# Venues and format requirements for Paper 3: conformal prediction intervals for soil-moisture forecasts (sensor dropout, temporal drift, EcoIrrigate Kolkata)

Research date: 2026-12-05. IMPORTANT access caveat: in this session WebFetch was blocked for every host tried (sciencedirect.com, elsevier.com, arxiv.org, data.mendeley.com, api.crossref.org: "getaddrinfo ENOTFOUND", outside the allowed network domains). Only WebSearch worked, so everything below is snippet-level evidence from search results. No official "Guide for authors" page was actually opened. Items marked UNVERIFIED are either not seen at all or come from my general background knowledge and must be checked on the live page before submission. No impact factors, quartiles or Scimago ranks were retrievable, so none are given.

## Which journals publish real-sensor IoT irrigation forecasting with uncertainty quantification, and what are the format requirements?

### Takeaway
Best-fit applied venues are Computers and Electronics in Agriculture and Smart Agricultural Technology (both Elsevier), with Agricultural Water Management as the irrigation-decision angle; IEEE Access, Sensors (MDPI) and Internet of Things (Elsevier) are lower-friction alternatives, and TMLR is the best "conformal side" venue for a negative-results, correctness-first paper. Exact format limits could mostly NOT be verified because journal guide pages were unreachable; only a few facts (APCs for SAT, IEEE Access template/checklist, TMLR rules, PRAG template limits) have snippet-level support.

### Cited Findings

