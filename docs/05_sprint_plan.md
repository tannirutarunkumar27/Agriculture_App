# Sprint plan — road to Paper 1, groundwork for Papers 2–6

**Assumptions (change them if wrong):** 2 people (you + one collaborator, both part-time on this),
2-week sprints, ~6 productive person-days each per sprint = **12 person-days capacity**, planned to
~75 % (9 days) to leave buffer. Estimates are in **person-days**, not story points. Dates start
Tue 2026-12-01 and ignore holidays/exams/PTO (none known) — **Sprint 2 spans the year-end break;
expect it to slip**. Owners are `A` (you) / `B` (collaborator) placeholders.

Inputs: `docs/03_code_review.md` (fix order), `docs/06_architecture_decisions.md` (ADR actions),
`docs/07_testing_strategy.md` (first 10 tests), research report Appendix A/B/C.

---

## Progress log
| Date | Done (evidence) |
|---|---|
| 2026-12-01 (Paper 3 improvement) | Model-side x conformal grid (`results/missing_conformal_*`): masked training cuts 40 %-MCAR set size 3.96 → 1.16 at equal coverage; mask-conditional diagnostic + bucket/CP-MDA-Exact repair; replicated on digits. Tech debt: shared model presets, ruff clean, pinned versions, CI workflow, results README. Pushing through a second local line (`push-line`) while the history rewrite is pending. See `docs/14`. |
| 2026-12-01 (Paper 3 ext.) | Paper 3 extended: `ClassConditionalConformal`, MAR/MNAR/block missingness; `results/conformal_kaggle_s0_fd550283_*`; `docs/10` rewritten (n=25/class; worst-class noise floor 0.77). Goals for all six papers in `docs/11_paper_goals.md`. 117 tests pass. |
| 2026-12-01 (Paper 2) | **Paper 2 groundwork:** `cropdss.knowledge` (envelopes with provenance, margins, masks, shuffled/perturbed controls), `cropdss.ecocrop` (EcoCrop temp/pH adapter, table not committed), `cropdss.exp_knowledge`; results in `results/knowledge_kaggle_*` and `docs/12_paper2_knowledge_results.md`. Hypothesis not supported on Kaggle; a brute-force regression test now guards an audit bug (object-dtype `np.mean` truncation). |
| 2026-12-01 (push working) | Branch pushed to GitHub after access was repaired. **Paper 3 groundwork:** `cropdss.conformal` (exact order-statistic threshold, LAC, randomised APS, non-empty option) + `cropdss.exp_conformal`; results in `results/conformal_kaggle_*` and `docs/10_paper3_conformal_results.md`. 85 tests pass (59 `tests/` + 26 `KG-Hybrid/tests/`). |
| 2026-12-01 (later) | **Two Paper-1 evidence runs committed:** `results/kaggle_audit_*` (DT 98.84 %, RF 99.51 %, XGB 99.45 %, RF≈XGB p = 0.75; no near-duplicate leakage) and `results/agrifield_audit_*` (AgriField is not a crop-selection or spatial-shift benchmark; label ignores NPK/rain; shipped rules reproduce 70.8 % of labels). 58 tests pass. |
| 2026-12-01 | Sprint-1 items **built ahead of schedule** in the agent session: `pyproject.toml` + `cropdss/` (run CLI, explicit seeding, run records), split generators with leakage guards, stats (McNemar, paired bootstrap, Nadeau–Bengio), MCAR/MAR/MNAR/block missingness with masks, numeric-literal lint (flags the original fabricated arrays), input-schema fix + tests. **52 tests pass.** Kaggle audit run end-to-end: `results/kaggle_audit_s0_da356ec3_ace128fb/metrics.json`. |
| still open from Sprint 1 | CI workflow (needs GitHub access — push is 403); golden end-to-end test with a fixture model (needs torch); out-of-fold leaf features / drop self-distillation; leaf-constant check + `weights_only` in the old KG-Hybrid code; remove the 24 `sys.path` hacks in `KG-Hybrid/src`. |
| **Resolved 2026-12-02** | GitHub access works. Everything is on `main`, authored as the owner only (`docs/16_status_and_next_steps.md`). The CI workflow is pushed but has never run. |

## Sprint 0 — Unblock (Dec 1–4, 4 working days · capacity 8 d · load 6.3 d)
**Goal:** the three blockers that decide everything downstream are cleared: GitHub works, the real-data anchor is chosen, and we know which citations are real.

