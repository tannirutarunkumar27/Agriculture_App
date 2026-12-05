# 35 — Papers 1-2: stronger controls, a positive control and an encoding comparison for the knowledge layer

Run record: `results/knowledge_controls_s0_dcff7cb6_92891350/` (clean tree, git `6bf62c9`, 20 repeats on the Kaggle table and 20 on the synthetic positive control). Code `cropdss/exp_knowledge_controls.py` (+ `KnowledgeBase.range_matched`, `KnowledgeBase.jittered`), config `configs/paper2/knowledge_controls.yaml`, tests `tests/test_knowledge_controls.py`. Few-shot protocol of docs/22: 5 random crops keep k = 5 or 20 training rows (4 on the synthetic data).

## Why
The earlier null (independent knowledge does not beat its shuffled control) leaves two reviewer questions. (1) Is "shuffled" the right control? A wrong crop's real range is a plausible-but-wrong prior; a **range-matched** box (same widths, random centre inside the feature's range) and a **jitter dose-response** (centres shifted by 0.1 / 0.25 / 0.5 hard widths) are different nulls. (2) Could the pipeline detect a benefit at all? A null without a **positive control** is uninterpretable.

## Positive control (synthetic: 12 classes, 7 features, overlapping uniform boxes, knowledge = the true generating box)
Generator parameters were fixed before looking at results. Rare-class recall, 5-shot, mean over 20 repeats (no knowledge: 0.367; 20-shot: 0.704):

| encoding | true box | shuffled | range-matched | jitter 0.1 | jitter 0.25 | jitter 0.5 |
|---|---|---|---|---|---|---|
| hard mask | **0.767** | 0.028 | 0.320 | 0.733 | 0.521 | 0.369 |
| soft prior (OOF strength) | **0.688** | 0.367 | 0.372 | 0.620 | 0.442 | 0.373 |
| pseudo-row augmentation | **0.754** | 0.320 | 0.383 | 0.681 | 0.555 | 0.442 |
| pooled prior | 0.569 | 0.367 | 0.367 | 0.480 | 0.375 | 0.367 |
| margin features | 0.427 | 0.427 | 0.382 | 0.400 | 0.386 | 0.376 |

The pipeline **can** detect real knowledge: true minus shuffled is +0.74 (mask), +0.32 (soft), +0.44 (augment) at 5 shots, all with intervals far from zero, and the benefit decays monotonically with the jitter dose. The margin-feature encoding is the exception: the shuffled box gives the same gain (+0.000 [−0.007, +0.007]), so its small gain comes from extra columns, not knowledge. Range-matched boxes give no benefit except for pseudo-row augmentation, where a random box still adds rows for the rare class (0.383 vs 0.367 none): part of the augmentation gain on real data can therefore be a class-balance effect, which is why the range control matters.

## Real knowledge on the Kaggle table (advisory table: 10 crops, temperature/humidity/pH boxes; EcoCrop: 22 crops, temperature + pH)
Rare-class recall change, true knowledge minus control, 5-shot (95 % interval over 20 repeats); "vs none" is the gain over no knowledge:

| source / encoding | vs none | minus shuffled | minus range-matched |
|---|---|---|---|
| advisory, margin features | +0.025 [+0.004, +0.045] | +0.003 [−0.003, +0.010] | +0.014 [−0.002, +0.031] |
| advisory, hard mask | −0.222 [−0.296, −0.148] | +0.033 [+0.002, +0.064] | +0.064 [+0.022, +0.106] |
| advisory, soft prior | +0.005 [−0.003, +0.014] | −0.000 [−0.003, +0.002] | −0.000 [−0.005, +0.004] |
| advisory, augmentation | +0.015 [−0.009, +0.038] | +0.006 [−0.013, +0.026] | +0.036 [+0.006, +0.066] |
| EcoCrop, margin features | −0.014 [−0.030, +0.002] | +0.001 [−0.006, +0.008] | +0.006 [−0.005, +0.017] |
| EcoCrop, hard mask | −0.034 [−0.053, −0.016] | +0.010 [−0.012, +0.032] | +0.030 [−0.003, +0.063] |
| EcoCrop, soft prior | +0.003 [−0.003, +0.008] | +0.000 [−0.006, +0.007] | −0.000 [−0.008, +0.008] |
| EcoCrop, augmentation | +0.018 [−0.020, +0.056] | +0.011 [−0.023, +0.044] | +0.023 [−0.012, +0.059] |

At 20 shots every "minus shuffled" interval for margin features, soft prior and augmentation contains 0 (hard mask: advisory +0.034 [+0.003, +0.065]).

## Reading (honest)
1. **The null survives the better controls and the positive control.** No encoding of either independent source beats its shuffled control by a margin the intervals distinguish from zero, except the hard mask, where the true table loses less than a wrong one (advisory: +0.033 [+0.002, +0.064] over shuffled, +0.064 over range-matched) but still **loses 22 points of rare recall against no knowledge**. The positive control shows the same pipeline recovers +0.3 to +0.7 when the knowledge is right, so the Kaggle null is not an artefact of the harness.
2. The only encoding that beats "none" with an interval above zero is the margin-feature encoding with the advisory table (+0.025 [+0.004, +0.045]) and it is **not knowledge-specific** (the shuffled table gives +0.022): the positive control shows the same non-specificity. We should not credit knowledge for it.
3. Range-matched is a weaker null than shuffled for the hard mask (a random box deletes the true class more often) and a *stronger* one for augmentation (it keeps the class-balance effect), so both are needed.
4. Why independent knowledge does not help here: its boxes cover 2-3 of 7 features and the Kaggle crops are already separable from 5 shots of data (rare recall 0.75 → 0.94 at 20); the jitter dose-response on the positive control shows knowledge has to be accurate to about a tenth of the envelope width to retain most of its benefit, a precision EcoCrop/advisory ranges do not have for this table.
5. Limits: one data table, one model (XGBoost-small), few-shot only (iid and induced shift are in docs/17, 22); the synthetic data is a toy designed to have headroom; strengths are chosen on out-of-fold probabilities with grids that include 0.
