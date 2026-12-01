# Code review — KG-Hybrid (`KG-Hybrid/src`)

*Reviewed at commit `57d8359` (after cleanup). Method: read the model, training, inference and
robustness code; confirm suspected bugs with a command where possible. "Confirmed" means I ran
or measured it; "By reading" means I traced the code but did not execute training (weights are
no longer in git and torch/xgboost are not installed in this container).*

## Summary
The pipeline hygiene is better than average (split is stratified and seeded, scaler/encoder and
KNN imputer are fit on train only). But the model's two defining mechanisms are inert, the
production path has a data-scaling bug that makes real inputs meaningless, and the evaluation
protocol cannot support any claim of improvement. **Verdict: Request changes** — do not build
the next papers on this code until items 1–6 are fixed.

## Critical issues
| # | File : line | Issue | Status |
|---|---|---|---|
| 1 | `inference/production_pipeline.py:143-154` (+ `__main__`) | **Scaler never applied.** XGBoost, the FT-Transformer and the KNN imputer were all fit on `data/processed/train.csv`, which is z-scored (first row `-1.33, 0.42, …`), but `predict_single` passes raw user values (`P=55, K=40, rainfall=210`) straight in. Real inputs are read as z-scores of 55 and 210. `test_production_pipeline.py` reads the already-standardised `test.csv`, so the tests pass while the real API is wrong. | Confirmed |
| 2 | `models/hybrid/knowledge_fusion.py:63-67` | **Gate is a forward-pass no-op**: `g*c + (1-g)*c.detach() == c`. The "adaptive gate" cannot change predictions (only gradients). | Confirmed (algebra) |
| 3 | `knowledge_fusion.py:44-46` | **Knowledge is an input-independent constant.** `knowledge_matrix` → `Linear` → one 192-d vector added to every sample (×0.1). It cannot express crop-vs-field compatibility. It is also `requires_grad=True`, so the "prior" is overwritten by training. | Confirmed (by reading) |
| 4 | `robustness/robustness_utils.py:34-37, 56` | **Hard-coded `NUM_TREES=4400`, `MAX_LEAVES_PER_TREE=27`**, while `train_kg_hybrid.py:79` derives max-leaves from data. After any retrain the two silently disagree, and `np.clip(raw, 0, TOTAL-1)` hides the out-of-range indices instead of failing. | By reading |
| 5 | `train_kg_hybrid.py:61-76` | **Stacking leakage.** Leaf indices for the *training* rows come from an XGBoost fit on those same rows (near-perfect, in-sample). The embedder therefore learns leaf paths that are cleaner than at test time — consistent with the poor missing-feature/noise results. Needs out-of-fold leaf features. | By reading |
| 6 | `train_kg_hybrid.py:183-190` | **Self-distillation from a moving, noisy teacher.** `logits_ft = ft_model(X_ft)` uses the same `ft_model` that is being fine-tuned (`optimizer` includes `ft_model.parameters()`), in `train()` mode (dropout on). The XGBoost teacher is in-sample on train (near one-hot). Distillation therefore adds little signal, which matches the A5 ablation (no gain). | By reading |
| 7 | `production_pipeline.py:132-138` | **Input validation bug.** `np.isnan(val)` is evaluated before `val == ""`, so an empty-string or non-numeric field raises `TypeError` instead of being treated as missing. No range checks at all (negative rainfall, pH 20 accepted). | Confirmed |
| 8 | `production_pipeline.py:158-176` | **Early exit reports `uncertainty_std: 0.0` and `safety_alert: None`.** Zero uncertainty is a claim, not a measurement, and the exit rule is raw (uncalibrated) XGBoost max-prob ≥ 0.90 on a model that is in-sample-overconfident. | By reading |
| 9 | Stage-2 path with imputed input | Under imputation the pipeline falls back to a model that scores 44 % at 40 % missing (raw), yet only alerts if MC-dropout std > 0.15 or confidence < 0.6. A confidently wrong answer gets no alert; the only warning is the generic "sensor fault" text. | By reading |

