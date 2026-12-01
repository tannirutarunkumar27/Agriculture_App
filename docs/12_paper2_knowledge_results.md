# Paper 2 groundwork — does crop-requirement knowledge help? (first results)

*Run:* `python -m cropdss.run configs/paper2/knowledge_kaggle.yaml` →
`results/knowledge_kaggle_s0_1c2d84c8_92891350/metrics.json` (git SHA `fc32ec87`, clean tree).
*Protocol:* Kaggle Crop_recommendation (2 200 rows, 22 crops); 5 repeats of a 70 / 30 stratified split; XGBoost
(60 trees, depth 4); 95 % t-intervals over repeats are in the file. Knowledge sources: **EcoCrop** (FAO-derived
Recocrop table, temperature + pH only, 22 crops, needs `cropdss.ecocrop.fetch`; not committed), the **AgriField
rule table** (temperature/humidity/pH, 10 mapped crops, box envelopes), **train_env** (envelopes estimated from the
training rows — *not independent knowledge*) and **oracle_env** (estimated from *all* rows including test — a
**leaky ceiling**, "what if knowledge were perfect"). Every source also has a **shuffled control** (same envelopes on the
wrong crops).

> **Correction (2026-12-01).** An earlier version of this audit (commit `8dc7839`) had a bug: a mean over an
> object-dtype array truncated each row's value to an integer, understating how often *wrong* crops are violated
> (EcoCrop 0.001 instead of the true 0.071). I told you at the time that EcoCrop's "wrong crops are almost never
> violated" — **that was wrong**. The corrected finding is the opposite: independent envelopes barely tell crops
> apart. A brute-force regression test now guards this (`tests/test_exp_knowledge.py`; it fails on the old code).

## What was found

**1. The independent sources conflict with the benchmark's own labels.**
The AgriField rule table is violated by the *labelled* crop in **73.7 %** of rows (temperature 26 %, humidity 50 %,
pH 34.6 %); for five of the ten mapped crops (chickpea, mango, mungbean, orange, papaya) it is violated in **every** row.
EcoCrop (temperature + pH) is violated in **5.5 %** of rows (pH 4.1 %, temperature 1.4 %), concentrated in five crops:
mothbeans 56 %, blackgram 20 %, grapes 18 %, pomegranate 15 %, orange 13 % (17 crops ≈ 0 %). Some of this is mapping
judgement (e.g. grapes → *Vitis vinifera*, orange → *Citrus sinensis*, blackgram → urd bean), which an agronomist should
review (`cropdss/ecocrop.py` lists every choice).

**2. Independent envelopes barely distinguish crops; the data's own envelopes do.**
Mean number of violated features for the right crop vs a wrong crop: EcoCrop 0.055 vs 0.071 (ratio 1.28), AgriField rules
1.106 vs 1.418 (ratio 1.28), versus the data-derived oracle 0.084 vs 4.72 (ratio 56). The Kaggle classes are separable by
ranges of *rainfall, humidity and N, P, K*, which EcoCrop does not provide; temperature and pH alone carry little class
information.

**3. Knowledge as margin features gives no real gain, and the shuffled control matches it.**
Accuracy change vs the base model (paired, mean [95 % CI]): iid — EcoCrop −0.001 [−0.003, +0.002] (shuffled −0.000),
AgriField −0.001 (shuffled −0.001), oracle features −0.005 [−0.007, −0.003]. In the 5-shot few-shot regime AgriField features
look better, +0.013 [+0.008, +0.018], but the **shuffled control gets +0.012 [+0.007, +0.017]**: the gain is a feature-augmentation
artefact, not knowledge content. Same pattern for train-derived envelopes (+0.020 vs shuffled +0.020).

**4. Hard feasibility masks from independent sources hurt.**
Because they remove the true crop when the data conflict with the envelope: EcoCrop mask (0 violations allowed) −5.2 points
iid, −4.8 at 5 shots; AgriField mask −32.9 points iid. (Allowing one violation does nothing for the two-feature EcoCrop table.)

**5. Only a leaky oracle mask helps — an upper bound, not a result.**
Masking with envelopes estimated from all rows raises 5-shot accuracy by **+5.2 points** [+2.4, +8.1] and rare-crop recall from
0.737 to 0.964; at 20 shots +0.8 [+0.3, +1.3]; iid 0.0. So even *perfect* envelope knowledge only has headroom in the few-shot
regime, and independent sources (EcoCrop −4.8, AgriField −29.9 at 5 shots) are nowhere near it.

**6. The induced "shift" is a label-preserving perturbation, and envelope methods are brittle under it.**
Moving test inputs (temperature +3 °C, humidity −10, pH +0.4, rainfall ×1.3) drops base accuracy from 0.994 to 0.660.
Envelope margin features estimated from the data make it worse (−15.5 points, shuffled the same), and the data-derived hard mask
fails open for **96 %** of rows because shifted inputs lie outside every crop's envelope. This is **not a climate-change test**
(the true labels are held fixed); it shows hard envelopes are the wrong tool for input perturbation.

## Status of the Paper 2 hypothesis
*"Independent, sourced crop-requirement knowledge improves recommendation under shift / with little data."* —
**not supported by these experiments.** Independent sources conflict with this benchmark's labels and cover too few of the
discriminating features; the only visible benefit is a leaky ceiling, restricted to few-shot.

## Caveats
* Kaggle data are augmented/synthetic; saturation limits what any arm can show (iid base accuracy 0.994).
* Five repeats, one small XGBoost configuration, one induced shift magnitude, one few-shot design (5 random crops, 5 or 20 shots).
* EcoCrop covers temperature and pH only (annual-rainfall columns not used: crop-cycle mm ≠ the Kaggle `rainfall` feature);
  the table's licence is unresolved, so it is fetched, not committed. The AgriField rules have no optimum band (boxes) and their
  agronomic sourcing is unverified; the shipped rules also fail to reproduce the v2025.3 labels (70.8 % agreement).
* `oracle_env` uses test rows by construction; never present it as a method.

## What this changes in the plan
1. Paper 2 cannot claim "knowledge helps" on Kaggle. Its defensible contributions are the **label-violation audit**, the
   **provenance-controlled comparison with shuffled controls**, and the **ceiling analysis** showing where knowledge *could*
   matter (few-shot).
2. To test the real hypothesis we need (a) independent envelopes for the *discriminating* features (rainfall in the right
   unit, humidity, N, P, K) from cited literature, (b) agronomist review of the mapping and rules, and (c) data with a real
   region/year shift (`docs/research/reports/Research plan inputs and data access.md`).
3. Next code: few-shot sweeps over more shots/crops, class-conditional metrics, and a mask that is *soft* (down-weights rather than
   removes) so a conflicting prior cannot delete the true class.
