# Paper 4 and continual-learning groundwork on a SYNTHETIC economy

*Runs (clean tree): `results/economics_synthetic_s0_3788881b_e3b0c442`, `results/bandit_synthetic_s0_36a03666_e3b0c442` and `results/ope_synthetic_s0_ceb91179_e3b0c442` (all 20 repeats). Configs: `configs/paper4/`. Code: `cropdss/economics.py`,
`exp_economics.py`, `bandit.py`, `exp_bandit.py`; 13 unit tests. Decision of 2026-12-01 (owner): develop on simulated data now,
check on real data later; use reinforcement-style continual learning with real farm feedback when real data exist.*

**What this is and is not.** The world is synthetic on purpose (no Manipur cost series exists, `docs/research/reports/Top sources for open research inputs.md`).
Crops have agronomic suitability `s_c(x)`, prices (shared market factor + crop noise), yields and costs; high-value crops are given narrower
agronomic niches so that "agronomically best" and "most profitable" disagree. **That disagreement is the premise, built in by construction.**
These studies establish mechanics and failure modes of the method. They support **no** claim about real farms.

## Study A — risk-aware ranking inside the conformal set (`economics_synthetic`)
Adviser sees classifier probabilities, a conformal set (LAC, α = 0.10; coverage 0.908, mean set size 1.72 of 8), `H` past price seasons and a believed
cost (true cost × `cost_error`). Policies choose a crop per field; truth is the analytic expected return and a Monte-Carlo CVaR₁₀ (400 seasons).
Regret_mean = best expected return − chosen; Regret_obj uses the objective 0.5·mean + 0.5·CVaR. Mean over 20 repeats [95 % CI]:

| policy (H = 80, cost believed correctly) | regret_mean | regret_obj |
|---|---|---|
| top-1 classifier (ignores economics) | 3.58 [2.97, 4.18] | 1.62 |
| set + mean ranking (λ = 0) | **0.89** [0.75, 1.03] | 1.05 |
| set + mean–CVaR (λ = 0.5) | 1.37 [1.16, 1.58] | **0.69** |
| menu (all crops) + mean–CVaR (λ = 0.5) | 1.35 [1.14, 1.56] | 0.68 |
| set + pure CVaR (λ = 1) | 6.74 [5.09, 8.40] | 2.71 |
| menu + pure CVaR (λ = 1) | 8.02 [5.29, 10.75] | 3.31 |
| oracle for the objective | 0.54 | 0 |

Paired vs top-1 (set + mean–CVaR, λ = 0.5): regret_mean −2.21 [−2.75, −1.67], regret_obj −0.92 [−1.20, −0.65].

**Findings (and what they do *not* show).**
1. Economics-aware choice **inside** the set removes ~75 % of mean regret relative to advice that ignores economics (3.58 → 0.89). This is mostly the built-in premise; the point is that the set keeps the choice agronomically plausible (coverage 0.91) while doing so.
2. **There is no free lunch from CVaR.** λ = 0.5 lowers the *objective* regret (1.05 → 0.69) but raises *mean* regret (0.89 → 1.37): it trades expected return for a better tail. Whether that is wanted is a farmer-preference question, not a modelling result.
3. **Pure CVaR (λ = 1) is harmful here**: tail estimates from 5–80 seasons are noisy (regret 6–8 vs 0.9). Use a blend, and report the estimation error.
4. **The conformal set matters mainly when beliefs are wrong and the ranking is extreme.** With cost believed 1.4× too high and λ = 1, menu ranking has regret_mean 17.99 vs 10.49 inside the set; at λ ≤ 0.5 set and menu are indistinguishable (2.52 vs 2.53). Claiming "the set protects against bad economics" is therefore true only for aggressive risk ranking.
5. More price history helps little beyond ~20 seasons at λ ≤ 0.5.
6. Cost misspecification changes the ranking: set + mean–CVaR regret_mean goes 1.37 → 2.53 at cost ×1.4 and 1.01 at ×0.7. For Manipur, where cost must be a proxy, the design must report rank stability over a cost-multiplier grid (as the research report proposes).

