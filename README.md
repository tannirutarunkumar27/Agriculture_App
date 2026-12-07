# Agriculture App — Crop Recommendation Research

> **Status (honest):** research prototype being re-scoped. The first-generation model
> (KG-Hybrid) is kept as a *baseline*. Its earlier headline claims were **not** supported by
> the repository's own result files — see [`docs/01_audit_research_level.md`](docs/01_audit_research_level.md).
> The research direction and paper plan are in [`docs/`](docs/).

## Try the farmer app

**Preview link: <https://claude.ai/artifact/XuGDVYbnPWWoKu3tcULbcH>** (Crop Advisor, 12 languages). This is a preview copy hosted on claude.ai: the district picker,
fields and advice work there, but GPS location, the live NASA climate call and sign-in need the real deployment
(see [`app/README.md`](app/README.md)). The owner may need to share the page from its Share menu before others can open it.
The advice is not validated on farms.

## Goal

Recommend **which crop a farmer should grow**, taking into account everything a real decision
needs: soil and weather, uncertainty, explanations, agronomic knowledge, privacy-preserving
learning across farms (federated), a simulation/digital-twin layer, economics and
sustainability — and evaluate it on benchmarks where models can actually be told apart.

## What is in the repo today

```
KG-Hybrid/
  data/raw/Crop_recommendation.csv      Kaggle crop dataset (2,200 rows, 22 crops) — SATURATED, see audit
  data/raw/AgriField-Manipur_v2025.3/   simulated field-level data, 95k rows, 52 crops — audited (docs/01 §2.1c):
                                        NOT a crop-selection or spatial-shift benchmark; label ignores NPK/rainfall
  data/raw/AgriField-Manipur_v2025.1/   generator code + advisory rules (reusable knowledge source)
  data/{interim,processed}/             fixed train/val/test split (seed 42, 70/15/15) + scaler/encoder
  src/                                  data, baselines, FT-Transformer, KG-Hybrid, ablation, robustness, inference
  outputs/{tables,robustness,ablation}  result JSON/CSV files (source of truth for numbers)
  outputs/figures                       diagrams and confusion matrices
docs/                                   audit, research report, roadmap, design docs
```

Model weights are **not** committed (see `.gitignore`); regenerate with the training scripts.

## Results actually recorded in the repo (test split, 330 rows; 1 sample = 0.30 %)

| Model | Test accuracy | Source |
|---|---|---|
| Random Forest | 0.9970 | `outputs/robustness/cross_dataset_results.json` |
| XGBoost | 0.9939 | same |
| KG-Hybrid (full) | 0.9909 | same |
| FT-Transformer | 0.9879 | same |

All differences are 1–3 samples. Reproducible audit (`python -m cropdss.run configs/paper1/kaggle_sanity.yaml`,
10×5-fold CV, `results/*/metrics.json`): unpruned decision tree **98.84 %**, random forest **99.51 %**,
XGBoost **99.45 %** (RF vs XGBoost p = 0.75), logistic regression 97.13 %.
**These numbers do not rank the models.** Under missing-feature and noise stress tests the
KG-Hybrid is not better than the baselines (`outputs/robustness/*.json`).

## Quick start

```bash
cd KG-Hybrid
pip install -r requirements.txt
python src/data/split.py
python src/knowledge/build_knowledge_matrix.py
python src/models/hybrid/extract_xgb_leaves.py
python src/models/hybrid/train_kg_hybrid.py
```

## Reproducing the experiments (`cropdss`)

```bash
pip install -r requirements-lock.txt          # exact tested versions (Python 3.13)
python -m pytest -q                           # 140+ tests, a few minutes at most
scripts/ci_local.sh                           # BEFORE pushing: CI's exact environment (fresh clone, Python 3.12, requirements-lock.txt, ruff + pytest)
python -m cropdss.run configs/paper1/kaggle_sanity.yaml        # Paper 1: repeated-CV audit
python -m cropdss.run configs/paper3/conformal_kaggle.yaml     # Paper 3: conformal under missing inputs (first pass)
python -m cropdss.run configs/paper3/missing_models_kaggle.yaml  # Paper 3: model-side handling x conformal methods
python -m cropdss.run configs/paper2/knowledge_kaggle.yaml     # Paper 2 (needs data/external/ecocrop.rds, see cropdss/ecocrop.py)
```
Results land in `results/<run>/metrics.json` with git SHA, data hash and seed (see `results/README.md`).
Documentation index: `docs/README.md`; per-paper goals and status: `docs/11_paper_goals.md`.

## Farmer app (`app/`)
An installable web app (PWA) with a small API: farmers answer up to nine picture questions (six core, three optional soil ones) in one of 12 Indian languages (with read-aloud) and see which crops suit the field, why, and which decision factors were NOT considered. It is guidance only and has not been validated on farms; translations are machine drafts awaiting native-speaker review. See `app/README.md` and `docs/44_farmer_app.md`.

## Data limits and validation status
No field-measured N, P, K, rain-gauge rainfall or humidity-logger data from several states, and no real expert review, are in this repository; the papers say so. What exists instead: real DES/UPAg district yields for Kerala, Tamil Nadu and Manipur, **gridded** NASA POWER weather, **modelled** SoilGrids soil (pH, total N, organic C, clay, sand; no P or K) in `data/soil/`, a multi-site field-data schema and validator, and an expert-review toolkit with pre-declared acceptance criteria. See `docs/48` (audit), `docs/49` (field campaign protocol), `docs/50` (expert protocol), `docs/51` (soil results and what still needs the owner).

## License
MIT (add a `LICENSE` file before publishing).
