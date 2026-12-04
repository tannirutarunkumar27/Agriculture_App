# Goals for every paper (living document)

*Status as of 2026-12-01, branch `claude/festive-gauss-18ymqe`. "Evidence" points at committed `results/*/metrics.json`
(each run records git SHA, data hash, config, seed). Venue ideas come from `docs/research/reports/` and are **unverified**.
Numbering follows `docs/02_roadmap_and_papers.md`; note that the separate repo `tannirutarunkumar27/agriculture-` uses
"Paper 2" for a different (cereal-legume regression) paper.*

Legend — **Done**: code + tests + a committed result. **Groundwork**: code + result, claim not yet testable on real data.
**Not started**: no code. **Blocked**: needs something only the owner can supply (see `docs/research/reports/Research plan inputs and data access.md`).

| # | Paper | Status |
|---|---|---|
| 1 | Benchmark audit + evaluation protocol | **Groundwork** (two evidence runs) |
| 2 | Knowledge under shift | **Groundwork** (hypothesis not supported on Kaggle) |
| 3 | Conformal sets + missing data | **Groundwork, improved** (method comparison done; still Kaggle + digits only) |
| 4 | Risk-aware economic ranking (+ safe continual learning) | **Groundwork, synthetic only** (`docs/15`); real claim **blocked** (no cost series) |
| 5 | Verifiable explanations + farmer study | **Groundwork** (computational kernel, `docs/20`); farmer study **blocked** (ethics) |
| 6 | Federated benchmark | **Groundwork** (numpy simulator, real natural clients, `docs/18`; DP-FedAvg + membership audit, `docs/19`); no federated benefit shown |

---

## Paper 1 — Benchmark audit and evaluation protocol
**Goal.** Show how much the Kaggle crop-recommendation protocol overstates progress and publish a protocol that can rank models.
**Falsifiable claims.**
* C1: on Kaggle, strong models are not separable within noise. *Evidence so far:* RF 99.51 %, XGB 99.45 % (Nadeau–Bengio p = 0.75); best baseline leaves ≈ 0.5 pp headroom (`results/kaggle_audit_*`).
* C2: no near-duplicate leakage inflates it. *Evidence:* 0 duplicates, test→train distance equals train→train (same run).
* C3: AgriField-Manipur is not a crop-selection or spatial-shift benchmark, its label ignores N, P, K, rainfall, and the shipped rules reproduce only 70.8 % of its labels (`results/agrifield_audit_*`).
**Success criteria.** C1–C3 hold across ≥ 10 seeds with CIs (C1–C3 done; the AgriField audit now uses 10 seeds, stride 3) **and** a literature census shows the ≥ 99 % claim is common; KG-Hybrid is evaluated under the same protocol.
**Kill / re-scope.** If the census finds an existing audit of this dataset, re-position as a protocol/benchmark-resource paper.
**Still needed (code).** Run KG-Hybrid (needs torch, retraining — your machine/WSL); duplicate audit of CTGAN-derived copies; literature census (needs full-text access).
**Needs from you.** Nothing blocking for the Kaggle part; a real-label anchor for the "credible protocol" half (inputs report §A).
**Venue ideas (unverified).** workshop track (next CCAI cycle) or an applied-agriculture journal.

