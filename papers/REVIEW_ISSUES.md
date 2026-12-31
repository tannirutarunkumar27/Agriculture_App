# Ten-aspect internal review of the three drafts, and what was done

Ten independent reviewers each took one aspect and read all three drafts (A: prevalence confound, B: FAO-style thresholds vs observed envelopes, C: state envelopes with shrinkage). Reviewer outputs are model-written and are treated as input to judge, not as authority. Raw reports are in the session scratchpad (not committed); this file is the consolidated list.

## Verdicts as first drafted

| Aspect | A | B | C |
|---|---|---|---|
| 1 Novelty and positioning | major | reject alone, merge into A | major, or fold into A |
| 2 Statistics | major | major | major (closest to minor) |
| 3 Design and leakage | major | major | major, borderline reject |
| 4 Reproducibility and licences | major | major | major |
| 5 Numbers and claims | major (claims) | major | major |
| 6 Literature and references | minor | major | major |
| 7 Writing | minor | minor/major | major |
| 8 Figures | minor | minor/major | minor |
| 9 Agronomy | minor | major | minor |
| 10 Honesty, ethics, venue | major | major | major, borderline reject |

**Would I accept them as drafted? No.** All three needed major revision, and B was a subset of A. Numbers were clean (about 215 numeric claims traced to the result files, no mismatches), but the claims, the design and the framing were not.

## Decision taken
- **A and B merged** into one paper (`paper1_presence_auc`). **C kept** as a short companion on state envelopes (`paper2_state_envelopes`), reframed as a controls-and-negative-result paper. The overlap is declared in both.
- A new analysis script (`knowledge/evaluate_revision.py`) was written to answer the design and statistics objections; all numbers in the new papers are read from result files at build time.

## Issues and status

Legend: **Fixed** = changed in the new papers or code; **Re-analysed** = new experiment run; **Open** = needs you or outside access.

### Critical and major
| # | Issue (reviewers) | Status |
|---|---|---|
| 1 | Papers overlap / salami slicing; B cites an unpublished "companion" (1, 10) | **Fixed**: A+B merged; companion declared in both; no citation of unpublished work |
| 2 | The state's "own season" is label-derived and drives the state-over-pooled gain (1, 3, 5, 10) | **Re-analysed**: with the national season the gain is +0.006 (random) and $-$0.004 (spatial); reported in both abstracts and a table |
| 3 | Climate-free "state records the crop" baseline beats the state envelope (3) | **Re-analysed**: presence indicator 0.830 vs state envelope 0.701; now a core result |
| 4 | Bootstrap over districts ignores state clustering (2, 3) | **Re-analysed**: bootstrap over 32 states added; intervals widen about 1.5-2.5x; both reported |
| 5 | K = 20 chosen on the evaluation folds; "best" not distinguishable from 5-10 (1, 2, 3, 5, 10) | **Re-analysed**: nested CV picks K = 5 in all folds, same accuracy; text no longer says K = 20 is best |
| 6 | Shuffled-state placebo falls back to pooled and is too easy (2, 3) | **Re-analysed**: strict placebo (only states with their own envelope); contrasts reported for both seasons |
| 7 | Envelopes fitted on any positive area, not only "grown" districts (3) | **Re-analysed**: variant fitted on growing districts only; fit set stated in Methods and Limitations |
| 8 | "Climate adds little" contradicted by the climate-only forest (0.929 vs prevalence 0.921) (5, 7, 10) | **Fixed**: claim restricted to trapezoid envelopes; forest and state-aware forest reported |
| 9 | B: "thresholds as informative as the learned one" rests on non-significance and ignores the state envelope (2, 5, 10) | **Fixed**: removed; paired interval over states stated; "we do not claim one is better" |
| 10 | B: "Ecocrop type / expert thresholds" label on an app-derived table; non-Ecocrop scoring (1, 3, 9, 10) | **Fixed** (labelling, provenance, per-crop table path) / **Re-analysed** (season-mean temperature does not rescue thresholds: 0.552 to 0.511) / **Open**: raw Ecocrop test not run |
| 11 | B: mechanism "gain comes from knowing which crops are common" untested (1, 5) | **Fixed**: removed as a finding; replaced by the measured presence/prevalence baselines |
| 12 | C: abstract omitted the season dependence and led with the favourable protocol (5, 10) | **Fixed**: abstract now gives both seasons and the spatial-block value |
| 13 | C: "most of the gap is local prevalence" contradicted by climate-only classifiers (5) | **Fixed**: sentence removed; classifiers reported as they are |
| 14 | Label threshold fixed at 0.5% (9) | **Re-analysed**: 0.1, 1 and 2% (Table 5); conclusions stable |
| 15 | Out-of-time and ICRISAT checks are weaker than they sound (2, 3) | **Fixed** (text) : stated as label-only change and overlapping statistics; **Open**: a truly independent dataset |
| 16 | Spatial blocks only separate neighbours inside a state (2, 3) | **Re-analysed** (follow-up): national blocks hold out whole regions. Prevalence falls from 0.921 to 0.630 and the presence indicator to 0.596; state, pooled and FAO-style scores are 0.633, 0.630 and 0.576. Both papers now state that state-level lookups are interpolation tools |
| 17 | Within-state test pools differently fitted fold models; overlapping cells; practice row artefact (2, 3) | **Fixed** (text, caveats, state-level intervals) |
| 18 | Licence statements contradict each other; C "released with the app" vs "wait" (4, 10) | **Fixed**: one consistent availability statement; no stand-alone release of state tables; **Open**: read original licences |
| 19 | Conflict-of-interest, intended-use and ethics statements missing (10) | **Fixed**: added to both papers |
| 20 | Farmer-misleading risk in the app's state mode (10) | **Fixed** for English (stronger caution); **Open**: the 11 other translations still carry the old text and need native review |

