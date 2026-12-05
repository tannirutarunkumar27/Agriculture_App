# Paper 4: OPE, contextual bandits and decision-focused economics methods (2019-2026)

Method note. arxiv.org, proceedings.mlr.press and ar5iv were NOT reachable from the session (DNS failure; they must be added to the session's allowed network domains for full-text reading). Only github.com fetched. Almost every finding below is therefore SNIPPET-LEVEL (WebSearch result summaries), i.e. UNVERIFIED against the full paper text, unless marked "read directly". No numbers were invented; where a paper's effect sizes were not visible they are listed as gaps.

Corrections to the brief's attributions (from search results):
- "Optimistic Shrinkage" (DRos) is Su, Dimakopoulou, Krishnamurthy, Dudik, ICML 2020 (arXiv 1907.09623), not Metelli et al. Metelli et al. 2021 proposed a different "smooth shrinkage" (DR-lambda) with sub-Gaussian concentration (journal version in Artificial Intelligence, 2025 per URL).
- "Conformal OPE, Zhang et al." is Zhang and Shi, "Conformal Off-Policy Prediction" (arXiv 2206.06711, 2022), concurrent with Taufiq et al.; I found no 2023 Zhang paper.
- "Garivier" non-stationary work is Garivier and Moulines (discounted/sliding-window UCB, MAB); D-LinUCB is Russac, Vernade, Cappe (NeurIPS 2019). Garivier is not an author on the latter.

---

## 1. OPE bias from estimated propensities: best practices and recommended default

### Takeaway
The mainstream remedy is a cross-fitted doubly robust / DML estimator with clipped or shrunk weights, selected with a data-driven procedure (SLOPE / PAS-IF) rather than a fixed hyperparameter. Our "GB propensity -> IPS bias +0.4 to +0.7, DR robust" pattern is exactly what DR theory predicts; the cheap upgrades are cross-fitting the propensity model, calibrating its probabilities, and swapping plain DR for a shrinkage DR (DRos / Switch / sub-Gaussian) or DML, all of which are already implemented in Open Bandit Pipeline (OBP) so results can be cross-checked against a vetted implementation.

### Cited Findings
- OBP (zr-obp) implements: DM, IPW, SNIPW, DR, Switch estimators, MRDR, DRos, Sub-Gaussian IPW (SGIPW), Sub-Gaussian DR (SGDR) and Double Machine Learning (DML), plus kernelized estimators for continuous actions. README read directly; it contains no formal benchmark table and gives no explicit "recommended estimator". — [st-tech/zr-obp README](https://github.com/st-tech/zr-obp)
- Open Bandit Dataset: real logged data from ZOZOTOWN, 7-day experiment, three campaigns (all/men/women), each run with Uniform Random or Bernoulli Thompson Sampling; this lets the true policy value of one policy be obtained on-policy and compared with OPE from the other's log. — [zr-obp README](https://github.com/st-tech/zr-obp); [Saito et al., NeurIPS D&B 2021](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/33e75ff09dd601bbe69f351039152189-Paper-round2.pdf)
- Headline OBP finding (snippet): estimator accuracy drops significantly when estimating the future/out-sample performance of a new policy. Per-estimator rankings were not visible in the snippet. — [arXiv 2008.07146 search result](https://arxiv.org/pdf/2008.07146v5)
- DRos (Optimistic Shrinkage): shrinks importance weights as w -> lambda*w/(w^2+lambda), chosen to minimise a bound on MSE; lambda -> infinity recovers standard DR; its shrinkage depends on the quality of the reward predictor. — [Su et al. 2020, arXiv 1907.09623 (search snippet)](https://arxiv.org/abs/1907.09623)
- Metelli et al. smooth shrinkage DR-lambda: weights ((1-lambda)w^s + lambda)^(1/s), designed for sub-Gaussian concentration; journal version adds a minimax concentration lower bound. Theorems not verified. — [Metelli et al., Artificial Intelligence (search result)](https://re.public.polimi.it/retrieve/f7138d72-483e-44d1-b45a-c0999d1c8d5f/1-s2.0-S0004370225001389-main.pdf)
- MRDR (Farajtabar, Chow, Ghavamzadeh, ICML 2018): learn the DR reward model by minimising the variance of the DR estimator; asymptotic optimality over a class of consistent, asymptotically normal estimators. — [PMLR v80](https://proceedings.mlr.press/v80/farajtabar18a.html); [Google Research](https://research.google/pubs/more-robust-doubly-robust-off-policy-evaluation/)
- Switch-DR (Wang, Agarwal, Dudik 2017): lambda=0 gives DM, lambda -> infinity gives DR; described as minimax optimal for suitable lambda. Only secondary-source evidence (primary not located). — [MIPS paper discussion, arXiv 2202.06317](https://arxiv.org/pdf/2202.06317)
- DML for OPE (arXiv 2002.08536, "Debiased Off-Policy Evaluation for Recommendation Systems"): cross-fitting removes overfitting bias by making the policy-value estimate independent of the estimated behaviour policy and Q-function; in its simulations DML had lower MSE than IPW and DR. Authors not visible in snippet. — [arXiv 2002.08536](https://arxiv.org/pdf/2002.08536)
- Cross-fitted efficient estimators reach root-n rates with flexibly estimated propensities if nuisance functions converge faster than n^(1/4); plug-in IPS/outcome regression need correct specification. (Positivity-free policy learning paper.) — [arXiv 2310.06969](https://arxiv.org/pdf/2310.06969)
- Double RL (Kallus and Uehara, JMLR 2020): cross-fold estimates of q-functions and density ratios; efficient at fourth-root rates, doubly robust; explicitly inspired by Chernozhukov et al. DML. (MDP-focused; for bandits it reduces to cross-fitted DR/DML.) — [JMLR v21/19-827](https://www.jmlr.org/beta/papers/v21/19-827.html)
- Estimated vs true behaviour policy (Hanna, Niekum, Stone, ICML 2019): replacing the true behaviour probability with its empirical estimate fitted on the same data gives asymptotically LOWER variance and lower MSE if the policy class is correctly specified. Important counter-caveat for us: this needs a well-specified/regularised estimate; an overfit gradient-boosted model is not that regime. — [ICML 2019 PDF](https://www.cs.utexas.edu/~pstone/Papers/bib2html-links/ICML2019-Hanna.pdf); [arXiv 1806.01347](https://arxiv.org/abs/1806.01347v3)
- Estimator selection: SLOPE (Su, Srinath, Krishnamurthy, ICML 2020) is a Lepski-type selection procedure giving oracle inequalities, because estimating an estimator's error is itself an OPE problem so cross-validation is not valid. — [PMLR v119 su20d](https://proceedings.mlr.press/v119/su20d.html)
- PAS-IF (Udagawa et al., AAAI 2023): best estimator depends on the evaluation policy; advanced estimators like DRos can be less accurate than IPS in some scenarios and DRos's bias-variance trade-off depends heavily on hyperparameters. — [AAAI 26195](https://ojs.aaai.org/index.php/AAAI/article/view/26195); [arXiv 2211.13904](https://arxiv.org/pdf/2211.13904)
- MIPS (Saito and Joachims, ICML 2022): importance weights on the marginal distribution of action embeddings; unbiased if embeddings mediate all action effects; lower variance than IPS for many actions. Follow-ups: learned embeddings (arXiv 2305.03954) and conjunct effect modeling (arXiv 2305.08062), the latter arguing MIPS can still have large bias/variance. — [Saito-Joachims](https://www.cs.cornell.edu/people/tj/publications/saito_joachims_22a); [arXiv 2305.03954](https://arxiv.org/pdf/2305.03954); [arXiv 2305.08062](https://arxiv.org/pdf/2305.08062)
- Cross-Validated OPE (arXiv 2405.15332): exists as a recent 2024 paper on selecting estimators/hyperparameters by cross-validation; contents NOT read (fetch blocked). — [arXiv 2405.15332](https://arxiv.org/html/2405.15332v4)

### Inferences
- Likely cause of our +0.4 to +0.7 IPS bias: the propensity model is fit on the same rows it evaluates (no cross-fitting) and gradient boosting yields over-confident, miscalibrated probabilities on a near-deterministic logger; small estimated propensities on taken arms inflate weights and clipping at 0.02 only partially fixes it. This is a hypothesis; nothing in the sources tests it on our setup. A direct ablation (in-sample vs K-fold cross-fitted vs calibrated vs logit) is cheap and would be a paper-quality result.
- Recommended default for the paper: cross-fitted DR/DML (K=5, propensity and outcome model fit out-of-fold) with SNIPS-style normalisation as a sensitivity row, DRos or Switch-DR as shrinkage variant, lambda chosen by SLOPE, and clipping reported at several thresholds. This is a synthesis of the sources, not a single paper's recommendation. OBP's own README gives no default.
- Probability calibration (isotonic/Platt/temperature) as an OPE-specific technique: I found NO OPE-specific source in this round; justify it as standard ML practice and treat it as an ablation, not a cited method. Positioning "cross-fitting + calibration" as a stated best practice would be UNSUPPORTED by what I read.
- Because DR's robustness depends on the outcome model, report DR with a deliberately bad reward model as a stress test; PAS-IF shows DRos is not uniformly better, so avoid claiming DRos dominates.
- MIPS is probably irrelevant for the headline (our crop menu is small); it becomes relevant only if actions are expanded to crop x variety x input-package combinations, where crop-group embeddings (water need, season, duration) fit MIPS's mediation assumption.

### Gaps
- No quantified bias/MSE improvement numbers were retrievable for DRos, Switch, MRDR, DML, SGDR (full text blocked). Pull Table results from Su et al. 2020, Metelli et al., and the OBP paper's Section 5 once arxiv.org is allowed.
- No source found on calibrating propensities specifically for OPE, or on cross-fitting vs not for estimated logging propensities in contextual bandits beyond the DML snippet.
- Policy learning/OPE with deterministic loggers: found only the generic positivity/support literature (positivity-free paper arXiv 2310.06969, snippet); not examined in depth. Our "support-gap gate" is consistent with it but no direct prior art was verified.

---

## 2. Conformal / set-valued action spaces and risk-sensitive ranking: prior art and remaining novelty

### Takeaway
Conformal prediction has been combined with bandits and OPE in several ways (intervals for off-policy outcomes, calibrating decisions directly, bandits that learn the conformal level), but I found no paper that uses a conformal feasible-set as the action menu, ranks inside it with mean-CVaR, and runs a set-restricted bandit with an economic (price/cost) reward. The novelty claim should be phrased as the specific composition plus the agronomic economics, not as "first conformal + bandit". Search depth was limited (about 5 searches), so this is "not found", not "does not exist".

### Cited Findings
- COPP (Taufiq, Ton, Cornish, Teh, Doucet, NeurIPS 2022, arXiv 2206.04405): conformal predictive intervals for outcomes under a NEW target policy from behaviour-policy data; finite-sample guarantees, stochastic policies and continuous actions; motivated by safety-critical settings. Intervals on outcome under a policy, not sets of feasible actions. — [NeurIPS 2022 poster](https://neurips.cc/virtual/2022/poster/54058); [arXiv 2206.04405](https://arxiv.org/pdf/2206.04405.pdf)
- Zhang and Shi, "Conformal Off-Policy Prediction" (arXiv 2206.06711): concurrent; extends to sequential decision making per Taufiq-related snippet. — [arXiv 2206.06711](https://pdf.arxiv.org/pdf/2206.06711)
- Conformal Decision Theory (Lekeufack, Angelopoulos, Bajcsy, Jordan, Malik, arXiv 2310.05921, v3 May 2024): calibrates DECISIONS directly for low risk via a "conformal controller" with a bounded loss in [0,1], without building prediction sets; distribution-free, non-iid; experiments in robot planning, stock trading, manufacturing. — [arXiv 2310.05921v3](https://arxiv.org/html/2310.05921v3)
- Wu and Li, "Adaptively Grouped Contextual Bandits for Heterogeneous Human-AI Decision Making with Conformal Prediction Sets" (ICML 2026, PMLR v306): arms are significance levels alpha; bandit learns set size per context. Different role of the bandit vs ours. — [PMLR v306 wu26aa](https://proceedings.mlr.press/v306/wu26aa.html)
- Conformal Bandits (arXiv 2512.09850): conformal prediction for MAB finite-time coverage of arm rewards in the small-gap regime. Snippet only. — [arXiv 2512.09850](https://arxiv.org/html/2512.09850v1)
- Conformal Risk-Averse Decision Making with Action Conditional Guarantee (arXiv 2606.05551): builds action-conditional policies from prediction sets so safety holds conditionally on the action taken. Closest in spirit to "conformal set + risk-averse choice"; snippet only, MUST be read before the novelty claim is written. — [arXiv 2606.05551](https://arxiv.org/pdf/2606.05551)
- Bandit class-specific conformal prediction (arXiv 2405.04393) and online conformal selection with bandit feedback (arXiv 2605.14953): conformal sets under bandit feedback; not decision/economic. Snippet only. — [arXiv 2405.04393](https://arxiv.org/abs/2405.04393v1); [arXiv 2605.14953](https://arxiv.org/html/2605.14953v1)
- Stochastic Conservative Contextual Linear Bandits (arXiv 2203.15629): framed around crop/seed choice maximising net profit under constraints (per search summary); a safety-constraint bandit, not conformal. — [arXiv 2203.15629](https://arxiv.org/pdf/2203.15629)
- CVaR off-policy: OPRA (Huang, Leqi, Lipton, Azizzadenesheli, NeurIPS 2021, arXiv 2104.08977) estimates the target policy's reward CDF then plugs in Lipschitz risk functionals (CVaR, variance, mean-variance), O(1/sqrt(n)) bounds. — [NeurIPS 2021](https://neurips.cc/virtual/2021/poster/27848); [arXiv 2104.08977](https://arxiv.org/pdf/2104.08977)
- Risk-averse contextual bandits: Farsang, Mineiro, Zhang (arXiv 2210.13573) give a conditional risk-averse regret and argue expectile loss is better than VaR/CVaR for algorithm design; Saux and Maillard (risk-aware linear bandits incl. CVaR/mean-variance) and Galichet et al. 2013 (non-contextual CVaR MAB) are earlier. — [arXiv 2210.13573](https://arxiv.org/pdf/2210.13573); [arXiv 2206.12463](https://arxiv.org/pdf/2206.12463)

### Inferences
- What looks still novel: (a) conformal FEASIBILITY set as the bandit's action space (rather than conformal intervals on rewards or conformal alpha as arm); (b) mean-CVaR ranking inside the set using price/cost scenarios; (c) the agronomic-economic framing with an infeasibility metric (73% infeasible picks for price-only). Each piece has precedent separately (COPP/CDT for conformal decisions, OPRA/Farsang for risk, conservative bandits for crop profit), so claims must be modest and the related-work section must cite them.
- Must-read before claiming novelty: arXiv 2606.05551 (conformal risk-averse decisions), CDT (2310.05921), and 2203.15629. Highest scooping risk is 2606.05551.
- A valid theoretical hook: conformal coverage of the "best feasible crop" implies the set contains it w.p. >= 1-alpha, so set-restricted regret decomposes into set-miss cost plus within-set regret. This is our own suggestion; not found in any source.
- Using OPRA-style CDF-based OPE would let the OPE section evaluate CVaR of the recommender policy (not just mean), which matches the paper's mean-CVaR objective; currently OPE targets mean only.

### Gaps
- No exhaustive novelty search (e.g., "conformal feasible set recommender", "prediction-set-constrained bandit", "chance-constrained bandits with conformal"). Only 1 search on this topic.
- Zhang 2023 conformal OPE not found; may not exist.
- Decision-focused learning / predict-then-optimize (Elmachtoub and Grigas SPO etc.) was NOT searched this round.

---

## 3. Non-stationary bandits and agricultural bandit prior art

### Takeaway
Exponential discounting is the standard, theoretically justified approach for linear bandits under drift (D-LinUCB), so our per-season discount is well grounded; the claimed benefit (11,417 vs 13,508 regret) is a modest improvement and needs seeds/CIs and a sliding-window comparator. Agricultural bandit prior art exists but is mostly single-step fertiliser/crop-yield maximisation, not economics-with-feasibility.

### Cited Findings
- D-LinUCB (Russac, Vernade, Cappe, NeurIPS 2019): discounted regularised least squares with exponential weights, recursive implementation, dynamic regret of order d * B_T^(1/3) * T^(2/3) (B_T = total variation of parameters), for both slowly varying and abrupt changes. — [NeurIPS 2019](https://proceedings.neurips.cc/paper/2019/hash/263fc48aae39f219b4c71d9d4bb4aed2-Abstract.html); [arXiv 1909.09146](https://arxiv.org/pdf/1909.09146)
- Both D-LinUCB and SW-LinUCB require knowing the variation budget B_T for tuning, noted as rarely practical (later paper per snippet). — [same search result](https://proceedings.neurips.cc/paper/2019/hash/263fc48aae39f219b4c71d9d4bb4aed2-Abstract.html)
- Garivier and Moulines: discounted and sliding-window UCB for MAB with regret O(sqrt(Gamma_T T)) when the number of breakpoints Gamma_T is known (via Russac snippet; Garivier-Moulines paper itself not opened). — [search summary, Russac et al.](https://arxiv.org/pdf/1909.09146)
- Agriculture bandits: Arya and Lin, nonlinear model-based bandits (Mitscherlich/logistic dose-response) for fertiliser (arXiv 2509.01924); Gautron et al. 2022, RL for crop management review plus bandit for maize nitrogen vs Explore-Then-Commit; contextual bandit crop recommendation on Swiss wheat trials (10 sites, 15 years, Agroscope; paper not identified); GWU thesis on offline contextual bandit fertiliser recommendation for smallholder maize in Chiapas with ensemble crop model, conservative policy optimisation and OPE, restricted to historically supported regimes. — [arXiv 2509.01924](https://arxiv.org/html/2509.01924v2); [Gautron review (FAO AGRIS)](https://agris.fao.org/search/en/records/65fab069ce216acd4b8049e2); [GWU thesis](https://scholarspace.library.gwu.edu/concern/gw_etds/js956g914)

### Inferences
- Add SW-LinUCB and a restart/changepoint variant as baselines; sweep gamma and show the regret-vs-gamma curve plus a "no-drift" control where discounting should not help or should slightly hurt (honest negative control).
- The GWU thesis is the closest agricultural OPE-in-bandits prior art (support-restricted recommendations plus OPE), so cite it; our difference is conformal feasibility + risk-ranking + price economics.
- Prior regret theory is for linear contexts with drift; our season-indexed drift is periodic, so a seasonal-feature model is a natural strong baseline (no source; suggestion).

### Gaps
- No seasonal-drift-specific benchmark found. Garivier-Moulines and the Swiss-wheat contextual-bandit paper were not opened or identified. No irrigation bandit source found.

---

## 4. Learning from compliance / partial adherence

### Takeaway
There is a clear literature on non-compliance in bandits, and it supports our finding that learning from the TAKEN arm beats learning from the RECOMMENDED arm, but it also warns that naive use of compliance information can break regret guarantees; an ITT/instrument framing is the principled alternative.

### Cited Findings
- Compliance-Aware Bandits (Della Penna, Reid, Balduzzi, 2016, arXiv 1602.02852): learner observes the action actually taken; extra information can help or hurt; naive use loses sublinear-regret guarantees. — [arXiv 1602.02852](https://arxiv.org/abs/1602.02852v1); [PapersWithCode](https://cs.paperswithcode.com/paper/compliance-aware-bandits)
- Instrument-armed bandits (Kallus, ALT 2018, arXiv 1705.07377): arm pull is an instrument; with non-compliance the pull is only intent-to-treat; standard UCB-style algorithms can fail. — [ALT 2018 PDF](https://research.cs.cornell.edu/conferences/alt2018/A/kallus18Paper.pdf)
- The Nah Bandit (Zhou, Cho, Wu, arXiv 2408.07897): user non-compliance as anchoring effect; EWC algorithm uses feedback from recommended and non-recommended options to speed preference learning. — [arXiv 2408.07897](https://arxiv.org/abs/2408.07897v2)
- Adherence-aware optimisation (arXiv 2209.01874); modified-action MDPs (arXiv 2102.07716); Thompson sampling with noncompliance (arXiv 1812.00856, authors not visible). — [2209.01874](https://arxiv.org/html/2209.01874v4); [2102.07716](https://arxiv.org/abs/2102.07716v1); [1812.00856](https://ar5iv.labs.arxiv.org/html/1812.00856)

### Inferences
- Our compliance experiment (regret 5,169 taken vs 22,351 recommended at compliance 0.3) is an empirical confirmation of "learn from the executed action" and should be framed as an instance of this literature; add an ITT/IV (Wald-type) estimator arm and the "naive recommended-arm" arm as the two cited failure modes.
- Farmer take-up is a confounded choice (farmers deviate based on private information), so taken-arm learning is observational; the DR/propensity machinery from Section 1 applies to the taken-arm data. This links the two contributions; own reasoning.

### Gaps
- Effect sizes in these papers not retrieved; all snippet-level.

---

## 5. Agricultural economics inputs for Manipur / India

### Takeaway
Real prices and costs are obtainable but with friction: Agmarknet price data exist as downloadable datasets/dashboards (no confirmed public API), cost of cultivation is published by DES (Department of Agriculture) as state-level tables, and Manipur-specific farm-harvest-price files are old. Plan for a hybrid: real Agmarknet modal prices plus MSP for the price side, DES state-level (not district) cost-of-cultivation per hectare, clearly labelled.

### Cited Findings
- data.gov.in resource "Current Daily Price of Various Commodities from Various Markets (Mandi)" states the API does not exist and suggests "Request API"; a separate "variety wise daily market prices" dataset (from AGMARKNET, Open Government License India) is downloadable. Fields in a community mirror: report_date, state_name, commodity, variety, arrivals, min/max/modal price (mirror, verify against official). — [data.gov.in resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi); [variety-wise dataset](https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity); [AIKosh listing](https://aikosh.indiaai.gov.in/home/datasets/details/variety_wise_daily_market_prices_of_commodity.html)
- Official channels listed: Agmarknet 2.0 dashboard and UPAg portal; Agmarknet daily report page requires choosing year/month/date. — [india.gov.in Agmarknet listing](https://www.india.gov.in/category/agriculture-rural-environment/subcategory/agricultural-produce/details/prices-arrival-reports-agmarknet)
- Ashoka CEDA hosts a processed Agmarknet archive with README (existence confirmed; coverage/licence not read). — [CEDA Agmarknet README](https://agmarknet.ceda.ashoka.edu.in/README.html)
- DES cost-of-cultivation/production data archive page and the Manual on Cost of Cultivation Surveys exist; the archive is the starting point for state-wise crop cost tables. — [desagri archive](https://desagri.gov.in/document-report-category/cost-of-cultivation-production-related-data-archive/); [Manual](https://desagri.gov.in/wp-content/uploads/2022/02/Manual-on-Cost-of-Cultivation-Surveys.pdf)
- Manipur farm harvest price PDFs on desagri are old (1998-99 to 2000-01 district-wise; 2004-05 crop-wise). — [FHP Manipur 98-2001](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_MANIPUR_98-2001-.pdf)
- indiastat hosts North East state-wise cost of cultivation per hectare of paddy tables (2019-20) but whether Manipur is included and whether data are paywalled was NOT confirmed. — [indiastat table](https://www.indiastat.com/table/template/north-east-region/agriculture/selected-state-wise-estimates-cost-cultivation-per/1426644)
- Manipur Assembly 2025-26 Agriculture Dept report: 1,64,660 ha under main paddy in Kharif 2025 (context for area weighting). — [Manipur assembly report](https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%202025-26_Agriculture%20Department.pdf)

### Inferences
- CACP (cacp.dacnet.nic.in) price policy reports and MSP tables were NOT reached in this search; MSP can be taken from CACP/PIB notifications but I have no verified URL here.
- Because cost data are state-level and annual, a farm-level cost simulator will remain partly synthetic; the paper should present real costs as the calibration anchor for the simulator's cost distribution (mean/variance), with sensitivity analysis, rather than as a replacement.

### Gaps
- eNAM data access, UPAg price series downloads, Manipur-specific cost-of-cultivation availability, and any working Agmarknet API were not verified. DES/UPAg pages not opened.

---

## 6. Accepted evaluation protocols and ways to make results more convincing

### Takeaway
Accepted protocols are (i) real logged data with a randomised logger and on-policy ground truth (OBD), and (ii) semi-synthetic supervised-to-bandit conversion with a stochastic softmax logger. For us, (ii) on the crop dataset plus a transparent simulator is the only feasible option; credibility comes from known logging propensities as a gold standard, multiple loggers with varying determinism, many seeds, and estimator-selection reporting.

### Cited Findings
- OBP protocol: evaluate OPE accuracy by using one policy's log to estimate another's value and compare with the on-policy value (e.g., estimate Random from Bernoulli TS logs). — [Saito et al. NeurIPS 2021 D&B](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/33e75ff09dd601bbe69f351039152189-Paper-round2.pdf)
- Supervised-to-bandit conversion (Beygelzimer and Langford 2009 procedure, as described in Boosted Off-Policy Learning, arXiv 2208.01148): sample part of training data to fit a softmax logging policy, then generate logged feedback; regularisation and early stopping prevent an overconfident logger. The Bietti and Agarwal contextual bandit bake-off also converts supervised datasets. — [arXiv 2208.01148](https://arxiv.org/pdf/2208.01148); [search result listing](https://arxiv.org/pdf/1802.04064v4)
- No paper found that converts the Kaggle crop recommendation dataset into bandit feedback (searched once). — [search result summary above](https://arxiv.org/pdf/2510.15429)

### Inferences
- Use OBP's `SyntheticBanditDataset`/multi-class-to-bandit utilities (README mentions quickstarts for synthetic, multi-class and OBD data) to build the semi-synthetic benchmark and to cross-validate our estimators.
- Make results convincing by: sweeping logger determinism (softmax temperature) and reporting estimator error vs minimum propensity; reporting bias/variance/MSE with 100+ seeds and CIs; including estimator-selection (SLOPE/PAS-IF) rather than cherry-picked estimators; adding at least one external benchmark (OBD, or a public bandit set) where our estimators run, so OPE claims do not rest on our own simulator; and reporting out-of-sample/future-season policy value since OBP found that regime is hardest.
- Being the first to turn the Kaggle crop table into bandit feedback is a minor novelty claim only (single search).

### Gaps
- No verified protocol specifically for agricultural recommendation OPE beyond the GWU thesis. Which venues accept simulator-only OPE papers was not researched.

---

## Priority actions suggested by the evidence (own synthesis)
1. Cross-fit and calibrate propensities; add DML/DRos/Switch/SGDR via OBP; select by SLOPE/PAS-IF; report vs in-sample GB.
2. Add OPRA-style CVaR OPE to match the mean-CVaR objective.
3. Add SW-LinUCB and a no-drift control; sweep gamma; CIs.
4. Cast the compliance study in the Della Penna / Kallus / Nah Bandit frame; add ITT/IV arm.
5. Read in full before submission: 2606.05551, 2310.05921, 2203.15629, 1907.09623, 2002.08536, OBP Section 5 (requires allowing arxiv.org).
6. Replace simulated prices with Agmarknet downloads plus MSP; anchor costs to DES state-level tables; keep sensitivity analysis.
