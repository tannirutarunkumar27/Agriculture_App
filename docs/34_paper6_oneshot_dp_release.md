# 34 — Paper 6: one-shot client-level DP release of ridge sufficient statistics vs DP-FedAvg

Run record: `results/oneshot_dp_s0_76d07083_4e8c1c0b/` (clean tree, git `c8e7ada`, 20 noise repeats). Code `cropdss/exp_oneshot_dp.py`, config `configs/real/oneshot_dp.yaml`, tests `tests/test_oneshot_dp.py`.

## Idea and protocol
DP-FedAvg (docs/23) spends its budget over rounds and loses to persistence at the 2014 origin (−1.25 / −0.26 / −0.15 % at ε = 1 / 4 / 16). A ridge model needs only X'X and X'y, so each district can release one clipped vector [vec(X_k'X_k), X_k'y_k] once and the server adds Gaussian noise to the **sum once** (add/remove-one-client adjacency, a plain Gaussian mechanism, σ from the repo's RDP accountant with one round). No rounds, no sampling, no learning rate. Same panel, target (log yield change, persistence = 0), no calendar-year feature, 609/629 clients at origins 2012/2014, test years T+3, T+4, δ = 1e-5.
The noisy matrix is symmetrised, negative eigenvalues set to 0, and a **noise-aware ridge** τ = m·σ·C·√p is added (m = 2 fixed before looking at results: the spectral edge of a p×p symmetric Gaussian matrix with entry std σC is about 2σC√p). Every private arm has a **noiseless control with the same τ**, so regularisation is not mistaken for signal, and the shrinkage toward persistence (0.7) is a public constant.

## Results (gain over persistence, client-averaged MAE, %, clip = 0.9-quantile of client vector norms, m = 2; 95 % interval over noise repeats)
| origin | ε | one-shot DP, raw | one-shot DP, shrunk 0.7 | noiseless control, shrunk | DP-FedAvg (docs/23) |
|---|---|---|---|---|---|
| 2012 | 1 | −1.4 [−2.6, −0.1] | +1.7 [+0.9, +2.6] | +6.1 | not run |
| 2012 | 4 | +2.4 [+1.8, +2.9] | +4.5 [+4.1, +4.8] | +6.6 | not run |
| 2012 | 16 | +4.2 [+4.0, +4.5] | +5.8 [+5.6, +6.0] | +6.7 | not run |
| 2014 | 1 | −5.1 [−6.9, −3.3] | −0.1 [−1.3, +1.0] | +5.4 | −1.25 |
| 2014 | 4 | −2.0 [−2.8, −1.2] | +2.3 [+1.8, +2.8] | +4.8 | −0.26 |
| 2014 | 16 | −0.6 [−1.0, −0.3] | +3.3 [+3.0, +3.5] | +4.4 | −0.15 |

Central non-private ridge: +5.4 % (2012), +0.1 % (2014); shrunk +6.7 % / +3.8 %.

## Honest reading
1. At ε ≥ 4 the one-shot release **beats persistence at both origins once shrunk** (+2.3 % at 2014, ε = 4) where DP-FedAvg did not, a gain of about 2.5-3.5 points over DP-FedAvg at ε = 4-16. At ε = 1 it does not beat persistence at 2014 (−0.1 % [−1.3, +1.0]).
2. **Without the noise-aware ridge the release is useless** (τ = 0: −16 % to −1527 %; corrected from an earlier "−22 %", which was the 2014 value only), because the noisy X'X is near singular. The method is the release plus the ridge, not the release alone. The ridge costs nothing in privacy (it uses only σ, C, p, all public).
3. Part of the gain is regularisation, not privacy-free signal: at 2014 the **noiseless** controls with the same τ already gain +4.4-5.8 % shrunk, more than the unregularised central model (+3.8 %). So the privacy cost is the gap to the control (about 2.5 points at ε = 4 and 1.1 at ε = 16 for 2014) and not the gap to persistence.
4. Sensitivity (record, shrunk gain at 2014, ε = 4): m = 1 / 2 / 4 gives −1.8 / +2.3 / +4.1 % at clip x1; clip x0.5 / x1 / x2 gives +2.9 / +2.3 / +1.4 % at m = 2. Larger m looks better here, but m was **not tuned on the test years**: m = 2 is the pre-fixed default and larger values are reported only as sensitivity. Choosing m on validation years would itself need a private selection step that this run does not charge.
5. Clip norms come from a data-dependent quantile (a pilot, uncharged, as in the DP-FedAvg experiments); a fully accounted version would need a public clip or a private quantile.
6. Scope: one panel, two origins, a linear model; DP unit is the district-client; the numbers say nothing about household-level privacy. Not a replacement for a formal comparison with DP-FTRL or adaptive clipping.
