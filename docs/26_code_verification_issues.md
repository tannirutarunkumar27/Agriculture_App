# 26 — Code verification: issues found, fixed and still open

Scope: every module under `cropdss/`, the experiment wrappers in `cropdss/run.py`, `scripts/download_nasa_power_manipur.py`, the tests and the
committed run records. Method: read the code against the claim each doc makes about it, re-derive key quantities independently (RDP accountant against
Google `dp_accounting`, a numerical Rényi divergence check), re-run the suite (`pytest`, `ruff`), and re-run every experiment from a clean git tree.
Status: **F** = fixed and covered by a test or a rerun, **M** = mitigated (wording or protocol change, residual risk stays), **O** = open (needs data,
access or an owner decision).

## A. Evaluation and statistics

| # | Issue | Why it matters | Status |
|---|---|---|---|
| A1 | The "fresh row" yield metric conditions on the OUTCOME (a row is "fresh" if the target year's yield differs from the previous year's). Persistence is then penalised by construction, so "model beats persistence on fresh rows" was biased in the model's favour. | The 5.4 % headline in docs/23 was computed on that subset. | **F** Headline is now all rows plus an ex-ante subset (`prev_carry` false, known before the target year). Ex-post fresh rows are reported only as a labelled sensitivity. Docs 17–19 conclusions (persistence is hard to beat; learned models lose in Manipur) are unchanged in direction but must cite the all-rows numbers. |
| A2 | `run.py` defaulted `parts` for `missing_extras` to three of the five implemented parts, so the official record never contained `pattern_mondrian` or `label_mask`. Found only when the rerun's keys were inspected. | Two experiments described in the plan had no run record behind them. | **F** Config lists all parts; `ALL_PARTS` constant; regression test compares the wrapper default with the experiment default; new record `missing_extras_s0_ff7789c1_4a7d3874`. |
| A3 | `git_dirty` flagged the previous run's `results/` output as uncommitted code, so a sequential rerun looked dirty. | Provenance flag was unreliable. | **F** `git_state` ignores `results/`; test added. |
| A4 | Docs 21–24 were written from pre-fix runs (old record hashes). | Numbers in prose could differ from the committed records. | **F** Docs regenerated from the new records; old records are marked superseded in `results/README.md`. |
| A5 | Permutation importance of the yield model was computed in-sample. | Optimistic importance. | **F** Computed on validation (gap) years. |
| A6 | Faithfulness (deletion/insertion) shares its value function with sampling Shapley, so local Shapley beating global importance is partly structural. | Circular evidence. | **M** Added random-row baseline and an interventional TreeSHAP cross-check. ROAR-style retraining is **O**. |
| A7 | Hyper-parameters in the federated studies were chosen with the test year visible. | Optimistic utility. | **M** The national run's shrinkage weight is chosen on validation years (2015–16), never on the test years; rolling-origin evaluation (origins 2010–2013) added. Manipur configs from docs/17–19 were not re-tuned and are exploratory. |
| A8 | The Paper 6 linear model included the calendar year as a numeric trend feature, which extrapolates linearly out of sample and made the model lose to persistence at three of four rolling origins (docs/23). | A feature-design error was reported as a property of the data. | **F** docs/30: removing it flips four origins to +3 to +5 %; robust loss + shrinkage +6 %; boosting +11 % (central). docs/23 bannered. |
| A8 | The rolling-origin check showed the central linear model LOSES to persistence at three of four origins (-6.1 %, -13.9 %, -1.6 %, +4.6 %), so the 2017–18 "small gain" is not a stable property. | Headline claim about Paper 6. | **F** Docs 23 and 27 state this; shrinkage arm has not been checked across origins (**O**). |
| A9 | Local Shapley was said to beat global permutation importance on deletion/insertion; with validation-year global importance the two are indistinguishable (0.295 vs 0.298). | Paper 5 claim. | **F** Claim retracted in docs/24. |
| A10 | A boosted-tree propensity was expected to match or beat the true propensity; it is much worse for IPS (bias +0.4 to +0.7). | Paper 4 claim. | **F** Reported as found (docs/22); cause (overconfidence plus the 0.02 floor, weights up to 50) is a hypothesis, not isolated (**O**). |

## B. Privacy accounting (Paper 6)

