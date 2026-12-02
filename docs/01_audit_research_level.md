# Audit: is the current work a research-level problem?

*Scope: everything tracked in `KG-Hybrid/` at commit `40f20cb`. Every number below was
re-derived from files in the repo or from a re-run of a baseline on the raw CSV.*

## 1. Verdict

**As it stands: no.** The problem (recommend a crop from 7 soil/weather numbers) is solved to
the noise floor by a single decision tree, so the benchmark cannot show that any method —
including KG-Hybrid — is better. The *direction* you describe (a recommender that handles
privacy, uncertainty, explanation, knowledge, simulation and real farm decisions) **is** a
research-level problem, but none of those parts exists in the code yet.

## 2. Evidence

### 2.1 The benchmark is saturated
| Model (single 5-fold stratified CV run, seed 0 — superseded by §2.1b) | Accuracy |
|---|---|
| Decision tree, depth 4 | 0.318 |
| **Decision tree, unpruned** | **0.9914 ± 0.0033** |
| Random forest, 100 trees | 0.9950 ± 0.0033 |

The test split has 330 rows, so **one misclassified sample = 0.30 %**. Every gap between the
models in the README (99.09 vs 99.39 vs 99.70) is 1–3 samples and far inside the CV standard
deviation. No significance test is reported.

#### 2.1b Repeated-seed audit (`python -m cropdss.run configs/paper1/kaggle_sanity.yaml`)
The table above is a *single* 5-fold run. The reproducible version (10 × 5-fold = 50 folds,
`results/kaggle_audit_s0_da356ec3_ace128fb/metrics.json`, clean git SHA recorded) gives:

| Model | Accuracy, mean [95 % CI over folds*] | Errors on the repo's frozen 330-row test split |
|---|---|---|
| Decision tree (unpruned) | **98.84 %** [98.67, 99.01] | 5 |
| Random forest (100) | 99.51 % [99.44, 99.59] | 1 |
| XGBoost (100) | 99.45 % [99.35, 99.56] | 3 |
| Logistic regression | 97.13 % [96.95, 97.30] | 7 |

\*Folds overlap, so these intervals are optimistic; the valid comparisons are the
Nadeau–Bengio tests: RF vs tree −0.67 pp (p = 0.017), XGBoost vs tree p = 0.072,
**RF vs XGBoost +0.06 pp (p = 0.75)**. On the frozen test split every pairwise McNemar test is
p > 0.2 except RF vs logistic regression (p = 0.031).

What this does and does not show:
* The benchmark separates "simple" from "ensemble" by <1 pp but **cannot rank the strong models**; the best baseline leaves ≈ 0.5 pp (≈ 1.6 test samples) of headroom.
* A shallow tree does **not** solve it (depth 4: 31.8 %; depth 8: 88.5 %; depth 10: 97.9 %; unpruned 98.9 %) — the classes need moderate-depth axis-aligned rules, which is consistent with a rule-based generator but does not prove one.
* **No near-duplicate leakage was found**: 0 duplicate rows, 0 conflicting labels, and the median distance from a test row to its nearest training row (0.393) equals the train-to-train value (0.391); 0 % of test rows lie within 0.05. (The research report listed this as a risk; the data says it is not one here.)
* KG-Hybrid is **not** in this run (needs torch + retraining); its comparison is still pending.

#### 2.1c What the simulated AgriField-Manipur file can and cannot support
`python -m cropdss.run configs/paper1/agrifield_audit.yaml` →
`results/agrifield_audit_s0_49bc2bcc_a7cc9213/metrics.json` (clean git SHA; every 3rd day per field; **10 seeds** as of 2026-12-02: crop recovery 15.1 % random rows, 15.1 % leave-district-out, 10.9 % last three months; suitability-label findings unchanged).

