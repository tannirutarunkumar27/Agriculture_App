# Paper 5 (verifiable explanations for crop recommendation + user study): published benchmarks, baselines, novelty

Method and access caveats (read first)
- All external findings below come from WebSearch result summaries (abstract/snippet level). WebFetch could not open arxiv.org, ar5iv.labs.arxiv.org or www.mecs-press.org: all three failed DNS resolution ("host outside the session's allowed network domains"). No full text of any paper was read, so no table, effect size or accuracy number inside a paper body was verified. Numbers that appear only in a search summary are labelled as such. Anything not retrievable is marked UNVERIFIED.
- Pages/papers NOT opened: AgroXAI full text, Akkem (IJISA 2025) full text, Cuzzocrea and Pilato (Multimedia Tools 2024) full text, XAI-CROP full text, Bansal et al. CHI 2021 full text, Buçinca et al. full text, Poursabzi-Sangdeh full text, Lai and Tan full text, Vaccaro et al. full text, CARLA full text, DiCE/FACE full text, Samek et al. (AOPC) original. Merrick and Taly "explanation game" was not found at all.
- Our own results (docs/20, docs/24, docs/25 read in full) are treated as OUR claims, not as verified.
- Search results contained a few suspicious arXiv ids and future-dated items (e.g. 2603.25070, 2607.13934, 2610.x). They are listed as UNVERIFIED and not relied on.

---

## 1. What do published crop-recommendation XAI papers do and report: is explanation quality evaluated, or just displayed?

### Takeaway
The crop-recommendation XAI papers I could find (SHAP/LIME/ELI5/DiCE on the Kaggle 22-crop table) apply post-hoc explainers and display them; from abstract-level evidence none reports faithfulness (deletion/insertion), stability, or a farmer/adviser user study. This is UNVERIFIED at full-text level, so the claim "none evaluate faithfulness" must be confirmed by reading the papers before it is written into Paper 5.

