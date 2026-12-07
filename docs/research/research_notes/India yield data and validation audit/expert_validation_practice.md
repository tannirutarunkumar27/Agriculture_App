# Expert validation and agronomist-agreement practice for crop-advisory / recommender / agricultural DSS (with India focus)

Evidence tags used below:
- **[API-verified]** the bibliographic record (title, authors, year, venue, DOI/arXiv ID) was resolved through Crossref, OpenAlex or export.arxiv.org; where a number is quoted, it comes from the abstract returned by that API.
- **[snippet]** the number or claim comes only from a WebSearch result summary (the full text was not opened). Treat as unverified until the paper is opened.
- **[computed]** my own arithmetic from standard formulas, not a literature claim.

Access limits for this run: WebFetch could not resolve arxiv.org, aclanthology.org, dpdpa.com, ethics.ncdirindia.org, doc.atlasti.com (not in the session's allowed network domains), and curl could reach only api.crossref.org, api.openalex.org, export.arxiv.org (abstracts only). So NO full text of any paper below was read, and the primary texts of the ICMR 2017 guidelines and the DPDP Act/Rules were NOT opened (only search summaries). Crossref also rate-limited (HTTP 429) once; the affected DOIs were re-resolved by title search.

---

## Q1. How many experts do published agricultural DSS / crop-advisory / LLM-advisory studies use, how are ratings collected, which agreement statistics are reported, and which thresholds are cited?

### Takeaway
I found no published crop-recommendation or agricultural-DSS paper (in the searches run) that reports a multi-agronomist blind-scenario rating study with kappa/alpha. Where agreement statistics do appear in agricultural AI work, they come from LLM-QA papers: small panels (2-3 raters), a sub-sample of items, Fleiss kappa / ICC / Cohen kappa / Spearman, and Landis-Koch wording. Most "crop recommendation" papers validate only against held-out dataset labels, with no expert at all.

### Cited Findings
- Agricultural QA (India; English/Hindi/Punjabi): a subset of QA pairs scored by **three annotators**; **Fleiss kappa** for binary "agricultural consensus" judgements, **ICC** for relevancy and factuality; reported as almost perfect for consensus and "moderate to good" for relevancy/factuality. [snippet] — [arXiv:2507.16974](https://arxiv.org/abs/2507.16974) (record and abstract [API-verified]: fine-tuned LLMs evaluated on human-created datasets for factuality, relevance, agricultural consensus)
- Agri-CPJ (pest diagnosis, LLM-as-judge): **two PhD plant pathologists** independently scored a random **10% sample (N=396)** of judged answer pairs; agreement with LLM selections **94.2%, Cohen kappa 0.88**. [snippet] — [arXiv:2604.23701](https://arxiv.org/abs/2604.23701) (record [API-verified], abstract does not contain these numbers)
- AgriGym (multimodal agri-consultation agents): **two agricultural experts** scored **40 trajectories**; the headline agreement statistic is **Spearman correlation** (inter-expert and expert-vs-judge), not kappa. [snippet] — [arXiv:2611.36217](https://arxiv.org/abs/2611.36217) (record [API-verified]; abstract says only "human-expert verification and cross-judge evaluation")
- The same snippet source says these papers interpret kappa with the Landis-Koch scale. [snippet]
- Climate-adaptation agricultural QA (ACL Findings 2025): LLMs were tested on questions posed by domain experts using criteria designed by experts; LLM evaluators were "not as competent at identifying high-quality answers and erroneous information compared to domain experts". Panel size not available to me. — [DOI 10.18653/v1/2025.findings-acl.368](https://doi.org/10.18653/v1/2025.findings-acl.368) [API-verified abstract]
- GPT-4 as evaluator for pest-management advice: used GPT-4 to score coherence, relevance, etc., with an expert-system threshold baseline for factual accuracy; abstract mentions no agronomist panel. — [arXiv:2403.11858](https://doi.org/10.48550/arxiv.2403.11858) [API-verified abstract]
- Digital Green/Farmer.Chat (India, Kenya, Ethiopia, Nigeria): 2026 paper evaluates against "expert-curated ground truth" (atomic "Golden Facts"), releases an expert-verified QA dataset and an expert pairwise preference dataset; crops and queries from Bihar. No rater count or kappa in the abstract. — [arXiv:2603.03294](https://arxiv.org/abs/2603.03294) [API-verified abstract]
- Agricultural-advisory LLM chatbot review proposes a five-layer protocol (technical accuracy, usability, trust, engagement, learning outcomes) and lists SUS, Chatbot Usability Scale, trust checklist, Cronbach alpha, knowledge testing. — [DOI 10.65287/josta.202610.de78](https://doi.org/10.65287/josta.202610.de78) [API-verified abstract; 2026, 0 citations at time of lookup, low-prominence venue, treat cautiously]
- Reporting-standard literature (non-agricultural, API-verified records): GRRAS reporting guideline for reliability and agreement studies — [10.1016/j.ijnurstu.2011.01.017](https://doi.org/10.1016/j.ijnurstu.2011.01.017); Hallgren tutorial on inter-rater reliability — [10.20982/tqmp.08.1.p023](https://doi.org/10.20982/tqmp.08.1.p023); Artstein and Poesio on inter-coder agreement (NLP) — [10.1162/coli.07-034-r2](https://doi.org/10.1162/coli.07-034-r2).
- Krippendorff alpha conventions: alpha >= 0.800 reliable; 0.667 <= alpha < 0.800 only tentative conclusions; < 0.667 discard. Secondary sources (Wikipedia, ATLAS.ti manual, CASRAI guide) attribute these to Krippendorff; the primary text was not opened. [snippet] The standard primary reference for alpha is — [Hayes and Krippendorff 2007](https://doi.org/10.1080/19312450709336664) [API-verified record].
- ICC interpretation (Koo and Li): 95% CI of the ICC judged: < 0.5 poor, 0.5-0.75 moderate, 0.75-0.9 good, > 0.9 excellent. [snippet] — [Koo and Li 2016](https://doi.org/10.1016/j.jcm.2016.02.012) [API-verified record]. The commonly quoted design advice (at least 30 subjects, at least 3 raters) was NOT confirmed in my search; verify in the paper (PMC4913118).
- Landis-Koch benchmarks are widely criticised as arbitrary: no empirical basis, authors admitted subjectivity, Ludbrook called them potentially "positively misleading", Fleiss gave a different scale. [snippet from secondary sources, incl. Wikipedia] — original: [Landis and Koch 1977](https://doi.org/10.2307/2529310) [API-verified record].
- Kappa is prevalence- and marginal-dependent ("high agreement but low kappa"): [Feinstein and Cicchetti 1990](https://doi.org/10.1016/0895-4356(90)90158-L) and [Byrt, Bishop, Carlin 1993](https://doi.org/10.1016/0895-4356(93)90018-V) [both API-verified records]. Remedy suggested by secondary sources: report prevalence/bias-adjusted kappa or maximum attainable kappa, and raw percent agreement alongside. [snippet] Also see [Gwet AC1 is not a substitute for kappa, 2023](https://doi.org/10.1016/j.mex.2023.102212) [API-verified record].
- For ordinal multi-rater data, a dedicated guide gives weighted-kappa generalisations, delta-method variances, and "a procedure to determine the minimum number of raters and patients needed" — [BMC Med Res Methodol 2024](https://doi.org/10.1186/s12874-024-02431-y) [API-verified abstract]. Cohen's original weighted kappa: [Cohen 1968](https://doi.org/10.1037/h0026256) [API-verified record]. Sim and Wright on kappa use/sample size: [10.1093/ptj/85.3.257](https://doi.org/10.1093/ptj/85.3.257) [API-verified record].

### Inferences
- Typical pattern for agri-AI "expert validation" is 2-3 domain experts on a sub-sample (40-400 items). Two raters cannot support Krippendorff alpha in a meaningful way (the expert-to-expert estimate rests on one pair); 3+ is the practical floor.
- Reviewers can reasonably accept: (a) kappa/alpha with CIs, (b) raw % agreement, (c) Spearman for ordinal/continuous scores. They should not accept a Landis-Koch label as the sole interpretation.
- Using Krippendorff's 0.667/0.800 as pre-declared decision rules is more defensible than Landis-Koch labels because alpha's convention is tied to a reliability-for-conclusions argument, but it is also a convention, not a derived threshold.

### Gaps
- No agricultural DSS paper with number of agronomists, scenario count and kappa/alpha for a crop-suitability/recommendation task was found. Likely exists in grey literature or journals not indexed by my queries; not confirmed absent.
- Rater counts for Farmer.Chat RLHF/DG-EVAL papers were not retrievable (full text blocked). A snippet-level claim of "over 25,000 expert-reviewed Q&A pairs" appears in a Knowledge4Policy summary of the RLHF paper ([DOI 10.37433/aad.v7i2.625](https://doi.org/10.37433/aad.v7i2.625), record [API-verified]); the number of annotators is unknown.
- Primary-source verification of all [snippet] numbers is outstanding.

---

## Q2. Validation designs beyond expert rating: field trials, on-farm demonstration, usability (SUS), Delphi, participatory validation in India (KVK/ICAR)

### Takeaway
Outcome evidence for digital advice in India comes mainly from randomized/quasi-experimental trials with hundreds of farmers, which find strong adoption/knowledge effects but weak or absent yield gains; the DSS-adoption literature stresses usability, performance and relevance. I did not find a verified KVK/ICAR participatory-validation protocol with sample sizes.

### Cited Findings
- Two-year study of a voice-based ICT advisory for smallholder cotton farmers in India: farmers changed information sources and adopted recommended inputs; willingness to pay below per-farmer cost; "We do not find systematic evidence of gains in yields or profitability". — [Cole and Fernando, Economic Journal 2020](https://doi.org/10.1093/ej/ueaa084) [API-verified abstract]
- Meta-analyses suggest digital agricultural information raised yields ~4% and odds of adopting recommended inputs by 22%. — [Fabregas, Kremer, Schilbach, Science 2019](https://doi.org/10.1126/science.aay3038) [API-verified abstract; author names from memory, confirm]
- Kisan Sarathi (KVK-linked multimodal advisory, Uttar Pradesh, 2024-25) evaluated for farmers' knowledge with a difference-in-differences design; abstract says empirical evidence on effectiveness "remains limited". — [Indian J Agric Sci 2026](https://doi.org/10.56093/ijas.v96i5.173527) [API-verified abstract; sample size not in abstract]
- AIEP (Kenya and Bihar): "an 800-farmer study found high user satisfaction (NPS ~60)"; five MVPs; corpus curation/validation "labor-intensive"; golden Q&A sets proposed for evaluation. — [arXiv:2601.11537](https://arxiv.org/abs/2601.11537) [API-verified abstract]
- Farmer.Chat first paper: deployed in four countries, >15,000 farmers, >300,000 queries; evaluation "combining quantitative analysis and qualitative insights". — [arXiv:2409.08916](https://arxiv.org/abs/2409.08916) [API-verified abstract]
- Plantix: a Nigeria accuracy evaluation reports 90-100% accuracy for "ma[ny]" pests/diseases (abstract truncated) and says little research had tested its accuracy in sub-Saharan Africa — [Ife J Sci 2023](https://doi.org/10.4314/ijs.v25i1.1) [API-verified abstract, truncated]; a 2025 "functional evaluation" of Plantix in a low-prominence journal describes capabilities (30+ crops, 400+ disorders) without independent validation in the abstract — [DOI 10.56975/ijcrt.v13i12.298178](https://doi.org/10.56975/ijcrt.v13i12.298178) [API-verified abstract; low-quality venue]. Plantix photos were used as crowdsourced labels in India (9 million photos 2017-2019) — [Remote Sensing 2020](https://doi.org/10.3390/rs12182957) [API-verified abstract].
- DSS adoption: 15 factors (usability, cost-effectiveness, performance, relevance, compliance compatibility) influence UK farmers/advisers; uptake "disappointingly low". — [Rose et al., Agricultural Systems 2016](https://doi.org/10.1016/j.agsy.2016.09.009) [API-verified abstract]. Irrigated-agriculture DSS review: little information on adoption and human factors — [Agric Water Manag 2021](https://doi.org/10.1016/j.agwat.2021.107161) [API-verified abstract]. Stakeholder involvement in DSS design — [Int J Agric Manag 2018](https://doi.org/10.17863/cam.25388) [API-verified abstract].
- SUS: average score 68 (50th percentile); "Good" about 71, "OK" about 51, > 85 "Excellent"; acceptable roughly > 70 and unacceptable < 50 (Bangor et al.). Small-sample SUS scores carry substantial uncertainty; report CIs. No agriculture/low-literacy norms found. [snippet] — [Bangor, Kortum, Miller 2008](https://doi.org/10.1080/10447310802205776) [API-verified record]
- Delphi: Diamond et al. systematic review: percent agreement the most common consensus definition (25 studies), **median threshold 75%**; consensus defined a priori in only 42 of the studies [snippet of abstract]. Individual studies use >= 70% or >= 80% with 15-30 experts; there is no agreed optimum panel size (examples range from five to > 1,000). [snippet] — [Diamond et al. 2014](https://doi.org/10.1016/j.jclinepi.2013.12.002) [API-verified record]. Delphi in agriculture: [agricultural innovation systems Delphi consensus](https://agritrop.cirad.fr/) (Cirad, 2019; OpenAlex title only, no DOI, not opened) and [targetCSA, Agric Systems 2016](https://doi.org/10.1016/j.agsy.2015.12.011) [API-verified record, not opened].
- Content-validity index (expert panels rating relevance): Lynn (1986) advised at least 3 experts; with <= 5 experts all must agree (I-CVI 1.00); with 6+ one disagreement tolerated (I-CVI 0.83); I-CVI >= 0.78 commonly cited for 3+ experts per Polit/Beck. A Frontiers paper labels 0.78 as a CVR value, which conflicts, so verify. [snippet] — [Lynn 1986](https://doi.org/10.1097/00006199-198611000-00017) [API-verified record], [Polit and Beck 2006](https://doi.org/10.1002/nur.20147) [API-verified record]

### Inferences
- An advisor with no yield-outcome evidence should say it provides only face/content validity from experts; Cole and Fernando-type results show even adopted advice may not move yields, so reviewers will not accept expert agreement as evidence of agronomic benefit.
- A staged design (expert review, then SUS/usability with 8-15 farmers or extension workers, then a small on-farm comparison or demonstration) matches what the literature treats as progressively stronger evidence.

### Gaps
- No verified numbers for KVK frontline-demonstration or ICAR participatory validation protocols (sample sizes, plot counts). Search results were dominated by low-quality crop-recommendation papers. Needs targeted search in Indian Journal of Extension Education / ICAR documents.
- No SUS studies with Indian farmers verified.

---

## Q3. Evidence about LLM/AI advisory validation by agronomists in India (Kisan Call Centre, Farmer.Chat, Digital Green, Plantix)

### Takeaway
Reported validation for Indian LLM advisory is mostly expert-curated ground truth plus LLM-as-judge, with human expert review of Q&A pairs at scale, but rater counts and inter-rater statistics were not retrievable from abstracts. Kisan Call Centre material is used as data and analysed descriptively; I found no study reporting agronomist-rated validation of a KCC-based advisor.

### Cited Findings
- Digital Green DG-EVAL (2026): atomic fact verification (recall, precision, contradiction) against expert-curated Golden Facts; Bihar crops; LoRA fine-tuned smaller model comparable to frontier models. — [arXiv:2603.03294](https://arxiv.org/abs/2603.03294) [API-verified abstract]
- Digital Green's RAG production evaluation uses LLM-as-a-judge on a binary 0/1 accuracy scale. [snippet] — [HF blog](https://huggingface.co/blog/digital-green-llm-judge) (not opened)
- Usage figures differ by source: >1.5 million queries (arXiv 2026) vs >670,000 farmers (RLHF paper abstract) vs >15,000 farmers / >300,000 queries (2024 paper) - different time points. — [2603.03294](https://arxiv.org/abs/2603.03294), [10.37433/aad.v7i2.625](https://doi.org/10.37433/aad.v7i2.625), [2409.08916](https://arxiv.org/abs/2409.08916) [all API-verified abstracts]
- RLHF paper (Advancements in Agricultural Development): web-based annotation tool, multi-phase implementation, quality assurance; an EU Knowledge4Policy summary says >25,000 expert-reviewed Q&A pairs. [snippet]
- Kisan Call Centre: descriptive analyses of 2-4 million calls per state (Punjab, Rajasthan, Haryana, Gujarat); no advisory-quality validation in abstracts — [Punjab](https://doi.org/10.58628/jae-2317-317), [Rajasthan](https://doi.org/10.48165/ijee.2024.60110), [Haryana](https://doi.org/10.48165/ijee.2024.60411) [API-verified abstracts]. A 2026 paper on retrieval over KCC records: [title "Answer Wording Limits Retrieval for Farmer Question Answering: Evidence from Kisan Call Centre Records"](https://openalex.org) (OpenAlex record, no DOI; not opened).
- Benchmarks built from expert-guided conversations: MIRAGE (> 35,000 real user-expert interactions) — [arXiv:2506.20100](https://arxiv.org/abs/2506.20100); KrishokChat (Bengali, 85,979 instances from 284 government publications) — [arXiv:2606.29243](https://arxiv.org/abs/2606.29243) [both API-verified abstracts].
- Exam-style evaluation: GPT-4 on agriculture exams from Brazil, India and others — [arXiv:2310.06225](https://doi.org/10.48550/arxiv.2310.06225) [API-verified abstract].

### Inferences
- The field's de facto standard for LLM advisory is "expert-curated reference answers plus automated judge, spot-checked by a few experts"; a blinded multi-expert review of tier-level crop advice would be stronger than most published work on rater independence but narrower in scope (scenario-level suitability, not free text).

### Gaps
- Number of agronomists, agreement statistics, and blinding in Farmer.Chat/DG-EVAL/RLHF studies: unknown (full texts inaccessible).
- Plantix: no independent India-specific agronomist validation found.

---

## Q4. Methodological guidance for expert panels: minimum raters, scenarios, sample-size formulas, "unsure", anonymisation and ethics (ICMR, DPDP)

### Takeaway
Agreement-study sample sizes are usually small and rarely justified (median about 71 subjects for kappa studies; two-thirds give no justification), 3+ raters is the working floor for alpha, and for non-clinical expert surveys in India the ethics requirement is "submit to the IEC for review or exemption; do not self-exempt". The DPDP Act has a research/statistics carve-out (s.17(2)(b)) conditional on standards, but its commencement timing and standards need primary-text confirmation.

### Cited Findings
- Review of 82 agreement studies (2018-2020): median sample size 50 (IQR 25-100) continuous, 119 (IQR 50-271) categorical; kappa studies median 71 (IQR 50-233); only 27 of 82 (33%) justified sample size. — [BMC Med Res Methodol 2022](https://doi.org/10.1186/s12874-022-01723-5) [API-verified abstract]
- Rule of thumb: 50-100 subjects as a starting point for a kappa study; software required because kappa's sampling distribution is non-normal near the bounds. — [Indian J Psychol Med 2026 tutorial](https://doi.org/10.1177/02537176261422290) [API-verified abstract]
- Kappa minimum sample size tables (Flack et al.): with equal marginals required n ranges from 2 to 698 depending on effect size; with unequal marginals often more than double. — [Epidemiol Biostat Public Health 2022](https://doi.org/10.2427/12267) [API-verified abstract]
- Proportion CI: Wilson interval is the recommended small-sample interval — [Brown, Cai, DasGupta 2001](https://doi.org/10.1214/ss/1009213286) [API-verified record]; original [Wilson 1927](https://doi.org/10.1080/01621459.1927.10502953) [API-verified record].
- ICC sample-size precision: [Bonett 2002](https://doi.org/10.1002/sim.1108) [API-verified record]; ICC form selection: [McGraw and Wong 1996](https://doi.org/10.1037/1082-989X.1.1.30) [API-verified record].
- Consensus-reporting: percent agreement threshold should be set a priori (Diamond 2014; only 42 studies did) — see Q2.
- ICMR National Ethical Guidelines 2017: all research must be submitted to the ethics committee for review or exemption; proposals "less than minimal risk" with no linked identifiers (e.g. public-domain data, public-behaviour observation) may be considered for exemption; **the investigator cannot decide on exemption without IEC approval**; exemption and consent waiver are separate, case-by-case decisions; community surveys may need gatekeeper consent. [snippet from search summaries of Table 4.2, section 4.8.2; primary PDF not opened] — [PDF](https://ethics.ncdirindia.org/asset/pdf/ICMR_National_Ethical_Guidelines.pdf), [Highlights, PMC6644181](https://pmc.ncbi.nlm.nih.gov/articles/PMC6644181)
- ICMR scope: the guidelines are titled for "Biomedical and Health Research Involving Human Participants" (PMC6644181 title, per search listing); whether they bind a purely agronomic expert-opinion survey is therefore an institutional/IEC question, not something the guidelines state for agriculture. [snippet; inference, not a cited claim]
- DPDP Act 2023 s.17(2)(b): Act does not apply to processing "necessary for research, archiving or statistical purposes" if personal data is not used to take a decision specific to a Data Principal and processing follows prescribed standards; DPDP Rules 2025 refer to standards in the Second Schedule; an FPF post said no standards had been released (may predate the Rules). [snippet] — [section 17](https://dpdpa.com/dpdpa2023/chapter-4/section17.html), [Rule 16](https://dpdpa.com/dparules/rule16.html), [FPF](https://fpf.org/blog/five-ways-in-which-the-dpdpa-could-shape-the-development-of-ai-in-india/)
- DPDP Rules 2025 notified 13/14 November 2025 with phased commencement: Rules 1, 2, 17-21 immediately; Rule 4 (consent managers) after ~12 months (Nov 2026); Rules 3, 5-16, 22, 23 from 13 May 2027 (~18 months). [snippet, sources disagree by a day on notification date] — [Tribune](https://www.tribuneindia.com/news/business/govt-notifies-digital-personal-data-protection-rules-rollout-in-phases-specified-obligations-for-data-fiduciaries), [YourStory](https://yourstory.com/2025/11/digital-personal-data-protection-dpdp-rules-2025-rollout-over-18-months), [PIB PDF](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf) (not opened)

### Inferences ([computed] items are my own arithmetic with standard formulas)
- [computed] Zero harmful ratings out of n scenarios gives a Wilson 95% upper bound of about z^2/(n+z^2): n=30 -> 11.4%; n=60 -> 6.0%; n=90 -> 4.1%; n=150 -> 2.5%. A claim "harmful rate < 5%" therefore needs roughly 75+ independent scenarios even with zero events.
- [computed] n for estimating a proportion p to half-width h (normal approximation): p=0.5, h=0.10 -> 97; p=0.05, h=0.05 -> 73; p=0.5, h=0.15 -> 43. The normal formula is poor for rare p; use Wilson/exact bounds.
- "Unsure" should be reported as a result (share per expert and per crop), analysed both as excluded and as worst-case (counted as disagreement or as unfit) in a sensitivity analysis; silently dropping it biases agreement upward.
- For personal data of experts (names, institution, experience), minimal data and consent are advisable regardless of which exemption applies. Whether a given expert survey needs IEC review depends on the host institution; for ICAR/SAU hosts the IEC/IBSC route should be asked, not assumed. The DPDP carve-out should not be relied on until the Second Schedule standards are read; its main obligations (Rules 3, 5-16) commence 13 May 2027 per the secondary sources, so as of 7 Dec 2026 they are probably not yet operative (unverified).

### Gaps
- Exact wording of ICMR 2017 exemption criteria and of DPDP s.17/Second Schedule: primary texts not opened.
- No published rule on minimum number of raters for Krippendorff alpha beyond conventions (3+ raters, adequate items); the 2024 BMC ordinal guide provides a procedure but I could not read its numbers.
- Pre-registration practice for expert-rating studies in agriculture: not found.

---

## Q5. Our context: does the blinded review sheet + analysis toolkit match best practice, and what is missing?

Inputs: `/home/user/Agriculture_App/docs/50_expert_validation_protocol.md` and `/home/user/Agriculture_App/cropdss/expert.py` (functions: make_review_package, krippendorff_alpha, weighted_kappa, wilson, n_for_proportion, analyse). Protocol: >=3 experts per region (5 better), equal allocation over three tiers (30 per tier), ~10% repeats, per-rater random order, hidden advisor tier, ordinal tiers good/marginal/unfit plus unsure, lower-median consensus, scenario-cluster bootstrap, no pass/fail threshold.

### Takeaway
The design is ahead of most published agricultural-AI practice (blinding, repeats, ordinal alpha, weighted kappa, cluster-aware intervals, harm-focused metrics). The main gaps are pre-specified decision thresholds and sample-size justification, calibration/anchor scenarios, a documented ground-truth hierarchy, handling of "unsure" as sensitivity analysis, pre-registration, and the fact that no expert has used it.

### Cited Findings
- (Local) The protocol states 3-5 experts, 30 items per tier, no threshold, consensus = lower median, and that it is a DRAFT with "no review has been run". — local file above
- Field norms for comparison: 2-3 experts and 40-400 items in agricultural LLM papers [snippet, Q1]; median kappa-study n = 71, two-thirds unjustified [Q4, BMC 2022]; Krippendorff conventions 0.667/0.800 [Q1]; Delphi thresholds declared a priori in a minority of studies, median 75% [Q2].

### Inferences
Matches best practice:
1. Blinding of advisor output and rater independence, randomised order per rater, repeated items for intra-rater consistency (GRRAS-style; [GRRAS](https://doi.org/10.1016/j.ijnurstu.2011.01.017)).
2. Ordinal-appropriate statistics (alpha ordinal, quadratic-weighted kappa) rather than plain kappa; plus exact agreement shown, as advised for prevalence sensitivity.
3. Wilson intervals and scenario-cluster bootstrap (several crops per scenario are not independent); n_for_proportion planned.
4. Asymmetric error accounting (harmful / over-optimistic / conservative) is better aligned to advisory risk than agreement alone.

Missing or weak (ranked):
1. **Pre-declared acceptance criteria.** The "no threshold" stance is defensible but reviewers criticise agreement without a priori targets (Diamond: most Delphi studies do not pre-specify). Recommend declaring before data: expert-to-expert alpha >= 0.667 (tentative) / 0.800 (good) as the gate for treating consensus as ground truth; weighted kappa lower CI bound above a stated floor (e.g. 0.4-0.6, explicitly a convention, not Landis-Koch-derived); harmful rate Wilson upper bound <= a stated ceiling (e.g. 5%); report that these are conventions.
2. **Minimum panel and sample size.** 3 experts is the floor (alpha with 2 is one pair); 5 gives a meaningful lower-median and lets you drop one rater. 30 per tier x 3 = 90 items is near the literature median (about 71) but cannot certify a rare harmful event (see [computed] bounds: 0/90 -> upper 4.1%); and "independent scenarios", not items, is the unit under cluster bootstrap, so count distinct scenarios.
3. **Calibration/anchor scenarios.** Include 5-10 anchor scenarios with agreed answers (from a consensus meeting or textbook-clear cases) and 2-3 deliberately obvious "unfit" cases as attention checks; run a short calibration round on the tier definitions before the real rating, otherwise low alpha confounds ambiguous definitions with rater idiosyncrasy (the protocol notes this in 5 but has no pilot step).
4. **"Unsure" handling.** Excluding it is stated; add worst-case sensitivity analysis and a pre-set rule (e.g. if > 15-20% unsure for a crop, flag the crop as out of the experts' scope).
5. **Consensus rule sensitivity.** Lower-median is conservative by design (ties to the cautious label), which can inflate "over-optimistic" rate; report also mean/mode consensus and leave-one-expert-out consensus, and the advisor's agreement with each expert individually vs expert-expert agreement (advisor-as-rater test: does adding the advisor lower alpha?).
6. **Ground-truth hierarchy.** State explicitly: expert consensus validates suitability judgement only; yield/income benefit needs field trials (the protocol says so). Where possible anchor a subset of scenarios in observed outcomes (district yield or on-farm trial results) so expert rating is not the only reference.
7. **Pre-registration and analysis lock.** Archive the protocol, scenario generator seed, and analysis code with a timestamp (OSF or similar) before sending sheets; the protocol already fixes analysis, so this is low-cost.
8. **Rater selection transparency.** Report sampling frame, response rate, expertise (years, crops), geographic match; avoid recruiting only colleagues; include at least two institution types (KVK vs state department vs SAU).
9. **Ethics path.** Obtain an IEC/institutional determination (review or documented exemption) before collecting; written consent for experts; store names separately from ratings. Do not describe the work as exempt on the researcher's own judgement.
10. **Not yet used.** Until at least 3 experts return sheets, all agreement numbers are tooling tests on constructed ratings (as `tests/test_expert.py` itself states) and must not be reported as evidence.

### Gaps
- No agricultural precedent found to calibrate "good enough" alpha/kappa for crop-suitability tiers; thresholds must be justified from general reliability conventions and the intended use.
- I did not inspect the sheet's wording, scenario realism or the tier definitions in the code beyond the protocol text.
