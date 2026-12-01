# Testing strategy

## 1. Where we are
| Area | State |
|---|---|
| Automated tests | **52 pytest tests pass** (`python -m pytest` from repo root). `KG-Hybrid/tests/` (26): 20 for `input_schema` (parsing, validation, scaler round-trip) and 6 for data integrity (split sizes, disjointness, stratification, no duplicate rows, processed = scaler(raw), scaler fit on train only). `tests/` (26): `cropdss` splits (disjointness, group leakage), stats (McNemar known values, bootstrap null/effect, Nadeau–Bengio conservatism), missingness (rates, MAR/MNAR dependence, block groups, no mutation, reproducibility), numeric-literal lint (incl. regression on the removed figure arrays), run-record provenance, seeding. Of the §4 list: **covered** — 1 (split integrity), 7 (missingness), 11 (statistical-test sanity); **partial** — 2 (scaler fit on train only; no fit-spy yet), 6 (`set_seed` determinism; no end-to-end `metrics.json` determinism test yet), 10 (numeric-literal lint done; report-from-metrics check not yet). **Not started** — 3 (metrics), 4 (conformal), 5 (calibration), 8 (explanations), 9 (rule-violation). |
| What those prove | The *data pipeline is sound*: no row leakage across splits, scaler fit on train only, stale artefacts would be caught. Real strength of the repo. |
| What is untested | Everything involving torch/xgboost/weights: models, training loops, production pipeline end-to-end, robustness harness, figure/report generation. Existing `src/**/test_*.py` files are **experiment scripts**, not tests (no assertions; pytest would execute them). |
| CI | None. (Also: the agent session cannot push — GitHub 403 — so CI must be set up by the owner.) |

## 2. Bugs found so far → the test that would have caught each
| Bug (see `03_code_review.md`) | Test that prevents recurrence | Type | Status |
|---|---|---|---|
| Production path never scaled inputs | Scaler round-trip (`test_scaler_reproduces_processed_training_rows`) + **golden end-to-end**: raw-unit sample for each crop family → expected crop with a small fixture model | unit + integration | unit ✅, golden ⬜ |
| `np.isnan("")` crash / no range checks / silent typo keys | Parametrised validation tests | unit | ✅ |
| Figures from hard-coded arrays; README ≠ JSON | **Numeric-literal lint** on `figures/`, `report/` code + **report-from-metrics test** (every number in a generated table appears in a `metrics.json`) | static + integration | ⬜ |
| Constant knowledge bias; gate no-op | **Mechanism tests**: (a) changing input changes the knowledge contribution; (b) a random-prior control must change predictions; (c) `gate≠1` must change forward output — these *fail today* by design | unit (torch) | ⬜ |
| Leaf-constant mismatch (`NUM_TREES`, `MAX_LEAVES`, silent `np.clip`) | Test that leaf-index range check **raises** instead of clipping; test constants equal values derived from the booster | unit | ⬜ |
| Self-distillation from a moving teacher | Test teacher parameters are frozen / `requires_grad=False` and in `eval()` during loss computation | unit (torch) | ⬜ |
| Early exit reports uncertainty `0.0` | Output-schema test: uncertainty is `None` or a measured value, never a placeholder constant | unit | ⬜ |

## 3. Test pyramid for this project
```
              ┌ E2E / golden (few) ──────────────────────────────┐
              │ raw JSON → API → set + rule trace + explanation  │  fixture model, 5–10 cases
              └──────────────────────────────────────────────────┘
            ┌ Integration (some) ──────────────────────────────────┐
            │ train tiny model on 200-row fixture → calibrate →    │
            │ conformal set → report generation from metrics.json  │  < 60 s, CPU
            └──────────────────────────────────────────────────────┘
        ┌ Unit (many, fast) ─────────────────────────────────────────┐
        │ input schema · knowledge rules · split generators ·        │
        │ missingness simulators · metrics · conformal scores ·      │  < 10 s total
        │ economics (CVaR) · explanation templates                   │
        └────────────────────────────────────────────────────────────┘
```