| Finding | Evidence |
|---|---|
| **One crop per field, fully balanced.** 260 fields, 52 crops, 5 districts; exactly 5 fields per crop and **exactly one field per crop per district**; soil type constant within a field. | `structure` block |
| **It is not a "which crop?" dataset.** Recovering the crop from the Kaggle-7 features gives only **15.2 %** (random rows), **14.9 %** (leave-district-out), **10.9 %** (train < Sep, test ≥ Sep) vs 1.9 % chance. The file records whether *the crop that was grown* suited its conditions; the counterfactual "what if another crop" is absent. | `crop_id_kaggle7` |
| **No leakage inflation from daily rows, no geographic shift either.** Random-row and leave-district accuracy are equal (15.2 vs 14.9). Because every district holds every crop under the same rules, leave-district-out is *not* a spatial-shift test (the crop–feature relation is identical everywhere). | same |
| **`crop_suitable` ≡ `suitability_score ≥ 82`** (0 mismatches); 86.7 % are "Yes". | `structure` |
| **The label is driven by climate/soil-moisture/pH, not by NPK or rainfall.** Leave-district-out accuracy (majority baseline 87.0 %): all inputs 99.28 %; **without N, P, K, rainfall 99.26 %**; N, P, K, rainfall + crop only 97.88 %; no crop 99.15 %; crop alone 87.02 %. NPK/rain add ≈ 0 once temperature, humidity, pH and soil moisture are known. | `suitability_label` |
| **The shipped generator rules do not reproduce this file's labels.** Re-applying `advisory_rules.yaml` (the v2025.1 rule: ≥ 3 of 4 range checks) agrees with only **70.8 %** of `crop_suitable` (rule says "Yes" 64.2 % vs file 87.0 %; 8,235 rows the file calls suitable that the rule rejects). The v2025.1 generator in the repo has no `suitability_score`, so **the generator that produced the v2025.3 CSV is not in the repo.** | `rules_v2025_1_vs_labels_v2025_3` |

Consequences for the plan (also recorded in ADR-005 and the sprint plan):
1. AgriField cannot be used as a crop-*selection* benchmark, nor as a spatial-shift benchmark as-is. Shift must be **induced** (perturb the rules/ranges and evaluate on the perturbed world) or taken from real data.
2. It *can* be a suitability-classification and label-dependence testbed — but a label that ignores N, P, K and rainfall cannot evaluate recommenders that rely on them.
3. For a controlled simulator with **known ground truth** (needed for Papers 2–3), regenerate data with the repo's v2025.1 generator + rules (self-consistent by construction) or obtain the v3 generator from the dataset authors; do not mix the v2025.3 CSV with the v2025.1 rules.
4. These are hypotheses I stated before running and two were **wrong** (I expected daily-row leakage and easy crop recovery; neither occurred) — report them as findings, not as design intent.


#### 2.1d The v2025.1 release files (`final_dataset.csv`, `ml_dataset.csv`) — checked 2026-12-01
Uploaded by the owner together with `config.yaml`, `fields_sample.csv` and `soil_by_district.csv`. The last three are byte-identical to the copies under `KG-Hybrid/data/raw/AgriField-Manipur_v2025.1/data/`.
* **They are the output of the bundled generator, reproduced exactly.** Running `code/agrifield_dataset_generator_full.py` (seed 42) in a scratch directory regenerated both CSVs with 0 differences. Nothing in them is measured.
* `final_dataset.csv`: 15 300 rows = 100 fields (20 per district, 5 districts) x 153 days (2025-06-01..2025-10-31), 52 crops, 18 columns, no nulls or duplicates; `ml_dataset.csv` is its first 14 columns, values identical. One crop per field; 2 fields per crop at most (many crops have 1).
* **Labels are almost constant:** `crop_suitable` is "Yes" in 98.9 % of rows (the v2025.3 file has 86.7 %); a depth-8 tree on features + crop scores 0.993 field-grouped accuracy vs 0.989 majority. `pest_risk` is Medium in 71 % of rows. Not usable as a supervised suitability benchmark.
* **Crop identification from the seven Kaggle-style features is near chance** (random forest, field-grouped 5-fold: 0.038 vs 0.019 chance), consistent with the v2025.3 audit (≈ 0.15 over 52 crops there).
* The value ranges (N 62-97, P 25-52, K 25-57, pH 5.75-7.07) come from a per-district soil table with small noise; N, P, K are not constant within a field but pH shows no day-to-day persistence (lag-1 autocorrelation -0.01), while temperature does (0.62).
Use: pipeline demo / simulator diagnostic only.

### 2.2 The ablations do not support the method
`outputs/ablation/a*_results.json` (test accuracy):

| Variant | Test acc |
|---|---|
| A1 w/o knowledge matrix | 0.9939 |
| A2 w/o adaptive gate | **0.9970** |
| A3 w/o XGBoost branch | 0.9939 |
| A4 w/o FT-Transformer branch | **0.9970** |
| A5 w/o distillation | 0.9909 |
| A6 w/o contrastive | 0.9939 |
| A7 w/o auxiliary losses | 0.9879 |
| Full KG-Hybrid (`cross_dataset_results.json`) | 0.9909 |

Removing the knowledge matrix, the gate, or an entire branch gives **equal or higher**
accuracy than the full model.

### 2.3 The robustness results contradict the claims
`outputs/robustness/*.json` — KG-Hybrid is the **worst or second-worst** model:

