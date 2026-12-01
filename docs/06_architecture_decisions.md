# Architecture decision records

All ADRs are **Proposed** (2026-12-01) and need sign-off from the project authors (the `Deciders`).
Evidence: `docs/01_audit_research_level.md`, `docs/03_code_review.md`, `docs/04_system_design.md`,
and the research report (citations there are unverified summaries — treat literature-based
reasoning below as *inference* until its Appendix A is checked).

---

## ADR-001: Demote KG-Hybrid to a baseline; tuned GBDT is the default base model
**Status:** Proposed · **Deciders:** authors

**Context.** Local evidence: an unpruned decision tree gets 99.14 ± 0.33 % in 5-fold CV; six of seven ablations match or beat the full model; the gate is a forward no-op and the knowledge bias is a constant; KG-Hybrid is last under missing-feature and single-feature tests. Literature (unverified summaries) says trees usually match or beat deep/hybrid models on small tabular data.

| Option | Complexity | Cost | Evidence for it |
|---|---|---|---|
| A. Keep KG-Hybrid as headline | High | Time spent defending an unsupported claim | None in repo |
| **B. GBDT default, KG-Hybrid/FT-T as comparisons** | Low | Lose the "novel architecture" story | Matches our data and the tabular literature |
| C. Rebuild hybrid with real knowledge mechanism | Med–High | Weeks | Only justified if it wins under shift |

**Decision.** B now; C only as an experiment inside Paper 2, kept if and only if it beats tuned GBDT on leave-region/leave-year splits with paired tests.
**Consequences.** Easier: honest ablation table, small deployable model. Harder: paper contribution must come from evaluation/knowledge/uncertainty, not architecture. Revisit after Paper 2.
**Actions.** [ ] equal-budget tuning harness · [ ] keep KG-Hybrid code under `baselines/` with its limitations documented.

---

## ADR-002: Conformal prediction sets (with calibration) instead of MC-dropout for uncertainty
**Status:** Proposed

**Context.** Current "uncertainty" is MC-dropout std with a fixed threshold, no coverage or calibration evaluation; early exit reports `uncertainty_std: 0.0`. Per the notes, only (split) conformal methods give a finite-sample coverage guarantee for a *set* of crops; MC-dropout and evidential methods give none.

| Option | Complexity | Guarantee | Notes |
|---|---|---|---|
| A. MC-dropout (status quo) | Low | None | Needs dropout nets; weak on tabular GBDT |
| B. Deep ensembles / Bayesian NN | Med | None (empirical) | Cost ×N |
| **C. Temperature scaling + split/APS/RAPS conformal (classwise/weighted variants)** | Low–Med | Marginal coverage under exchangeability | Needs a calibration set per zone/season; guarantee weakens under shift |

**Decision.** C; keep MC-dropout only as a critiqued baseline (Paper 3).
**Consequences.** Output becomes a set with a stated coverage; abstention when set is large. Classwise coverage is noisy at ~100 rows/class → report set size and CIs. Exchangeability fails across regions → use weighted/group-aware calibration and *measure* the gap.
**Actions.** [ ] calibration split policy · [ ] coverage/set-size/selective-risk metrics · [ ] remove hard-coded `0.0` uncertainty.

---

## ADR-003: Knowledge = sourced feasibility filter + input-dependent features (not a learned constant)
**Status:** Proposed

**Context.** `knowledge_matrix` is hand-typed, includes a non-dataset crop (`wheat`), is flattened to one vector added to every sample, and is trainable (so it is overwritten). It cannot encode field-vs-crop compatibility and has no provenance.

| Option | Auditable | Input-dependent | Provenance |
|---|---|---|---|
| A. Constant bias (status quo) | No | No | None |
| **B. Envelope rules → (i) hard mask, (ii) features `margin(feature, crop)`, (iii) optional soft penalty/monotone constraints** | Yes (rule trace) | Yes | Required field per rule |
| C. Knowledge graph + reasoner | Yes | Yes | Heavy; resources unverified |

**Decision.** B, with source/version/licence stored per rule; Paper 2 compares *no knowledge / hand-set / sourced / shuffled-prior* priors and reports **hard-violation rate**.
**Consequences.** Easier: explanations and a first-class agronomic metric. Harder: curating sourced envelopes (EcoCrop-style data licence is unverified); some crops lack data.
**Actions.** [ ] rule schema + loader · [ ] port `advisory_rules.yaml` · [ ] agronomist-labelled audit set.

---

## ADR-004: One shared library for serving and experiments; results only from metrics files
**Status:** Proposed

**Context.** Figures were drawn from typed-in arrays (mostly matching saved files, but untraceable; one SHAP chart had no saved source) and different saved runs gave different accuracies for the same model (97.88 / 99.09 / README 99.55); README numbers conflicted with result files; the production path silently skipped the scaler because tests used pre-scaled data.

