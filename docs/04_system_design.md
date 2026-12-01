# System design: crop recommendation as a decision system

*Status: proposal. Every number marked (assumption) is a planning guess to be replaced by
measurement. The research claims behind the design are in
`docs/research/reports/Crop recommendation research gaps.md` and are unverified until its Appendix A is worked.*

## 1. Requirements

### Functional
| ID | Requirement | Serves paper |
|---|---|---|
| F1 | Input: field context (location/agro-zone, season, soil test or sensors, optional farm size, irrigation, budget/risk preference). Missing values allowed and *flagged*, not silently imputed. | 1, 3 |
| F2 | Output: a **set** of feasible crops with a stated coverage level (e.g. 90 %), ranked by risk-adjusted expected net return, each with a rule trace and a computed explanation. | 3, 4, 5 |
| F3 | Hard feasibility layer: crops outside their agronomic envelope (EcoCrop-style temperature/pH/rainfall/soil limits) are excluded and the exclusion is explained; **rule-violation rate** is logged for every recommendation. | 2 |
| F4 | Abstain / "get a soil test" when the set is too large or inputs are outside the training range. | 3 |
| F5 | Feedback capture: what the farmer/extension officer planted and the realised outcome (opt-in). | 4, 5 |
| F6 | Offline experiment platform: reproduce every table/figure in every paper from a config + seed. | all |
| F7 | Optional: federated training across zones/organisations with privacy accounting and an attack audit. | 6 |
| F8 | Optional: process-model ensemble (PCSE/WOFOST) producing yield distributions, assimilated with remote-sensing when available. | 4 |

### Non-functional
| Quality | Target |
|---|---|
| Latency | p95 < 500 ms per recommendation on a CPU VM (assumption); the model is tabular, so this is easy. A process-model ensemble is **off the request path** (pre-computed per zone/season). |
| Connectivity | Must degrade gracefully: cached zone tables and a lightweight model usable offline in an app/extension-officer tablet; SMS/voice front-ends are channel adapters, not new logic. |
| Languages | Text lives in message catalogues (English + Meitei/Hindi/others as agreed); numbers/units never embedded in strings. |
| Reproducibility | Every result carries `git_sha + data_hash + config + seed`; no number in a paper may be typed by hand (lesson from the hard-coded figures removed in `57d8359`). |
| Privacy | Farm locations are coarsened to agro-zone/district by default; raw field-level data stays with its owner when federated. |
| Safety | A recommendation is advice, never a guarantee; abstention and uncertainty are first-class outputs. No `uncertainty = 0.0` placeholders. |
| Cost | Single small VM + object storage (assumption: < USD 50/month for a pilot). |

### Constraints
Small team, academic timeline, Python/PyTorch/XGBoost already in use; no verified real yield/price
data for Manipur yet (biggest risk, see Decision 2 in the research report); GitHub access from the
agent session is currently broken (403), so CI must run elsewhere until fixed.

## 2. High-level design

```
              ┌──────────── Channels (thin adapters) ────────────┐
              │  Web/PWA   Extension-officer app   SMS/voice (later) │
              └───────────────────────┬──────────────────────────┘
                                      │ JSON, physical units, locale
                         ┌────────────▼────────────┐
                         │  Recommendation API      │  FastAPI, stateless
                         │  1 validate+scale        │  (input_schema.py already exists)
                         │  2 feasibility filter ◄──┼── Knowledge service (rules + EcoCrop-derived envelopes, versioned)
                         │  3 yield/price/cost dist ◄┼── Context store (zone tables, forecasts, prices, cost-of-cultivation)
                         │  4 base model(s) → probs │  ◄── Model registry (versioned artifacts)
                         │  5 calibrate + conformal │  ◄── Calibration sets per zone/season
                         │  6 mean–CVaR ranking     │
                         │  7 explain + rule trace  │
                         └───────┬─────────────┬───┘
                                 │             │ events
                       response  │             ▼
                                 │      ┌──────────────┐
                                 │      │ Feedback log │ (append-only)
                                 │      └──────┬───────┘
                                 ▼             ▼
                      farmer / officer   ┌─────────────────────────────────────────────┐
                                         │ Research platform (offline, same code path)  │
                                         │  data/ → splits/ → train/ → eval/ → report/  │
                                         │  Paper 1 protocol · 2 knowledge · 3 conformal│
                                         │  4 economics · 5 XAI · 6 federated (Flower)  │
                                         └─────────────────────────────────────────────┘
        Optional, off the request path:  Twin service (PCSE/WOFOST ensemble + EnKF) → writes yield distributions to Context store
```

**Key design principle:** the serving path and the experiment path share *one* library (`cropdss/`), so a number
in a paper and a number served to a farmer come from the same function.

## 3. Components

