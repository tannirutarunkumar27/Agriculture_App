# Paper plan v2: what the evidence supports

Numbers come from `evaluate_alternatives.py` (`evaluation_alternatives.json`). Metric: mean per-district AUC for "crop grown vs not grown", 95% bootstrap intervals,
every method on the same districts. State matrix = state envelope where at least 5 districts grow the crop, otherwise the pooled one; K=20; scored with the state's own typical season.
Literature status (novelty, venues) is in `reports/State wise crop matrices novelty check.md` and is mostly unverified search snippets.

## The problems we had, and what the alternatives showed
| Problem | Alternative tested | Result |
|---|---|---|
| The classifier beats the matrices | Hypothesis: matrices win when data is scarce (train on 5%-50% of districts) | **Refuted.** At 5% of training districts: classifier 0.765 (0.786 state-aware) vs matrices about 0.594. The classifier is more data-efficient at every size. |
| "Grown" is not "suited" (circular) | Independent outcome: Spearman of score vs district **yield** among districts that grow the crop | Weak but positive for observed-data matrices: pooled 0.103, state 0.079; classifier 0.019 pooled, 0.061 state-aware; **FAO -0.006**. State beats FAO in 15 of 24 crops. Yield also reflects irrigation and inputs, so this is only partly independent. |
| Spatial optimism | Leave-one-**state**-out, with a regional prior built only from neighbour states | **Regional prior is worse than the pooled national data** (0.606 vs 0.644, diff -0.038 [-0.049, -0.027]), though still above FAO (0.562). Neighbours do not substitute for the state's own data. Classifier 0.858. |
| No out-of-time test | Fit on 2001-2008, test on 2009-2014 (565 districts) | State 0.696, pooled 0.671 (+0.025 [0.019, 0.033]), shuffled 0.618, FAO 0.559. Holds. |
| Licence risk of the crop-area mirror | Replicate on the ICRISAT district database (CC BY 4.0 per its repo), 17 crops, 259 districts | Same ordering: state 0.690, pooled 0.673 (+0.017 [0.005, 0.031]), shuffled 0.625, FAO 0.575. Replicates. |

## Headline table (all districts, held-out within state; n = 602)
| Method | AUC | 95% CI |
|---|---|---|
| FAO / ICAR expert thresholds | 0.552 | 0.541 to 0.563 |
| Shuffled-state placebo | 0.616 | 0.608 to 0.623 |
| Pooled observed envelope (all India) | 0.671 | 0.661 to 0.681 |
| **State matrix** | **0.701** | 0.690 to 0.711 |
| Per-crop logistic regression, climate only | 0.894 | 0.888 to 0.900 |
| Per-crop logistic regression + state | 0.943 | 0.938 to 0.948 |

Paired: state - pooled +0.030 [0.023, 0.036]; state - shuffled +0.085 [0.078, 0.093]; state - FAO +0.149 [0.136, 0.162]; logistic(state) - state matrix +0.242 [0.230, 0.253].

## Claims the data support
1. **Expert thresholds disagree with real cropping.** FAO/ICAR trapezoids score barely above chance (0.55) at telling which crops farmers grow in a district. Envelopes learned from observed area score 0.67 to 0.70. Holds in time and on a second dataset.
2. **State-specific information is real, and modest.** A wrong state's matrix (placebo) scores 0.08 lower than the right one. The right state's matrix beats one pooled matrix by about 0.02 to 0.03, in three settings (within-state, out-of-time, ICRISAT replication). It needs the state's own data and the state's own crop season.
3. **Regional priors do not transfer.** For an unseen state, neighbour-state data is worse than all-India pooled data.
4. **Matrices are not a better predictor.** A plain per-crop logistic regression beats them by about 0.24 AUC, at every data size and on unseen regions. The case for a matrix is that it is readable and editable, and it tracks yield slightly better than the classifier does (0.08 to 0.10 vs 0.02 to 0.06), not that it predicts better.

## Claims the data do NOT support (do not write these)
- "State matrices beat a classifier / are more data-efficient."
- "Regional or zone priors improve recommendations for new places."
- "The matrix measures agronomic suitability." It measures agreement with current practice; yield agreement is weak (rho about 0.1).
- "First" or "state of the art". Use: "In a search of arXiv, Springer, MDPI, Frontiers, PMC and publisher-indexed results we found no prior work that..." and say IEEE Xplore and Elsevier were not searched directly.

## Two honest framings (pick one)
- **A. Evaluation paper (recommended).** "Do expert crop thresholds and state-specific priors describe real cropping? A placebo-controlled test across Indian districts." Claims 1 to 4. The classifier result goes in the abstract. Strength: placebo, out-of-time, held-out-state and replication tests, all with paired intervals.
- **B. Method paper.** "State-aware crop-presence models" with the classifier as the method and the matrix as a distilled, readable summary. Needs a method contribution beyond logistic regression (for example per-state response curves or a distillation step), which is not built yet.

## Outline (framing A)
1. Introduction: expert thresholds are used as priors in crop recommenders; nobody checks them against real cropping.
2. Data: crop area (APY mirror and ICRISAT), NASA POWER district climate, licences and limits.
3. Priors compared: FAO/ICAR, pooled observed, state (with shrinkage), shuffled-state placebo, classifier rival.
4. Protocols: held-out districts, held-out states, out-of-time, replication; AUC with paired bootstrap; yield check.
5. Results: Tables 1 to 3, Figure (data efficiency curve), per-state gains.
6. Limits: grown is not suited, climate only (soil, irrigation add little once the state is known), area-file licence, spatial dependence, no field validation.
7. Resource: matrices and code released; the app shows them as an experimental option.

## Still to do before submission
- Read the core papers named in the novelty report; run direct IEEE Xplore, ScienceDirect and Scholar searches (snippet-level search is weak evidence).
- Resolve the licence of the APY mirror, or make ICRISAT the primary dataset (it replicates).
- Add a Maxent or random-forest baseline (ecology reviewers will ask).
- Run a state- or zone-blocked version of the main table (leave-one-state-out only exists for pooled and regional priors).
- Verify the soil and irrigation datasets at their original sources if they are cited.
