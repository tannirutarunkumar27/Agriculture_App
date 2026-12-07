#!/usr/bin/env python3
"""Write paperN/GUIDE.md for Papers 2-6: every formula, figure and table of the manuscript with its purpose and how to read it.

Equations are copied VERBATIM from main.tex (so the guide cannot drift from the paper); table columns and rows are read from generated/*.tex; section titles are found
from main.tex. The descriptions below are the only hand-written part. The script FAILS if main.tex has a labelled equation, figure or table without a description here
(or a description without a label), so a new item cannot be added to a paper without being explained.

Run from the repository root:  python3 scripts/build_paper_guides.py
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------------------------------------------------------------- descriptions
# EQ[label] = (name, what it computes and why it is needed, code location)
# FIG[label] = (purpose, how to read it)
# TAB[label] = (purpose, how to read it)
G: dict[str, dict] = {}

G["paper"] = dict(
    title="Paper 2: Audit and negative result on the Kaggle Crop Recommendation benchmark and independent agronomic knowledge",
    EQ={
        "eq:nb": ("Corrected resampled t-test", "Compares two models over the 50 overlapping cross-validation partitions. The factor n_test/n_train corrects the naive paired t-test, which is far too optimistic because the training sets overlap.", "cropdss/stats.py: nadeau_bengio"),
        "eq:mcnemar": ("McNemar's exact test", "Compares two models on one fixed split using only the rows on which they disagree; the exact binomial p-value is conservative.", "cropdss/stats.py: mcnemar_exact"),
        "eq:holm": ("Holm step-down correction", "Adjusts the p-values of the several paired contrasts in one regime so that the chance of any false positive stays at 5%.", "cropdss/stats.py: holm_adjust"),
        "eq:margin": ("Trapezoid margin of an agronomic envelope", "Turns a measured value (for example temperature) into a number between 0 and 1: 1 inside the crop's optimal range, falling to 0 at its survivable limits. These margins are the 'knowledge features'.", "cropdss/knowledge.py: trapezoid, KnowledgeBase.margin_tensor"),
        "eq:mask": ("Violation count and hard mask", "Counts how many of a crop's survivable ranges a row violates and removes crops with any violation. It shows why hard masks fail when the knowledge conflicts with the labels: a violated crop is deleted for good.", "cropdss/knowledge.py: violation_counts, apply_mask"),
        "eq:score": ("Soft prior score", "Aggregates the margins into one non-positive score per crop, capped at -3, so a conflicting source can lower a crop's probability but never delete it.", "cropdss/priors.py: prior_score"),
        "eq:softforms": ("Soft margin prior, linear pooling, logit adjustment", "The three safe ways to use a prior: add lambda times the score to the log-probability, mix the model's probabilities with a softmax of the score, or correct the class prior by dividing by pi^tau. Used to test whether any use of knowledge, or of the class prior, helps.", "cropdss/priors.py: soft_margin, linear_pool, logit_adjust"),
        "eq:cbll": ("Class-balanced log-loss", "Selection criterion for the prior strengths (lambda, w, tau) on out-of-fold probabilities; each class gets equal total weight so rare crops are not drowned out.", "cropdss/priors.py: balanced_logloss, choose_strength"),
    },
    FIG={
        "fig:depth": ("Shows that the Kaggle table is separable by a very small model, so it cannot rank strong classifiers.", "Accuracy rises with tree depth and reaches the ceiling at about depth 10; the band is the 95% interval over 15 partitions."),
        "fig:agcrop": ("Shows that the simulated AgriField-Manipur data do not allow the crop to be recovered from the soil and weather sensor columns.", "Bars are crop-identification accuracy under three splits against the dashed chance level (52 classes); the nearer to chance, the less information the sensors carry about the crop."),
        "fig:arms": ("Shows the effect of each knowledge source on accuracy, against its shuffled control, in each regime.", "Each point is a paired accuracy change against the model without knowledge. If a real source (blue) is no better than its shuffled control (grey), the gain is not knowledge-specific; hard masks fall below zero."),
        "fig:few": ("Compares every knowledge prior and the class-prior correction on rare-crop recall at five shots.", "Larger bars are better. Shuffled controls (grey) match real priors; logit adjustment of the class prior is far ahead; the leaky oracle (orange) is a ceiling, not a method."),
    },
    TAB={
        "tab:protocol": ("Summarises the six-step audit protocol: the question each step asks, the test it uses and what it found on the datasets of this paper.", "Read across a row: question, test, result here, section. Use it as a checklist for any tabular benchmark; the steps are ordered so that cheap checks (headroom, leakage) come before expensive ones (knowledge controls)."),
        "tab:kaggle": ("Shows how close the strong models are on the Kaggle table, so differences are within noise.", "Mean accuracy over 50 partitions with a 95% interval, and the number of errors on one fixed 330-row split."),
        "tab:aglabel": ("Tests which features the simulated suitability label depends on.", "Accuracy under leave-district-out validation for several feature sets; if adding N, P, K and rainfall does not move accuracy above the majority rate, the label does not depend on them."),
        "tab:second": ("Provides a second, unsaturated table to show the audit method is not specific to Kaggle, and that random folds overstate generalisation.", "Accuracy and macro-F1 under random 5-fold and leave-site-out validation; the gap between the two column groups is the overstatement; 'weather columns only' identifies the site."),
        "tab:realwx": ("Gives real, multi-state evidence (Kerala, Tamil Nadu, Manipur) on whether gridded rainfall, humidity and temperature improve a yield forecast over lagged yields, and shows that persistence is a strong baseline.", "Rows are state and calibration regime; the three log-MAE columns compare persistence, the lag-only forest and the lag-plus-weather forest (lower is better, fresh rows only); the two coverage columns compare nominal-0.90 interval coverage. Differences between the last two columns in each group are the effect of the weather; they are small and of both signs."),
        "tab:viol": ("Audits whether the independent knowledge sources agree with the benchmark's labels.", "Share of rows violated by the labelled crop against the mean number of violations for other crops; a ratio near 1 means the source barely discriminates between crops."),
        "tab:know": ("Tests whether margin features or hard masks from independent knowledge improve accuracy beyond a shuffled control.", "Paired accuracy change in points; bold entries are significant after Holm correction. Compare each real source with its '(shuffled control)' row; hard masks are negative."),
        "tab:controls": ("Adds stronger controls (range-matched) and a synthetic positive control, to show a null is meaningful.", "Each cell is true knowledge minus its control; the synthetic positive control column shows the pipeline can detect a benefit when one exists."),
        "tab:few": ("Compares safe soft priors with class-prior correction for rare crops.", "Change against the base model in rare-crop recall (5 and 20 shots) and in common-class accuracy (5 shots); soft priors equal their shuffled controls, logit adjustment gives the large gain."),
    },
)

G["paper3"] = dict(
    title="Paper 3: Prediction intervals for soil-moisture forecasts under sensor dropout and temporal drift",
    EQ={
        "eq:err": ("Interval and miss indicator", "Defines the interval around the forecast and err_t, whether the realised error exceeded the half-width. Every adaptive method below is driven by err.", "cropdss/exp_sensor_*.py (indicator inside each method)"),
        "eq:split": ("Split-conformal half-width", "The static rule: the ceil((n+1)(1-alpha))-th smallest March score. Gives 90% coverage if March and April are exchangeable.", "cropdss/conformal.py: conformal_quantile"),
        "eq:aci": ("Adaptive conformal inference (ACI)", "Moves the working miscoverage level after every delayed label, so persistent under-coverage widens the interval. The cap at the largest March score keeps the width finite.", "cropdss/exp_sensor_conformal.py: aci_halfwidths"),
        "eq:decay": ("Recency-weighted conformal quantile", "A weighted quantile of March and arrived April scores with weights that halve every h days, so recent errors count more. Used to repair the shift without an online update.", "cropdss/exp_sensor_drift.py: weighted_quantile, decay_halfwidths"),
        "eq:track": ("Quantile tracker", "Increases the half-width by eta after a miss and decreases it by eta*alpha otherwise; the proportional term of conformal PID control. The paper's main practical method.", "cropdss/exp_sensor_scores.py: track; exp_sensor_drift.py: tracker_halfwidths"),
        "eq:sfogd": ("SF-OGD", "Scale-free online gradient descent on the pinball loss: a tracker whose step shrinks with the accumulated gradients, removing the step-size choice.", "cropdss/exp_sensor_scores.py: sf_ogd"),
        "eq:ewa": ("Fixed-share aggregation of trackers", "Weights several trackers with different steps by their delayed pinball loss, with a small share mass so no expert is lost. Tests whether aggregation beats a single tracker.", "cropdss/exp_sensor_scores.py: ewa_trackers"),
        "eq:norm": ("Normalised score", "Divides the error by a model of how large it is expected to be for this mask, so intervals are wider where more channels are down.", "cropdss/exp_sensor_scores.py (norm_* arms)"),
        "eq:cqr": ("CQR score", "Conformalised quantile regression: calibrates the 5%/95% quantile band instead of the absolute error.", "cropdss/exp_sensor_scores.py (cqr_* arms)"),
        "eq:cost": ("Irrigation decision cost", "Per-step cost of the rule 'irrigate when the lower bound is below the stress level': r times a missed stress event plus one times a false alarm.", "cropdss/exp_sensor_scores.py: decision_metrics"),
        "eq:onesided": ("One-sided tracker", "A lower bound that holds with probability r/(1+r), which is the cost-optimal threshold for the cost in the previous equation if the forecast distribution were known.", "cropdss/exp_sensor_scores.py (onesided_r* arms)"),
    },
    FIG={
        "fig:static": ("Shows which protocol and dropout mask lose the most coverage with the static interval.", "Each bar is April coverage; the dashed line is the 0.90 target; farm 2 is the worst protocol."),
        "fig:frontier": ("Shows the coverage-width trade-off of all online methods for both forecasters.", "Better is up (more coverage) and to the left (narrower); the star is the hindsight constant width, which no online method reaches."),
        "fig:decision": ("Shows when intervals pay off in the irrigation decision.", "Cost per step against the miss:false-alarm ratio; lower is better; at ratio 2 the point forecast is as good, at ratio 10 intervals win."),
    },
    TAB={
        "tab:monthly": ("Documents the temporal shift between the calibration month and the test month.", "Mean volumetric moisture by month and farm; April is wetter than March, which breaks exchangeability."),
        "tab:reference": ("Fixes the point-forecast accuracy the interval widths are read against.", "Six-hour MAE for persistence and two learned forecasters on each protocol; the learned model does not beat persistence."),
        "tab:static": ("Tests whether static rules, with or without mask conditioning, reach 0.90 coverage.", "Coverage as mean and [min, max] over 12 cells, width, and worst-bucket coverage; coverage below 0.90 in every row means they under-cover."),
        "tab:staticprot": ("Gives the per-protocol numbers behind the static-coverage figure, with uncertainty.", "Coverage with a 95% interval over 5 repeats for each protocol."),
        "tab:percell": ("Reports coverage separately for each farm protocol and dropout regime, so a pooled average cannot hide a failing cell.", "Rows are the four farm protocols and three dropout masks; for each forecaster, static and tracker coverage should be compared with the 0.90 target, and the worst-bucket column shows the coverage of the weakest missing-count bucket (all below target)."),
        "tab:drift": ("Compares drift-aware methods on coverage, width and robustness.", "Coverage near 0.90 with a small 'width / oracle' is best; 'worst week' shows whether coverage fails temporarily."),
        "tab:scores": ("Tests mask-aware scores, bounded trackers, aggregation and SF-OGD against the plain tracker.", "Compare each row with the plain tracker at the same coverage: a method helps only if it is narrower, or has a higher worst-bucket coverage, at that coverage."),
        "tab:decision": ("Shows what each interval rule is worth in an irrigation decision.", "Sensitivity (stress events caught), false-alarm rate and cost per step at three cost ratios; lower cost is better, but rules marked 'invalid coverage' are not recommended."),
    },
)

G["paper4"] = dict(
    title="Paper 4: Risk-aware crop recommendation: feasibility sets, safe bandits and off-policy evaluation (synthetic study)",
    EQ={
        "eq:return": ("Net return", "Yield times price minus cost per hectare; the quantity the economics layer ranks crops by.", "cropdss/economics.py: net_return"),
        "eq:set": ("Conformal feasibility set", "The crops whose classifier score is within the calibrated threshold; it contains the agronomically suitable crop with probability at least 1-alpha.", "cropdss/conformal.py: SplitConformal"),
        "eq:meancvar": ("Mean-CVaR score and choice inside the set", "Trades expected return against the average of the worst 10% of scenarios (CVaR); lambda=0 is risk-neutral, lambda=1 is pure tail risk. The choice is made only among crops in the set.", "cropdss/economics.py: cvar, mean_cvar_score, choose_in_set"),
        "eq:regret": ("Regret", "The shortfall of the chosen crop against the best crop in expected return; the metric of Tables 1-2 and 5-6.", "cropdss/economics.py: regret"),
        "eq:linucb": ("Set-restricted LinUCB", "Per-crop ridge regression with an optimism bonus; the argmax is taken only over the conformal set. This restriction is the 'safe exploration' of the paper.", "cropdss/bandit.py: ArmwiseRidge, LinUCB"),
        "eq:discount": ("Discounting (forgetting)", "Shrinks old data at each season's end while keeping the ridge prior, so the learner adapts when prices shift.", "cropdss/bandit.py: ArmwiseRidge.flush"),
        "eq:cusum": ("CUSUM change detector", "Accumulates standardised excess prediction error per season and resets the learner when the sum passes a threshold; tests whether detection beats a fixed discount.", "cropdss/exp_paper4_more.py: _part_detector"),
        "eq:logging": ("Logging policy and propensities", "The deployed adviser's action probabilities (softmax inside the set plus uniform exploration), known exactly in the experiments; needed for off-policy evaluation.", "cropdss/exp_ope.py: _logging_probs"),
        "eq:diag": ("Support gap and effective sample size", "The two diagnostics that gate any off-policy estimate: the share of the evaluated policy's mass on crops never logged, and the Kish effective sample size of the importance weights.", "cropdss/ope.py: support_gap, effective_sample_size, evaluable"),
        "eq:ips": ("IPS and SNIPS", "Importance-weighted average of the logged rewards, plain and self-normalised.", "cropdss/ope.py: ips, snips"),
        "eq:dr": ("Doubly robust (DR)", "Direct-method value plus an importance-weighted correction by the reward model's residual; stays unbiased if either the propensities or the reward model is right.", "cropdss/ope.py: doubly_robust"),
        "eq:switch": ("Switch-DR", "Uses the importance-weighted correction only where the weight is at most tau, falling back to the direct model otherwise; repairs the failure of IPS and DR with estimated propensities.", "cropdss/ope.py: switch_dr"),
        "eq:dros": ("DR with optimistic shrinkage", "Replaces each weight w by lambda*w/(w^2+lambda), which equals w for small weights and decays for large ones.", "cropdss/ope.py: dr_os"),
        "eq:wcvar": ("Importance-weighted CVaR", "Self-normalised estimate of a policy's lower-tail CVaR from logged data: the weighted mean of the worst tau share of probability mass.", "cropdss/ope.py: weighted_cvar"),
        "eq:deviate": ("Non-compliant planting with a hidden confounder", "How a farmer who ignores the advice chooses a crop; the hidden field factor z both drives the choice and shifts the return, which is what makes learning from the planted crop biased.", "cropdss/exp_paper4_more.py: _part_confounded"),
    },
    FIG={
        "fig:prop": ("Shows at a glance how badly each estimator is biased when propensities have to be estimated.", "Absolute bias on a log scale; the IPS bar with boosted propensities is the failure; Switch-DR and DR-OS stay low."),
        "fig:forget": ("Shows the trade-off of forgetting: helpful after a price change, harmful without one.", "Last-quarter regret for each forgetting rule with and without a change; lower is better."),
        "fig:compliance": ("Shows where learning from the planted crop stops being better than learning from the recommendation.", "Regret against hidden-confounder strength for the two learning rules; the lines cross as the confounder strengthens."),
    },
    TAB={
        "tab:econ": ("Shows what ranking by profit and by tail risk inside the conformal set costs and buys.", "Mean regret, objective regret and mean regret when the believed cost is 40% too high; compare 'conformal set' rows with 'all crops' rows."),
        "tab:bandit": ("Shows how much learning from farm feedback helps and what exploring costs, with and without the set restriction.", "Cumulative, first-quarter and last-quarter regret, share of loss-making advice and share outside the feasible set; compare 'inside the set' with 'all crops'."),
        "tab:ope": ("Shows which policies can be evaluated from the log and how the error shrinks with more data.", "RMSE of DM / IPS / DR at two log sizes and the support gap; a policy with a large gap is not evaluable whatever the data size."),
        "tab:real": ("Checks whether the estimator failures seen in the synthetic study also appear when the rewards are real district yields (logging still simulated).", "Bias with RMSE in parentheses for each estimator and propensity source; the true policy value is stated in the caption. IPS and plain DR should break with estimated propensities, Switch-DR and shrinkage should stay near zero, as in the synthetic table."),
        "tab:prop": ("Shows which estimators survive when propensities are estimated.", "Bias (and spread) for logged, logit and boosted propensities; IPS fails with boosted propensities, Switch-DR and DR-OS do not."),
        "tab:drift": ("Shows when forgetting helps and when it hurts, and how a detector compares with a fixed discount.", "Regret per decision after a price change (three columns) and in a stationary world; a good rule is low in both."),
        "tab:compliance": ("Shows when learning from the crop actually planted beats learning from the recommendation, and when a hidden confounder reverses this.", "Last-quarter regret by compliance rate c and confounder strength; compare the 'taken arm' and 'ITT' rows column by column."),
        "tab:cvar": ("Shows whether tail-risk policy values can be estimated off-policy and whether their intervals are reliable.", "Bias of the weighted CVaR for logged, logit and boosted propensities and of the naive CVaR; the last column is the coverage of the 95% bootstrap interval, which should be near 0.95."),
    },
)

G["paper5"] = dict(
    title="Paper 5: Verifiable explanations for crop recommendation",
    EQ={
        "eq:value": ("Interventional coalition value", "The mean prediction when a subset of features takes the row's values and the rest are drawn from a background sample; the value function Shapley attributions are built on.", "cropdss/explain.py: exact_shapley"),
        "eq:shapley": ("Shapley value and additivity", "The fair share of the prediction assigned to each feature. The additivity identity (sum of attributions plus baseline equals the prediction) is the first check of the verifier.", "cropdss/explain.py: exact_shapley, additivity_gap"),
        "eq:sampling": ("Sampling Shapley estimator", "Average of marginal contributions along random permutations; the estimator whose error against the exact values is measured.", "cropdss/explain.py: shapley_sampling"),
        "eq:err": ("Relative L1 error and top-1 agreement", "The two accuracy metrics of an attribution estimator against the exact reference: total absolute error, and whether the top feature agrees.", "cropdss/exp_paper5_more.py"),
        "eq:delins": ("Deletion and insertion areas", "The circular faithfulness test: delete or insert features in the attribution's order and measure the area under the model output. Reported as gains over random order.", "cropdss/explain.py: deletion_insertion, faithfulness"),
        "eq:cf": ("Counterfactual cost, success and robustness", "What a counterfactual explanation must satisfy: small scaled L1 change, the target crop is predicted, and it still is after 2% noise.", "cropdss/explain.py: counterfactual, support_checker"),
    },
    FIG={
        "fig:err": ("Shows how many permutations sampling Shapley needs before its error is acceptable.", "Relative L1 error against the number of permutations, one line per benchmark cell; it falls slowly, so 10 permutations can reorder features."),
        "fig:roar": ("Shows the non-circular faithfulness test: accuracy after retraining with the top features kept (KAR) or removed (ROAR).", "KAR: higher is better for a good ranking; ROAR: lower is better for a good ranking; compare local, global and random rankings."),
    },
    TAB={
        "tab:shapley": ("Measures how far each attribution estimator is from the exact Shapley values.", "Relative L1 error (range over benchmark cells) and top-1 agreement with the truth; exact enumeration is the reference row."),
        "tab:cat": ("Tests whether integer-coded categorical variables distort attributions compared with grouped one-hot players.", "Relative L1 errors of each encoding against its exact reference; similar errors mean the concern is not supported."),
        "tab:delins": ("The cheap faithfulness check, shown to be partly circular.", "Deletion and insertion gains over random order for each ranking on the crop classifier and the yield regressor; larger is better."),
        "tab:sanity": ("Data-randomisation sanity check: attributions must change when the model is trained on shuffled labels.", "Compare the shuffled-labels rows with the other-seed rows: low rank correlation and top-1 agreement near the random floor for shuffled labels, high for the re-seeded model, mean the attributions depend on what the model learned."),
        "tab:roar": ("The retraining-based faithfulness test.", "KAR accuracy (higher is better) and ROAR accuracy (lower is better) at several k for each ranking; only KAR at k=1 separates local from global."),
        "tab:cf": ("Compares counterfactual generators on cost, plausibility and robustness.", "Success, L1 cost, features changed, plausibility and robustness to noise; no method wins on all of them."),
        "tab:tamper": ("Shows which edits of an explanation record each verifier detects.", "Share of records flagged for each tampering (rows) by four cumulative verifiers (columns); the first row is the false-positive rate on clean records."),
    },
)

G["paper6"] = dict(
    title="Paper 6: Private district yield forecasting across Indian districts",
    EQ={
        "eq:gain": ("Gain over persistence", "The headline metric: percentage reduction of the client-averaged MAE relative to predicting no change. Positive means better than persistence.", "cropdss/exp_oneshot_dp.py, exp_federated_national.py (summ)"),
        "eq:ridge": ("Ridge model and shrinkage", "The central model and the public shrinkage factor toward persistence; the building block of every arm.", "cropdss/federated.py: ridge_fit"),
        "eq:dpfedavg": ("DP-FedAvg update", "One round of federated training with client-level clipping and Gaussian noise added once to the sum; the comparator for the one-shot release.", "cropdss/dp.py: dp_fedavg_sampled; exp_paper6_more.py: dp_fedavg_fixed"),
        "eq:rdp": ("RDP of the subsampled Gaussian mechanism", "The privacy cost of one round with Poisson client sampling at rate q; the accountant behind every epsilon of DP-FedAvg.", "cropdss/dp.py: rdp_subsampled_gaussian"),
        "eq:convert": ("RDP to (epsilon, delta) conversion", "Converts the composed Renyi cost to the reported (epsilon, delta) guarantee; the noise multiplier is found by bisection on this.", "cropdss/dp.py: epsilon, epsilon_subsampled, sigma_for_epsilon"),
        "eq:release": ("One-shot Gaussian release of sufficient statistics", "Each client sends its clipped X'X and X'y once; the server adds noise once. No rounds, sampling or learning rate, so no sampling assumption is needed.", "cropdss/exp_oneshot_dp.py; exp_paper6_more.py: _release"),
        "eq:solve": ("Noise-aware ridge solve", "Repairs the noisy matrix (symmetrise, set negative eigenvalues to zero) and adds a ridge tau scaled to the spectral edge of the noise; without it the release loses by large margins.", "cropdss/exp_oneshot_dp.py: _solve; exp_paper6_more.py: _tau"),
        "eq:split": ("Charging the clip norm: precision split", "Splits the privacy budget so the private quantile (14 bisection steps plus a count) and the release together cost the same as one release.", "cropdss/exp_paper6_more.py: private_norm_quantile, _part_public_clip"),
        "eq:canary": ("Empirical lower bound on epsilon", "The canary audit: from the true- and false-positive rates of a threshold test, with Clopper-Pearson limits, a bound that holds with 95% joint confidence. An implementation that claims epsilon but yields a larger bound has a bug.", "cropdss/exp_paper6_more.py: empirical_epsilon_lower"),
        "eq:exacteps": ("Exact epsilon of one Gaussian mechanism", "The true epsilon of a single release at the calibrated noise, which is lower than the RDP accountant's claim; the correct reference for the audit.", "cropdss/exp_paper6_more.py: epsilon_gaussian_exact"),
        "eq:pool": ("State-level partial pooling", "Each state's weights are the pooled solution plus a ridge correction fitted on that state's statistics; tests whether state structure helps with and without privacy.", "cropdss/exp_paper6_more.py: _pooled_state_solution"),
    },
    FIG={
        "fig:ladder": ("Shows the persistence-first ladder as a picture: which models beat persistence at which training origin.", "Gain over persistence by origin, one line per model; removing the calendar-year feature changes the sign of the ridge gain at three of five origins."),
        "fig:pu": ("Shows the privacy-utility trade-off of the one-shot release against DP-FedAvg.", "Gain over persistence against epsilon; the gap to the noiseless control is the privacy cost; the one-shot release is above DP-FedAvg at epsilon >= 4."),
    },
    TAB={
        "tab:ladder": ("Shows which simple models beat persistence at which origin, and that the calendar-year feature, not the data, made learned models lose.", "Gain over persistence (%) at five training origins; positive is better; central (non-federated) models."),
        "tab:fed": ("Shows what federation and DP-FedAvg noise cost relative to the central model.", "Gain on all rows and ex-ante rows at origin 2014 for each training scheme."),
        "tab:oneshot": ("Shows the privacy-utility trade-off of the one-shot release, with controls.", "Gain over persistence at epsilon 1, 4, 16; compare the private arm with the noiseless control (cost of noise) and the last column without the noise-aware ridge."),
        "tab:clip": ("Shows what it costs to account for the clipping norm instead of picking it from the data for free.", "Gain for four clip rules at the same total epsilon; the private quantile matches the pilot at epsilon >= 4."),
        "tab:canary": ("Checks that the implementation really delivers the claimed privacy and that the audit detects injected bugs.", "Empirical lower bound on epsilon for the correct code and two bugs; an asterisk means the bound exceeds the claim (bug detected); compare with the exact epsilon column."),
        "tab:fixed": ("Shows how much extra noise is needed when the accountant's sampling assumption does not hold.", "Noise multiplier and gain for Poisson sampling against fixed-size cohorts accounted without amplification; the ratio column is the extra noise."),
        "tab:accounting": ("Shows what noise each mechanism needs for the same claimed budget, and that the claimed epsilon is conservative.", "Noise multiplier sigma of DP-FedAvg, the one-shot release and fixed-size cohorts at claimed epsilon 1, 4 and 16, and the epsilon of the DP-FedAvg noise under the tight conversion; larger sigma means more noise for the same claimed budget."),
        "tab:baselines": ("Shows what sharing and privacy cost against the free option of not sharing.", "Gain of the pooled model, the local-only model and the one-shot private release at the rolling origins; compare the local-only row with the private rows at 2012 and 2014."),
        "tab:agro": ("Tests whether gridded weather and modelled soil rescue the learned arms against persistence on the Manipur panel.", "Fresh-row MAE of persistence, central ridge, local models and FedAvg with lags only and with weather, soil or both; persistence wins every row and weather raises the error."),
        "tab:pool": ("Tests whether letting each state deviate from the pooled model helps, without and with privacy.", "Gain for national, partially pooled and private versions at two origins; private partial pooling hurts."),
    },
)

# ---------------------------------------------------------------------------------------------------------------------------------- extraction
G["paper7"] = dict(
    title="Paper 7: A Replay-Evaluated Digital Shadow Prototype for Field Soil Moisture: Persistence Is Hard to Beat",
    EQ={
        "eq:ra": ("Extraterrestrial radiation", "FAO-56 radiation at the top of the atmosphere from latitude and day of year; the input to the evaporation formula.", "cropdss/twin.py: extraterrestrial_radiation"),
        "eq:et0": ("Hargreaves reference evapotranspiration", "Daily evaporative demand from air temperature only (the file has no humidity, wind or radiation), converted from MJ to mm.", "cropdss/twin.py: hargreaves_et0, daily_et0"),
        "eq:ks": ("Stress coefficient and crop evapotranspiration", "Scales evaporative demand by the crop coefficient and by a stress factor that falls once the soil is drier than the readily available water.", "cropdss/twin.py: stress_coefficient"),
        "eq:step": ("One water-balance step", "Moisture falls with crop evapotranspiration, rises with water inputs (rain or irrigation) and drains above field capacity; the what-if interface is this step with a scenario input.", "cropdss/twin.py: step, rollout"),
        "eq:ekf": ("Kalman update with an adaptive crop coefficient", "Corrects the state, and optionally the crop coefficient, with each sensor reading; large innovations are flagged as water inputs.", "cropdss/twin.py: run_filter"),
        "eq:conf": ("Split conformal interval", "Half-width from the calibration errors, used for the static intervals of the forecasts and the end of an outage.", "cropdss/conformal.py: conformal_quantile; exp_twin.py"),
        "eq:aci": ("Adaptive conformal update", "Moves the working miscoverage level after each forecast whose target has been observed; repairs the April regime shift where it can.", "cropdss/exp_sensor_conformal.py: aci_halfwidths"),
    },
    FIG={
        "fig:mae": ("The main comparison of the twin and baselines across horizons.", "Lower is better; the twin lines lie above persistence on both farms."),
    },
    TAB={
        "tab:forecast": ("Compares the twin with persistence and a constant dry-down rate at three horizons, with interval coverage.", "MAE with a 95% block-bootstrap interval, the dry-window MAE, and static and adaptive coverage against the nominal 0.90."),
        "tab:params": ("Reports the fitted twin parameters.", "Crop coefficient, drainage time constant and sensor-relative moisture limits per farm."),
        "tab:transfer": ("Tests whether the failure comes from poor calibration on one farm.", "24-h MAE with parameters from the same farm or the other; neither beats persistence."),
        "tab:outage": ("Compares fills of simulated sensor outages.", "Error over the outage and at its end, and coverage at the end; interpolation is non-causal."),
        "tab:structure": ("Consistency checks of the what-if behaviour.", "Mass-balance residual, monotonicity in dose and demand, and the share of steps flagged as water inputs."),
        "tab:baselines": ("Tests whether any method, simple or learned, beats persistence, with uncertainty on every ratio.", "April MAE divided by persistence's with 95% paired block-bootstrap intervals; bold means the interval is wholly below 1; the last row is a non-causal upper bound that is told the future water inputs."),
        "tab:conformal": ("Shows that the 72 h adaptive-conformal collapse comes from the interval cap, not from the method.", "Static, capped-ACI, uncapped-ACI and quantile-tracker coverage on the sparse April stream, the share of steps where the cap binds and the constant half-width that would reach 0.90."),
        "tab:reconcile": ("Reconciles the static and adaptive coverage reported in Paper 3 and here.", "Persistence coverage at 6 h, nominal 0.90, from Paper 3's record and from this paper on a dense and a sparse stream; differences are stream length and sampling, not a contradiction."),
        "tab:sensitivity": ("Tests whether any reasonable parameter choice rescues the twin.", "Range of the 24-h MAE ratio over the listed changes, and the best case with Kc and a redistribution loss tuned on the test month, an optimistic bound."),
        "tab:diagnosis": ("Shows why the twin fails: demand rose but the dry-down did not (farm 1), and the sensed water inputs are mostly noise.", "Per farm and period: event-free windows, dry-down per day, ET0, the positive-increment sum against its noise floor, the water implied by persistent rises, and mean moisture."),
        "tab:improved": ("Tests whether a learned forecaster beats persistence, whether offering it the twin helps, and at which horizons.", "April MAE divided by persistence's with 95% paired block-bootstrap intervals for the diurnal shift, the median-regression boosting model, its refit, the same with twin features, and a shrunk twin; bold means below 1."),
        "tab:selected": ("Tests whether a method chosen on the March calibration month keeps its advantage in April.", "The chosen method, its March ratio, its April ratio with a paired interval, and its April ratio on an hourly stream."),
        "tab:artefacts": ("Checks whether the sensed rises are noise, thermal artefacts or persistent changes, and whether they can be called rain or irrigation.", "Persistent-rise counts and sizes, the noise-only expectation, and circular-shift tests against temperature and the hour of day."),
    },
)

def _section_of(tex: str, pos: int) -> str:
    last = "(before the first section)"
    for m in re.finditer(r"\\(section|subsection)\*?\{([^}]*)\}", tex[:pos]):
        last = m.group(2)
    return re.sub(r"\\[a-zA-Z]+\{?|[{}]", "", last).strip()


def _equation(tex: str, label: str) -> str:
    i = tex.index("\\label{" + label + "}")
    begins = [m for m in re.finditer(r"\\begin\{(equation|align)\*?\}", tex[:i])]
    b = begins[-1]
    env = b.group(1)
    end = tex.index("\\end{" + env + "}", i)
    body = tex[b.end():end]
    if env == "align":                                      # one labelled line of an align block (each line carries its own label)
        for line in re.split(r"\\\\\s*\n", body):
            if "\\label{" + label + "}" in line:
                body = line
                break
    body = re.sub(r"\\label\{[^}]*\}", "", body)
    return "\n".join(ln.rstrip() for ln in body.strip().splitlines())


def _clean_cell(c: str) -> str:
    c = re.sub(r"\\cmidrule(\([^)]*\))?\{[^}]*\}", "", c)
    c = re.sub(r"\\multicolumn\{\d+\}\{[^}]*\}\{(.*)\}", r"\1", c.strip())
    c = re.sub(r"\\(quad|emph|textbf|,)\\?", "", c).replace("\\%", "%").replace("\\\\", "").strip()
    return re.sub(r"\s+", " ", c)


def _table_shape(src) -> tuple[list[str], list[str]]:
    """src: a path to a generated table, or the text of a table written inline in main.tex (marked by an "inline:" prefix)."""
    text = src[len("inline:"):] if isinstance(src, str) else src.read_text()
    body = [ln for ln in text.splitlines() if not ln.startswith("%")]
    top = next(i for i, ln in enumerate(body) if ln.strip().startswith("\\toprule"))
    mid = next(i for i, ln in enumerate(body) if ln.strip().startswith("\\midrule"))
    head = " ".join(body[top + 1: mid])
    heads = [_clean_cell(c) for c in re.split(r"(?<!\\)&", head.replace("\\\\", " ")) if _clean_cell(c)]
    rows = []
    for ln in body[mid + 1:]:
        if ln.strip().endswith("\\\\") and not ln.strip().startswith("\\multicolumn{"):
            first = _clean_cell(re.split(r"(?<!\\)&", ln)[0])
            if first:
                rows.append(first)
    return heads, rows


def _items(tex: str):
    for m in re.finditer(r"\\begin\{(table|figure)\*?\}.*?\\end\{\1\*?\}", tex, re.S):
        blk = m.group(0)
        lab = re.search(r"\\label\{([^}]+)\}", blk).group(1)
        fm = re.search(r"(?:fittable|input|includegraphics(?:\[[^\]]*\])?)\{([^}]+)\}", blk)
        f = fm.group(1) if fm else "inline:" + blk
        cap = re.search(r"\\caption\{(.*)\}\\label", blk, re.S).group(1)
        yield m.group(1), lab, f, cap, m.start()


def _plain(s: str) -> str:
    s = s.split(" Purpose:")[0]                          # the purpose is printed separately
    s = re.sub(r"\\textbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\(emph|texttt)\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\\(ref|eqref)\{([^}]*)\}", r"\2", s)
    return s.replace("\\%", "%").replace("~", " ").strip()


def build(d: str) -> pathlib.Path:
    g = G[d]
    tex = (ROOT / d / "main.tex").read_text()
    eq_labels = re.findall(r"\\label\{(eq:[^}]+)\}", tex)
    items = {lab: (kind, f, cap, pos) for kind, lab, f, cap, pos in _items(tex)}
    for name, have, want in (("equation", set(eq_labels), set(g["EQ"])), ("figure", {k for k, v in items.items() if v[0] == "figure"}, set(g["FIG"])),
                             ("table", {k for k, v in items.items() if v[0] == "table"}, set(g["TAB"]))):
        if have != want:
            sys.exit(f"{d}: {name} labels differ. in main.tex only: {sorted(have - want)}; described only: {sorted(want - have)}")
    out = [f"# {g['title']}", "",
           f"Guide to the **{len(eq_labels)} formulae**, **{len(g['FIG'])} figures** and **{len(g['TAB'])} tables** of `{d}/main.tex`. "
           "Generated by `scripts/build_paper_guides.py`: the LaTeX of each formula is copied from the manuscript, the table columns and rows from `generated/`, "
           "and every number in the tables comes from the committed run records in `supplementary/run_records/` (through `make_assets.py`).", "",
           "## 1. Formulae (numbered as in the PDF)", ""]
    for n, lab in enumerate(eq_labels, 1):
        name, what, code = g["EQ"][lab]
        sec = _section_of(tex, tex.index("\\label{" + lab + "}"))
        out += [f"### Equation ({n}): {name}  (`{lab}`)", "", f"*Section:* {sec}  ·  *Code:* `{code}`", "", "```latex", _equation(tex, lab), "```", "", f"**Purpose.** {what}", ""]
    out += ["## 2. Figures", ""]
    fig_no = 0
    for lab, (kind, f, cap, pos) in items.items():
        if kind != "figure":
            continue
        fig_no += 1
        purpose, read = g["FIG"][lab]
        out += [f"### Figure {fig_no}: `{f}`  (`{lab}`)", "", f"*Section:* {_section_of(tex, pos)}", "", f"**Purpose.** {purpose}", "", f"**How to read it.** {read}", "", f"**Caption in the paper.** {_plain(cap)}", ""]
    out += ["## 3. Tables", ""]
    tab_no = 0
    for lab, (kind, f, cap, pos) in items.items():
        if kind != "table":
            continue
        tab_no += 1
        purpose, read = g["TAB"][lab]
        heads, rows = _table_shape(f if f.startswith("inline:") else ROOT / d / f)
        shown = "table written in main.tex" if f.startswith("inline:") else f
        out += [f"### Table {tab_no}: `{shown}`  (`{lab}`)", "", f"*Section:* {_section_of(tex, pos)}", "", f"**Purpose.** {purpose}", "", f"**How to read it.** {read}", "",
                "**Columns.** " + "; ".join(heads), "", "**Rows.** " + "; ".join(rows), "", f"**Caption in the paper.** {_plain(cap)}", ""]
    path = ROOT / d / "GUIDE.md"
    path.write_text("\n".join(out))
    return path


if __name__ == "__main__":
    for d in sys.argv[1:] or list(G):
        print("wrote", build(d).relative_to(ROOT))