### Cited Findings
- Cuzzocrea and Pilato, "Analyzing and assessing explainable AI models for smart agriculture environments", Multimedia Tools and Applications 83, 37225-37246 (2024): multiclass Crop Recommendation dataset, five classifiers, SHAP and LIME compared; discusses strengths and limitations of each; abstract-level only, no faithfulness metric seen in the snippet — [Springer](https://link.springer.com/article/10.1007/s11042-023-17978-z), [CNR PDF](https://iris.cnr.it/retrieve/59844593-94e8-4921-b891-212bcc134930/s11042-023-17978-z.pdf)
- Shams et al., XAI-CROP, Neural Computing and Applications (2024): crop recommender that uses LIME to explain; reports better accuracy and transparency than compared systems (per search summary; "transparency" appears claimed, not measured by a faithfulness metric as far as the snippet shows) — [Springer](https://link.springer.com/article/10.1007/s00521-023-09391-2)
- Akkem, IJISA 17(1) (2025): LIME for local explanations, SHAP for global importance, and DiCE counterfactuals for alternative crop suggestions (per search summary) — [MECS PDF](https://www.mecs-press.org/ijisa/ijisa-v17-n1/IJISA-V17-N1-3.pdf) (could not be opened)
- AgroXAI (arXiv 2412.16196, Dec 2024): crop recommendation with ELI5, LIME, SHAP and counterfactual "alternative crops" tables for regional conditions; the authors note that models giving the same prediction can give different feature-impact explanations (summary of abstract/snippets; counterfactual generator and any quantitative evaluation NOT verified) — [arXiv](https://arxiv.org/abs/2412.16196v1)
- Counterfactuals in other agricultural prediction tasks exist but are small-scale: DiCE for rice-yield stress factors (Engineering Reports 2025, claims finer insight than LIME; per search summary), genetic-algorithm counterfactuals for nitrogen response curves (Morales and Sheppard, Montana State), counterfactual data augmentation for grass growth (Temraz et al. 2021) — [Manipal record](https://impressions.manipal.edu/open-access-archive/14409), [Montana](https://scholarworks.montana.edu/bitstreams/aa483fd5-fa3f-466a-94b4-5f2a69c8b706/download), [arXiv 2104.04008](https://www.arxiv.org/pdf/2104.04008)
- Reviews: a 2025 Springer review "Explainable AI in agriculture" (includes a research question on how farmers vs agronomists interpret explanations) and a 2025/2026 Engineering Research Express review; I did not open either, and found no review that counts how many agricultural XAI papers include user studies — [Springer review](https://link.springer.com/article/10.1007/s10462-025-11459-5), [Manipal listing](https://impressions.manipal.edu/open-access-archive/12566)
- A dairy-farmer explainability study (arXiv 2506.11665; 40 German dairy farmers, 5 personas by k-means) states that evaluation of explainability is largely theoretical and lacks end-user evaluation, and that agricultural XAI is mostly technical interpretability; arXiv 2509.16249 (explainability needs in agriculture) makes a similar point and cites an XAI yield-estimation system whose validation did not include farmers — [arXiv 2506.11665](https://arxiv.org/html/2506.11665v1), [arXiv 2509.16249](https://arxiv.org/html/2509.16249v1)

### Inferences
- Our "faithfulness audit with exact efficiency" is a differentiator relative to the display-only pattern, but the claim must be phrased as "we found no paper that reports ..." after a systematic check, not as a universal.
- Counterfactual explanations for crop recommendation are NOT novel per se (AgroXAI and Akkem report them). Novelty must rest on bound-respecting and data-support-constrained counterfactuals with measured success/cost trade-offs.

### Gaps
- Full-text confirmation of whether any crop-recommendation XAI paper reports fidelity/faithfulness/stability. Needs arxiv.org and publisher access.
- Which counterfactual generator AgroXAI uses (DiCE or other) and whether it respects feature bounds or actionability: UNVERIFIED.
- No count of agricultural XAI papers with user studies (no review found that gives it).

---

## 2. Standard XAI evaluation metrics and benchmarks, critiques of Shapley and baseline choice

### Takeaway
Deletion/insertion/AOPC, Sensitivity-n and ROAR are the standard faithfulness families, local Lipschitz-style robustness is the standard stability metric; none comes with agreed "typical numbers" for tabular crop models, so our values (deletion gain 0.295, Spearman 0.99) can only be interpreted against our own random/global baselines. Known critiques (baseline/reference distribution, off-manifold perturbation, disagreement, adversarial scaffolding) apply directly to our sampling-Shapley-with-training-row-baseline design and to deletion/insertion with the same replacement.

### Cited Findings
- ROAR (RemOve And Retrain), Hooker et al., NeurIPS 2019: replaces top-ranked features with an uninformative value and retrains, which controls for degradation caused by the replacement itself; on ImageNet, Food101 and Birdsnap many popular methods were no better than random feature importance; ensembles (SmoothGrad-Squared, VarGrad) far outperformed — [arXiv 1806.10758](https://arxiv.org/abs/1806.10758), [Google Research](https://research.google/pubs/evaluating-feature-importance-estimates/)
- Sensitivity-n (Ancona et al., ICLR 2018) generalizes completeness / summation-to-delta: removes subsets of n features and checks whether output change matches the sum of attributions — [arXiv 1711.06104](https://arxiv.org/pdf/1711.06104v2); [Gevaert et al. 2022 summary](https://arxiv.org/html/2202.12270v2)
- AOPC / deletion: area between the output-score-vs-number-perturbed curve and the original-score line; commonly credited to Samek et al. (year cited as 2015 or 2017 in different sources; original not retrieved, UNVERIFIED) — [Gevaert et al.](https://arxiv.org/html/2202.12270v2)
- Stability: Alvarez-Melis and Jaakkola (ICML 2018 WHI workshop) introduce local Lipschitz-style robustness metrics (similar inputs should give similar explanations) and report that LIME, SHAP and others perform poorly on UCI classification datasets — [arXiv 1806.08049](https://arxiv.org/pdf/1806.08049.pdf), [MSR page](https://www.microsoft.com/en-us/research/publication/on-the-robustness-of-interpretability-methods/)
- Kumar et al., ICML 2020: Shapley-based feature importance introduces mathematical properties that may not match what users expect from an explanation; cautions against use except in narrow settings with a clear interpretation; fixes add complexity (e.g. causal reasoning) — [PMLR](https://proceedings.mlr.press/v119/kumar20e.html), [arXiv 2002.11097](https://arxiv.org/abs/2002.11097v2)
- Janzing, Minorics and Blöbaum (AISTATS 2020): the distribution used for dropped features is the crux; baseline defined as expectation over a distribution; argues it should reflect the causal setup, not just observed data — [PMLR v108](https://proceedings.mlr.press/v108/janzing20a.html)
- The Inadequacy of Shapley Values for Explainability (Huang and Marques-Silva, arXiv 2302.08160): exact Shapley values can give incorrect importance to features (per search summary; authors not confirmed in my search) — [arXiv 2302.08160](https://arxiv.org/pdf/2302.08160)
- Slack et al., AIES 2020: scaffolding lets an adversary build a biased classifier whose behaviour on LIME/SHAP-generated perturbed inputs looks innocuous (COMPAS demo) — [arXiv 1911.02508](https://arxiv.org/abs/1911.02508v2), [AIES PDF](https://www.aies-conference.com/2020/wp-content/papers/174.pdf)
- Krishna et al., TMLR (arXiv 2202.01602): 84% of interviewed data scientists encountered disagreement among post-hoc explanations; online study: 86% of responses said practitioners use arbitrary heuristics or do not know how to resolve it; study covered 4 datasets, 6 explanation methods, 6 models — [arXiv 2202.01602](https://arxiv.org/pdf/2202.01602)
- AgroXAI authors themselves observe that equal predictions can come with different explanations (see Q1 source).

### Inferences
- Circularity risk: our deletion/insertion curves use the same background-replacement value function that sampling Shapley optimises, so local Shapley beating global importance is partly structural. Independent checks needed: ROAR-style retraining (cheap for 7 to 11 tabular features), Sensitivity-n, and deletion under an alternative (conditional or kNN-imputed) replacement.
- Our training-row baseline is a marginal/interventional value function, the exact object critiqued by Janzing and by Kumar for creating unrealistic feature combinations; our docs already admit this. A conditional or on-manifold variant should be reported as a sensitivity analysis. This also links to Slack et al.: off-manifold queries are where explainers can be fooled, which is an argument for our support constraint.
- Exact efficiency (gap 0) is by construction for permutation sampling with telescoping, so it is a correctness check, not an empirical result; reviewers will not credit it as a finding.
- Spearman 0.991 (noise) vs 0.906 (seed) for Manipur: seed instability (sampling variance) is the weaker number; report Lipschitz-style stability (Alvarez-Melis) alongside rank correlation, and increase permutations or use exact TreeSHAP for tree models as a variance-free comparator.
- Integer-coded season/crop in the Manipur model makes attributions arbitrary (we already flag this); critique relevant.

### Gaps
- No retrieved source gives "typical" deletion/insertion or AOPC numbers for tabular models; image-domain values do not transfer. UNVERIFIED that any tabular benchmark states typical ranges. OpenXAI / Quantus benchmark libraries were not searched in this pass.
- Merrick and Taly "The explanation game" not retrieved (UNVERIFIED claims about its baseline recommendations).
- Original Samek AOPC paper and its year not confirmed.

---

## 3. Counterfactual plausibility baselines, and the state of "verifiable/auditable explanation records"

### Takeaway
DiCE, FACE, Growing Spheres and Wachter are the standard comparators and CARLA is the benchmarking framework; Karimi et al. supply the plausibility-vs-actionability distinction we need to adopt. Machine-verifiable explanation records have adjacent work (proof-carrying output, formal verified explanations, certificates) but I found no established "explanation record" standard and nothing in agriculture; our recompute-and-check verifier is a weaker, cheaper cousin, so novelty is real but must be framed modestly.

### Cited Findings
- CARLA (Pawelczyk et al., NeurIPS 2021 Datasets and Benchmarks, arXiv 2108.00783): library benchmarking 11 counterfactual/recourse methods with standardized measures and datasets; supports immutable-feature settings; includes DiCE, FACE, Growing Spheres, Wachter, CEM; pip package carla-recourse, MIT licence — [arXiv](https://arxiv.org/abs/2108.00783), [GitHub](https://www.github.com/indyfree/CARLA)
- DiCE (Mothilal, Sharma, Tan, FAT* 2020): diversity via determinantal point processes, feasibility via filtering on causal constraints; library supports simple feature constraints — [arXiv 1905.07697](https://arxiv.org/pdf/1905.07697), [MSR](https://www.microsoft.com/en-us/research/publication/explaining-machine-learning-classifiers-through-diverse-counterfactual-examples/)
- FACE (Poyiadzi et al.): feasible and actionable counterfactuals via shortest paths through density-weighted graph over observed data (Dijkstra), so feasibility comes from data density — [arXiv 1909.09369](https://arxiv.org/pdf/1909.09369)
- Karimi, Barthe, Schölkopf and Valera, ACM Computing Surveys 2022: separates contrastive explanations ("why") from consequential recommendations ("how"); separates plausibility from actionability/feasibility and cost vs distance; notes these distinctions are largely ignored — [arXiv 2010.04050](https://arxiv.org/pdf/2010.04050)
- Proof-carrying output (PCO), Avni, Dolev, Yagudaev and Yung, IACR ePrint 2026/994: AI returns answer plus machine-checkable proof (Rocq/Coq), tested on tax computation, AV compliance, recommendation transparency (per search summary; not opened) — [ePrint](https://eprint.iacr.org/2026/994)
- Formally verified explanations: VeriX (arXiv 2212.01051) argues sampling-based explainers give no formal guarantees; VeriX+ (arXiv 2409.03060) — [VeriX](https://arxiv.org/pdf/2212.01051), [VeriX+](https://arxiv.org/pdf/2409.03060)
- Blum et al. (arXiv 2504.08377): short certificates (small training subsets) as proofs of a prediction under realizability — [arXiv](https://arxiv.org/abs/2504.08377?context=cs)
- "In Search of Verifiability" (arXiv 2305.07722): explanations rarely enable complementary performance because they do not let users verify the decision — [arXiv](https://arxiv.org/pdf/2305.07722)
- Model cards / datasheets as documentation records: NOT retrieved in this pass (UNVERIFIED; do not cite specifics).

### Inferences
- Positioning: our `verify_record` is verification by recomputation (re-run model, re-check additivity, bounds, target reached), not a proof or zero-knowledge certificate. Compare explicitly with PCO/VeriX and say what guarantee level is provided (integrity and re-executability, not soundness of the attribution as a causal claim).
- Reviewers will ask for DiCE, FACE and Growing Spheres on the same Kaggle XGBoost model under the same HARD_BOUNDS and support constraint. CARLA can run these but integration with a non-image tabular XGBoost model and custom hard bounds needs checking; its metric list (distance, success, violation, redundancy, time) is from memory and UNVERIFIED.
- Our support constraint (kNN-distance quantile) is a plausibility proxy similar in spirit to FACE density and to plausibility metrics; the 0.92 to 0.65 drop at q=0.7 is an interesting, publishable trade-off only if compared to methods that respect data support by construction (FACE) and if success is defined identically. Karimi's point that plausibility is not actionability is exactly the limitation we already state; actionability list needs agronomists (pH, rainfall, humidity not decision variables; fertilizer N, P, K, and crop choice/sowing date are).

### Gaps
- No agriculture-specific work on verifiable or auditable explanation records found; absence of evidence from a few searches, not proof.
- No retrieved numbers on typical counterfactual success/validity/proximity across CARLA methods on tabular data.
- Model cards, explanation provenance (e.g. W3C PROV, FactSheets) not searched.

---

## 4. Human-subject evidence on explanations and appropriate reliance; effect sizes; agriculture

### Takeaway
General decision-support literature is mixed to pessimistic: explanations often raise acceptance of AI advice irrespective of correctness, rarely improve complementary performance beyond a confidence display, and meta-analyses find no explanation benefit over AI alone. Agricultural evidence on farmer/extension-officer reliance on explained advice is thin and mostly self-reported trust. Our planning effect dz = 0.5 is optimistic for the explanation contrasts.

### Cited Findings
- Bansal et al., CHI 2021: explanations did not increase complementary team performance beyond simpler strategies such as showing AI confidence; explanations increased acceptance of AI recommendations even when wrong; three NLP tasks with human and AI accuracy comparable; proposed adaptive explanation (per preprint abstract; full text not opened) — [arXiv 2006.14779](https://arxiv.org/abs/2006.14779v2), [UW IDL](https://idl.uw.edu/papers/ai-explanations-team-performance)
- Buçinca, Malaya and Gajos, CSCW 2021: study with 199 participants; cognitive forcing functions (e.g. checklists, diagnostic time-outs) reduced overreliance more than simple explanations, but received the least favourable subjective ratings; benefit larger for high Need for Cognition — [arXiv 2102.09692](https://arxiv.org/pdf/2102.09692), [Harvard](https://www.eecs.harvard.edu/~kgajos/papers/2021/bucinca2021trust.shtml)
- Vasconcelos et al., CSCW 2023: five studies (N=731, maze task, simulated AI); explanations reduced overreliance when the task was hard and the explanation easy to verify; higher benefit of engaging reduced overreliance; frames reliance as cost-benefit — [arXiv 2212.06823](https://arxiv.org/abs/2212.06823), [Stanford HAI](https://hai.stanford.edu/news/ai-overreliance-problem-are-explanations-solution)
- Poursabzi-Sangdeh et al. (CHI 2021): pre-registered, 3,800 participants; clear few-feature models improved ability to simulate the model, no significant difference in trust measures, and transparency hampered detection of sizable model mistakes (information overload) — [arXiv 1802.07810](https://arxiv.org/abs/1802.07810), [MSR](https://www.microsoft.com/en-us/research/publication/manipulating-and-measuring-model-interpretability/)
- Lai and Tan, FAT* 2019 (deception detection): explanations alone (without predicted label) slightly improved human performance; a trade-off between performance and human agency along a spectrum of machine assistance — [arXiv 1811.07901](https://arxiv.org/abs/1811.07901v4)
- Schemmer et al., IUI 2023 "Appropriate Reliance on AI Advice": Appropriateness of Reliance (AoR) as two measures, relative self-reliance (correctly overriding wrong AI) and relative AI-reliance (correctly following), built on four outcome cells (correct self-reliance, over-reliance, correct AI reliance, incorrect self-reliance); reliance cannot be assessed when human initial decision and AI advice agree — [arXiv 2302.02187](https://arxiv.org/abs/2302.02187v3)
- Schemmer et al. meta-analysis (arXiv 2022): positive effect of XAI on performance vs no AI support, but no effect of explanations compared with sole AI predictions — [KIT repository](https://publikationen.bibliothek.kit.edu/1000147671/149214046) (summary via search; effect sizes not seen)
- Haag meta-analysis (preprint 2024; journal version Journal of Decision Systems 2026 per search summary): pools 4,589 participants for XAI vs unaided and 7,706 for XAI vs AI-only; explanation type has negligible role, risk of bias moderates effects (per search summary; effect sizes not seen) — [Bamberg repository](https://fis.uni-bamberg.de/bitstreams/5d6558fa-c440-4b29-b4b8-d9c7dab96d7e/download)
- Vaccaro, Almaatouq and Malone, Nature Human Behaviour 2024: 106 experiments / 370 results; human-AI combinations on average worse than the best of human or AI alone, better than humans alone (g = 0.64, 95% CI 0.53 to 0.74, per the PMC version as summarised); gains when humans outperform AI alone, losses when AI outperforms humans — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11659167/). A later automated re-analysis (arXiv 2610.42001, UNVERIFIED id/source quality) reports g = 0.53 vs humans alone and g = -0.35 vs the better of the two.
- Trust meta-analysis (arXiv 2504.12529): explainability positively and significantly correlated with trust, high heterogeneity (per search summary) — [arXiv](https://arxiv.org/pdf/2504.12529)
- Agriculture, trust: Ghanaian developer-led survey of 36 smallholders (verification by an extension officer increased stated trust; evaluation of own system) — [arXiv 2607.13934](https://arxiv.org/pdf/2607.13934) (UNVERIFIED id, not opened); Farmer.Chat (Kenya, 300+ users, qualitative; trust assessed generally, not about explanations) — [arXiv 2409.08916](https://arxiv.org/html/2409.08916v2); US crop-advisor study (Technological Forecasting and Social Change) found advisers favour easy-to-use tools that support rather than replace judgment, and want clarity on cost, accuracy, trade-offs — [UVM news](https://www.uvm.edu/cals/news/farm-advisors-trust-their-gut-over-algorithms-now); IFPRI focus groups with ~30 extension officers from 7 African countries, trust a key barrier — [IFPRI](https://www.ifpri.org/blog/grounding-ai-in-practice-what-extension-gets-wrong-what-extension-gets-right-and-what-ai-can-learn/)
- Smart-farming XAI dissertation (Portuguese, master's): control vs heatmap vs example-based explanations; preference for example-based; calls for assessing effects on diagnostic accuracy in field conditions — [UNL repository](https://run.unl.pt/bitstreams/550e72f2-d035-4cdb-aa97-476554025edd/download) (low-tier source)
- I found no study that measures appropriate reliance (accuracy and over/under-reliance with seeded faulty AI) with farmers or extension officers on explained recommendations.

### Inferences
- Effect-size realism: no retrieved source reports Cohen's d for explanation contrasts. Evidence direction (Bansal; Schemmer meta-analysis; Poursabzi-Sangdeh null trust) suggests the C-B contrast (explanation vs set only) may be near zero or negative on reliance gap, so a power analysis at dz = 0.5 (n = 34) is optimistic; plan for dz 0.3 to 0.4 (n about 90 to 52 pairs for 80% power, paired t) or treat the study as estimation with CIs, and pre-register that null/negative reliance results are informative. Vaccaro's g = 0.64 is human+AI vs human alone, which is the right planning anchor only for a no-AI vs AI contrast, not for explanations.
- Design implications: (a) include a confidence/set-only condition as Bansal suggests (our B does this); (b) consider a cognitive-forcing arm (Buçinca) since display alone may raise blind acceptance; (c) measure reliance with Schemmer's AoR (relative self-reliance and relative AI-reliance) in addition to our reliance gap, noting trials where human prior and AI agree are uninformative, so use a human-first-then-AI (two-stage) design; (d) the seeded-fault rate (25%) and relative human vs AI accuracy matter: complementary performance is only achievable when neither dominates; our Kaggle model is saturated, so AI will dominate humans and Vaccaro predicts losses for combination, which undermines the study unless scenarios are made hard (Manipur yield, ambiguous soil-climate cases) or the AI is deliberately degraded.
- Vasconcelos suggests explanations help when verification is cheap: counterfactuals and short attribution lists that an adviser can check against field knowledge are plausible; long attribution lists risk overload (Poursabzi-Sangdeh).
- Without a user study the paper can only claim computational properties; the title and abstract should not claim "helps advisers".

### Gaps
- Actual Cohen's d / reliance-change values from Bansal, Buçinca, Vasconcelos, Lai and Tan: not retrievable from search summaries; full texts needed.
- Zhang et al. (FAT* 2020, confidence and explanation on trust calibration) not searched; NASA-TLX and SUS validation references and typical SUS benchmarks (68 average) not searched here (UNVERIFIED from memory).
- No farmer or extension-officer reliance study with explanations located; Hindi/Manipuri-language or low-literacy explanation evaluation not found.

---

## 5. What is novel in Paper 5, honest novelty risk, and what is missing

### Takeaway
Novel combination: exact-efficiency Shapley with a faithfulness/stability audit on a real (and deliberately poor) agricultural model, bound-respecting plus data-support-constrained counterfactuals with a measured success-vs-plausibility trade-off, and a recompute-verifiable record. Each component individually is known; the novelty risk is high if framed as a methods paper and moderate if framed as an audit and protocol paper for agricultural decision support. Without human data the paper cannot support its central "helps advisers" claim.

### Cited Findings
- Each component has prior art: Shapley/LIME/DiCE in crop recommendation (Q1), faithfulness metrics (Q2), counterfactual plausibility/feasibility (Q3), verifiable output frameworks (Q3), and a mixed human-study literature (Q4). See sources above.
- Agricultural XAI is described as lacking end-user evaluation (arXiv 2506.11665, 2509.16249); this is the identified gap that a well-run study could fill — [arXiv 2506.11665](https://arxiv.org/html/2506.11665v1)
- Meta-analytic and individual evidence that explanations do not reliably improve complementary performance (Q4) means a null or negative result is plausible and publishable, but a positive claim needs data.

### Inferences
Novelty claims that look defensible (subject to a systematic literature check):
1. First (to our knowledge, UNVERIFIED) faithfulness+stability audit of attribution methods on a crop-recommendation model and on a district-level yield model, including the finding that a faithful explanation can explain a model worse than persistence (RMSE 0.176 vs 0.095). The "faithful is not useful" message is a clean contribution but needs a point of reference model comparison, e.g. the same audit on a persistence-beating model.
2. Support-constrained counterfactuals showing a success drop from 0.92 to 0.65 at the tight quantile with unchanged cost; interesting but measured only on 20 rows x 5 repeats of a saturated Kaggle table, with kNN-quantile as a proxy; needs comparison with FACE and DiCE and a plausibility metric used in CARLA-style benchmarks.
3. Machine-verifiable explanation records: engineering contribution; frame as audit-trail integrity (re-executable, tamper-evident) and relate to PCO/VeriX/certificate literature.
4. Pre-specified user-study toolkit and protocol; releasing it is useful but is not a result.

Main novelty risks
- "Another SHAP+DiCE crop recommender" perception (AgroXAI, Akkem); counter by leading with evaluation, not display.
- Circular faithfulness evaluation (Q2) and marginal-baseline critique (Kumar, Janzing).
- Kaggle crop data is saturated and synthetic-like (already stated in docs/20); explanations of a near-perfect model on an easy dataset prove little; the real Manipur model is poor.
- Verifier claims overreach if called "proof" or "verified explanation"; it checks internal consistency, not correctness of the attribution as explanation.
- No human data; no agronomist review of actionability; categorical coding issue in Manipur model.

Missing for a publishable paper (prioritised)
1. Human study or, at minimum, a pilot (5 to 8 people) with ethics approval; alternatively submit as a registered-report style protocol plus computational audit to a workshop.
2. Baselines: KernelSHAP/TreeSHAP and LIME for attribution; DiCE, FACE, Growing Spheres (via CARLA or reimplementation) for counterfactuals under identical bounds and support.
3. Independent faithfulness checks (ROAR-style retraining, Sensitivity-n, conditional-baseline deletion), Lipschitz-style stability, and disagreement between methods (Krishna et al.) and an adversarial/off-manifold sensitivity check (Slack et al.).
4. Agronomist-defined actionability and monotonic/feasibility rules (e.g. which features are controllable, NPK combinations), with expert rating of counterfactual plausibility.
5. Categorical-aware attribution (one-hot or grouped Shapley) for season/crop.
6. Revised power analysis (dz 0.3 to 0.4 or CI-based), two-stage human-first design, AoR measures, a hard enough task so human and AI are comparable, forcing-function or confidence-only arms; pre-registration.
7. Ethics: institutional approval, consent in local language, no payment tied to work evaluation, debrief about seeded errors (already in docs/25).

### Gaps
- Systematic literature search (Scopus/Web of Science queries for crop recommendation AND (explain* OR counterfactual) AND (faithful* OR user study)) was not run; novelty statements remain provisional.
- Not retrieved: Zhang et al. 2020 on confidence vs explanations, Bansal full effect sizes, CARLA metric definitions, OpenXAI/Quantus benchmarks, model-card and provenance standards, Computers and Electronics in Agriculture papers specifically (search did not surface that journal's papers).