### Minor and presentation
| # | Issue | Status |
|---|---|---|
| 21 | Drafting notes in the text ("we did not open the paper", "could not open FAO pages") (7) | **Fixed**: moved into limitations/search statements |
| 22 | Undefined terms (AUC, envelope, K, placebo, APY) and dense abstracts (7) | **Fixed**: defined at first use; abstracts reduced |
| 23 | "Mostly local practice" title sounds causal (1, 7) | **Fixed**: neutral title |
| 24 | Allouche cited as showing AUC independent of prevalence; Leroy/TSS mis-framed (6) | **Fixed**: reworded to kappa/TSS prevalence dependence; no claim that AUC depends on prevalence |
| 25 | Heikonen/Kummu cited for unverified method detail (6) | **Fixed**: cited only as related work |
| 26 | Placeholder references (wheat arXiv, NASA POWER, Ecocrop), garbled initials, Fourcade year, Koldasbayeva article number (6) | **Fixed** (wheat, Fourcade, Koldasbayeva; Ecocrop in the form used by Ramirez-Villegas et al.); **Open**: NASA POWER reference string and version, Ecocrop URL and date |
| 27 | Missing literature: popularity baselines, SDM method comparison, spatial CV extras, small-area book, Tiwari 2026 (1, 6) | **Fixed**: added only entries confirmed by Crossref (Cremonesi 2010, Elith 2006, Meyer and Pebesma 2021, Rao and Molina, Tiwari 2026, Buhlmann 1969) |
| 28 | Buhlmann formula cited unread (1, 6) | **Fixed** (worded as "has the form of a credibility factor"; stated as unverified in Limitations); **Open**: read the paper |
| 29 | Figures: colour-blind-unsafe palette, truncated bar axes, undefined interval types, wrong design arrows, overflowing text, redundant figures, unexplained district counts (8) | **Fixed**: Okabe-Ito palette with distinct markers, dot plots with chance line, interval types in captions, redrawn diagrams, 602 analysed districts shown, a stated rule for state selection (largest number of districts) |
| 30 | Reproducibility: data paths, seeds, versions, district matching, script-to-table map, dropped districts (4) | **Fixed**: `papers/REPRODUCE.md`, `knowledge/data_manifest/*.csv`, repo-relative data path, `data_raw/` git-ignored |
| 31 | Ties: many envelope scores are exactly zero (2) | **Fixed** (stated in Methods and Limitations); no re-analysis |
| 32 | Agronomy: annual rainfall for irrigated crops, 0.5% rule, perennials, reanalysis at centroids, absolute-extreme table entries (9) | **Fixed** (stated and illustrated with rice rainfall); **Open**: rainfed-only or growing-period rainfall analysis |
| 33 | Number provenance: "33 crops" vs 25 scored; 717 vs 602 districts; abstract within-state numbers unlabelled (5) | **Fixed**: 25 scored, 602 districts, both fold types labelled |
| 34 | Venue fit: evaluation / negative-results track, not "new method" (10) | **Noted** in the cover summary |

## Still open (cannot be closed from this session)
1. Original licences: APY (government data), ICRISAT terms, NASA POWER licence, Ecocrop terms; the repository also contains committed Kaggle raw CSVs under `KG-Hybrid/data/raw/` that conflict with the "do not republish" advice.
2. Scopus / Google Scholar novelty sweep; read Yadav 2026 and Buhlmann in full; confirm NASA POWER reference text and version; Ecocrop URL and access date.
3. Raw-Ecocrop threshold test; rainfed-only rainfall test; an independent second dataset.
4. Native-speaker review of the translated cautions (11 languages); affiliations and supervisor in the author block.
5. An independent reproduction by someone outside the team.

## Would I accept them now?
Paper 1: **major revision** (a clear and honest evaluation paper; blocked by unresolved data licences, one dataset family and a limited literature sweep). Paper 2: **major revision, probably better as a short note or merged as a section**: its main finding is largely negative and its overlap with Paper 1 is only partly separable.
