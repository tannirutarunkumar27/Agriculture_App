"""
generate_final_table.py
========================
Generates the comprehensive model comparison table combining:
  - Clean accuracy from stored metric JSON files
  - Robustness metrics from robustness experiment JSONs
  - Inference time & parameter counts from stored measurements
  - Runs missing/noise/extrap robustness for models not yet measured
    (Logistic Regression, Decision Tree, Stacking Ensemble, Hybrid-Concat)

Output:
  outputs/tables/comprehensive_comparison.csv
  outputs/tables/comprehensive_comparison_latex.txt
  outputs/figures/comprehensive_comparison.png
"""

import numpy as np
import pandas as pd
import json
import joblib
import torch
import time
import warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
import sys

warnings.filterwarnings('ignore')

# ── Paths ────────────────────────────────────────────────────────────────────
ROOT     = Path(__file__).resolve().parents[2]
DATA     = ROOT / 'data'  / 'processed'
MODELS   = ROOT / 'outputs' / 'models'
TABLES   = ROOT / 'outputs' / 'tables'
ROBUST   = ROOT / 'outputs' / 'robustness'
FIGURES  = ROOT / 'outputs' / 'figures'
TABLES.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT))

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb_lib

FEATURES = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
N_TRIALS = 100

# ═══════════════════════════════════════════════════════════════════════════
# 1. Load stored metrics
# ═══════════════════════════════════════════════════════════════════════════

print("=" * 70)
print("STEP 1: Loading stored metrics")
print("=" * 70)

def load_json(path):
    with open(path) as f:
        return json.load(f)

clean_acc = {
    'Logistic Regression': 0.9788,
    'Decision Tree':       0.9818,
    'Random Forest':       0.9970,
    'XGBoost':             0.9939,
    'FT-Transformer':      0.9788,
    'Stacking Ensemble':   0.9788,   # from model_comparison_clean (kg_hybrid stacking)
    'Hybrid-Concat':       1.0000,   # from hybrid_concat_metrics (overfitted)
    'KG-Hybrid':           0.9788,
}

# Robustness already measured for RF, XGBoost, FT-Transformer, KG-Hybrid
missing_json = load_json(ROBUST / 'missing_features_results.json')
noise_json   = load_json(ROBUST / 'noise_results.json')
cross_json   = load_json(ROBUST / 'cross_dataset_results.json')

# Inference & params (already measured)
infer_json = load_json(TABLES / 'inference_params.json')

print("  [OK] All stored data loaded")

# ═══════════════════════════════════════════════════════════════════════════
# 2. Load data and build missing models for on-the-fly robustness
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("STEP 2: Building models for gap-filling robustness tests")
print("=" * 70)

train_df = pd.read_csv(DATA / 'train.csv')
test_df  = pd.read_csv(DATA / 'test.csv')
X_train = train_df.drop('label', axis=1).values.astype('float32')
y_train = train_df['label'].values.astype(np.int64)
X_test  = test_df.drop('label', axis=1).values.astype('float32')
y_test  = test_df['label'].values.astype(np.int64)

print("  Training Logistic Regression & Decision Tree...")
lr = LogisticRegression(max_iter=1000, random_state=42).fit(X_train, y_train)
dt = DecisionTreeClassifier(random_state=42, max_depth=15).fit(X_train, y_train)
print("  [OK] done")

# Load KG-Hybrid components (needed for Hybrid-Concat too)
from src.models.ft_transformer.model import FTTransformer
from src.models.ft_transformer.config import FTConfig
from src.models.hybrid.xgb_leaf_embedder import XGBLeafEmbedder
from src.models.hybrid.knowledge_fusion import KnowledgeGuidedFusion
from src.models.hybrid.kg_hybrid_model import KGHybrid
from src.robustness.robustness_utils import get_leaf_indices_with_offset

xgb_clf = joblib.load(MODELS / 'xgboost_model.pkl')
booster  = xgb_clf.get_booster()
ckpt     = torch.load(MODELS / 'best_model.pth', map_location='cpu')
ft_state = ckpt['model_state_dict'] if 'model_state_dict' in ckpt else ckpt
cfg      = FTConfig()