## Paper 2 — Does crop-requirement knowledge help under shift?
**Goal.** Test, with provenance and shuffled controls, whether independent crop-requirement knowledge improves recommendation under shift or with little data.
**Hypothesis (H2).** Independent sourced envelopes improve accuracy/rare-crop recall beyond a shuffled-prior control.
**Improvement attempt (`results/fewshot_priors_*`, `docs/12` last section):** soft priors / linear pooling with out-of-fold strength never harm and give no gain (= shuffled controls); class-prior logit adjustment gives +15.1 pp rare recall at 5 shots (induced imbalance).
**Evidence so far (`results/knowledge_kaggle_*`).** **H2 not supported on Kaggle:** feature gains match their shuffled controls; hard masks from EcoCrop (−5.2 pp) and the AgriField table (−32.8 pp) hurt (20 repeats, Holm-corrected) because they conflict with the labels (AgriField violated by the labelled crop in 73.7 % of rows, EcoCrop in 5.5 %, mostly 5 crops); only a *leaky oracle* mask helps (+4.9 pp at 5 shots, +0.9 at 20, +0.2 iid) — an upper bound.
**Success criteria for a positive paper.** Independent envelopes for the *discriminating* features (rainfall in the right unit, humidity, N, P, K) beat the shuffled control with a CI excluding 0 on a real region/year shift. **Otherwise** the paper is the negative/diagnostic one: label-violation audit + provenance-controlled comparison + ceiling analysis.
**Kill / re-scope.** If the oracle ceiling is ≈ 0 on real data, drop the "knowledge helps" framing entirely.
**Still needed (code).** Soft (down-weighting) prior; few-shot sweep over more shots/crops; per-crop mapping sensitivity; cited N/P/K/humidity envelopes.
**Needs from you.** Agronomist reviewer for the EcoCrop mapping and rule table; cited literature envelopes; real shifted data (inputs report §B, §C). EcoCrop table licence unresolved (not committed).
**Venue ideas (unverified).** applied-agriculture / knowledge-systems journals; negative-results track.

## Paper 3 — Conformal crop sets with missing data
**Goal.** Calibrated set-valued recommendations that stay valid, and expose their cost, under realistic missing sensors.
**Claims.**
* C1: split conformal holds on clean data but gives empty sets with forest probabilities (9.2 % at α = 0.10) — fix: add the arg-max.
* C2: with a clean-calibrated threshold, missing inputs silently break coverage (0.60–0.86 vs 0.90 promised) while the set stays a singleton.
* C3: calibrating under the deployment missingness restores marginal coverage (0.90–0.92) at set size 1.4–5.4 of 22 crops → size is the abstention signal.
* C4: marginal coverage hides under-covered crops (below the 0.77 binomial noise floor); class-conditional conformal repairs it at a size cost.
* C5 (new): masked-augmentation training removes most of the cost — at MCAR 40 % set size 3.96 → 1.16 (XGB, paired −2.80 [−3.00, −2.59]) at equal coverage; replicated on digits.
* C6 (new): marginal calibration hides a mask-conditional deficit (worst missing-count bucket 0.66–0.77 vs 0.90); bucket-Mondrian and CP-MDA-Exact restore 0.87–0.91 at ~0.4 crops extra.
*Evidence:* `results/conformal_kaggle_*` (first pass: 20 repeats, MCAR/MAR/MNAR/block) and `results/missing_conformal_*` (model-side x conformal grid; `docs/14_paper3_improvement_results.md`).
**Success criteria.** C1–C4 replicate on a non-saturated real dataset; native-missing GBDT and mask-aware models are compared with imputation; abstention curves (coverage–size policy) reported.
**Kill / re-scope.** If mask-aware models make set sizes under missingness ≈ clean, the missingness-cost claim shrinks to "imputation baselines".
**Done since:** MAR in the grid, a superset-augmentation baseline (**not** the reference CP-MDA-Nested), frequent-pattern coverage, LAC-vs-APS ablation (`docs/14` Result 3). **Still needed (code).** (faithful Exact/Nested analogues done, docs/14 Result 3b; PDFs unread); Fan et al. (arXiv 2512.14221) weighted baseline;  selective-risk/abstention curves; MC-dropout critique baseline; a real or spatially-split dataset.
**Real-data check (2026-12-03):** conformal yield intervals on the Manipur DES panel hold under random and leave-district-out splits and fail in either direction under temporal splits depending on the calibration years (`docs/17`). **Needs from you.** Weather/soil covariates and real sensor missingness for the classification-with-missing-inputs claims.
**Venue ideas (unverified).** ML-methods journal (TMLR-style) or applied-agriculture journal.

