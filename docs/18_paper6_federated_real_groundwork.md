# Paper 6 groundwork on real data: federated yield-change forecasting with the nine Manipur districts as natural clients

> **Correction (see docs/26 A1):** "fresh rows" in this document means rows whose yield differs from last year's — a subset selected on the OUTCOME, which penalises persistence by construction. Conclusions about persistence being hard to beat are unaffected in direction, but any "model beats persistence on fresh rows" statement should be read as a sensitivity result. Current headline metrics (all rows and ex-ante rows) are in docs/23.

*Run: `python -m cropdss.run configs/real/federated_apy.yaml` → `results/federated_apy_s0_5b5f8af3_4e8c1c0b/metrics.json` (clean SHA `3068699`, 10 repeats for the stochastic arms).
Code: `cropdss/federated.py`, `cropdss/exp_federated.py`, 7 tests. Data: the real DES/UPAg Manipur panel (not committed; `docs/17`). Everything is a **single-machine simulation in numpy**:
no secure aggregation, no differential privacy, no communication, standardisation pooled over training clients. (Flower needs Python ≥ 3.11 and a ray pin that excludes native Windows; a numpy reference is also what a framework run would be checked against.)*

**Setup.** Clients = the 9 districts (132-140 training rows each in 2008-2018). Task: predict *change* in log yield from last year's (so persistence predicts 0) from lag deviations, last-year area, a trend term and crop/season one-hots (a linear model, 29 parameters).
Arms: persistence, local-only ridge, central pooled ridge (upper reference), FedAvg, FedProx (µ = 0.1), FedAvg + local fine-tuning. Protocols: `temporal_late` (train ≤ 2014, test 2017-18; carry-forward era), `temporal_early` (train ≤ 2011, test 2012-13), `cold_start` (one district never takes part, other eight train on all years).
Metric: MAE of log yield, averaged over clients, and the **worst client**; 60 rounds × 2 local epochs; 276 480 bytes exchanged per run.

| protocol | persistence | central | local | FedAvg | FedProx | FedAvg + fine-tune |
|---|---|---|---|---|---|---|
| temporal_late: mean / worst client | **0.047** / 0.093 | 0.124 / 0.140 | 0.130 / 0.223 | 0.133 / 0.153 | 0.133 / 0.153 | 0.134 / 0.181 |
| temporal_early: mean / worst client | **0.071** / 0.085 | 0.128 / 0.173 | 0.156 / 0.275 | 0.148 / 0.170 | 0.148 / 0.170 | 0.148 / 0.191 |
| cold_start (unseen district): mean / worst | **0.123** / 0.157 | 0.133 / 0.166 | n/a | 0.131 / 0.165 | 0.131 / 0.165 | n/a |

**Findings (honest, small and mostly negative).**
1. **No learned model beats "last year's value" on these data**, whether centralised, local or federated, in any protocol (0.12-0.15 against 0.05-0.07 in the temporal splits; 0.13 against 0.12 for an unseen district). District-level lag features carry little forecastable signal for year-to-year yield *change*; weather and other covariates are what is missing, not a better algorithm. Federated learning therefore has nothing to improve here yet.
2. **Federation protects the worst-served district.** Local-only models are unstable for some districts (worst-client MAE 0.223 late, 0.275 early); FedAvg/FedProx cut that to 0.153 / 0.170 and track the central model, at nearly equal *average* MAE (local is slightly better on average in the late split, 0.130 vs 0.133, worse in the early one, 0.156 vs 0.148). The mean differences are small relative to the repeat-to-repeat spread of FedAvg (±0.004); I make no claim of an average-accuracy gain.
3. **FedProx is indistinguishable from FedAvg** (µ = 0.1): these natural clients are only mildly heterogeneous in this feature space; there is no client drift to correct. **Personalising by local fine-tuning hurts** the worst client (0.181 vs 0.153): with ~135 rows each, local adaptation overfits.
4. **Metric caveat.** The "rounds to within 5 % of central" statistic reads 1 round for every run: it is degenerate. FedAvg starts at w = 0, which *is* persistence, and persistence beats the central model here, so the model gets worse as it trains. The honest learning-curve reading is "training does not help"; early stopping at round 0 is optimal.

**What this does and does not support for Paper 6.** It gives a working, tested federated simulator with genuinely natural clients on real agricultural data and the protocol (temporal, cold-start, worst-client reporting) to build on. It does **not** show a federated benefit, because the task has no learnable signal at the district-year level without covariates; privacy (DP accounting, membership-inference audit) is not implemented; and nine districts are a small federation.
Next: add the weather/soil covariates (`docs/research/reports/Manipur covariates and price download recipes.md`), then re-run; implement DP-FedAvg with an accountant and a loss-threshold membership-inference audit; use a larger natural federation (other states of the same national panel).