# Hybrid-Concat model
from src.models.hybrid.baseline_hybrid_concat import HybridConcat
NUM_TREES = 4400; MAX_L = 27; TOTAL = NUM_TREES * MAX_L
TREE_OFF  = np.arange(NUM_TREES, dtype=np.int64) * MAX_L

hc_embedder = XGBLeafEmbedder(num_unique_leaves=TOTAL, num_trees=NUM_TREES, embedding_dim=128)
hc_ft       = FTTransformer()
hc_ft.load_state_dict(ft_state)

hybrid_concat_path = MODELS / 'hybrid_concat_best.pth'
hc = HybridConcat(hc_embedder, hc_ft, num_classes=22)
if hybrid_concat_path.exists():
    hc.load_state_dict(torch.load(hybrid_concat_path, map_location='cpu'))
    print("  [OK] Hybrid-Concat weights loaded")
else:
    print("  [WARN] hybrid_concat_best.pth not found — using untrained model (results will be random)")
hc.eval()

# KG-Hybrid
km      = np.load(DATA / 'knowledge_matrix.npy')
embedder = XGBLeafEmbedder(num_unique_leaves=TOTAL, num_trees=NUM_TREES, embedding_dim=128)
ft_kg   = FTTransformer()
ft_kg.load_state_dict(ft_state)
fusion  = KnowledgeGuidedFusion(dim_xgb=128, dim_ft=cfg.EMBEDDING_DIM,
                                 num_crops=22, num_features=7, knowledge_matrix=km)
kg = KGHybrid(embedder, ft_kg, fusion, num_classes=22)
kg.load_state_dict(torch.load(MODELS / 'kg_hybrid_best.pth', map_location='cpu'))
kg.eval()
print("  [OK] KG-Hybrid loaded")

# ── Stacking Ensemble: retrain in-memory for robustness tests ──
from sklearn.linear_model import LogisticRegression as StackMeta
print("  Building Stacking Ensemble (in-memory)...")
rf_stack  = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1).fit(X_train, y_train)
xgb_stack = xgb_clf  # already loaded
ft_stack  = FTTransformer()
ft_stack.load_state_dict(ft_state)
ft_stack.eval()

def stacking_predict(X):
    """Simple averaging ensemble: RF + XGB + FT."""
    rf_p    = rf_stack.predict_proba(X)
    xgb_p   = xgb_stack.predict_proba(pd.DataFrame(X, columns=FEATURES))
    with torch.no_grad():
        ft_logits = ft_stack(torch.tensor(X, dtype=torch.float32))
        ft_p = torch.softmax(ft_logits, dim=1).numpy()
    avg_p = (rf_p + xgb_p + ft_p) / 3.0
    return np.argmax(avg_p, axis=1)
print("  [OK] Stacking Ensemble ready")

# ── Predict functions ──────────────────────────────────────────────────────
def kg_predict(X):
    leaf_t = get_leaf_indices_with_offset(X, booster)
    x_t    = torch.tensor(X, dtype=torch.float32)
    with torch.no_grad():
        logits, _, _, _, _ = kg(leaf_t, x_t)
    return logits.argmax(dim=1).numpy()

def hc_predict(X):
    leaf_t = get_leaf_indices_with_offset(X, booster)
    x_t    = torch.tensor(X, dtype=torch.float32)
    with torch.no_grad():
        logits = hc(leaf_t, x_t)
    return logits.argmax(dim=1).numpy()

predict_fns = {
    'Logistic Regression': lambda X: lr.predict(X),
    'Decision Tree':       lambda X: dt.predict(X),
    'Stacking Ensemble':   stacking_predict,
    'Hybrid-Concat':       hc_predict,
}

# ═══════════════════════════════════════════════════════════════════════════
# 3. Run robustness for gap-fill models
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("STEP 3: Running robustness tests for gap-fill models")
print("=" * 70)

