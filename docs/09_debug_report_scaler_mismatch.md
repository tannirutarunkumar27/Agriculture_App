# Debug report: production pipeline ignores feature scaling

## Reproduction
* **Expected:** `predict_single({"N": 90, "P": 42, …})` returns the crop for a field with those soil/weather values.
* **Actual:** inputs in physical units are fed to models trained on z-scores, so the result is meaningless.
* **Steps (re-run in this repo; random forest used as a stand-in because torch/xgboost are not installed in the review container — the bug is in the data path, not the model):**
  1. Train on `data/processed/train.csv` (z-scored).
  2. Predict `data/interim/test_raw.csv` (physical units) directly → **accuracy 0.045 (chance = 1/22), all 330 rows predicted "apple"**.
  3. Predict `scaler.transform(test_raw)` → **accuracy 0.997**.

## Root cause
`src/data/preprocessing.py` fits a `StandardScaler` and writes z-scored CSVs; XGBoost, FT-Transformer, the KNN imputer and the leaf extractor are all trained on those. `ProductionCropRecommender.predict_single` never loads `scaler.pkl`, so a farmer's `rainfall=210` is read as "210 standard deviations". It went unnoticed because `test_production_pipeline.py` builds its samples from the already-scaled `test.csv`. The pipeline's own `__main__` demo (raw values) was therefore broken too.

Secondary defects in the same function: `np.isnan(val)` is evaluated before `val == ""`, so an empty string raises `TypeError` instead of being "missing"; nothing rejected impossible values (pH 20, humidity 130 %, negative rainfall); a misspelt key (`"Ph"`) silently became a missing feature.

## Fix (minimal)
* New `src/inference/input_schema.py` (no torch/xgboost): `parse_features` (missing markers `None/""/whitespace/NaN`, numeric coercion, finite check, hard physical bounds → `InputError`, unknown keys rejected, training-range warnings) and `to_model_space` (apply fitted scaler, NaNs preserved).
* `production_pipeline.py`: load `scaler.pkl`; parse → scale → impute (imputer was fit on z-scored data, so it must see z-scored input); inputs outside the training range are flagged in `data_status` and **cannot take the XGBoost early exit**.

## Verification
* `python -m pytest KG-Hybrid/tests` → **20 passed** (round-trip test: real `scaler.pkl` applied to `train_raw.csv` reproduces `train.csv` to 1e-4).
* `py_compile` on both modules passes.
* **Not verified:** an end-to-end run of `ProductionCropRecommender` — it needs torch, xgboost and the model weights (no longer tracked). Do this in the first sprint (`docs/05_sprint_plan.md`).

## Not fixed here (tracked in `docs/03_code_review.md`)
Early exit still reports `uncertainty_std: 0.0` and `safety_alert: None`; confidence is uncalibrated; stage-2 gives no alert for confident wrong answers under imputation.

## Prevention
* Golden test with a raw-unit input through the full pipeline (needs weights; run in CI with a small fixture model).
* Make "physical units in, physical units out" the only public interface; keep z-scored arrays internal.
* Ship the scaler inside the model artifact so they cannot drift apart.
