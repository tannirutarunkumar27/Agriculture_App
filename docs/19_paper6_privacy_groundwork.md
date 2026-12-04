# Paper 6 privacy groundwork: client-level DP-FedAvg and a membership-inference audit (real Manipur panel)

> **Correction (see docs/26 A1):** "fresh rows" in this document means rows whose yield differs from last year's — a subset selected on the OUTCOME, which penalises persistence by construction. Conclusions about persistence being hard to beat are unaffected in direction, but any "model beats persistence on fresh rows" statement should be read as a sensitivity result. Current headline metrics (all rows and ex-ante rows) are in docs/23.

*Run: `python -m cropdss.run configs/real/privacy_apy.yaml` → `results/privacy_apy_s0_739432a0_4e8c1c0b/metrics.json` (clean SHA `cdb500f`, 10 repeats = 10 random member/non-member partitions).
Code: `cropdss/dp.py`, `cropdss/exp_privacy.py`, 7 tests. Same simulation setting as `docs/18` (nine districts as clients, linear yield-change model, train ≤ 2014, test 2017-18); data not committed (`docs/17`).*

**What is implemented.** (1) DP-FedAvg: each round every client's update is clipped to norm C (0.065, the 90th percentile of non-private client updates) and the sum is perturbed with N(0, σ²C²I), fixed equal weights, all nine clients every round.
(2) An exact Rényi-DP accountant for that mechanism (T = 30 rounds, δ = 1e-5; unit-tested against the closed form ε = T/2σ² + √(2T ln(1/δ))/σ, monotonicity and its bisection inverse). **No client sampling, so no subsampling amplification is claimed or implemented.**
(3) A loss-threshold membership attack with members = a random half of each district's 2008-2014 rows (the training set) and non-members = the other half. A model that learned nothing must score AUC 0.5 under this exchangeable split, and persistence does (0.507 [0.498, 0.517]).
(An earlier design with later years as non-members gave a null AUC of 0.34 from the shift in difficulty alone and was discarded.) A **positive control** (unpruned decision tree) shows the audit can find leakage.

| model | test MAE (log yield) | membership AUC [95 % CI] | note |
|---|---|---|---|
| persistence (learns nothing) | **0.047** | 0.507 [0.498, 0.517] | null: ≈ 0.5 |
| central ridge | 0.116 | 0.517 [0.509, 0.525] | |
| FedAvg | 0.128 | 0.512 [0.505, 0.519] | |
| FedAvg + clipping, no noise | 0.120 | 0.512 [0.505, 0.519] | |
| DP-FedAvg, ε = 32 (σ = 1.2) | 0.123 | 0.512 [0.502, 0.522] | noise std on the average update 0.009 |
| DP-FedAvg, ε = 8 (σ = 3.8) | 0.168 | 0.508 [0.497, 0.520] | 0.027 |
| DP-FedAvg, ε = 2 (σ = 13.7) | **0.812** | 0.504 [0.493, 0.514] | 0.099: the model is destroyed |
| **positive control: unpruned tree** | 0.083 | **0.984** [0.982, 0.987] | train MAE 0.000: the attack works when there is memorisation |

**Findings.**
1. **The audit is sound** (null ≈ 0.5, positive control 0.98), so the low numbers below are informative, not a broken attack.
2. **These linear models leak almost nothing at record level**: AUC 0.51-0.52 (attack advantage ≈ 0.05), small but slightly above chance for central and FedAvg (their intervals exclude 0.5). Federation does not remove it (0.512 vs 0.517).
3. **Client-level DP is expensive with nine clients**: with a fixed clipping norm, noise std on the average update is σC/K; at ε = 8 test error rises 31 % over non-private FedAvg (0.168 vs 0.128), and at ε = 2 it collapses (0.81, far worse than persistence). ε = 32 costs nothing visible but is a weak guarantee. Client-level DP needs hundreds of clients; the nine Manipur districts are too few.
4. **A mismatch to keep in mind:** the DP guarantee here protects a whole *client* (a district's participation and data), whereas the membership audit tests *record*-level inference. DP-FedAvg is not designed to defeat record-level attacks on a model this weakly overfit and the audit cannot certify the DP guarantee; the accountant does. Also, none of the learned models beats persistence (`docs/18`), so the privacy cost is paid for no utility gain yet.

**Not done.** Sampling-amplified accounting (needs many clients), record-level DP (DP-SGD), attribute-inference and model-inversion audits, secure aggregation, and a larger natural federation (other states of the same national panel).