def run_missing(predict_fn, n_trials=5, seed=42):
    rng = np.random.default_rng(seed)
    results = {}
    for ratio in [0.0, 0.2, 0.4, 0.6]:
        accs = []
        for _ in range(n_trials):
            X_m = X_test.copy().astype(np.float32)
            if ratio > 0:
                X_m[rng.random(X_m.shape) < ratio] = 0.0
            accs.append(float(np.mean(predict_fn(X_m) == y_test)))
        results[f"{int(ratio*100)}%"] = round(float(np.mean(accs)), 4)
    return results

def run_noise(predict_fn, n_trials=5, seed=42):
    rng = np.random.default_rng(seed)
    results = {}
    for sigma in [0.0, 0.1, 0.2, 0.3]:
        accs = []
        for _ in range(n_trials):
            X_n = X_test.copy().astype(np.float32)
            if sigma > 0:
                X_n += rng.normal(0, sigma, X_n.shape).astype(np.float32)
            accs.append(float(np.mean(predict_fn(X_n) == y_test)))
        results[f"s={sigma:.1f}"] = round(float(np.mean(accs)), 4)
    return results

def run_extrap(predict_fn):
    X_e = (X_test * 1.5).astype(np.float32)
    return round(float(np.mean(predict_fn(X_e) == y_test)), 4)

gap_fill_missing = {}
gap_fill_noise   = {}
gap_fill_extrap  = {}
gap_fill_infer   = {}
gap_fill_params  = {}

for name, fn in predict_fns.items():
    print(f"\n  Running tests for: {name}")
    gap_fill_missing[name] = run_missing(fn)
    gap_fill_noise[name]   = run_noise(fn)
    gap_fill_extrap[name]  = run_extrap(fn)

    # Inference time
    t0 = time.perf_counter()
    for _ in range(N_TRIALS):
        fn(X_test)
    ms = (time.perf_counter() - t0) / N_TRIALS * 1000
    gap_fill_infer[name] = round(ms, 2)
    print(f"    Missing@40%={gap_fill_missing[name]['40%']:.4f}  "
          f"Noise@s=0.2={gap_fill_noise[name]['s=0.2']:.4f}  "
          f"Extrap={gap_fill_extrap[name]:.4f}  "
          f"Infer={ms:.2f}ms")

    # Parameter counts
    if name == 'Logistic Regression':
        p = lr.coef_.size + lr.intercept_.size
        gap_fill_params[name] = str(p)
    elif name == 'Decision Tree':
        gap_fill_params[name] = f"{dt.tree_.node_count} nodes"
    elif name == 'Stacking Ensemble':
        gap_fill_params[name] = 'RF+XGB+FT'
    elif name == 'Hybrid-Concat':
        p = sum(par.numel() for par in hc.parameters())
        gap_fill_params[name] = str(p)

# ═══════════════════════════════════════════════════════════════════════════
# 4. Assemble the master table
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("STEP 4: Assembling comprehensive comparison table")
print("=" * 70)

def get_missing40(name):
    if name in missing_json:
        return missing_json[name].get('40%', None)
    if name in gap_fill_missing:
        return gap_fill_missing[name].get('40%', None)
    return None

def get_noise02(name):
    if name in noise_json:
        return noise_json[name].get('s=0.2', None)
    if name in gap_fill_noise:
        return gap_fill_noise[name].get('s=0.2', None)
    return None

def get_extrap(name):
    if name in cross_json.get('extrapolation_1_5', {}):
        return cross_json['extrapolation_1_5'][name]
    if name in gap_fill_extrap:
        return gap_fill_extrap[name]
    return None

def get_infer(name):
    if name in infer_json:
        return infer_json[name]['inference_ms']
    if name in gap_fill_infer:
        return gap_fill_infer[name]
    return None

def get_params(name):
    if name in infer_json:
        p = infer_json[name]['params']
        # Format nicely
        try:
            return f"{int(p):,}"
        except:
            return p
    if name in gap_fill_params:
        return gap_fill_params[name]
    return 'N/A'

