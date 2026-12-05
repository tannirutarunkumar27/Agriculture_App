# 30 — Paper 6: what it takes to beat persistence on district yield change (and what it does not)

Records: `results/yield_baselines_s0_a9746554_4e8c1c0b/` (ladder, five rolling origins, git `4c91052`, clean) and `results/federated_national_s0_a8bc40b1_4e8c1c0b/` (national federation without the calendar-year feature, git `708b54f`, clean). Code: `cropdss/exp_yield_baselines.py`, `exp_federated_national.py` (`drop_year`), configs `configs/real/yield_baselines.yaml`, `federated_national_noyear.yaml`, tests `tests/test_yield_baselines.py`. Data: DES national district panel (not committed), era 2008-2018, ~500-630 district clients per origin. Target: log yield minus last year's log yield; persistence predicts 0.
Motivation: docs/23 reported that the linear model loses to persistence at three of four rolling origins. The research report (`docs/research/reports/Beating baselines and sharpening novelty.md`; literature evidence is snippet-level, UNVERIFIED) listed likely remedies: drop copied labels, remove a linear-trend feature, a robust loss, shrinkage toward persistence fixed on validation years, simple mean-change baselines. They were tested under one protocol: train on years <= T, validate T+1..T+2 (used only to choose the shrinkage factor), test T+3..T+4, for T = 2010..2014.

## Gain over persistence (client-averaged MAE, all rows; positive = better than persistence)
| arm | 2010 | 2011 | 2012 | 2013 | 2014 | mean | clients beating persistence |
|---|---|---|---|---|---|---|---|
| global / state / district mean change | -1.0 / -2.3 / -3.6 | -1.6 / -2.4 / -3.4 | -0.6 / -1.7 / -2.5 | +0.2 / -1.7 / -2.5 | -0.9 / -2.6 / -3.4 | -0.8 / -2.1 / -3.1 | 17-55 % |
| ridge (docs/23 model, with calendar year) | -6.1 | -13.9 | -1.6 | +4.6 | +0.1 | -3.4 | 25-59 % |
| ridge + shrinkage | +4.4 | -2.9 | +5.0 | +6.7 | +4.3 | +3.5 | 40-70 % |
| **ridge without calendar year** | +4.7 | +3.2 | +5.4 | +4.3 | +0.1 | +3.5 | 44-64 % |
| **ridge without year + shrinkage (alpha 0.4-0.7)** | **+7.0** | **+6.0** | **+6.7** | **+6.2** | **+3.8** | **+5.9** | 53-77 % |
| ridge without year, clean training labels | +4.2 | +2.7 | +5.0 | +3.9 | -0.5 | +3.1 | 42-63 % |
| Huber loss, clean labels, no year | +6.3 | +4.0 | +6.5 | +6.8 | +3.5 | +5.4 | 51-68 % |
| Huber + shrinkage | +7.3 | +5.6 | +7.1 | +7.0 | +4.7 | +6.3 | 55-76 % |
| **boosting (absolute-error loss), clean labels, no year** | **+11.3** | **+7.1** | **+12.0** | **+15.5** | **+10.3** | **+11.2** | 62-76 % |

Paired per-client differences to persistence (t interval over clients): the lower bound is positive at every origin for the shrunk no-year ridge (>= +0.005 log-MAE), the Huber-shrunk arm (>= +0.007) and the boosted arm (>= +0.011); it is negative for the docs/23 ridge at four origins.

## Reading (honest)
1. **The docs/23 loss was caused by our own feature, not by the data.** The calendar-year column is a linear trend that cannot extrapolate; removing it turns -6.1 / -13.9 / -1.6 / +4.6 into +4.7 / +3.2 / +5.4 / +4.3 for the same ridge. The earlier statement "persistence is hard to beat; the learned model loses at 3 of 4 origins" must be retired; docs/23 carries a banner.
2. Label cleaning (dropping copied labels from TRAINING) did **not** help the linear model (+3.1 vs +3.5 %); it is kept only as a sensitivity. A robust loss helps (+5.4 %), shrinkage toward persistence helps further (+5.9 to +6.3 %), a boosted tree with absolute-error loss is clearly best (+11.2 %; ex-ante gains are 7.2 to 15.7 % with the same ordering of arms).
3. **Simple mean-change baselines lose to persistence at every origin** (-0.8 to -3.1 %): the signal is mean reversion toward the district's own history (the `hist_mean - lag1` style features), not a systematic drift.
4. **The 2014 origin (test years 2017-18, the docs/23 headline) stays hard:** the linear model is at +0.1 %, FedAvg and DP-FedAvg without the year feature stay within -1.3 / +0.5 % of persistence (federated record), the shrunk blend is +3.8 to +4.3 %, only boosting reaches +10.3 %. Test years 2017-18 contain more copied values (carry-forward rate 7.1 % and 8.9 % against 4.4-5.8 % in 2008-2016), which favour persistence; on ex-ante rows the same ridge is +2.4 % and the shrunk arms +5.4 to +6.2 %.
5. **Federated and DP findings are unchanged in kind:** without the year feature at origin 2014, FedAvg (all clients) -0.24 %, sampled FedAvg -0.68 %, personalised +0.45 %, DP-FedAvg eps 1 / 4 / 16 (tight conversion 0.80 / 3.46 / 14.6) -1.25 / -0.26 / -0.15 % (all rows), +0.97 / +1.97 / +2.09 % on ex-ante rows; a clipping norm x0.25 gives +0.75 %. The privacy cost stays small compared with the gap to a better model; the boosted and Huber arms are **central** models (no federated version implemented; boosting is not a FedAvg model), so no federated claim is made for them.
6. Transfer to Manipur from the other states (no year feature): persistence MAE 0.0445 against 0.094-0.110 for every learned arm, i.e. 2.1-2.5x worse, as before; Manipur's yield dynamics are not those of the national panel.

## Limits
Central models except where stated; one panel (DES) with copied values and a 2014-2018 reporting-quality change; the boosting configuration was not tuned; shrinkage factors differ by origin (0.35-1.0) and were fixed on two validation years each; no covariates (weather, NDVI) were added (not reachable from this sandbox); the paired intervals treat districts as independent although neighbouring districts share weather shocks.

## What this changes for the paper
A defensible Paper 6 claim now has three parts: (a) a persistence-first protocol on ~600 natural clients with ex-ante metrics and rolling origins; (b) the finding that a calendar-year trend feature silently turns a good linear model into a loser, and that mean reversion + robust loss + shrinkage beats persistence by about 6 % at every origin; (c) federated/DP training reproduces the linear arm's behaviour at small privacy cost but does not by itself beat persistence at the 2014 origin. Federated boosted trees or a federated partial-pooling model are the open next step (docs/27).