| # | Issue | Status |
|---|---|---|
| B1 | DP-FedAvg weights clients equally with a fixed denominator `q·K`, FedAvg weights by `n_k`. They are different estimators, so "privacy costs X %" mixed two effects. | **F** A non-private clipped, sampled, equal-weight reference (`dp_reference_clipped_sampled_no_noise`) isolates the noise cost. |
| B2 | Classical RDP→(ε,δ) conversion is conservative; integer orders only. | **F** Tight conversion (Balle et al. 2020) added and reported next to the classical one; both cross-checked as upper bounds against `dp_accounting` RDP. |
| B3 | Subsampled-Gaussian RDP implementation had no independent check. | **F** Numerical Rényi divergence test and a `dp_accounting` cross-check in `tests/test_paper6_extras.py`. |
| B4 | Clipping norm comes from a non-private pilot and feature standardisation pools over training clients; neither is charged. | **M** Documented as uncharged; clip-multiplier sensitivity (×0.25, ×0.5, ×2) reported. Charging them (adaptive clipping, private standardisation) is **O**. |
| B5 | Poisson sampling of districts is not how production DP-FL runs (fixed-size rounds). | **O** Accountant is correct for what is simulated; a fixed-size / DP-FTRL comparison is future work. |
| B6 | District aggregates are public, so the threat model for client-level DP is weak. | **O** Needs a real federation (state departments, insurers) or farm-level data. |
| B7 | Membership audit is loss-threshold, record-level, average-case. | **O** Canary-client and low-FPR audits not implemented. |
| B8 | No secure aggregation; everything is a single-machine simulation. | **O** Flower needs Python ≥ 3.11 (see docs/18). |

## C. Data handling