| Option | Pros | Cons |
|---|---|---|
| A. Separate research scripts + service (status quo) | Fast to write | Drift, duplicated logic |
| **B. `cropdss/` package used by API and experiments; figures/tables generated from `results/<run>/metrics.json`; CI check that fails on numeric literals in plotting/report code** | Single source of truth, reproducible | Up-front refactor |

**Decision.** B. Every run records `git_sha`, `data_hash`, config, seed. Paper tables are generated artifacts.
**Consequences.** Easier: reviewer-proof reproducibility. Harder: stricter workflow.
**Actions.** [ ] `pyproject.toml`, drop `sys.path` hacks (24 files) · [ ] `run` CLI · [ ] literal-number lint · [ ] pre-commit.

---

## ADR-005: Evaluation protocol — group/spatial/temporal splits, repeated seeds, proper missingness; Kaggle is a sanity check only
**Status:** Proposed

**Context.** 330-row test set ⇒ 1 sample = 0.30 %; single seed; test reused for ≥15 comparisons; "missing" = 0 in z-space (mean imputation); "×1.5 extrapolation" scales z-scores.

**Decision.**
1. Report on **real or well-characterised data** with leave-district and leave-year splits (AgriField-Manipur as a *controlled simulator* with leave-field/-district/-rule-perturbation splits; real yield-derived labels once a source is chosen).
2. ≥10 seeds/repeats, CIs, paired bootstrap/McNemar, Nadeau–Bengio corrected tests; model/threshold selection on validation only; test touched once per paper.
3. Missingness via MCAR/MAR/MNAR simulators **with a mask** given to models that can use it.
4. Shift tests in physical units.
5. Kaggle reported only as a labelled sanity check with duplicate audit.

**Amendment 2026-12-01 (from `results/agrifield_audit_*`).** Point 1's "leave-district/-field on AgriField" is **not a shift test**: every district holds one field per crop under identical rules, and leave-district accuracy equals random-row accuracy (14.9 % vs 15.2 % for crop-ID). Shift on AgriField must be *induced* (rule/range perturbation, temporal split) and labelled as such; spatial shift needs real data. AgriField also lacks counterfactual suitability for non-grown crops, so it cannot rank crops.
**Consequences.** Smaller headline numbers, credible claims; negative results become publishable. Depends on obtaining real labelled data (open risk).
**Actions.** [ ] split registry · [ ] simulators · [ ] stats module · [ ] run Kaggle duplicate audit.

---

## ADR-006: Use the term "digital twin" only with a synchronisation loop
**Status:** Proposed

**Context.** Surveys (via the notes) require a physical entity, a virtual entity and a bidirectional near-real-time link; a static classifier or dashboard does not qualify. No peer-reviewed crop *ranking* from an assimilated crop-model ensemble was found, but that rests on few searches.

| Option | Effort | Claim |
|---|---|---|
| A. Call the recommender a digital twin | None | Likely rejected by reviewers |
| B. Call it a decision-support system; drop "twin" | None | Honest |
| **C. Build PCSE/WOFOST ensemble + EnKF assimilation (Sentinel-2 LAI) as an optional module; call *that* a twin** | High | Defensible, potential Paper 4 extension |

**Decision.** B everywhere today; revisit C after Paper 4's economics core exists. Until then use "scenario simulator" for any crop-model runs.
**Consequences.** Removes an over-claim; keeps an upgrade path. **Actions.** [ ] check twin-ranking novelty with a systematic search before claiming it.

---

## ADR-007: Federated learning is a benchmark with natural clients, outside the serving path
**Status:** Proposed

**Context.** Existing FL crop papers (per notes) mostly split the Kaggle file into emulated farms and report ~92–99 %; federated XGBoost reportedly beats federated deep models on non-IID tabular data (unverified). Serving is cheap centrally, so FL buys nothing at inference.

| Option | Verdict |
|---|---|
| A. FedAvg on random Kaggle splits | Not publishable at a good venue (per notes) |
| B. Federated serving/online learning | Complexity without need |
| **C. Benchmark: natural agro-zone/organisation clients, leave-zone-out and cold-start, FedAvg/FedProx/SCAFFOLD/personalised/clustered/federated-GBDT, DP accounting + membership/attribute-inference audit** | Fits Paper 6; depends only on Paper 1 data |

**Decision.** C, run in parallel with Papers 2–5. Clients must come from genuinely distinct sources; if none exist, drop the FL claim (Decision 7 in the research report).
**Actions.** [ ] choose client definition · [ ] Flower baseline · [ ] privacy audit protocol.

---

## Open questions the authors must answer
Real-data anchor and label target · whether human studies are in scope (ethics/budget) · venue tier and APC budget · who owns the agronomist review of rules.