| Component | Responsibility | Notes |
|---|---|---|
| `input_schema` | Parse, validate, scale; flag missing/out-of-range | Exists (`KG-Hybrid/src/inference/input_schema.py`, tested). |
| Knowledge service | Feasibility envelopes and advisory rules with **provenance** (source, version, licence); returns pass/fail/margin per feature | Replace the hand-typed 22×7 matrix. Seed from EcoCrop-style envelopes and `advisory_rules.yaml`; provenance mandatory so Paper 2 can run the shuffled-prior control. |
| Base models | Tuned GBDT (default), FT-Transformer, KG-Hybrid (baseline), optional mask-aware model for missing data | All behind one `predict_proba(X, mask)` interface; equal tuning budgets. |
| Calibrator + conformal | Temperature scaling; split/APS/RAPS, class-conditional and weighted (shift) variants | Needs a **held-out calibration set per zone/season**; with ~100 rows/class classwise coverage is noisy → report set size and coverage with CIs. |
| Economics module | Price/yield/cost distributions → net-return samples → mean–CVaR ranking *within* the conformal set | Input data availability for Manipur is unverified (assumption). |
| Explainer | TreeSHAP/KernelSHAP/counterfactuals computed from the served model; rule trace from the knowledge service | Every explanation stores model hash, background set and seed; unit test forbids numeric literals in explanation templates. |
| Twin service (optional) | Ensemble crop-model runs conditioned on assimilated observations | Only labelled "digital twin" if a synchronisation loop exists; otherwise call it "scenario simulator". |
| Federated layer (optional) | Flower/FedTree-style training; DP accounting; membership/attribute-inference audit | Natural clients = agro-zones/organisations, not random splits of Kaggle. |
| Feedback log | Append-only record of recommendation, choice, outcome | Consent captured; locations coarsened. |

## 4. Data model (core tables)

```
field_context(id, zone_id, season, soil{N,P,K,pH,OC,...}, soil_source{lab|sensor|map}, weather_ref, created_at)
crop_envelope(crop_id, feature, min, opt_lo, opt_hi, max, source, source_version, licence)
recommendation(id, field_context_id, model_hash, calib_hash, coverage_target, set[crop_id], ranking[crop_id,score,cvar], abstained, explain_ref, created_at)
rule_trace(recommendation_id, crop_id, rule_id, status{pass|fail|margin}, value, threshold)
outcome(recommendation_id, planted_crop_id, yield, price, cost, reported_by, consent)
experiment_run(id, paper_id, git_sha, data_hash, split_id, config_json, seed, metrics_json, artifact_uri)
```

## 5. API contract (v1 sketch)

`POST /v1/recommend`
```json
{ "zone": "IMPHAL_WEST", "season": "kharif",
  "soil": {"N": 90, "P": 42, "K": 43, "ph": 6.5},
  "weather": {"temperature": 24.5, "humidity": 82, "rainfall": 203},
  "risk_preference": "moderate", "locale": "en" }
```
Response (all values computed; missing → explicit):
```json
{ "recommendations": [ {"crop": "rice", "net_return_mean": 0, "cvar_10": 0, "in_set": true,
                         "rule_trace": [{"rule": "ph_range", "status": "pass", "margin": 0.7}],
                         "explanation": {"method": "treeshap", "model_hash": "…", "top_features": []}} ],
  "coverage_target": 0.90, "set_size": 3, "abstained": false,
  "data_quality": {"missing": ["K"], "out_of_training_range": []},
  "versions": {"model": "…", "knowledge": "…", "calibration": "…"} }
```
Errors: `422` with `InputError` message for impossible/malformed values (already implemented in `input_schema`).

## 6. Experiment platform (what makes six papers cheap)

* `configs/<paper>/<exp>.yaml` → `python -m cropdss.run <config>` → `results/<run_id>/{metrics.json,preds.parquet,figs/}`; figures are produced only from `metrics.json`.
* Shared pieces built once in Paper 1: dataset registry with hashes; split generators (random, group, **leave-district, leave-year**); shift diagnostics; missingness simulators (MCAR/MAR/MNAR with a mask); statistics (repeated-seed CIs, paired bootstrap, Nadeau–Bengio correction).
* CI runs fast unit tests and a smoke experiment on a 200-row fixture; full experiments run on a manual/nightly job.

## 7. Scale and reliability
Pilot load is tiny (assumption: < 1 request/s peak, < 10⁵ recommendations/year). One stateless API container, SQLite/Postgres, object storage for artifacts; scale vertically. Reliability work is about **correctness**, not throughput: input validation, version pinning (`versions` in every response), reproducible artifacts, and monitoring for drift (input range, set size, abstention rate, feedback-reported regret).

## 8. Trade-offs
| Decision | Chosen | Alternative | Why / cost |
|---|---|---|---|
| Base model | Tuned GBDT default, others as comparison | KG-Hybrid as headline | Literature and our ablations say deep/hybrid rarely beats GBDT on small tabular data; keep hybrid only if it wins under shift (Paper 2). |
| Uncertainty | Conformal sets (+ temperature scaling) | MC-dropout / evidential | Only conformal gives a finite-sample coverage statement; MC-dropout kept as a *critiqued baseline* (Paper 3). |
| Knowledge | Feasibility **filter + features** with provenance | Learned constant bias | Input-dependent, auditable, testable; cost is curating sourced rules. |
| Economics | Mean–CVaR inside the set | Profit as a classifier feature | Separates agronomic feasibility from economics; needs price/cost data we may not have. |
| Twin | Off-path scenario ensemble; label "twin" only with assimilation | Real-time twin | Avoids over-claiming; saves effort. |
| Federated | Benchmark with natural clients; not in serving path | Federated serving | Serving is simple centrally; FL is a research contribution and a data-governance option. |
| Serving stack | FastAPI + stateless container | Serverless/mobile on-device | Simplest; on-device model is a later offline option (GBDT exports small). |

## 9. What I would revisit as it grows
* Real data access (yield, price, cost) — may force a different region or label target.
* Whether coarse zone-level calibration is enough or per-district calibration sets are needed.
* On-device inference for offline use; SMS/voice channels; consent and data-protection review before collecting feedback.
* Replacing the hand-built economics module with forecast models once price series are available.