## 4. ML-specific tests (the part that protects the papers)
1. **Split integrity / leakage** (✅ exists for random split). Add for each new split generator: leave-district, leave-year, leave-field → *no* district/year/field appears in both train and test; test fails if group column is missing.
2. **Preprocessing leakage:** scaler/imputer/encoder `fit` called only on train indices (spy on `fit`); results unchanged when test rows are permuted or removed.
3. **Metric correctness:** compare our accuracy/ECE/Brier/coverage/set-size/CVaR against sklearn or hand-computed tiny cases; edge cases (empty set, single class, ties).
4. **Conformal guarantee tests:** on synthetic exchangeable data with a known model, empirical coverage over many repeats ∈ [1−α, 1−α+1/(n+1)+tolerance] (marginal); on a deliberately shifted calibration set, assert the *measured* coverage gap is reported, not hidden. Class-conditional variant: per-class coverage ≥ 1−α−tol with n large enough.
5. **Calibration:** temperature scaling must not change argmax; ECE on a known over-confident synthetic model decreases.
6. **Determinism:** same `(config, seed)` → bit-identical `metrics.json` on CPU; different seeds → different but within CI. Seeding must be explicit in `run()`, never an import side effect (today it is — `ft_transformer/config.py:177`).
7. **Missingness simulators:** MCAR rate ≈ target; MAR/MNAR depend on the stated variable; a mask is returned; the original array is not mutated.
8. **Explanation faithfulness:** SHAP additivity (`sum(φ)+base ≈ f(x)`), deletion-curve monotonicity on a synthetic linear model, counterfactuals respect HARD_BOUNDS and feasibility rules.
9. **Rule-violation metric:** a recommendation outside an envelope is counted; a shuffled-prior control is a different, reproducible object.
10. **Report integrity:** parse generated LaTeX/CSV tables → every number maps to a `metrics.json` key (with rounding). No numeric literals in plotting code (AST scan, allow-list for axis limits/ticks).
11. **Statistical-test sanity:** paired bootstrap on identical predictions gives p≈1 / CI containing 0; on a model that is strictly better by construction gives CI excluding 0.

## 5. API tests (when FastAPI exists)
Contract (OpenAPI schema snapshot) · 422 for invalid inputs · versions block always present · idempotent for identical input · latency smoke (< 500 ms on fixture, assumption) · no PII/exact location in logs · fuzz the input schema (hypothesis).

## 6. Coverage targets (realistic)
* `input_schema`, splits, simulators, metrics, conformal, economics: **≥ 90 % line, 100 % branch on validation paths**.
* Model code: mechanism/shape/determinism tests rather than a % target.
* Experiment scripts: smoke-run on fixture in CI; full runs manual.

## 7. CI (to be configured by the repo owner)
```
on: push, pull_request
jobs:
  fast:   ruff/black --check · pytest -m "not slow" (unit + data integrity)      # every push
  fixture: pytest -m integration (tiny model, CPU, < 2 min)                      # every PR
  nightly: reproduce Paper-1 protocol on fixture; compare metrics.json hashes    # scheduled
  lint:   numeric-literal lint, no hard-coded paths, pickle/torch.load(weights_only) check
```
Markers: `unit`, `integration`, `slow`, `needs_weights`.

## 8. What cannot be tested yet (and why)
| Item | Blocker | Plan |
|---|---|---|
| `ProductionCropRecommender` end-to-end, stage-2 neural path, MC-dropout | torch/xgboost not installed in this review container; model weights no longer tracked | Build a **tiny fixture model** (10 epochs, 200 rows) in CI so golden tests need no release artefact. |
| Real-world accuracy / calibration on farm data | No real yield/price/outcome data identified for Manipur | First sprint decision (Decision 2). Until then tests use synthetic generators with known truth. |
| Human-study instruments, farmer usability | Needs ethics approval and partners | Usability test plan separate from automated tests. |
| Federated privacy attacks | Needs multi-client data and an agreed threat model | Unit-test DP accounting math; attack audit is an experiment, not a unit test. |
| GitHub-side CI | Agent session has no push access (403) | Owner reconnects GitHub, then adds the workflow file. |

## 9. First 10 tests to write (ordered by value/effort)
1. golden raw-unit → API response (fixture model) 2. numeric-literal lint 3. leaf-index range raises
4. group-split disjointness 5. MCAR/MAR/MNAR simulator 6. conformal coverage on synthetic data
7. determinism of `run()` 8. SHAP additivity 9. `weights_only=True` loader test (rejects arbitrary pickle) 10. report-from-metrics check