Fit evidence (what exists in the literature):
- A 2026 arXiv preprint (not confirmed peer reviewed) pairs a physics-based water-balance model with a Random Forest correction and uses conformal prediction for 90% intervals for smart-irrigation decision support; its CQR variant gave a Winkler score 0.0405 vs 0.0517 for constant-width conformal. This is the closest prior art found for "conformal + soil moisture + irrigation"; it must be read and cited/positioned against. — [arXiv 2609.13864 (search snippet)](https://arxiv.org/pdf/2609.13864)
- The same search found no result for conformal prediction on IoT irrigation deployments with sensor dropout or temporal drift, i.e. the niche appears open (absence in one search only, not proof). — [search result set above, same source](https://arxiv.org/pdf/2609.13864)
- Related soil-moisture forecasting in Smart Agricultural Technology (Elsevier) exists, e.g. Baldi et al. 2025 multi-task NN multi-step forecasting in vineyards with IoT sensors, showing the journal publishes this topic family. — [DOAJ article record (search snippet)](https://doaj.org/article/70b3b4086a8347edaa4331ddba377474)
- A review "From Traditional Machine Learning to Fine-Tuning LLMs: A Review for Sensors-Based Soil Moisture Forecasting" exists (PMC12656173), useful for related work. — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12656173/)

#### Candidate 1: Computers and Electronics in Agriculture (CEA)
- Publisher: Elsevier. Scope per Elsevier shop page: advances in the development and application of computer hardware, software, electronic instrumentation and control systems for solving problems in agriculture. — [Elsevier shop page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699)
- A secondary page states that applying existing technology to a particular crop for the first time does not count as an innovation for the journal; this matters for a "single-site, existing methods applied" study (secondary source, UNVERIFIED against the official guide). — [search snippet, shop/aggregator results](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699)
- A third-party aggregator lists "keywords in the manuscript" and "Graphical Abstracts / Highlights files (where applicable)" as submission items (secondary). — [wanweixueshu listing](https://wanweixueshu.com/sci/detail/54114)
- APC: one aggregator (CASRAI guide) cites USD 3,870 for CEA; not confirmed on the official page. — [CASRAI guide](https://casrai.org/guides/computers-and-electronics-in-agriculture)
- Indexing, quartile: UNVERIFIED (not retrieved).
- LaTeX/reference style/bst: UNVERIFIED this session. Background knowledge only (unverified): Elsevier journals accept the `elsarticle` class with `elsarticle-harv.bst`/`elsarticle-num.bst`; author-year (Harvard-type) is common for CEA.
- Abstract limit, keyword count, highlights count/length, graphical abstract size, figure rules, data/code and ethics statement: UNVERIFIED for CEA. Generic Elsevier evidence only: one other Elsevier guide says abstracts up to 250 words; keyword limits differ by journal (up to six in one guide, up to 10 in another); graphical abstract is submitted as a separate file. — [Elsevier Crop Protection guide](https://www.elsevier.com/journals/crop-protection/0261-2194/guide-for-authors); [Elsevier graphical abstract page](https://www.elsevier.com/authors/journal-authors/graphical-abstract)
- Simulated missingness / single-site: no explicit policy found. A 2026 Biosystems Engineering editorial (see candidate 8) indicates Elsevier agri-AI journals now stress open data/code, proper validation, novelty. For CEA, treat the real-data negative-result framing plus a clear methodological novelty (mask-aware scores, decision-cost layer) as necessary; UNVERIFIED.
- Fit: HIGH. Reason: exact scope match (sensors + ML + irrigation), but novelty bar and single-site limitation are risks.

#### Candidate 2: Smart Agricultural Technology (SAT)
- Publisher: Elsevier; fully open access. APC "up to USD 1800" per DOAJ, same figure on Elsevier's journal page per the search summary and researcher.life; a waiver policy exists (criteria not seen). — [DOAJ TOC](https://doaj.org/toc/2772-3755); [researcher.life](https://researcher.life/journal/smart-agricultural-technology/42384)
- Do not use the USD 3,870 figure for SAT (it belongs to CEA per the CASRAI listing). — [CASRAI guide](https://casrai.org/guides/computers-and-electronics-in-agriculture)
- Publishes IoT soil-moisture forecasting (Baldi et al. 2025). — [DOAJ article](https://doaj.org/article/70b3b4086a8347edaa4331ddba377474)
- Indexing page exists at Elsevier ("abstracting indexing") but contents not retrieved; Scopus/quartile UNVERIFIED. — [Elsevier indexing page](https://www.elsevier.com/journals/smart-agricultural-technology/2772-3755/abstracting-indexing)
- Format items (abstract, keywords, highlights, graphical abstract, template, bst, figure rules, data/ethics): UNVERIFIED; expect standard Elsevier conventions (see candidate 1).
- Simulated/single-site acceptance: UNVERIFIED.
- Fit: HIGH. Reason: topic and mid-cost OA, applied-technology scope accepts case studies better than CEA; confirm indexing status before committing.

#### Candidate 3: Agricultural Water Management (AWM)
- Publisher: Elsevier. Scope per a Cirad directory listing: water balance problems, exploitation and protection of water resources, flooding/erosion control etc.; data deposit is recommended and recommended repositories are listed. — [Cirad "Où publier" record](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3257)
- Abstract limit, keywords, highlights, template, APC, indexing: UNVERIFIED (search returned only other journals).
- Fit: MEDIUM. Reason: the irrigation decision-cost layer fits, but AWM generally expects agronomic/hydrological/water-saving evidence; a pure forecasting-UQ paper with simulated dropout may be seen as out of scope unless the cost layer is quantified in water/cost terms. (Inference.)

#### Candidate 4: IEEE Access
- Publisher: IEEE; gold open access. Double-column, single-spaced, required IEEE Access template; submission needs LaTeX or Word source plus PDF that match exactly; file size cap 40 MB. — [IEEE Access Submission Checklist](https://ieeeaccess.ieee.org/wp-content/uploads/2025/09/IEEE-Access-Submission-Checklist.pdf); [snippet summary](https://ieeeaccess.ieee.org/authors/preparing-your-article/)
- LaTeX template zip URL cited in results: https://ieeeaccess.ieee.org/wp-content/uploads/2025/08/ACCESS_latex_template_20240429.zip (seen as a link, not downloaded). Overleaf template: https://www.overleaf.com/latex/templates/ieee-access-latex-template/cdxrhtbjgszv
- APC paid after acceptance via CCC; APC waiver exists for authors in World Bank low-income countries (India is not low-income, so likely not applicable; inference). AI-generated text must be disclosed in the acknowledgements. Accepted papers go to Early Access within days. — [IEEE Access Post Acceptance Guide](https://ieeeaccess.ieee.org/authors/post-acceptance-guide/)
- APC amount: not seen. Abstract limit: the 150-250 words found was from IEEE Transactions templates, not confirmed for Access. Keywords (IEEE Index Terms), reference style (IEEE numeric, `IEEEtran.bst` by background knowledge), highlights/graphical abstract, data and ethics rules: UNVERIFIED.
- Fit: MEDIUM-HIGH. Reason: broad scope, accepts negative/application results if technically sound; weaker agricultural audience.

#### Candidate 5: Internet of Things (Elsevier, ISSN 2542-6605)
- Publisher: Elsevier; six issues per year; scope "IoT & Cyber Physical Human Systems"; special-issue proposals via Elsevier CSSI. — [Elsevier shop page](https://shop.elsevier.com/journals/internet-of-things/2542-6605)
- Guide-for-authors URL (not opened): https://www.elsevier.com/journals/internet-of-things/2542-6605/guide-for-authors (cited by [HAL archive record](https://aurehal.archives-ouvertes.fr/journal/read/id/142744)).
- APC, CiteScore, OA policy, abstract/keyword/highlight rules: UNVERIFIED (not returned).
- Fit: MEDIUM. Reason: IoT framing (dropout, edge decision layer) fits, but the journal favors systems/architecture contributions over statistical-method evaluation.

#### Candidate 6: Sensors (MDPI)
- Publisher: MDPI; open access. A Scribd copy of an (older) Sensors template says abstract is a single paragraph of about 200 words maximum and 3 to 10 keywords. Treat as secondary/dated. — [Scribd copy](https://www.scribd.com/document/693421032/Type-of-the-Paper)
- MDPI sister-journal pages show a Data Availability Statement is a back-matter item and a Word/LaTeX template is provided (Remote Sensing, Chemosensors, IoT). — [MDPI Remote Sensing instructions](https://www.mdpi.com/journal/remotesensing/instructions); [MDPI IoT instructions](https://www.mdpi.com/journal/iot/instructions)
- Official Sensors instructions: https://www.mdpi.com/journal/sensors/instructions (URL pattern; page not opened). APC, indexing, reference style (MDPI numeric, `mdpi.bst` by background knowledge): UNVERIFIED.
- Fit: MEDIUM-HIGH for acceptance probability, lower prestige. Reason: broad sensor scope with special issues on smart agriculture, quick turnaround; negative results acceptable if reported rigorously (inference).

#### Candidate 7: Transactions on Machine Learning Research (TMLR) (conformal-methods side)
- Mandatory LaTeX style: `tmlr.sty` and `tmlr.bst` (plus `tmlr.tex` shell); deviations may cause rejection without review; double-blind via OpenReview; PDF must be generated from the TMLR template; appendix allowed after references; arXiv preprints allowed (use the "preprint" option); an action editor is assigned within about a week. — [TMLR submission instructions](https://www.jmlr.org/tmlr/submissions.html); [TMLR author guide](https://jmlr.org/tmlr/author-guide.html)
- Overlap policy: the editorial policy permits overlap with non-archival venues; the index page says no overlap with previously published work. — [TMLR editorial policies](https://jmlr.org/tmlr/editorial-policies.html)
- Overleaf template: https://www.overleaf.com/latex/templates/tmlr-journal-submission/fcjxjtfqrsqb
- APC/fees: not seen (TMLR is background-knowledge free to authors; UNVERIFIED). Abstract limit, keywords: UNVERIFIED. Data/code: a code page exists at jmlr.csail.mit.edu/tmlr/code.html (not read).
- Fit: MEDIUM. Reason: review criteria (correctness, evidence supporting claims, not perceived novelty; background knowledge, UNVERIFIED) suit a well-documented negative-results study, but reviewers will require a genuine ML/conformal contribution beyond an agricultural case study.

#### Candidate 8: Precision Agriculture (Springer)
- Publisher: Springer. The 2024 PRAG template PDF states abstract "between 150 and 300 words maximum" and asks for 4 to 6 keywords for indexing. — [PRAG Template 2024](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/11119_PRAG%20Template_2024.pdf)
- Scope: innovative research on resource use efficiency, productivity, quality, profitability and sustainability of agricultural production. — [Springer journal page](https://www.springer.com/journal/11119)
- LaTeX template/bst (Springer Nature `sn-jnl` with `sn-basic.bst`/`sn-mathphys-*.bst` by background knowledge), APC (hybrid OA), data/ethics statements, indexing: UNVERIFIED. Springer journals generally list data availability, code availability and ethics declarations; mandatory status is journal-specific. — [example Springer journal guideline page](https://link.springer.com/journal/10618/submission-guidelines)
- Fit: MEDIUM. Reason: audience cares about decision value and field validation; a single-site 110-day real dataset is thin for this journal.

#### Alternates not in the main eight (briefly)
- IEEE Internet of Things Journal: overlength charge USD 175 per page beyond first eight published pages (mandatory page charges accepted on submission); hybrid OA APC listed at US$2,800 (2026) with an older figure of US$2,695 on the author page per CASRAI (conflicting, confirm at submission). Author guidelines PDF at https://ieee-iotj.org/wp-content/uploads/2025/04/IEEE-IoTJ-Author-Guidelines.pdf (not read). Fit: MEDIUM-LOW (novelty bar, networking focus). — [IoTJ Information for Authors](https://ieee-iotj.org/?p=18); [CASRAI IoTJ guide](https://casrai.org/guides/ieee-iot-journal)
- IEEE Sensors Journal: no information retrieved (UNVERIFIED). Fit: MEDIUM-LOW (sensor-hardware emphasis; background knowledge).
- Biosystems Engineering (IAgrE/Elsevier): optional OA cost listed as USD 2,750 (Cirad record, updated 21/03/2024; may be outdated). A 2026 editorial (vol. 263) on AI submissions emphasises open datasets and code, appropriate validation, meaningful novelty and relevance to scope. Fit: MEDIUM. — [Elsevier shop](https://shop.elsevier.com/journals/biosystems-engineering/1537-5110); [Cirad record](https://ou-publier.cirad.fr/en/node/3309); [Monash record of the editorial](https://research.monash.edu/en/publications/good-practices-of-artificial-intelligence-in-biosystems-engineeri/)
- Environmental Modelling & Software (Elsevier): scope covers environmental modelling and software; guide not retrieved. Fit: MEDIUM-LOW. Software-availability statement conventions in related publishers (GMD, AGU) require a code availability section; EM&S rule UNVERIFIED. — [Elsevier shop](https://shop.elsevier.com/journals/environmental-modelling-and-software/1364-8152)
- Hydrology and Earth System Sciences (Copernicus): article types are research article, opinion, education/communication; sister journal NHESS accepts `.tex` or `.docx`, requires latexdiff-marked revision, and APC agreement at submission. Abstract limit, template name, APC: UNVERIFIED. Fit: LOW (hydrological process science expected). — [HESS manuscript types](https://hydrology-and-earth-system-sciences.net/about/manuscript_types.html); [NHESS submission page](https://www.natural-hazards-and-earth-system-sciences.net/submission.html)
- Machine Learning (Springer, journal 10994) and JMLR: no journal-specific guideline retrieved for Machine Learning. JMLR: authors format their own articles, copyright stays with authors under CC-BY, official style file and guide at https://www.jmlr.org/author-info.html; no explicit fee statement found. Fit: LOW for both (methodological novelty bar high, agri case study insufficient). — [JMLR Information for Authors](https://www.jmlr.org/author-info.html)

Amrita-associated / India-commonly-used venues:
- No journal published by Amrita was found. Amrita authors in the search results publish agricultural IoT/ML in Springer conference series (e.g. a 2026 Springer CCIS chapter on IoT automated irrigation with ML, DOI 10.1007/978-3-032-16038-6_2, Coimbatore campus), Springer chapters (2022 "Adaptive IoT System for Precision Agriculture", Amritapuri), ICICICT 2017, and IEEE ICIRCA 2022. These are conference/chapter venues, not journals. — [Amrita publication page 1](https://www.amrita.edu/?p=653208); [page 2](https://www.amrita.edu/publication/adaptive-iot-system-for-precision-agriculture/); [page 3](https://www.amrita.edu/?p=59967); [page 4](https://amrita.edu/?p=517589)
- A related 2025 manuscript with an Amrita School of Computing (Chennai) co-author on IoT smart irrigation ML exists in an institutional repository (JGU); venue not confirmed. — [JGU repository PDF](https://pure.jgu.edu.in/id/eprint/9507/1/Exploring%20advanced%20learning%20capabilities%20in%20an%20Internet%20of%20Things%20%28IoT%29%20based%20smart%20plant%20irrigation%20system_25_05_14_16_48_37.pdf)

### Inferences
- Recommended order for submission: (1) Smart Agricultural Technology or CEA as primary, with SAT likelier to accept a single-site real-data study with negative results; (2) IEEE Access or Sensors (MDPI) as faster fallbacks; (3) TMLR if the paper is reframed around conformal methodology under dropout/drift with the real-data result as an honest negative finding; (4) AWM only if the decision-cost layer is expressed in water/cost terms.
- A single 110-day, two-farm dataset plus simulated dropout is the main weakness for every agri venue; wording should say "simulated missingness" and "single region" explicitly in abstract and limitations to meet likely reviewer/ethics expectations (no venue's explicit policy on this was verified).
- Because no ranking/quartile data were retrievable, venue choice should be checked against Scimago/JCR before committing.

### Gaps
- Guide-for-authors pages (CEA, SAT, AWM, Internet of Things, Biosystems Eng., EM&S, Sensors, IEEE Access/IoTJ/Sensors J., HESS, Machine Learning) could not be opened (hosts blocked); abstract limits, keyword counts, highlights, graphical abstract specs, figure rules, data/code/ethics statement wording, bst files, and indexing/quartiles remain UNVERIFIED for all except where cited above.
- Elsevier generic numbers (highlights 3-5 bullets of at most 85 characters, graphical abstract about 5x13 cm, `elsarticle` class) are background knowledge only; a search specifically for them returned no confirmation.
- APCs: only SAT (USD 1800, aggregator/DOAJ), CEA (USD 3,870, aggregator only), Biosystems Eng. (USD 2,750, Cirad 2024), IEEE IoTJ (US$2,800 / US$2,695 conflicting) have snippet-level support. None for IEEE Access, Sensors, AWM, Internet of Things, Precision Agriculture, TMLR.
- Journals' policies on simulated-missingness/single-site studies were not found anywhere.

## Which venues published the conformal-under-missing-data/drift references, and what is the citation metadata? (Vovk 2005; Lei 2018; Tibshirani 2019; Barber 2023; Gibbs and Candes 2021, 2024; Zaffran 2022, 2023; Angelopoulos 2023; Bhatnagar 2023; Romano 2019)

### Takeaway
All eleven references were located and their venues confirmed via search snippets; volume/page/DOI/arXiv items are listed below only where they appeared in results. The conformal-drift/missing-data literature sits in ML conferences (NeurIPS, ICML) and JMLR/Annals/JASA, so a methods-oriented venue for Paper 3 would be TMLR/JMLR-type, not agri journals.

### Cited Findings
- Vovk, Gammerman, Shafer, Algorithmic Learning in a Random World, Springer, 2005; DOI 10.1007/b106715; ISBN 978-0-387-00152-4 (print), 978-0-387-25061-8 (electronic); xiv/xvi + 324 pp. (catalogs differ slightly). A Second Edition exists (DOI 10.1007/978-3-031-06649-8, 2022; year not shown in snippet). — [Springer record](https://link.springer.com/book/10.1007/b106715); [second edition](https://link.springer.com/doi/10.1007/978-3-031-06649-8)
- Lei, G'Sell, Rinaldo, Tibshirani, Wasserman, "Distribution-Free Predictive Inference for Regression", JASA 113(523): 1094-1111, 2018 (IDEAS/RePEc record URL encodes v113 y2018 i523 p1094-1111); arXiv 1604.04173; DOI 10.1080/01621459.2017.1307116 appears only in a secondary newsletter record (treat as secondary-source). — [IDEAS/RePEc](https://ideas.repec.org/a/taf/jnlasa/v113y2018i523p1094-1111.html); [arXiv](https://arxiv.org/abs/1604.04173v2); [SUFE record](https://academicnewsletter.sufe.edu.cn/info/444171)
- Tibshirani, Foygel Barber, Candes, Ramdas, "Conformal Prediction Under Covariate Shift", NeurIPS 2019 (Advances in Neural Information Processing Systems 32); arXiv 1904.06019 (v3 July 2020). Page range and DOI: not seen. Author order differs between sources (NeurIPS/arXiv listing has Tibshirani first). — [arXiv](https://arxiv.org/abs/1904.06019); [NeurIPS proceedings](https://papers.nips.cc/paper/8522-conformal-prediction-under-covariate-shift)
- Barber, Candes, Ramdas, Tibshirani, "Conformal prediction beyond exchangeability", Annals of Statistics 51(2): 816-845, April 2023; DOI 10.1214/23-AOS2276; arXiv 2202.13415. — [Project Euclid / DOI](https://doi.org/10.1214/23-AOS2276); [arXiv](https://arxiv.org/html/2202.13415v5)
- Gibbs and Candes 2021, "Adaptive Conformal Inference Under Distribution Shift", NeurIPS 2021 (Advances in NeurIPS 34), arXiv 2106.00170 (v1 1 Jun 2021, v3 28 Oct 2021). Page range: not seen. — [NeurIPS proceedings](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html); [arXiv](https://arxiv.org/abs/2106.00170v3)
- Gibbs and Candes 2024, "Conformal Inference for Online Prediction with Arbitrary Distribution Shifts", JMLR 25(162): 1-36, 2024 (submitted 10/22, revised 5/24, published 5/24); arXiv 2208.08401 (v3 Oct 2023). DOI: not seen. — [JMLR page](https://www.jmlr.org/papers/v25/22-1218.html); [JMLR bib](https://jmlr.org/papers/v25/22-1218.bib)
- Zaffran, Dieuleveut, Feron, Goude, Josse, "Adaptive Conformal Predictions for Time Series", ICML 2022, PMLR 162: 25834-25866 (page numbers from a search summary of the PMLR page); arXiv 2202.07282; proposes AgACI; code on GitHub. — [PMLR](https://proceedings.mlr.press/v162/zaffran22a.html); [arXiv](https://arxiv.org/pdf/2202.07282)
- Zaffran, Dieuleveut, Josse, Romano, "Conformal Prediction with Missing Values", ICML 2023, PMLR 202: 40578-40604; arXiv 2306.02732; proposes missing data augmentation (CP-MDA), mask-conditional validity, evaluated on synthetic and critical-care data. — [PMLR](https://proceedings.mlr.press/v202/zaffran23a.html); [arXiv](https://arxiv.org/abs/2306.02732v1)
- Angelopoulos, Candes, Tibshirani, "Conformal PID Control for Time Series Prediction", NeurIPS 2023; arXiv 2307.16895; code github.com/aangelopoulos/conformal-time-series. Volume (NeurIPS 36 by background knowledge, UNVERIFIED) and pages: not seen. — [NeurIPS poster](https://neurips.cc/virtual/2023/poster/69896); [arXiv (ar5iv)](https://ar5iv.labs.arxiv.org/html/2307.16895)
- Bhatnagar, Wang, Xiong, Bai, "Improved Online Conformal Prediction via Strongly Adaptive Online Learning", ICML 2023, PMLR 202: 2337-2363; arXiv 2302.07869; method SAOCP. — [PMLR](https://proceedings.mlr.press/v202/bhatnagar23a.html); [arXiv](https://arxiv.org/abs/2302.07869)
- Romano, Patterson, Candes, "Conformalized Quantile Regression", NeurIPS 2019 (33rd NeurIPS), pp. 3543-3553 per the NeurIPS metadata snippet; arXiv 1905.03222 (submitted 8 May 2019). Volume (32 by background knowledge) and DOI: not seen. — [arXiv](https://arxiv.org/abs/1905.03222v1); [NeurIPS metadata](https://proceedings.neurips.cc/paper_files/paper/2019/file/5103c3584b063c431bd1268e9b5e76fb-Metadata.json)

### Inferences
- The snippet for Romano 2019 says "33rd Conference on NeurIPS" (the conference number) while the proceedings volume is 32; use "Advances in Neural Information Processing Systems 32" in BibTeX once confirmed.
- The paper cites "Tibshirani et al. 2019" consistent with the NeurIPS author order (Tibshirani, Foygel Barber, Candes, Ramdas).

### Gaps
- Page ranges for Gibbs and Candes 2021, Tibshirani 2019, Angelopoulos 2023 not seen; DOIs not seen for any NeurIPS/ICML/JMLR item (these proceedings generally have none; not verified). Mark these fields "unverified" in the .bib or leave them out.
- Page numbers for Zaffran 2022/2023, Bhatnagar 2023 and Romano 2019 are from search-engine summaries of official pages, not from the page text itself; re-check on PMLR/NeurIPS before final submission.

## EcoIrrigate dataset and the paper "From Rule-Based to Deep Learning: Multi-Task Sensor Calibration and Soil Moisture Forecasting for Precision Irrigation"

### Takeaway
The dataset is located (Mendeley Data, DOI 10.17632/8x4v7yy3ds.1, published 23 Feb 2026) but the companion paper itself was not found, so its authors, venue and DOI are unverified; licence not retrievable.

### Cited Findings
- Dataset title: "EcoIrrigate: Multi-Sensor Soil Moisture Monitoring Dataset from Kolkata, India (Jan-Apr 2025)", Mendeley Data, version 1, published 23 Feb 2026, DOI 10.17632/8x4v7yy3ds.1. Two experimental farms in Kolkata (22.57 N, 88.36 E), 110 days, readings every 15 minutes. Hardware: capacitive soil-moisture sensors, Arduino Mega 2560 with ESP8266 Wi-Fi, solar-powered nodes, data sent to ThingSpeak. — [Mendeley Data page (via search summary)](https://data.mendeley.com/datasets/8x4v7yy3ds/1)
- The listing says it supports reproducibility of an associated manuscript on multi-task deep learning for sensor calibration and soil-moisture forecasting, and points to GitHub repo `spyder0010/EcoIrrigate` (scheduling simulation script in `deep_learning_model/experiments`, plus `DATA_DICTIONARY.md`). — [Mendeley Data page (via search summary)](https://data.mendeley.com/datasets/8x4v7yy3ds/1)
- Exact-title searches for the paper returned only the dataset page; no abstract, authors or venue. — [search result](https://data.mendeley.com/datasets/8x4v7yy3ds/1)

### Inferences
- The paper is probably unpublished or under review as of the dataset deposit (Feb 2026); Paper 3 should cite the dataset DOI and describe the paper as "associated manuscript" until a DOI is found.
- Mendeley Data deposits are commonly CC BY 4.0 (background knowledge only); do not assume.

### Gaps
- Dataset authors, institution, licence, file list, and the companion paper's authors/venue/DOI: not retrievable (data.mendeley.com blocked to WebFetch; search summary did not include them). Action: open the Mendeley page and the GitHub README manually and copy the licence and citation string.