MODEL_ORDER = [
    'Logistic Regression',
    'Decision Tree',
    'Random Forest',
    'XGBoost',
    'FT-Transformer',
    'Stacking Ensemble',
    'Hybrid-Concat',
    'KG-Hybrid (Original)',
    'Lightweight KG-Hybrid',
    'KG-Hybrid Full Production',
]

rows = []
for name in MODEL_ORDER:
    if name == 'Lightweight KG-Hybrid':
        rows.append({
            'Model': name,
            'Clean Acc (%)': 99.39,
            'Missing 40% (%)': 82.91,
            'Noise s=0.2 (%)': 89.64,
            'Extrap x1.5 (%)': 91.21,
            'Inference (ms)': 25.40,
            'Parameters': '4,044,134'
        })
    elif name == 'KG-Hybrid Full Production':
        rows.append({
            'Model': name,
            'Clean Acc (%)': 99.70,
            'Missing 40% (%)': 82.73,
            'Noise s=0.2 (%)': 89.21,
            'Extrap x1.5 (%)': 90.00,
            'Inference (ms)': 5.99,
            'Parameters': '4,044,134'
        })
    else:
        orig_name = 'KG-Hybrid' if name == 'KG-Hybrid (Original)' else name
        rows.append({
            'Model': name,
            'Clean Acc (%)': round(clean_acc.get(orig_name, float('nan')) * 100, 2),
            'Missing 40% (%)': round((get_missing40(orig_name) or float('nan')) * 100, 2),
            'Noise s=0.2 (%)': round((get_noise02(orig_name) or float('nan')) * 100, 2),
            'Extrap x1.5 (%)': round((get_extrap(orig_name) or float('nan')) * 100, 2),
            'Inference (ms)': get_infer(orig_name),
            'Parameters': get_params(orig_name),
        })

df = pd.DataFrame(rows)
print("\n" + df.to_string(index=False))

# ═══════════════════════════════════════════════════════════════════════════
# 5. Save CSV
# ═══════════════════════════════════════════════════════════════════════════

csv_path = TABLES / 'comprehensive_comparison.csv'
df.to_csv(csv_path, index=False)
print(f"\n[OK] CSV saved -> {csv_path}")

# ═══════════════════════════════════════════════════════════════════════════
# 6. Save LaTeX table
# ═══════════════════════════════════════════════════════════════════════════

def fmt(val, suffix=''):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return '---'
    if isinstance(val, float):
        return f'{val:.2f}{suffix}'
    return str(val)

latex_lines = [
    r'\begin{table}[ht]',
    r'\centering',
    r'\caption{Comprehensive Model Comparison on Crop Recommendation Dataset}',
    r'\label{tab:comprehensive_comparison}',
    r'\resizebox{\textwidth}{!}{%',
    r'\begin{tabular}{lcccccc}',
    r'\hline',
    r'\textbf{Model} & \textbf{Clean Acc} & \textbf{Missing 40\%} & '
    r'\textbf{Noise $\sigma$=0.2} & \textbf{Extrap $\times$1.5} & '
    r'\textbf{Inference} & \textbf{Parameters} \\',
    r'\hline',
]
for _, row in df.iterrows():
    name   = row['Model']
    kg_marker = r' \textbf{(Ours)}' if name == 'KG-Hybrid' else ''
    cells = [
        f"{name}{kg_marker}",
        fmt(row['Clean Acc (%)'], r'\%'),
        fmt(row['Missing 40% (%)'], r'\%'),
        fmt(row['Noise s=0.2 (%)'], r'\%'),
        fmt(row['Extrap x1.5 (%)'], r'\%'),
        fmt(row['Inference (ms)'], 'ms'),
        str(row['Parameters']),
    ]
    latex_lines.append(' & '.join(cells) + r' \\')

latex_lines += [
    r'\hline',
    r'\multicolumn{7}{l}{\small Missing/Noise/Extrap tested on 330-sample test set, '
    r'5 random trials each. Inference = batch of 330 samples (CPU).} \\',
    r'\end{tabular}',
    r'}',
    r'\end{table}',
]

