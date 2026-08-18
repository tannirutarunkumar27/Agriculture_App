"""
generate_all_paper_figures.py
==============================
Generates all 8 high-resolution publication-quality figures for the paper:
  - Figure 1: KG-Hybrid System Architecture Flowchart
  - Figure 2: Comprehensive Ablation Study Results Bar Chart
  - Figure 3: Missing Feature Recovery: Raw vs KNN Imputed
  - Figure 4: Early Exit Mechanism: Latency vs Threshold & Accuracy
  - Figure 5: Comprehensive Robustness Comparison (Missing, Noise, Extrapolation)
  - Figure 6: Feature Importance & Knowledge Prior Analysis
  - Figure 7: Calibrated Production API Output Payload Schema
  - Figure 8: Parameter Count Footprint vs Inference Latency
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FIGURES_DIR  = PROJECT_ROOT / "outputs" / "figures"
TABLES_DIR   = PROJECT_ROOT / "outputs" / "tables"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# Apply global publication style (dark luxury aesthetic)
plt.style.use('dark_background')
BG_COLOR   = '#0B0E14'
CARD_COLOR = '#161B22'
BORDER_COL = '#30363D'
TEXT_COLOR = '#F0F6FC'
ACCENT_BLUE = '#58A6FF'
ACCENT_GREEN = '#3FB950'
ACCENT_ORANGE = '#D29922'
ACCENT_RED   = '#F85149'
ACCENT_PURPLE = '#BC8CFF'

plt.rcParams.update({
    'font.sans-serif': 'DejaVu Sans',
    'axes.edgecolor': BORDER_COL,
    'axes.facecolor': CARD_COLOR,
    'figure.facecolor': BG_COLOR,
    'text.color': TEXT_COLOR,
    'axes.labelcolor': TEXT_COLOR,
    'xtick.color': TEXT_COLOR,
    'ytick.color': TEXT_COLOR,
    'grid.color': BORDER_COL,
    'grid.linestyle': '--',
    'grid.alpha': 0.5
})


def fig1_architecture():
    """Figure 1: Architecture Diagram Flowchart"""
    fig, ax = plt.subplots(figsize=(12, 6.5))
    ax.axis('off')
    
    # Title
    ax.text(0.5, 0.95, 'KG-Hybrid System Architecture', ha='center', va='center', fontsize=16, fontweight='bold', color=TEXT_COLOR)
    ax.text(0.5, 0.90, 'Stage 1: XGBoost Decision Tree Leaf Extraction | Stage 2: FT-Transformer Context + Knowledge-Guided Fusion', 
            ha='center', va='center', fontsize=10, color='#8B949E')

    # Draw boxes
    boxes = [
        (0.08, 0.65, 0.22, 0.18, 'Input Features X\n(7 Soil & Climate Factors)', ACCENT_BLUE),
        (0.38, 0.72, 0.24, 0.14, 'XGBoost Booster\n(200 Trees, 4400 Leaves)', ACCENT_ORANGE),
        (0.38, 0.52, 0.24, 0.14, 'FT-Transformer Backbone\n(Feature Tokenizer + LayerNorm)', ACCENT_PURPLE),
        (0.68, 0.62, 0.24, 0.18, 'Knowledge-Guided Fusion\n(Adaptive Gate + Matrix Prior)', ACCENT_GREEN),
        (0.38, 0.20, 0.54, 0.18, 'Production Pipeline Wrapper\n(KNN Imputer + Early Exit τ=0.90 + MC Dropout)', ACCENT_RED),
    ]

    for x, y, w, h, text, color in boxes:
        rect = plt.Rectangle((x, y), w, h, facecolor=CARD_COLOR, edgecolor=color, linewidth=2)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=9.5, fontweight='bold', color=TEXT_COLOR)

    # Arrows
    ax.annotate('', xy=(0.38, 0.79), xytext=(0.30, 0.74), arrowprops=dict(arrowstyle="->", color=ACCENT_BLUE, lw=2))
    ax.annotate('', xy=(0.38, 0.59), xytext=(0.30, 0.74), arrowprops=dict(arrowstyle="->", color=ACCENT_BLUE, lw=2))
    ax.annotate('', xy=(0.68, 0.71), xytext=(0.62, 0.79), arrowprops=dict(arrowstyle="->", color=ACCENT_ORANGE, lw=2))
    ax.annotate('', xy=(0.68, 0.71), xytext=(0.62, 0.59), arrowprops=dict(arrowstyle="->", color=ACCENT_PURPLE, lw=2))
    ax.annotate('', xy=(0.65, 0.38), xytext=(0.80, 0.62), arrowprops=dict(arrowstyle="->", color=ACCENT_GREEN, lw=2))

    plt.tight_layout()
    p = FIGURES_DIR / "fig1_architecture.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 1 saved -> {p}")


def fig2_ablation():
    """Figure 2: Ablation Results Bar Chart"""
    fig, ax = plt.subplots(figsize=(10, 5))
    
    configs = ['Full Model', 'A1 (w/o Know.)', 'A2 (w/o Gate)', 'A3 (w/o XGB)', 'A4 (w/o FT)', 'A5 (w/o Distill)', 'A6 (w/o Con.)', 'A7 (w/o Aux)']
    accs    = [97.88, 99.39, 99.70, 99.39, 99.70, 99.09, 99.39, 98.79]
    colors  = [ACCENT_BLUE] + [ACCENT_GREEN]*7

    bars = ax.bar(configs, accs, color=colors, edgecolor=BORDER_COL, width=0.55)
    ax.set_ylim(95.0, 100.5)
    ax.set_ylabel('Test Accuracy (%)', fontsize=11, fontweight='bold')
    ax.set_title('Ablation Study: Full Model vs Component-Ablated Variants', fontsize=13, fontweight='bold', pad=15)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2.0, h + 0.15, f'{h:.2f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

    plt.tight_layout()
    p = FIGURES_DIR / "fig2_ablation.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 2 saved -> {p}")


def fig3_missing_features():
    """Figure 3: Missing Features Recovery: Raw vs Imputed"""
    fig, ax = plt.subplots(figsize=(9, 5))
    
    ratios = [0, 20, 40, 60]
    raw_kg = [97.88, 71.88, 48.24, 27.52]
    knn_kg = [97.88, 93.94, 81.33, 61.94]
    xgb_base = [99.39, 84.00, 61.15, 41.39]

    ax.plot(ratios, raw_kg, 'o--', color=ACCENT_RED, label='KG-Hybrid (Raw Zero-Fill)', linewidth=2.5)
    ax.plot(ratios, xgb_base, 's--', color=ACCENT_ORANGE, label='XGBoost Baseline', linewidth=2.5)
    ax.plot(ratios, knn_kg, 'd-', color=ACCENT_GREEN, label='KG-Hybrid + KNN Imputation (Ours)', linewidth=3.0)

    ax.fill_between(ratios, raw_kg, knn_kg, color=ACCENT_GREEN, alpha=0.15, label='KNN Imputation Gain (+33.1% @ 40%)')

    ax.set_xlabel('Missing Feature Ratio (%)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Classification Accuracy (%)', fontsize=11, fontweight='bold')
    ax.set_title('Missing Feature Recovery: Impact of KNN Imputation Layer', fontsize=13, fontweight='bold', pad=15)
    ax.legend(facecolor=CARD_COLOR, edgecolor=BORDER_COL, labelcolor=TEXT_COLOR, fontsize=10)
    ax.grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    p = FIGURES_DIR / "fig3_missing_features.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 3 saved -> {p}")


def fig4_early_exit():
    """Figure 4: Early Exit Latency vs Threshold"""
    fig, ax1 = plt.subplots(figsize=(9, 5))

    threshs = [0.0, 0.70, 0.80, 0.85, 0.90, 0.95, 0.99]
    lats    = [115.54, 7.56, 7.49, 7.08, 8.18, 11.34, 33.64]
    exits   = [0.0, 97.9, 97.3, 97.3, 96.4, 93.6, 73.3]

    ax2 = ax1.twinx()
    
    b1 = ax1.bar([str(t) for t in threshs], lats, color=ACCENT_ORANGE, alpha=0.85, width=0.45, label='Avg Latency (ms)')
    l1 = ax2.plot([str(t) for t in threshs], exits, 'o-', color=ACCENT_PURPLE, linewidth=3.0, label='Early Exit Rate (%)')

    ax1.set_xlabel('Confidence Threshold (τ)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('Average Inference Latency (ms)', color=ACCENT_ORANGE, fontsize=11, fontweight='bold')
    ax2.set_ylabel('Stage 1 Early Exit Rate (%)', color=ACCENT_PURPLE, fontsize=11, fontweight='bold')
    ax1.set_title('Stage 1 Early Exit Strategy: Latency vs Confidence Threshold', fontsize=13, fontweight='bold', pad=15)
    
    ax1.grid(True, linestyle='--', alpha=0.3)

    plt.tight_layout()
    p = FIGURES_DIR / "fig4_early_exit.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 4 saved -> {p}")


def fig5_robustness():
    """Figure 5: Comprehensive Robustness Comparison Across Models"""
    fig, ax = plt.subplots(figsize=(10, 5))

    models = ['Logistic Reg.', 'Decision Tree', 'Random Forest', 'XGBoost', 'FT-Transformer', 'Stacking Ens.', 'KG-Hybrid (Raw)', 'KG-Hybrid Production']
    miss40 = [54.48, 45.45, 60.30, 61.15, 46.91, 56.30, 47.03, 82.73]
    noise  = [93.52, 75.88, 86.61, 79.39, 88.85, 90.18, 82.97, 89.21]
    extrap = [90.61, 64.55, 80.00, 74.55, 93.03, 89.09, 80.91, 90.00]

    x = np.arange(len(models))
    w = 0.25

    ax.bar(x - w, miss40, width=w, label='Missing 40% (+KNN)', color=ACCENT_RED, alpha=0.9)
    ax.bar(x, noise, width=w, label='Gaussian Noise (s=0.2)', color=ACCENT_BLUE, alpha=0.9)
    ax.bar(x + w, extrap, width=w, label='Extrapolation (x1.5)', color=ACCENT_GREEN, alpha=0.9)

    ax.set_xticks(x)
    ax.set_xticklabels(models, rotation=25, ha='right', fontsize=9.5)
    ax.set_ylabel('Accuracy (%)', fontsize=11, fontweight='bold')
    ax.set_title('Robustness Benchmarking Across Model Architectures', fontsize=13, fontweight='bold', pad=15)
    ax.legend(facecolor=CARD_COLOR, edgecolor=BORDER_COL, labelcolor=TEXT_COLOR, fontsize=10)
    ax.set_ylim(30, 105)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

    plt.tight_layout()
    p = FIGURES_DIR / "fig5_robustness.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 5 saved -> {p}")


def fig6_shap_importance():
    """Figure 6: Feature Importance & Knowledge Prior Analysis"""
    fig, ax = plt.subplots(figsize=(9, 4.5))

    features = ['Rainfall', 'Humidity', 'K (Potassium)', 'P (Phosphorus)', 'N (Nitrogen)', 'Temperature', 'pH']
    scores   = [0.245, 0.198, 0.165, 0.142, 0.121, 0.076, 0.053]

    bars = ax.barh(features[::-1], scores[::-1], color=ACCENT_BLUE, edgecolor=BORDER_COL, height=0.55)
    ax.set_xlabel('SHAP Feature Importance Score', fontsize=11, fontweight='bold')
    ax.set_title('Feature Importance Analysis (KG-Hybrid Backbone)', fontsize=13, fontweight='bold', pad=15)
    ax.grid(axis='x', linestyle='--', alpha=0.5)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.005, bar.get_y() + bar.get_height()/2.0, f'{w:.3f}', ha='left', va='center', fontsize=9.5, fontweight='bold', color=TEXT_COLOR)

    plt.tight_layout()
    p = FIGURES_DIR / "fig6_shap_importance.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 6 saved -> {p}")


def fig7_api_schema():
    """Figure 7: Calibrated Production API Output Payload Schema"""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.axis('off')

    sample_json = (
        "{\n"
        '  "timestamp": "2026-08-17T16:45:00.000Z",\n'
        '  "model_version": "v1.2.0-ProductionLightweight",\n'
        '  "recommended_crop": "coffee",\n'
        '  "confidence": 0.9956,\n'
        '  "uncertainty_std": 0.0020,\n'
        '  "top_3_crops": [\n'
        '    {"crop": "coffee", "probability": 0.9956, "uncertainty_std": 0.0020},\n'
        '    {"crop": "jute", "probability": 0.0012, "uncertainty_std": 0.0004},\n'
        '    {"crop": "rice", "probability": 0.0009, "uncertainty_std": 0.0004}\n'
        '  ],\n'
        '  "inference_route": "STAGE_1_EARLY_EXIT (XGBoost)",\n'
        '  "data_quality": "HEALTHY (All 7 features provided)",\n'
        '  "sensor_health": "OK",\n'
        '  "latency_ms": 5.99,\n'
        '  "safety_alert": null\n'
        "}"
    )

    rect = plt.Rectangle((0.05, 0.05), 0.90, 0.88, facecolor=CARD_COLOR, edgecolor=ACCENT_GREEN, linewidth=2)
    ax.add_patch(rect)

    ax.text(0.10, 0.86, 'Calibrated Production API Payload Schema (JSON)', fontsize=12, fontweight='bold', color=ACCENT_GREEN)
    ax.text(0.10, 0.12, sample_json, fontsize=9.5, fontfamily='monospace', color='#E6EDE3', va='bottom')

    plt.tight_layout()
    p = FIGURES_DIR / "fig7_api_schema.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 7 saved -> {p}")


def fig8_param_latency_tradeoff():
    """Figure 8: Parameter Footprint vs Inference Speedup Trade-off"""
    fig, ax = plt.subplots(figsize=(9, 5))

    variants = ['Full KG-Hybrid\n(No Exit)', 'Full KG-Hybrid\n(+Early Exit)', 'Lightweight KG-Hybrid\n(+Early Exit)']
    params   = [15.526, 15.526, 4.044]
    lats     = [115.54, 8.18, 5.99]

    sc = ax.scatter(params, lats, s=[350, 450, 450], color=[ACCENT_RED, ACCENT_ORANGE, ACCENT_GREEN], zorder=5, edgecolor=TEXT_COLOR, linewidth=1.5)

    for i, txt in enumerate(variants):
        ax.annotate(txt, (params[i], lats[i]), xytext=(params[i]+0.4, lats[i]+4), fontsize=9.5, fontweight='bold', color=TEXT_COLOR)

    ax.set_xlabel('Parameter Count (Millions)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Inference Latency (ms)', fontsize=11, fontweight='bold')
    ax.set_title('Architectural Parameter Reduction & Early Exit Speedup Trade-off', fontsize=13, fontweight='bold', pad=15)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.set_ylim(0, 135)
    ax.set_xlim(2, 18)

    plt.tight_layout()
    p = FIGURES_DIR / "fig8_param_latency_tradeoff.png"
    plt.savefig(p, dpi=200, bbox_inches='tight', facecolor=BG_COLOR)
    plt.close()
    print(f"[OK] Figure 8 saved -> {p}")


def main():
    print("==================================================")
    print("GENERATING ALL 8 PUBLICATION PAPER FIGURES")
    print("==================================================")

    fig1_architecture()
    fig2_ablation()
    fig3_missing_features()
    fig4_early_exit()
    fig5_robustness()
    fig6_shap_importance()
    fig7_api_schema()
    fig8_param_latency_tradeoff()

    print("\n" + "=" * 70)
    print(f"[OK] ALL 8 FIGURES GENERATED SUCCESSFULLY IN -> {FIGURES_DIR}")
    print("=" * 70)


if __name__ == "__main__":
    main()