## Evaluation / reproducibility
| # | Issue | Why it matters |
|---|---|---|
| 10 | Single seed (42), single split, no repeated runs or CIs. Seeding happens as an **import side-effect** of `models/ft_transformer/config.py:177`. | Differences of 1–3 test samples cannot be distinguished from seed noise. |
| 11 | Model selection by **val accuracy with strict `>`** on 330 rows, while LR scheduling uses val **loss**. `best_epoch` 3 for A1 is first-to-hit, not best. | Selection is noise-driven; the two criteria can disagree. |
| 12 | The **same 330-row test split** is used to compare ≥ 15 variants/thresholds (A1–A7, lightweight, concat, early-exit thresholds). | Implicit test-set tuning; reported maxima are optimistically biased. |
| 13 | "Missing feature" test sets cells to `0.0` **in standardised space** (`test_missing_features.py:37`), i.e. **mean imputation**, not missingness. Models are not given a missingness mask. | Measures sensitivity to mean-imputation, not to missing sensors; unfair to any model that could use a mask. No MCAR/MAR/MNAR distinction. |
| 14 | Extrapolation test multiplies *standardised* features by 1.5 (`test_cross_dataset.py`), not the physical value. | The "x1.5 beyond training range" label is wrong: z-scores are scaled, which is not a physical shift. |
| 15 | `kg_hybrid_cv_scores.json` (92.7 % ± 2.4) vs 99 % test accuracy for the same model. | Unexplained 6-point gap; either CV was run with a different recipe or the test split is easier. Investigate before quoting either. |
| 16 | 24 modules mutate `sys.path`; no package/`pyproject`; `test_*.py` files are heavy experiment scripts with no assertions (pytest would try to run them); no CI. | Fragile imports; no regression safety net. |

## Security
| # | File | Issue | Severity |
|---|---|---|---|
| 17 | 20+ call sites (`grep torch.load / joblib.load`) | `torch.load` without `weights_only=True` and `joblib.load` of pickles execute arbitrary code if an artifact is tampered with. This matters the moment weights are distributed (Releases/Zenodo) or in a federated setting where clients exchange models. | Medium |
| 18 | removed README snippet (`zipfile.extractall`) | Extracting an untrusted zip without path checks (zip-slip). Removed with the zips; do not reintroduce. | Low |
| 19 | `production_pipeline.py` | No authentication, rate-limit or input schema — fine for a script, not for the "API" the figures advertised. | Info |

## Performance
* `train_kg_hybrid.py:183-188` rebuilds a pandas DataFrame and an XGBoost `DMatrix` **per batch** for the distillation teacher; precompute teacher margins once.
* `EmbeddingBag(118 800 × 128)` ≈ 15.2 M parameters for 1 540 training rows — over-parameterised by four orders of magnitude; a hashed or per-tree-pooled embedding would be far smaller.
* MC-dropout flips global module state (`enable_mc_dropout`) — not thread-safe for a server.

## What looks good
* Stratified, seeded 70/15/15 split saved to `data/interim`; scaler and label encoder fit on train only.
* KNN/median imputer fit on train only.
* Ablation scripts write one JSON per variant; robustness results are saved as JSON (which is how the disagreements between the README and the saved results were caught).
* Distillation KL uses the correct `log_target=True` form and T² scaling.

## Fix order (feeds `docs/05_sprint_plan.md`)
1. Apply scaler in production path; add a golden test with a raw-unit input.
2. Replace the gate with a real mechanism **or delete it**; make knowledge input-dependent (feature-vs-crop compatibility scores) and report rule-violation rate.
3. Out-of-fold leaf features (or drop the leaf branch); remove self-distillation or use a frozen teacher.
4. Evaluation harness: repeated seeds + group/spatial CV + paired tests; proper MCAR/MAR/MNAR missingness with mask; physical-unit shift tests.
5. Input schema validation; calibrated confidence; no `0.0` uncertainty.
6. `weights_only=True`, XGBoost native JSON model, `pyproject.toml`, pytest with assertions, CI.
