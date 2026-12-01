# Paper 4 and continual-learning groundwork on a SYNTHETIC economy

*Runs (clean tree, SHA `1b762b9`): `results/economics_synthetic_s0_3788881b_e3b0c442` (20 repeats) and
`results/bandit_synthetic_s0_36a03666_e3b0c442` (20 repeats). Configs: `configs/paper4/`. Code: `cropdss/economics.py`,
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

## Why a contextual bandit and not "full RL" — and what real deployment needs
A recommendation for one field-season does not change the next field's state, and feedback arrives once per season, so the right abstraction is a **delayed-feedback contextual bandit** (full RL would only be needed for multi-season rotation/soil-state effects). Real-world conditions that the synthetic study ignores:
* **Time scale.** 40 seasons × 50 fields is 40 *years* if seasons are annual; learning must pool many farms per season. With fewer farms the early-regret advantage of the set becomes more important, not less.
* **Non-stationarity** (prices, climate): use discounted statistics / change detection; evaluate with rolling windows.
* **Confounding and logging**: log the recommendation propensities; evaluate any new policy **offline first** (inverse-propensity / doubly-robust) before it touches a farmer; farmers do not always follow advice (compliance is not modelled here).
* **Ethics**: a learning advisory system affects livelihoods; exploration needs an ethics review and a safety floor (do not explore outside the set; cap exposure per farmer; human agronomist override).
* **Reward definition**: realised net return needs yield, price and cost records; with proxy costs the reward itself is uncertain.

## Status
Paper 4 goes from *not started* to **groundwork (synthetic only)**: the method, regret metrics, sensitivity to proxy cost and a safe-learning extension are implemented and tested; the real claim remains blocked on Manipur price/yield/cost data. See `docs/11_paper_goals.md`.
