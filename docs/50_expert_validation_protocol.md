# 50. Expert-validation protocol for the crop advisor and the papers' agronomic assumptions (DRAFT; no review has been run)

Purpose: obtain independent, quantified expert judgement on (a) the advisor's suitability tiers and (b) the assumptions behind them, and report agreement honestly. This protocol builds the instrument; it contains no expert opinion. Any result must be described as "reviewed by N experts under this protocol", never as validation of outcomes on farms.

## 1. Who
At least three independent experts per region reviewed (planning minimum; five is better): KVK scientists, state agriculture department officers or agricultural-university agronomists with local experience of the crops concerned. They must not see each other's ratings or the advisor's answer. Record role, institution and years of experience; publish them only with consent.

## 2. What is rated
**Part A: scenario ratings.** Each item is a field scenario (season, irrigation, temperature, pH, rainfall, soil texture, drainage, salinity, previous crop; real observations from `docs/49` if available, otherwise constructed) and one crop. The expert rates the suitability of that crop for that field: `good` (a reasonable first choice), `marginal` (possible with care or extra inputs), `unfit` (should not be recommended), or `unsure`. The advisor's tier is hidden.
**Part B: assumption register.** `docs/templates/assumption_register.csv` lists 18 assumptions (picture-class intervals, EcoCrop code readings, nutrient cut points, margin thresholds, rotation multipliers, irrigation defaults, root depth, the Paper 2 species mapping, translations). Each reviewer marks accept / change / reject with their own value and a source.

## 3. How the review set is built
```bash
python scripts/expert_review.py make --scenarios scenarios.csv --n-raters 3 --per-tier 30 --out review/
# or from real observations:  --field-data observations.csv
```
Items are drawn with equal allocation over the advisor's three tiers (so the rare "good" and "marginal" calls are examined as much as "unfit"); about 10% are repeated in a different position to measure each expert's self-consistency; every expert receives the same items in a different random order; `KEY_PRIVATE.csv` holds the advisor's answers and must not reach the experts. Scenarios on which the advisor abstains are dropped and counted.

## 4. Analysis (fixed before data are seen)
```bash
python scripts/expert_review.py analyse --key review/KEY_PRIVATE.csv --ratings review/rater_1_done.csv review/rater_2_done.csv review/rater_3_done.csv --out analysis.json
```
Reported, all with intervals (scenario-cluster bootstrap, because several crops share a scenario): expert-to-expert agreement (Krippendorff's alpha, ordinal); each expert's self-consistency on the repeats; the advisor's agreement with the experts' consensus (quadratic-weighted kappa, exact agreement); the **over-optimistic rate** (advisor better than consensus), the **conservative rate**, and the **harmful rate** (advisor "good" where consensus is "unfit"); the confusion matrix; crops with the largest disagreement. Consensus is the lower median of the experts' ratings (ties go to the more cautious label); "unsure" is excluded and its share reported.
**Pre-declared read-out (`analyse` -> `acceptance`).** The tool now reports a pass/fail read-out against criteria fixed before any ratings exist: at least 3 experts; Krippendorff's ordinal alpha >= 0.667; lower 95% bound of the advisor-vs-consensus weighted kappa >= 0.4; upper 95% bound of the share of *harmful* disagreements <= 0.05. Only the alpha figure has a literature source (Krippendorff's tentative-conclusion convention, which we have read about in secondary sources only); the kappa and harmful-share limits are our own choices and are not literature-backed, so the reviewing body, funder or journal should replace them in advance (`criteria=` argument). If fewer experts than required are present or the experts disagree too much (alpha below the limit), the verdict is "not informative", not "fail": expert consensus then cannot serve as a reference. Two sensitivities are always reported: leave-one-expert-out advisor-vs-consensus rates (needs >= 3 experts) and a worst-case bound that counts every "unsure" rating as the most adverse label. Register the criteria and the analysis plan (for example on OSF) before recruiting, and obtain institutional ethics review before any expert or farmer is asked for ratings. Size the review with `cropdss.expert.n_for_proportion`, for example the number of independent scenarios needed to estimate the harmful rate to a chosen half-width.

## 5. Interpreting results
* Low expert-to-expert agreement means the tier labels are not well defined for these crops and regions; fix the definitions before judging the advisor.
* Disagreement concentrated in one crop or one factor points to the specific assumption to change; update the register, re-run, and say so in the changelog.
* A good agreement shows consistency with expert judgement for the scenarios reviewed. It does not show that following the advice improves yield or income; that needs a field trial.

## 6. Ethics
Experts are participants: informed consent, no personal data in outputs, institutional ethics approval for any study intended for publication (see `docs/25`).

## 7. Tests of the tooling
`tests/test_expert.py` checks the arithmetic on constructed ratings (including that Krippendorff's alpha reproduces the published worked example). Those ratings are not expert opinions and must never be reported as such.