## Paper 4 — Risk-aware, forecast-conditioned economic ranking
**Goal.** Show that mean–CVaR ranking inside a conformal set lowers net-return regret versus accuracy-only recommendation.
**Hypothesis.** Regret(mean–CVaR within set) < Regret(top-1 classifier) out-of-sample over ≥ 10 seasons.
**Evidence.** Synthetic only (`docs/15_paper4_and_bandit_synthetic_results.md`): economics-aware choice inside the set cuts mean regret 3.58 → 0.89; λ = 0.5 mean–CVaR trades expected return for a better tail; pure CVaR hurts; the set matters mainly under extreme risk ranking with wrong cost beliefs. A delayed-feedback contextual bandit restricted to the conformal set cuts early regret and loss rounds 3× vs menu exploration (owner's RL direction for real data).
**Success criteria.** Positive regret difference with CI on a real district-year panel with prices and costs.
**Kill.** If no cost series exists for Manipur and a proxy changes the ranking (sensitivity analysis), restrict to a synthetic-economics *method* paper.
**Done since:** off-policy evaluation (DM/IPS/SNIPS/DR, support-gap gate, season-clustered intervals; `docs/15` Study C). **Still needed (code).** propensity estimation for logs without recorded propensities, non-stationary bandits, compliance model, cost-multiplier rank-stability report. **Blocked on:** Manipur cost-of-cultivation (none found), price history (start Agmarknet snapshots now) — inputs report §A.

## Paper 5 — Verifiable explanations + farmer study
**Goal.** Explanations that are computed, traceable and faithful; test whether set + rule trace helps extension officers.
**Evidence (2026-12-04).** `docs/20`: exact-additive sampling Shapley, deletion/insertion faithfulness (local Shapley deletion area 0.149 vs 0.398 random, global rankings 0.27-0.30), stability (Spearman 0.98 under 1 % noise), counterfactuals inside HARD_BOUNDS (88.5 % found, 1.9 features changed), 100 % of explanation records verified. Plus `KnowledgeBase.rule_trace` (computed, with provenance).
**Success criteria.** Faithfulness metrics (additivity, deletion curves) pass on the served model; numeric-literal lint clean; a within-subject study shows a benefit (needs ethics + partners).
**Kill.** If no ethics route/partners, the paper shrinks to computed-explanation fidelity.
**Still needed (code).** real-data (Manipur) audit, feasibility rules in counterfactuals, user-study protocol and instruments. **Blocked on:** ethics route, extension partners, agronomist review of wording — inputs report §C.

## Paper 6 — Federated benchmark with natural clients
**Goal.** Compare local / central / FedAvg / FedProx / personalised / clustered / federated-GBDT under agro-zone heterogeneity, with a privacy audit.
**Evidence (2026-12-03).** Privacy: `docs/19` (client-level DP costs +31 % error at ε = 8 with nine clients; record-level audit AUC 0.51-0.52 vs 0.98 for the positive control). `docs/18`: numpy FedAvg/FedProx/personalised with the 9 Manipur districts as clients on real data; no learned model beats persistence, federation mainly protects the worst-served district. Environment finding: flwr 1.45.0 needs Python ≥ 3.11 and its simulation extra pins ray 2.56.0, which excludes native Windows on Python 3.13/3.14 → use WSL2 + Python 3.12 (inputs report §D).
**Success criteria.** Natural clients (districts/organisations, not random Kaggle splits), leave-zone-out and cold-start, ε accounting and an attack audit.
**Kill.** If no genuinely distinct clients exist, drop the "natural clients" claim and do not publish a FedAvg-on-Kaggle paper.
**Still needed (code).** Partition generators from real zones, Flower baselines, DP accounting, membership/attribute-inference audit.

---

## Cross-cutting decisions that gate several papers (owner)
1. **Real-data anchor and label target** (Papers 1–4, 6). 2. **Agronomist reviewer** (2, 5). 3. **Ethics route** (5). 4. **Where KG-Hybrid fits** (baseline only, per `docs/06_architecture_decisions.md` ADR-001).
5. **Which repo is canonical** (`Agriculture_App` vs `agriculture-`) — the latter has its own Paper-2 ledger and was not updated from here (push attach was denied).