## Study B — safe continual learning from farm feedback (`bandit_synthetic`)
Fields arrive in seasons of 50 (feedback only for the **chosen** crop, committed at the season's end), 2 000 fields = 40 seasons. Per-crop ridge models on
features `[1, √ŝ_c, ŝ_c]` (ŝ = classifier probability normalised by its max). LinUCB (β = 1) and linear Thompson sampling, each **over all crops** (menu)
or **only inside the conformal set** (set). Mean over 20 repeats:

| policy | cumulative regret | regret, first quarter | regret, last quarter | share of rounds with a loss | share outside the feasible set |
|---|---|---|---|---|---|
| static top-1 (never learns) | 7 921 | 3.97 | 3.98 | 0.012 | 0.003 |
| LinUCB, menu | 16 997 | 29.35 | 1.44 | 0.080 | 0.084 |
| **LinUCB, set** | **5 455** | 5.43 | 1.64 | 0.026 | 0.038 |
| TS, menu | 8 659 | 12.73 | 1.51 | 0.042 | 0.049 |
| **TS, set** | **4 722** | 4.60 | 1.53 | 0.023 | 0.029 |

Paired vs static top-1: LinUCB-set cumulative regret −2 466 [−3 690, −1 242]; TS-set −3 200 [−4 318, −2 082]; last-quarter regret −2.3 to −2.5 for all learners.

**Findings.** (1) Everything that learns ends ~2.5× better than advice that never updates (last-quarter regret 1.4–1.6 vs 3.98). (2) Letting the learner explore **only inside the conformal set** cuts the cost of learning 3× for LinUCB (cumulative 16 997 → 5 455; early regret 29 → 5) and loss-making recommendations 3× (8.0 % → 2.6 %), with the same end state. (3) Menu LinUCB is **worse than not learning** until ~season 12; a safe-exploration rule is what makes learning deployable. (4) Static top-1 has fewer loss rounds than any learner (1.2 %), because it never explores: learning is not free of risk even inside the set.

## Study C — off-policy evaluation: how far can logged data be trusted? (`ope_synthetic`, `results/ope_synthetic_s0_ceb91179_e3b0c442`, 20 repeats, clean SHA `bc1903d`)
Question: before a new recommendation policy touches farmers, can its value be estimated from data logged under the *old* policy? Estimators (`cropdss/ope.py`): direct method (DM), inverse-propensity (IPS), self-normalised IPS (SNIPS), clipped IPS, doubly robust (DR), with effective sample size, a support-gap diagnostic and season-clustered 95 % intervals. Logging policy: softmax over the adviser's believed return **inside the conformal set** plus 10 % uniform exploration, propensities exact; 1 000 / 4 000 / 16 000 logged decisions (50 per season, i.e. 20 / 80 / 320 seasons); reward model fitted by 2-fold cross-fitting, either well specified ("ridge") or deliberately misspecified ("constant" per-crop mean). Values are expected net return / 100 (higher is better); ground truth is analytic. Bias / RMSE of the estimate, temperature 0.05:

| evaluated policy | support gap | 1 000 logged: DM · IPS · DR (RMSE) | 16 000 logged: DM · IPS · DR (RMSE) |
|---|---|---|---|
| top-1 classifier (well-specified reward model) | 0 | 0.074 · 0.069 · 0.073 | 0.018 · 0.018 · 0.017 |
| top-1 classifier (**misspecified** reward model) | 0 | 0.101 · 0.069 · 0.072 | **0.046** · 0.018 · 0.017 |
| uniform inside the set (misspecified) | 0 | 0.060 · 0.059 · 0.065 | **0.055** · 0.016 · 0.017 |
| best believed return over all crops | 0.8 % | 0.075 · 0.078 · 0.073 | 0.019 · 0.020 · 0.019 |
| **price-only (ignores agronomy; often outside the set)** | **73 %** | 0.415 · 0.246 · 0.414 | 0.248 · 0.257 · 0.247 |

**Findings.**
1. **Policies that stay inside the logging support are estimable.** Every estimator is essentially unbiased and RMSE shrinks from ≈ 0.07 (20 seasons) to ≈ 0.017 (320 seasons); season-clustered intervals cover 0.90–1.00. The dominant error is the **shared market draw per season**, not the estimator: treating decisions as independent would give intervals far too narrow (tested), so real OPE intervals must be clustered by season.
2. **A wrong reward model biases DM and does not average out** (top-1: bias −0.075 → −0.038, RMSE 0.046 even with 16 000 decisions), while IPS and DR stay unbiased because the propensities are exact: double robustness works as designed. **DR did not beat IPS here**: with exact propensities and a large effective sample size there was no variance problem to fix, so this study does *not* show a DR advantage over IPS or SNIPS.
3. **A policy that leaves the logging support cannot be evaluated, and more data does not help.** The price-only policy puts 73 % of its mass on crops the logged advice (confined to the conformal set) never recommended: every estimator is off by 0.2–1.0 against a true value of 0.015, interval coverage is 0–15 %, SNIPS is the worst (+0.9: normalisation inflates the visible fraction) and a misspecified DM/DR extrapolates to ≈ +1.0. At 16 000 decisions the error is unchanged. `ope.evaluable(pi, b, max_gap=0.05)` rejects exactly this policy (gap 0.72) and accepts the others (gap ≤ 0.9 %).
4. **Consequence for the RL plan.** Restricting exploration to the conformal set (Study B) makes learning safe but fixes what can later be evaluated offline: candidate policies must stay inside the set, or be tested online under a safety cap. Always report the support gap and ESS next to any off-policy value.

**Caveats.** Synthetic world; exact logging propensities (real advisory logs rarely have them: they must be estimated or logged by design, and farmer compliance with advice is a second unmodelled step); no confounding or non-stationarity; contexts independent across decisions; one logging-policy family.

## Why a contextual bandit and not "full RL" — and what real deployment needs
A recommendation for one field-season does not change the next field's state, and feedback arrives once per season, so the right abstraction is a **delayed-feedback contextual bandit** (full RL would only be needed for multi-season rotation/soil-state effects). Real-world conditions that the synthetic study ignores:
* **Time scale.** 40 seasons × 50 fields is 40 *years* if seasons are annual; learning must pool many farms per season. With fewer farms the early-regret advantage of the set becomes more important, not less.
* **Non-stationarity** (prices, climate): use discounted statistics / change detection; evaluate with rolling windows.
* **Confounding and logging**: log the recommendation propensities; evaluate any new policy **offline first** (inverse-propensity / doubly-robust) before it touches a farmer; farmers do not always follow advice (compliance is not modelled here).
* **Ethics**: a learning advisory system affects livelihoods; exploration needs an ethics review and a safety floor (do not explore outside the set; cap exposure per farmer; human agronomist override).
* **Reward definition**: realised net return needs yield, price and cost records; with proxy costs the reward itself is uncertain.

## Status
Paper 4 goes from *not started* to **groundwork (synthetic only)**: the method, regret metrics, sensitivity to proxy cost and a safe-learning extension are implemented and tested; the real claim remains blocked on Manipur price/yield/cost data. See `docs/11_paper_goals.md`.