| Pri | Item | Est | Owner | Depends on |
|---|---|---|---|---|
| P0 | Reconnect GitHub / install Claude GitHub App on the repo; push the 4 local commits on `claude/festive-gauss-18ymqe` (currently 403) | 0.3 | A | – |
| P0 | **Real-data anchor + label target decision** (Decisions 2–3): check ICRISAT DLD / CropNet / NE-India sources for Manipur yield, price, cost coverage and licences | 2.0 | A+B | – |
| P0 | Verify top ~25 citations in report Appendix A against full texts (needs a machine that can reach arXiv/ScienceDirect/IEEE) | 2.0 | B | – |
| P0 | Decide fate of KG-Hybrid (ADR-001) and AgriField positioning (Decision 4) | 0.5 | A+B | audit docs |
| P1 | Novelty searches for Paper 1 ("crop recommendation" + spatial CV / benchmark critique) | 1.0 | B | – |
| P1 | Pin environment (`requirements` with versions incl. xgboost, torch) and confirm training scripts run end-to-end once | 0.5 | A | – |

**Exit:** anchor dataset + label target written into `docs/` as accepted ADR-008; citation table updated; repo pushed.

---

## Sprint 1 — Trustworthy harness (Dec 7–18 · capacity 12 d · load 9 d P0 + 1 d P1)
**Goal:** one command reproduces a metrics file from a config + seed, on tested, leak-free code.