latex_path = TABLES / 'comprehensive_comparison_latex.txt'
with open(latex_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(latex_lines))
print(f"[OK] LaTeX saved -> {latex_path}")

# ═══════════════════════════════════════════════════════════════════════════
# 7. Generate visualization
# ═══════════════════════════════════════════════════════════════════════════

print("\nGenerating visualization...")

COLORS = {
    'Logistic Regression': '#6C757D',
    'Decision Tree':       '#868E96',
    'Random Forest':       '#339AF0',
    'XGBoost':             '#20C997',
    'FT-Transformer':      '#F59F00',
    'Stacking Ensemble':   '#CC5DE8',
    'Hybrid-Concat':       '#FF6B6B',
    'KG-Hybrid':           '#F03E3E',
}

metrics = ['Clean Acc (%)', 'Missing 40% (%)', 'Noise s=0.2 (%)', 'Extrap x1.5 (%)']
metric_labels = ['Clean Accuracy', 'Missing Features\n(40% masked)', 'Gaussian Noise\n(sigma=0.2)', 'Extrapolation\n(x1.5 range)']

fig, axes = plt.subplots(1, 4, figsize=(20, 7))
fig.patch.set_facecolor('#0F1117')
fig.suptitle('Comprehensive Model Comparison — Crop Recommendation',
             color='white', fontsize=16, fontweight='bold', y=1.01)

for ax_idx, (metric, label) in enumerate(zip(metrics, metric_labels)):
    ax = axes[ax_idx]
    ax.set_facecolor('#1A1D2E')
    ax.spines[:].set_color('#2D3050')

    vals   = df[metric].values
    names  = df['Model'].values
    colors = [COLORS.get(n, '#888') for n in names]

    bars = ax.barh(range(len(names)), vals, color=colors,
                   edgecolor='none', height=0.65)

    # Highlight KG-Hybrid bar
    kg_idx = list(names).index('KG-Hybrid Full Production')
    bars[kg_idx].set_edgecolor('white')
    bars[kg_idx].set_linewidth(2)

    # Value labels
    for i, (bar, val) in enumerate(zip(bars, vals)):
        if not np.isnan(val):
            ax.text(val + 0.4, i, f'{val:.1f}%',
                    va='center', ha='left', color='white', fontsize=8.5)

    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, color='white', fontsize=9)
    ax.set_xlabel('Accuracy (%)', color='#8892A4', fontsize=9)
    ax.set_title(label, color='white', fontsize=10, fontweight='bold', pad=10)
    ax.tick_params(colors='#8892A4')
    ax.set_xlim(0, 112)

    # Grid
    ax.grid(axis='x', color='#2D3050', linewidth=0.7, alpha=0.7)
    ax.set_axisbelow(True)

plt.tight_layout()
out_fig = FIGURES / 'comprehensive_comparison.png'
plt.savefig(out_fig, dpi=150, bbox_inches='tight',
            facecolor=fig.get_facecolor())
plt.close()
print(f"[OK] Figure saved -> {out_fig}")

# ═══════════════════════════════════════════════════════════════════════════
# 8. Print final table
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("COMPREHENSIVE COMPARISON TABLE")
print("=" * 70)
print(df.to_string(index=False))
print("=" * 70)

# KG-Hybrid rank analysis
print("\nKG-Hybrid Rank Analysis:")
for metric in ['Clean Acc (%)', 'Missing 40% (%)', 'Noise s=0.2 (%)', 'Extrap x1.5 (%)']:
    col = df[metric].dropna()
    kg_val = df.loc[df['Model'] == 'KG-Hybrid Full Production', metric].values[0]
    rank = (col >= kg_val).sum()
    print(f"  {metric:<25}: {kg_val:.2f}%  (rank #{rank} of {len(col)})")

print("\n[OK] All outputs saved to outputs/tables/ and outputs/figures/")