| # | Issue | Status |
|---|---|---|
| C1 | `weather.n_days` counted all rows, including POWER fill values (-999), so "days observed" overstated coverage. | **F** Counts valid rainfall days; rain total is NaN if none are valid; test added. |
| C2 | `read_power_csv` raised `StopIteration` on truncated / non-POWER text. | **F** Raises `ValueError`. |
| C3 | `scripts/download_nasa_power_manipur.py` (the file you pasted): no retries or timeouts, no validation of the response, non-atomic writes, several districts silently share one 0.5°×0.625° MERRA-2 cell, no CLI. | **F** Rewritten: argparse, retries with back-off, response validation, atomic write, shared-grid-cell report. **O** District coordinates in the script are approximate centroids and must be checked by the owner; the script has not been run here (network). |
| C4 | Carry-forward artefact (DES repeats the previous year's yield/area): about 15–18 % of Manipur yields and 31–52 % of areas in 2014–2018. | **M** Detected and reported (`prev_carry`), used in the ex-ante metric. Whether to treat these as label noise in training is **O**. |
| C5 | Integer-coded season and crop in the Manipur explanation model make attributions arbitrary. | **O** Needs categorical-aware attribution (one-hot groups). |
| C6 | Kaggle crop table is synthetic-style and saturated (≈99.5 %). | **M** Reported as saturation, not as skill; real-data replacements are **O** (see docs/16). |
| C7 | The Agmarknet market-wise file you uploaded is a three-day, all-India snapshot. | Usable only to sanity-check price scale and the price/MSP ratio; **not** for volatility or correlation (thin-arrival commodities swing 27–45 % in three days, which is a reporting-mix effect). See docs/22. |

| C8 | EcoIrrigate Kolkata (owner-supplied): `QUALITY_REPORT.json` reports PASS / 0 % missing although gaps were linearly interpolated and unflagged; soil temperature and air temperature are identical across both farms; "calibrated" moisture is a function of the ADC (R² 0.94-0.95). | **M** Audited in docs/28; dropout is simulated; derived channels are not treated as independent measurements. **O** Raw export with real gaps from the dataset authors. |
| C9 | Adaptive conformal (ACI) in `exp_sensor_conformal.py` is capped at the largest calibration residual instead of returning +inf, so it cannot fully repair a shift beyond the calibration range. | **M** Documented in code, tests and docs/28; coverage 0.90 is reached at 4-6x wider intervals. |
| C10 | A first sensor-forecast design predicted the moisture LEVEL and was about 3x worse than persistence (trees cannot extrapolate to the wetter April). | **F** Predict base + change; the change of target is recorded in docs/28. |
| C11 | Owner-supplied `daily_temperature_extracted.csv` / `daily_pressure_extracted.csv` (2025-01-01..04-25) vs the unified file: the 15-min `Atm_Temperature_C` is a smooth diurnal interpolation around the daily min/max (daily min/max correlate 0.998/0.999 with the daily file, mean abs difference 0.20/0.32 °C, almost never exactly equal); the daily pressure file has only 18 distinct values over 115 days on a 0.01 inHg grid (69 % multiples of 0.02), i.e. rounded/smoothed rather than raw METAR. | The weather channels are not independent 15-min measurements; the daily files add a Jan 1 start and could serve as exogenous daily covariates, but carry **no rainfall**, which is the likely driver of the April errors. **M** documented in docs/28; not used as a headline input. |
| C12 | The docs/28 headline "ACI intervals are 4-6x wider" was partly an implementation artefact: our ACI draws its quantile from March scores only and is capped at their maximum (at the cap in 45 % of April steps). | The width, not just the coverage, of the adaptive baseline was overstated as a property of online conformal. | **F** docs/29: methods that use April's delayed errors reach coverage 0.89 at 3.5 pp vs ACI 5.65 pp; docs/28 reading 3 updated. |

## D. Explanations and user study (Paper 5)

| # | Issue | Status |
|---|---|---|
| D1 | `verify_record` re-computes the explanation; it does not prove it. | **M** Wording: "recompute-verifiable", never "proof". Cryptographic options are future work. |
| D2 | Support constraint (kNN quantile) is plausibility, not actionability: pH or rainfall are not farmer decisions. | **O** Needs an agronomist-reviewed actionability table. |
| D3 | Counterfactual comparators (DiCE, FACE, Growing Spheres) are not implemented. | **O** |
| D4 | Planned effect size dz = 0.5 (n = 34) is optimistic given the literature. | **F** docs/25 now plans dz 0.3–0.4 (n ≈ 90–52), a confidence-only arm and a harder task. |
| D5 | Seeded faulty AI trials are incomplete disclosure / deception; extension officers sit in a hierarchy; consent must be in the local language. | **M** docs/25 now follows the ICMR 2017 guidance you supplied (full-committee review for deception, debrief, witnessed consent, no gatekeeper-only consent, voluntary non-coercive recruitment). ICMR 2017 covers biomedical/health research, so whether your institution applies it to a crop-advice study is the committee's call. **O**: ethics submission, pilot. |

## E. Papers 3–4 specifics

| # | Issue | Status |
|---|---|---|
| E1 | Our CP-MDA Exact/Nested are classification analogues written from the papers' descriptions; not compared with the authors' code. | **O** Authors' code is regression-only; no reference implementation for classification exists to check against. |
| E2 | Our weighted conformal baseline is a marginal logistic density ratio, not Fan et al.'s method. | **M** Always labelled "analogue". Effective sample size reported. |
| E3 | Mondrian by missing-count bucket is coarser than by exact pattern. | **F** `PatternMondrianConformal` with bucket fallback added and run; on 2 200 rows it falls back to buckets for 66–100 % of rows, so it cannot be distinguished from buckets here (docs/21). |
| E4 | Published guarantees assume mask independence; label-dependent masks break them. | **F** `label_mask` stress test added and run. |
| E5 | Flexible (gradient-boosting) propensities were hypothesised to remove the OPE bias of the logit model. | **F** Run; the hypothesis was wrong for IPS (docs/22, A10). |
| E6 | Bandit headline "75 % regret drop" in notes vs 16,997 → 5,455 in docs/15 (= 68 %). | **F** Docs use the arithmetic from the record. The drop is by construction of the simulator. |
| E7 | Prices and costs are simulated; no Manipur cost series exists. | **O** |

## F. Repository hygiene

| # | Issue | Status |
|---|---|---|
| F1 | `ruff` errors in `KG-Hybrid/` and paper-build directories (outside `cropdss/tests/scripts`). | **O** Not part of the maintained package; listed so nobody mistakes "ruff clean" for whole-repo clean. |
| F2 | Several 2026 arXiv identifiers and numbers in the research notes are search-snippet level. | **M** Tagged UNVERIFIED in `docs/research/reports/Paper novelty and published benchmarks.md`. Reading them needs arxiv.org / publisher hosts unblocked. |
| F3 | `dp-accounting` install warns about a `typing_extensions` pin; tests still pass. | **M** Dev-only dependency. |

## G. Audit of 2026-12-05 (code written since section A-F: Papers 3-6 experiments, generators, manuscripts)

Method: read `exp_paper6_more`, `exp_oneshot_dp`, `dp`, `exp_sensor_drift`, `ope`, `conformal`, the exact/sampling Shapley code and the Paper 4 detector and CVaR-bootstrap parts against the claim each makes; whole-repo `ruff`; full `pytest`; compile of every manuscript (TeX Live 2023, after which four problems were found in the LaTeX/BibTeX, not in the Python); every number quoted in prose checked against its run record. Checked and found correct: the RDP bookkeeping of the private quantile (1/sg^2 = 1/sg_r^2 + (steps+1)/sg_c^2), the label delay in the Paper 3 tracker and recency-weighted conformal (a score is used only `delay` steps after it is issued), the conformal quantile and conditional wrappers, IPS/SNIPS/DR/Switch-DR/DR-OS and the lower-tail weighted CVaR, the exact Shapley enumeration (coalition weights, bit pairing), the CUSUM detector (prediction before the update; reference re-estimated after a reset) and the season-clustered bootstrap.

| # | Issue | Why it matters | Status |
|---|---|---|---|
| G1 | The canary audit's lower bound used each Clopper-Pearson limit at 5 % one-sided, so it held only with probability >= 90 % jointly while the text called it "one-sided". | A 95 % claim was really 90 %. | **F** `alpha` is now the joint miscoverage (limits at alpha/2); test added; canary re-run alone (record `paper6_more_s0_7bdaecc9_4e8c1c0b`). Every bound fell by 0.1-0.2, detection pattern unchanged (eps 1: clip bug detected; eps 4: both; eps 16: neither). The manuscript sentence "within one unit of the exact value" no longer held (2.18 vs 3.25) and was corrected. docs/40 carries the corrected table. |
| G2 | The base ridge of the one-shot release is `lam * n_total`, the total training row count, a data-dependent quantity that is not charged. The Paper 6 text said the ridge used only public quantities. | Overstated what the guarantee covers. | **M** Wording: the noise-aware part uses only sigma, C, p; `n_total` is treated as public and listed as uncharged in the manuscript and README. Charging it would need a private count and a rerun (**O**). |
| G3 | In the private partial-pooling arm the curvature scale that sets kappa is computed from the TRUE per-state sums. | An uncharged data-dependent hyper-parameter inside a private arm. | **M** It favours the private arm, so the reported loss of private partial pooling is, if anything, understated; stated in the manuscript. A private estimate of the scale is **O**. |
| G4 | `KG-Hybrid/src/robustness/run_all_robustness.py` printed an error when an experiment subprocess failed, then loaded the JSON of an EARLIER run and plotted it. | A crashed experiment could be reported from stale results. | **F** Warns that the loaded files are stale and exits non-zero. |
| G5 | Eight BibTeX entries of `paper/refs.bib` carried a `% comment` on the `@article{key,` line; BibTeX does not accept it, dropped the author field and warned "need author or key". | Those eight references would print without authors and sort wrongly. | **F** Comments moved above the entries; the Papers 3-6 bibliographies were checked for the same. |
| G6 | Compiling for the first time found: `\usepackage[T1]{fontenc}` without a scalable font (pdfTeX font-expansion error, no PDF) in `paper/` and Papers 4-6; tables wider than the page; text overflowing lines. | The manuscripts had never been compiled. | **F** `lmodern`, tables fitted with `adjustbox`, `\emergencystretch`; all five compile without errors, undefined references or overfull lines. |
| G7 | Paper 3 attributed the CP-MDA method to an unverifiable "Fan 2026" entry; the method is Zaffran, Dieuleveut, Josse, Romano (ICML 2023). | A wrong attribution in a related-work section. | **F** Corrected; the Fan et al. entry (arXiv 2512.14221 per the authors' code repository) is kept as a separate, flagged entry. |
| G8 | docs/34 gave the loss without the noise-aware ridge as "-22 % to -1527 %"; the record's range is -16 % to -1527 % (-22 % was the 2014 origin at eps 16 only). | A wrong number in a write-up. | **F** Corrected; Paper 6 generator now asserts and prints the range. |
| G9 | Whole-repo `ruff` reports 543 findings, all in `KG-Hybrid/` (legacy owner code: 177 whitespace, 100 import order, 99 late imports, 46 unused imports, 12 `zip` without `strict`, 2 bare `except`, 6 unused variables that are dead code). `cropdss`, `tests`, `scripts` and the paper generators are clean. | Style only; no behaviour error found among them. | **O** Not reformatted: a mass reformat of the owner's legacy code would bury real diffs. |
| G10 | The privacy audit and the fixed-size accounting say "valid for any cohort rule"; strictly it holds for a cohort chosen independently of the data. | Slight overstatement. | **M** Wording in docs/40 stays, with this caveat recorded here. |

Not done and not possible here: reading the primary papers (hosts blocked), verifying any reference at its DOI, a private count and private curvature scale for G2-G3, a longer audit for large epsilon.