| Pri | Item (source) | Est | Owner | Depends on |
|---|---|---|---|---|
| P0 | `pyproject.toml` + `cropdss/` skeleton; remove 24 `sys.path` hacks (ADR-004, review #16) | 1.5 | A | – |
| P0 | `run` CLI: explicit seeding (not import side-effect), run record `{git_sha, data_hash, config, seed}` (review #10) | 1.0 | A | skeleton |
| P0 | Split registry: random, group, **leave-district/-year/-field** + disjointness tests (testing §4.1) | 1.5 | B | skeleton |
| P0 | Stats module: repeated seeds, paired bootstrap, McNemar, Nadeau–Bengio (ADR-005) + sanity tests | 1.5 | B | – |
| P0 | Numeric-literal lint + report-from-metrics check (ADR-004, testing §4.10) | 1.0 | A | skeleton |
| P0 | Leaf-constant check raises instead of `np.clip`; `weights_only=True`; XGBoost native JSON (review #4, #17) | 0.5 | A | – |
| P0 | Golden end-to-end test with tiny fixture model (200 rows, CPU) incl. raw-unit input (debug report) | 1.5 | A | skeleton |
| P0 | CI workflow (fast + integration) | 0.5 | B | GitHub fixed |
| P1 | Kaggle audit as a script: duplicates, separability, tree-depth curve, near-duplicate leakage across folds | 1.0 | B | splits |
| P2 | Demote KG-Hybrid into `baselines/` with limitations README | 0.5 | A | – |

**Goal check:** `python -m cropdss.run configs/paper1/kaggle_sanity.yaml` → `metrics.json`; CI green.

---

## Sprint 2 — Shift-aware data and simulators (Dec 21–Jan 1, holiday risk · load 9 d P0 + 1.5 d P1)
**Goal:** the datasets and shift/missingness protocols Paper 1 needs exist and are tested.

| Pri | Item | Est | Owner | Depends on |
|---|---|---|---|---|
| ~~P0~~ done | AgriField loader + structure/crop-ID/label-dependence audit (`cropdss.audit_agrifield`, results committed). **Revised scope:** leave-district is not a shift test (see ADR-005 amendment) | – | – | – |
| P0 | **Induced-shift protocol** for a controlled simulator: regenerate data with the repo's v2025.1 generator (or get the v3 generator), perturb rules/ranges for the test world; define what is "known truth" | 2.0 | B | audit |
| P0 | Ask the AgriField authors (or find) the generator for the v2025.3 labels — the repo's rules agree with only 70.8 % of them | 0.5 | A | – |
| P0 | Real-label anchor ingestion (per Sprint 0 decision): licence file, covariate join (climate/soil), leave-year split | 3.0 (high uncertainty) | A | S0 decision |
| P0 | Missingness simulators MCAR/MAR/MNAR **with mask**; replace "zero-fill" test (review #13) | 1.5 | A | – |
| P0 | Shift tests in physical units (review #14) | 1.0 | A | – |
| P1 | Literature census of reported accuracies on the Kaggle file (needs Appendix-A access) | 1.5 | B | S0 verification |
| P2 | Duplicate audit of CTGAN-derived Kaggle copies | 1.0 | B | – |

**Risk:** the real-label ingestion is the largest unknown; if it overruns, Paper 1 proceeds with Kaggle + AgriField only and the real anchor becomes the first Paper 2 task (state this explicitly in the paper).

---

## Sprint 3 — Paper 1 experiments and draft (Jan 4–15 · load 9 d P0 + 1 d P1)
**Goal:** a results table for Paper 1 generated by one command, and a methods+results draft.

| Pri | Item | Est | Owner |
|---|---|---|---|
| P0 | Equal-budget tuned baselines: decision tree, RF, XGBoost/LightGBM, FT-Transformer, KG-Hybrid; 10 seeds; all splits | 3.0 | A |
| P0 | Tables/figures generated **only** from `metrics.json`; lint passes | 1.5 | B |
| P0 | Analysis: how much Kaggle overstates; honest ablation of KG-Hybrid; missing-data results with masks | 1.0 | A+B |
| P0 | Draft methods + results; protocol checklist as an artefact | 2.5 | A+B |
| P0 | Internal code-review pass of the experiment code (`/code-review`) | 1.0 | B |
| P1 | Related-work section from verified citations | 1.0 | B |

**Done when:** Paper 1 draft reproducible by a third party from a clean clone (no weights needed).

---

## Sprints 4–8 — outline (low confidence; re-plan at each retro)
| Sprint | Focus | Output |
|---|---|---|
| 4 (Jan 18–29) | Paper 1 polish + submit/preprint; start Paper 6 data partitions (natural agro-zone clients) | Paper 1 submitted |
| 5 (Feb 1–12) | Paper 2 groundwork: knowledge rule schema with provenance, sourced envelopes, `margin` features, hard-mask, rule-trace; agronomist-labelled audit set (needs a named expert) | knowledge service v0 |
| 6 (Feb 15–26) | Paper 2 experiments incl. shuffled-prior control; start Paper 3 calibration/conformal core | Paper 2 results |
| 7 (Mar 1–12) | Paper 3: classwise/weighted conformal + missing-data experiments; MC-dropout critique | Paper 3 results |
| 8 (Mar 15–26) | Paper 4 prototype (price/yield/cost → mean–CVaR in sets) **or** Paper 6 Flower baseline, chosen by data availability | go/no-go for 4 or 6 |

Paper 5 (human study) needs ethics approval and partners — start the approval process in **Sprint 4** even if the study runs later.

---

## Risks
| Risk | Impact | Mitigation |
|---|---|---|
| No real yield/price/outcome data for Manipur | Papers 4–5 and the "real-world" claims stall | Sprint 0 decision; fall back to another region or to AgriField as a clearly-labelled simulator; frame Paper 1 around protocol, not deployment |
| Citations unverified (all notes came from search summaries) | Wrong or fabricated references in a manuscript | Sprint 0 verification; nothing cited that is not opened and read |
| GitHub access stays broken | No CI, no backup of local commits | Sprint 0 P0; until then push from another clone |
| Hybrid model loses everywhere | Weakens "novel model" story | Planned for (ADR-001); negative results are publishable inside Paper 1/2 |
| AgriField circularity (learning the generator) | Reviewer rejects results on it | Circularity audit + rule-perturbation shift, used only as a controlled simulator |
| Two-person bandwidth / holidays | Sprint 2 slips | 75 % load, P1/P2 cut-list, re-plan at mid-sprint check |
| Agronomist for rule review not identified | Paper 2 prior quality unsupported | Name the reviewer in Sprint 0–1 |

## Definition of done (per item)
- [ ] Code reviewed (self + other) and merged; CI green
- [ ] Unit/integration test for any behaviour change (`docs/07_testing_strategy.md`)
- [ ] No numeric literal in report/plot code; every reported number traces to a `metrics.json`
- [ ] Docs/ADR updated if a decision changed
- [ ] Reproduces from a clean clone with `python -m cropdss.run <config>`

## Key dates
| Date | Event |
|---|---|
| Dec 1 | Sprint 0 start |
| Dec 4 | Sprint 0 review: anchor decision, citation status, GitHub fixed |
| Dec 7 / Dec 11 / Dec 18 | Sprint 1 start / mid-check / demo + retro |
| Dec 21 – Jan 1 | Sprint 2 (year-end; expect slippage) |
| Jan 4 – Jan 15 | Sprint 3 → Paper 1 draft |
| Jan 29 | Target: Paper 1 submitted/preprinted (stretch; depends on S2 real-data result) |