| Missing features | RF | XGB | FT-T | KG-Hybrid |
|---|---|---|---|---|
| 40 % | 0.603 | 0.632 | 0.481 | 0.443 |
| 60 % | 0.382 | 0.404 | 0.254 | 0.247 |

Zeroing one feature (worst case): RF 0.791, XGB 0.779, FT-T 0.679, **KG-Hybrid 0.624**.
The "83.8 % at 40 % missing" figure in the README comes from adding KNN imputation in front
of the model, which would help any model and is not a property of KG-Hybrid.

### 2.4 Two mechanisms do not do what the paper text says
`src/models/hybrid/knowledge_fusion.py`:

1. **The gate is a no-op in the forward pass.**
   `gate * c + (1 - gate) * c.detach()` is numerically `c` for every gate value; only the
   gradient path differs. It is not "gated attention".
2. **The knowledge matrix is a constant.** The 22×7 matrix is flattened, linearly projected
   to one 192-d vector and added (×0.1) to *every* sample. It never sees the input, so it
   cannot encode "this crop needs more rain than this field gets". It is a learned bias.
   Moreover the 0–1 scores in `build_knowledge_matrix.py` are hand-typed (with a `wheat`
   row for a crop that is not in the dataset), not derived from FAO/ICAR tables as the
   comment claims.

### 2.5 Figures were drawn from typed-in numbers (corrected 2026-12-01)
> **Correction.** An earlier version of this section called these figures "fabricated" and said
> they "contradict the result files". That was **wrong** and I retract it. I had compared them
> with only some of the saved files. Checked against everything saved at the original commit:
> * Fig. 2 ablation bars A1–A7: all seven match `outputs/ablation/a*_results.json` to two decimals.
> * Fig. 3 / Fig. 4 series (`[97.88, 71.88, 48.24, 27.52]`, early-exit sweep): match `outputs/tables/production_readiness_results.json` and `realworld_*.csv`.
> * Fig. 5 noise values and Fig. 8 parameters/latency: match `noise_results.json`, `comprehensive_comparison.csv`, `inference_params.json` (15 526 022 params).
> * **Only Fig. 6 ("SHAP importance" `[0.245, 0.198, …]`) has no matching saved artifact** I could find at that commit (a later repo, `tannirutarunkumar27/agriculture-`, stores real saved SHAP values).

What *is* a real problem:
1. **Traceability.** `generate_all_paper_figures.py` / `generate_light_paper_figures.py` contain literal arrays instead of reading the saved files, so a figure can drift from its source without anyone noticing (the reason for the numeric-literal lint).
2. **Saved runs disagree with each other about the same model.** KG-Hybrid "clean accuracy" is 97.88 % (`production_readiness_results.json`), 99.09 % (`cross_dataset_results.json`), 99.55 % (README, no file). Figures that mix files therefore mix runs. One canonical run per number is needed.
3. Fig. 6's SHAP values are unsupported by a saved artifact.

The figures and generators were removed in commit `57d8359`; they are recoverable from git history (`40f20cb`) and can be regenerated from the saved JSON/CSV once point 2 is resolved. Do not describe them as fabricated.

### 2.6 Other inconsistencies
* Test accuracy of the lightweight model: 99.32 % (README), 99.70 % (`lightweight_kg_hybrid_results.json`), 99.39 % (`production_pipeline_results.json`).
* README ablation names (A1 "No domain knowledge", A2 "No XGBoost leaves", …) differ from the result files (A2 = "w/o adaptive gate", A3 = "w/o XGBoost").
* `kg_hybrid_cv_scores.json` reports 92.7 % CV accuracy for the same model reported at 99 % on the test split.
* The XGBoost leaf embedding has 4 400 trees × 27 leaves × 128 dims ≈ 15.2 M parameters for 1 540 training rows — it can memorise.
* The AgriField-Manipur data (95 k rows, 52 crops) is present but **never used** by any script.
* "Uncertainty" is MC-dropout std with no calibration, coverage or OOD evaluation; "early exit" is an XGBoost-confidence threshold on a task where XGBoost is already ~99 % accurate.

## 3. What is salvageable
* A clean, reproducible train/val/test pipeline and several baselines.
* The AgriField generator and `advisory_rules.yaml` (real, citable rule content for a knowledge layer — kept).
* The engineering idea of an imputation + abstention + structured-output production wrapper.
* The honest negative result (§2.2–2.3) is itself publishable *if* framed as a benchmark/evaluation critique.

## 4. Decision
Stop optimising accuracy on Kaggle. Re-frame the project around the **decision problem**
(see `docs/02_roadmap_and_papers.md`) and treat the existing KG-Hybrid as a baseline.
