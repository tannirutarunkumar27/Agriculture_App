# Journal venues and format requirements: Paper 1+2 (Kaggle audit / negative result) and Paper 5 (verifiable crop-recommendation explanations)

Evidence-quality warning, read first. In this session every publisher host that was tried failed to resolve (sciencedirect.com, elsevier.com, keaipublishing.com, jmlr.org, openreview.net, doaj.org: "outside the session's allowed network domains"). WebFetch was unusable, so nothing below was read from a Guide for Authors page. All "Cited Findings" are search-engine snippet summaries of those pages or of third-party mirrors, and are labelled [snippet] or [third-party]. Anything that could not be found is under Gaps, not guessed. No impact factors, quartiles or word limits are asserted unless a snippet gave them. The earlier report (Paper related work and venue format.md) was read and is built on, not repeated; where this session adds to or conflicts with it, that is stated. Hosts to allow for a verification pass: www.sciencedirect.com, www.elsevier.com, www.keaipublishing.com, jmlr.org / www.jmlr.org, openreview.net, doaj.org, link.springer.com / www.springer.com, www.acm.org / authors.acm.org, ieeeaccess.ieee.org, www.nature.com.

## Q1. Candidate venues and per-journal format facts for Paper 1+2 (audit and negative-result paper)

### Takeaway
Best fits are TMLR (rolling, correctness over novelty, official tmlr.sty/tmlr.bst now identified), PLOS ONE (explicitly welcomes negative, null and replication studies and does not judge novelty) and Artificial Intelligence in Agriculture (fully OA agri-AI journal with short-communication and technical-note types). Computers and Electronics in Agriculture is a poor fit because its scope text demands novelty and treats work on previously published data as preliminary. Most per-journal numeric limits (abstract words, highlight counts) could not be verified because publisher hosts were blocked.

### Cited Findings

Shared facts that apply to several candidates:
- Elsevier LaTeX class elsarticle provides `highlights` and `graphicalabstract` environments, keywords separated by `\sep`, and `authoryear` / `number` natbib options (e.g. `\documentclass[preprint,12pt,authoryear]{elsarticle}`); the names elsarticle-harv / elsarticle-num / model5 were NOT confirmed by the snippet (they appear only as file-name labels) [snippet] — [Overleaf Elsevier template](https://www.overleaf.com/latex/templates/elsevier-article-elsarticle-template/vdzfjgjbckgz); [CTAN elsarticle README](https://tug.ctan.org/macros/latex/contrib/elsarticle/README)
- Many Elsevier guides carry a "Declaration of generative AI in scientific writing" section; highlights and keyword limits vary per journal, e.g. up to six keywords in one guide and 3-10 in another (those are other journals, not the candidates) [snippet] — [Elsevier Geothermics guide](https://www.elsevier.com/journals/geothermics/0375-6505/guide-for-authors); [Elsevier J Liver Transplantation guide](https://www.elsevier.com/journals/journal-of-liver-transplantation/2666-9676/guide-for-authors)

Per-journal profiles (fields: publisher; indexing; scope fit; OA/APC; template; reference style; abstract; keywords; highlights; figures; data/code/ethics; negative results; fit):

1. Transactions on Machine Learning Research (TMLR)
   - Publisher/indexing: JMLR-affiliated, run on OpenReview; no Scopus/SCIE quartile verified (see Gaps).
   - Scope: original work on computational and mathematical principles of learning, "technical correctness over subjective significance"; acceptance question 1 is whether claims are "supported by accurate, convincing and clear evidence" [snippet] — [TMLR editorial policies](https://jmlr.org/tmlr/editorial-policies.html); [TMLR index](https://jmlr.org/tmlr/index.html)
   - Template: submissions must be PDFs from the official TMLR stylefile; Overleaf template states files are `tmlr.sty` and `tmlr.bst` (LaTeX2e), `tmlr.tex` as shell; changes to formatting may mean rejection without review; "preprint" option for arXiv posting [snippet] — [Overleaf TMLR template](https://www.overleaf.com/latex/templates/tmlr-journal-submission/fcjxjtfqrsqb); [TMLR submissions](https://www.jmlr.org/tmlr/submissions.html); [TMLR FAQ](https://jmlr.org/tmlr/faq.html). This resolves the earlier report's gap on the style-file name.
   - Reference style: ships its own `tmlr.bst` (the style is therefore whatever tmlr.bst produces; author-year in practice is recalled, not verified).
   - Length: appendix goes after references; more than 12 pages of main text waives the normal short review timeline [snippet] — [TMLR author guide](https://jmlr.org/tmlr/author-guide.html); [TMLR FAQ](https://jmlr.org/tmlr/faq.html)
   - Ethics: submissions should discuss potential negative societal impacts where applicable; rare rejection for ethics violations [snippet] — [TMLR Ethics Guidelines](https://jmlr.org/tmlr/ethics.html)
   - Reproducibility Certification exists among certifications automatically considered for accepted papers [snippet] — [TMLR editorial policies](https://www.jmlr.org/tmlr/editorial-policies.html)
   - Negative results: not stated explicitly in the snippets; correctness-over-significance criterion is the supporting evidence.
   - Fit: HIGH if the paper is framed as a general evaluation protocol (shuffled-knowledge control plus forensic test); MED otherwise (earlier report's conclusion stands).

2. PLOS ONE
   - Publisher: PLOS (OA). Indexing not verified.
   - Scope fit: article-types guidance tells editors "DO NOT consider novelty. PLOS ONE welcomes all well-conducted valid scientific research, including negative, null and replication studies"; criteria page says it considers work "independent of impact"; PLOS ran a "Positively Negative" collection on negative, null and inconclusive results [snippet] — [PLOS ONE article types](https://genweb.plos.org/rr/PLOS-ONE-Article-Types.pdf); [PLOS criteria for publication](https://journals.plos.org/plosone/s/criteria-for-publication); [Positively Negative collection](https://everyone.plos.org/?p=6466)
   - APC, template, reference style (PLOS uses Vancouver numeric, recalled), abstract/keyword limits, data availability (PLOS has a mandatory data policy, recalled): not retrieved.
   - Fit: HIGH on the negative-result criterion; MED on audience (general, not agri-AI).

3. Artificial Intelligence in Agriculture (AIA)
   - Publisher: KeAi (Elsevier distributes via ScienceDirect), ISSN 2589-7217, fully open access [snippet] — [Journal Metrics](https://www.journalmetrics.org/journal/artificial-intelligence-in-agriculture); [LetPub](https://letpub.com/journal-selector/journal/32080)
   - Scope/article types: original research, reviews, short communications, technical notes; AI theory and practice in agriculture, food and bio-system engineering [snippet] — [KeAi AIA guide (search listing)](https://www.keaipublishing.com/en/journals/artificial-intelligence-in-agriculture/guide-for-authors/)
   - Submission site editorialmanager.com/aia per a Chinese-language listing, to be verified [snippet] — [Cirad listing](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=6128)
   - APC: earlier report said USD 1,100 plus VAT from the KeAi OA page; LetPub lists USD 900, Journal Metrics calls its figure indicative. CONFLICT, unresolved — [KeAi OA page via earlier report](https://www.keaipublishing.com/en/journals/artificial-intelligence-in-agriculture/open-access/); [LetPub](https://letpub.com/journal-selector/journal/32080)
   - Metrics: sources agree on Q1 (SJR 1.75 in Resurchify for 2024; CiteScore snapshots conflict at 29.1 vs 23); do not quote a value — [Resurchify](https://www.resurchify.com/impact/details/21101042196); [LetPub](https://letpub.com/journal-selector/journal/32080)
   - Highlights, graphical abstract, abstract/keyword limits, template, reference style: not retrieved.
   - Negative results: no explicit statement found. Fit: HIGH (domain match, short-communication type, no novelty-only wording found).

4. Smart Agricultural Technology (SAT)
   - Publisher: Elsevier, ISSN 2772-3755, OA since 2021; APC USD 1,800 (Elsevier shop page); aggregators show Scopus, Web of Science and DOAJ indexing but no primary Scopus source was seen; no CiteScore found [snippet] — [Elsevier shop page](https://shop.elsevier.com/journals/smart-agricultural-technology/2772-3755); [DOAJ](https://doaj.org/toc/2772-3755); [Elsevier abstracting/indexing page](https://www.elsevier.com/journals/smart-agricultural-technology/2772-3755/abstracting-indexing)
   - Scope: smart systems combining advanced computing with electronic instrumentation or controls for agricultural planning and production [snippet] — [Cirad listing](https://ou-publier.cirad.fr/en/node/6307)
   - Template: elsarticle (generic Elsevier); highlights, abstract and keyword limits for this journal not retrieved (Elsevier journals typically require highlights as a separate file, per the earlier report, not verified for SAT).
   - Fit: MED-HIGH (domain match and OA; no negative-result language found).

5. Ecological Informatics
   - Publisher: Elsevier; DOAJ lists publication fees "up to 2200 USD" with a waiver policy (may be outdated) [snippet] — [DOAJ](https://doaj.org/toc/1878-0512)
   - Scope: "ecoinformatics, computational ecology and systems ecology" [snippet] — [Cirad listing](https://ou-publier.cirad.fr/en/node/4557)
   - Guide for Authors content (highlights, graphical abstract, limits): not retrieved; a third-party guide says to check the live guide [snippet] — [Manusights](https://manusights.com/blog/ecological-informatics-submission-guide)
   - Fit: MED (benchmark-audit and leakage themes echo ecological-ML critique, e.g. Stock et al. in the earlier report, but crop recommendation is off the ecology core).

6. Scientific Reports
   - Publisher: Springer Nature (Nature Portfolio), OA. Official page: no strict word or page limits in most cases; abstract unstructured; up to 6 keywords; Data availability statement mandatory; LaTeX submission template on Overleaf [snippet] — [Nature SciRep guidelines](https://www.nature.com/srep/publish/guidelines); [SciRep for authors](https://www.nature.com/srep/publish). A 200-word abstract limit appears only in a third-party blog ([Manusights](https://manusights.com/blog/scientific-reports-formatting-requirements)) and is unverified.
   - APC: not retrieved. Negative results: not stated in snippets.
   - Fit: MED (earlier report notes the main-text limit conflicts across captures).

7. Expert Systems with Applications (ESWA)
   - Publisher: Elsevier. Reference style APA (author-year) per the Overleaf ESWA template, which loads elsarticle with `model5-names` and `apalike` — the template itself notes these two settings do not obviously match; abstract "about 250 words" appears only in a third-party template page; a third-party page says Highlights, CRediT and a data availability statement are expected, unconfirmed against the official guide [snippet] — [Overleaf ESWA template](https://www.overleaf.com/latex/templates/eswa-journal-article-template/xryvqrgpxdvx); [SciSpace ESWA](https://scispace.com/templates/elsevier-expert-systems-with-applications-template-20rrumpe72t20l9)
   - Scope/novelty/negative results: not retrieved. Fit: LOW-MED for Paper 1+2 (application journal, a benchmark audit with a null result is not its typical content; this is an inference).

8. India / Amrita-associated: Springer Cluster Computing, Concurrency and Computation: Practice and Experience (Wiley), Sādhanā (Springer, Indian Academy of Sciences), IEEE Access
   - Earlier report: Amrita-listed crop papers sit in J. Phys. Conf. Ser., Springer book chapters, Concurrency and Computation 34(5) e6695, IEEE ICOEI/ICSES, and Cluster Computing (Amrita affiliation of that last one unverified). No Amrita-specific submission guidance exists and none was found.
   - Sādhanā: multidisciplinary engineering journal, median 36 days to first decision per the Springer page [snippet] — [Springer Sādhanā](https://www.springer.com/journal/12046); [Springer-hosted author information PDF (dated)](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/367298_173709708_12046-Information-Authors_updated_25th%20May.pdf)
   - IEEE Access: keywords minimum 3, maximum 10; double-column IEEE Access template in Word or LaTeX plus matching PDF; short biographies required for all authors; use of AI-generated text must be disclosed in the acknowledgements section [snippet] — [IEEE Access submission guidelines](https://ieeeaccess.ieee.org/authors/submission-guidelines/); [IEEE Access checklist](https://ieeeaccess.ieee.org/wp-content/uploads/2025/09/IEEE-Access-Submission-Checklist.pdf); [IEEE Access post-acceptance guide](https://ieeeaccess.ieee.org/authors/post-acceptance-guide/). APC conflict: USD 2,160 (third-party Manusights, citing an Oct 2026 check) vs USD 2,075 (IEEE OA FAQ, undated); discounts exist for low and lower-middle-income countries (25-50%, full waiver for low-income) — [Manusights](https://manusights.com/blog/ieee-access-apc-open-access); [IEEE OA FAQ](https://open.ieee.org/about/faqs/); [IEEE LMIC discount](https://open.ieee.org/for-authors/ieee-low-and-lower-middle-income-country-open-access-discount-program/). IEEE Access abstract limit: not found (150-250 words is unverified). Older IEEE Access template text says the abstract is one paragraph without equations or tables.
   - Fit: Cluster Computing / Concurrency and Computation / IEEE Access LOW-MED (engineering-system audience, conventional accuracy-on-split papers, weak fit for a negative result); Sādhanā LOW-MED (India-commonly-used, scope text only).

9. Computers and Electronics in Agriculture (CEA): do not use as primary
   - Scope text: reviewers weigh novelty heavily; applying existing technology to a crop for the first time does not count as innovation; early ML prototyping is treated as preliminary and authors are told to build a more rigorous controlled dataset first [snippet] — [Elsevier shop page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699); [CASRAI CEA guide](https://casrai.org/guides/computers-and-electronics-in-agriculture)
   - Metrics conflict: 10.3 (CASRAI, Q1), 8.9 and 7.7 (other listings), unreliable — [CASRAI CEA guide](https://casrai.org/guides/computers-and-electronics-in-agriculture)
   - CTAN lists a dedicated CEA LaTeX package ("Produce papers for Computers and Electronics in Agriculture"), age unknown [snippet] — [CTAN cea entry](https://ctan.csail.mit.edu/obsolete/help/Catalogue/entries/cea.html); it sits under "obsolete", so use the current Elsevier elsarticle template instead.
   - Fit: LOW for Paper 1+2.

### Inferences
- Ranking for Paper 1+2: TMLR (if generalised protocol framing) > AIA > PLOS ONE (for negative-result safety) > SAT > Ecological Informatics > Scientific Reports > ESWA > IEEE Access / Cluster Computing / Sādhanā > CEA. This extends the earlier report's TMLR-first, AIA-second order; PLOS ONE is added because it is the only candidate with explicit negative-result and no-novelty language found.
- Write one neutral natbib/BibTeX manuscript and re-skin: tmlr.sty/tmlr.bst for TMLR, elsarticle (authoryear for ESWA/Ecological Informatics-style author-year journals) for Elsevier titles, IEEE Access template for IEEE Access.
- If the paper must be Amrita-affiliated and visible to Indian evaluators, AIA or SAT carry more domain credibility than IEEE Access or conference-proceedings venues; this is judgement, not sourced.

### Gaps
- No Guide for Authors page could be opened for any journal; abstract word limits, keyword counts, highlight counts, graphical-abstract rules and figure rules for AIA, SAT, Ecological Informatics, ESWA, CEA, PLOS ONE are unverified.
- No verified Scopus/SCIE quartile for any venue; only conflicting aggregator values.
- AIA APC unresolved (USD 1,100 vs 900); IEEE Access APC unresolved (2,075 vs 2,160); TMLR APC (reported as no fee in recalled background) not confirmed; PLOS ONE and Scientific Reports APCs not retrieved.
- TMLR's generative-AI policy was not returned by the search (searched twice).
- No Amrita-specific submission guidance or institutionally preferred venue list found; "Amrita-associated" venues here are inferred from author listings in the earlier report.

## Q2. Candidate venues and per-journal format facts for Paper 5 (verifiable explanations; user study not yet run)

### Takeaway
Paper 5 is an XAI/human-facing paper, so ACM TiiS (user-study journal) and Information Fusion / Knowledge-Based Systems / ESWA / Neural Computing and Applications (where crop-recommendation XAI papers already appear) are the natural targets. TiiS and any human-subjects journal will expect the user study to be done and ethics-reviewed; without it, the computational-verification contribution fits better in Elsevier/Springer applied-AI journals or AIA. The ACM, IEEE and Springer pages themselves were mostly unreadable; ACM TiiS specifics are thin.

### Cited Findings

1. ACM Transactions on Interactive Intelligent Systems (TiiS)
   - Publisher: ACM. Scopus/SCIE quartile not verified.
   - Template: ACM general journal guidance says submit in single-column manuscript format for review, `\documentclass[manuscript]{acmart}` [snippet] — [ACM submitting articles to journals](https://www.acm.org/publications/authors/submissions). A mirror of a 2016 TiiS author page just says "use ACM Transactions format" and is outdated — [2016 TiiS mirror](https://media.contaction.li/tiis-2016/for-authors.html).
   - Scope/links: IUI conference papers are invited to submit extended versions to TiiS (2025 announcement); IUI scope includes XAI methods, mixed-methods evaluation, trust and reliance, and expects "rigorous evidence ... (e.g., user study, system evaluation, computational analysis)" [snippet] — [IUI 2026 CFP](https://iui.acm.org/2026/call-for-papers/); [IUI 2027 CFP](https://iui.acm.org/2027/?p=244208). IUI 2026 cycle closed (notification 12 Dec 2025, camera-ready 23 Jan 2026).
   - Ethics analogue (conference, not TiiS): ACM DIS 2026 states that human-subjects research must go through the ethics review applicable to the authors' environment and asks not to reveal too much detail about study locations — [DIS 2026 papers](https://dis.acm.org/2026/papers/)
   - Reference style (ACM-Reference-Format.bst, recalled), abstract limit, keyword/CCS concept requirements, highlights, APC (ACM is moving to OA with APCs; not checked), data/code statements: not retrieved.
   - Fit: HIGH on topic, conditional on completing the user study (see Q5).

2. Information Fusion (Elsevier)
   - Scope: multi-sensor fusion, fusion under imperfect data, fusion applications; no explainability mention in the snippet [snippet] — [Elsevier shop page](https://shop.elsevier.com/journals/information-fusion/1566-2535). A secondary copy of its guide (host not clearly identified in the snippet list) says Highlights are required: 3-5 bullets, max 85 characters including spaces, as a separate editable file; article types original papers, letters, occasional invited reviews — treat as unverified.
   - Related: Shwartz-Ziv and Armon, Information Fusion 81 (earlier report), shows tabular-ML content is published there.
   - Fit: LOW-MED (fusion framing needed; Paper 5's fit is a stretch unless explanations are framed as fusing multiple attribution signals; this is an inference).

3. Knowledge-Based Systems (Elsevier)
   - Scope: "knowledge-based and other artificial intelligence techniques-based systems, with applications in business, government, education, engineering and healthcare" [snippet] — [Elsevier shop page](https://shop.elsevier.com/journals/knowledge-based-systems/0950-7051). Guide for Authors figures not retrieved. A third-party blog says hybrid OA — unverified.
   - Fit: MED.

4. Expert Systems with Applications (Elsevier): same snippet-level facts as in Q1 item 7 (APA author-year; template with model5-names plus apalike; about 250-word abstract per third-party page; highlights per third-party page) — [Overleaf ESWA template](https://www.overleaf.com/latex/templates/eswa-journal-article-template/xryvqrgpxdvx). Fit: MED-HIGH for an application-oriented XAI method paper (inference; scope text not read).

5. Neural Computing and Applications (Springer) and Human-Centric Intelligent Systems (Springer)
   - Crop-recommendation XAI papers appear in NCA (Shams et al. 36(11); Akkem et al. 36(32)) and HCIS (Prity et al. 4(4)) per the earlier report; closest prior art for Paper 5 (LIME, SHAP, ELI5, counterfactuals: AgroXAI, IEEE BigData 2024, arXiv 2412.16196) is in the same literature. NCA guideline page was not returned by search.
   - Springer Nature policy (earlier report): data availability statement mandatory, LLM use documented in Methods, no AI-generated images — [Springer AI policy](https://www.springer.com/de/editorial-policies/artificial-intelligence--ai-/25428500); [Springer Nature data policy](https://www.springernature.com/gp/authors/research-data-policy)
   - Template: Springer Nature sn-jnl.cls with options such as sn-mathphys-ay, and sn-basic / numeric variants (earlier report cites Overleaf; recalled for NCA specifically) — [Springer Nature Overleaf template](https://www.overleaf.com/latex/templates/springer-nature-latex-template/myxmhdsbzkyd)
   - Fit: MED-HIGH (NCA, topical precedent); MED (HCIS).

6. Artificial Intelligence in Agriculture, Smart Agricultural Technology, Computers and Electronics in Agriculture: facts as in Q1 items 3, 4, 9. For Paper 5, CEA is more plausible than for Paper 1+2 only if the paper presents a concrete new verifiable-explanation method evaluated on real crop data (novelty bar still applies). Fit: AIA MED-HIGH, SAT MED, CEA LOW-MED.

7. IEEE Access: facts as Q1 item 8. Fit: MED (accepts broad engineering ML work; weaker prestige for an XAI paper; no user-study ethics wording seen).

8. TMLR: fits the computational-faithfulness half only (exact vs sampling Shapley, deletion/insertion metrics, tamper detection), and its ethics guidance concerns societal impacts [snippet] — [TMLR Ethics Guidelines](https://jmlr.org/tmlr/ethics.html). Fit: LOW-MED unless the paper is generalised beyond crops.

### Inferences
- Ranking for Paper 5 (now, user study not run): AIA ~ ESWA ~ NCA > SAT > KBS > IEEE Access > Information Fusion > TMLR; ranking after the user study is completed: ACM TiiS moves to the top for the human-centred half, with ESWA/NCA/KBS as fallbacks.
- Option: split Paper 5 into a computational paper (verification, tamper detection) for an applied-AI journal now, and a user-study paper for TiiS later; sourced only by the TiiS/IUI scope above and a judgement call, not a journal rule.
- Because the TiiS submission format (acmart `manuscript`) is a different class from elsarticle, keep the content in neutral LaTeX with BibTeX and decide the class last.

### Gaps
- TiiS author guidelines (abstract limit, CCS concepts, ACM reference style, current APC/OA model, ethics wording) not retrieved.
- Information Fusion highlight rule and abstract limit are from a secondary copy only; KBS, ESWA, NCA, HCIS official guide numbers not retrieved.
- No Amrita-specific XAI venue guidance found (earlier report also found no Amrita XAI papers).

## Q3. Which venues explicitly welcome negative results, benchmark audits and reproducibility studies?

### Takeaway
Only PLOS ONE gave explicit, quotable negative/null/replication language. TMLR supports it indirectly (correctness over significance; Reproducibility Certification). No agricultural-AI or XAI Elsevier journal in this search was seen to welcome negative results. The earlier report's NeurIPS Evaluations and Datasets track (negative results and evaluation audits, 2026 deadlines passed, 2027 unconfirmed) remains the clearest conference option.

### Cited Findings
- PLOS ONE: "welcomes all well-conducted valid scientific research, including negative, null and replication studies"; novelty not considered — [PLOS ONE article types](https://genweb.plos.org/rr/PLOS-ONE-Article-Types.pdf); [PLOS criteria](https://journals.plos.org/plosone/s/criteria-for-publication)
- TMLR: scope emphasises technical correctness over subjective significance; Reproducibility Certification offered; a fragment refers to work re-implementing an already-reproduced idea but context was not returned — [TMLR editorial policies](https://jmlr.org/tmlr/editorial-policies.html)
- CEA: novelty weighted heavily; previously published datasets and prototypes treated as preliminary (negative for this purpose) — [Elsevier shop page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699)
- A 2024 ML position paper argues negative results (including replication studies) are under-published and notes specialised negative-results journals exist in ecology and pharmacy but names no ML equivalent — [Position: Embracing Negative Results in Machine Learning](https://arxiv.org/html/2406.03980v1)
- A Precision Agriculture paper says data-driven crop-yield modelling is "flooded" with problematic studies and that validation choices strongly affect results, supporting the audit framing in an agri venue — [Springer Precision Agriculture](https://link.springer.com/10.1007/s11119-024-10212-2)
- A 2023 CABI Agriculture and Bioscience commentary says reproducibility problems in agriculture are unappreciated and underreported — [DOAJ record](https://doaj.org/article/c9ab0795491d416fba11d3e8871966f2)
- Search for an agri-ML journal that explicitly accepts negative or replication results returned none — [search summary, no single URL]

### Inferences
- Frame the abstract as "audit and replication with controls" rather than "negative result" in Elsevier agri-journals, and use the explicit phrase "negative result" for PLOS ONE and TMLR.
- The Precision Agriculture critique and the CABI commentary are citable motivation, and Precision Agriculture itself (earlier report: template with 4-6 keywords, impact statement; OA fee conflict) may be a viable extra target; its scope for negative results was not checked.

### Gaps
- No explicit negative-result wording found for AIA, SAT, Ecological Informatics, ESWA, KBS, Information Fusion, NCA, IEEE Access, Scientific Reports, or ACM TiiS.
- Journal-level replication-article types (ReScience C, DMLR) could not be verified; the search did not return their policies.

## Q4. Which require highlights, graphical abstract, declaration of AI use, data availability statement?

### Takeaway
Elsevier journals are the likeliest to require highlights, a graphical abstract (optional in most), a generative-AI declaration, and a data availability statement, but the per-journal confirmations were not obtainable. IEEE Access requires AI-text disclosure in acknowledgements; Scientific Reports and Springer Nature require a data availability statement.

### Cited Findings
- Elsevier generative-AI declaration section present in several Elsevier guides (not the candidate journals) — [Geothermics guide](https://www.elsevier.com/journals/geothermics/0375-6505/guide-for-authors); [J Liver Transplantation guide](https://www.elsevier.com/journals/journal-of-liver-transplantation/2666-9676/guide-for-authors). Elsevier policy (earlier report): statement above the references, authors verify AI-generated references — [Elsevier AI policy](https://www.elsevier.com/en-gb/about/policies-and-standards/the-use-of-generative-ai-and-ai-assisted-technologies-in-writing-for-elsevier)
- elsarticle supports `highlights` and `graphicalabstract` environments — [Overleaf Elsevier template](https://www.overleaf.com/latex/templates/elsevier-article-elsarticle-template/vdzfjgjbckgz)
- Information Fusion: highlights 3-5 bullets, 85 characters, separate file (secondary copy, unverified) — see Q2
- ESWA: highlights, CRediT, data availability statement expected (third-party page, unconfirmed) — [SciSpace ESWA](https://scispace.com/templates/elsevier-expert-systems-with-applications-template-20rrumpe72t20l9)
- Scientific Reports: data availability statement mandatory; abstract unstructured; up to 6 keywords — [Nature SciRep guidelines](https://www.nature.com/srep/publish/guidelines)
- IEEE Access: AI-generated text disclosure in acknowledgements; 3-10 keywords; bios for all authors — [IEEE Access post-acceptance guide](https://ieeeaccess.ieee.org/authors/post-acceptance-guide/); [IEEE Access submission guidelines](https://ieeeaccess.ieee.org/authors/submission-guidelines/)
- Springer Nature: AI/LLM use documented in Methods, no AI-generated images, data availability mandatory — [Springer AI policy](https://www.springer.com/de/editorial-policies/artificial-intelligence--ai-/25428500); [Springer Nature data policy](https://www.springernature.com/gp/authors/research-data-policy)
- TMLR: no data-availability or AI statement requirement found; ethics/broader-impact discussion expected where applicable — [TMLR Ethics Guidelines](https://jmlr.org/tmlr/ethics.html)

### Inferences
- Prepare a reusable declarations block (data availability pointing to the repository plus Kaggle source, code availability with commit hash, generative-AI statement, CRediT, competing interests, funding, ethics) and a highlights file of 3-5 bullets under 85 characters each; this satisfies the strictest pattern seen and is cheap to drop.
- The AI-use disclosure should cover both writing assistance and the agent-assisted analysis, per Elsevier's note that AI used in the research process belongs in Methods (earlier report).

### Gaps
- Official highlights/graphical-abstract/AI-statement requirements for AIA, SAT, CEA, Ecological Informatics, KBS, ESWA, Information Fusion, TiiS, NCA could not be read.
- KeAi's AI-use policy (as distinct from Elsevier's) not retrieved.

## Q5. User-study and ethics requirements relevant to Paper 5

### Takeaway
No journal in the candidate set was verified to state a human-subjects requirement for explanation user studies; the one sourced analogue is ACM DIS requiring local ethics review. In practice (inference), ACM TiiS, Elsevier XAI journals and Springer NCA will expect IRB/ethics approval or an exemption statement and informed consent for any user study, so the study should not be run without institutional ethics clearance first.

### Cited Findings
- ACM DIS 2026 requires human-subjects research to go through the ethics review applicable in the authors' environment and asks authors not to over-describe study sites in anonymised submissions — [DIS 2026 papers](https://dis.acm.org/2026/papers/)
- IUI (the venue feeding TiiS) expects rigorous evidence such as user studies for XAI contributions and lists mixed-methods evaluation and trust/reliance in scope — [IUI 2026 CFP](https://iui.acm.org/2026/call-for-papers/); [IUI 2027 CFP](https://iui.acm.org/2027/?p=244208)
- A survey of user studies for model explanations exists for positioning the study design — [Towards Human-centered Explainable AI: A Survey of User Studies for Model Explanations](https://arxiv.org/pdf/2210.11584)
- TMLR asks for discussion of potential negative societal impacts where applicable — [TMLR Ethics Guidelines](https://jmlr.org/tmlr/ethics.html)
- Earlier report: Paper 1+2 needs only a "public tabular data, no human or animal subjects" ethics statement; Paper 5 does not have this luxury once a user study is run.

### Inferences
- Pre-register or at minimum document the user-study protocol (sample, tasks, consent, data handling) in the existing toolkit and obtain an ethics/IRB determination from the authors' institution before running it; farmers or extension workers as participants may need language, consent and compensation provisions.
- Until the study is run, state explicitly in the paper that the user study is a protocol/toolkit contribution (as in the project's status) so that reviewers at TiiS or similar do not read it as an unfulfilled claim; this is a judgement call, not a sourced rule.

### Gaps
- No journal-specific human-subjects policy text found for TiiS, Information Fusion, KBS, ESWA, NCA, AIA, SAT or CEA; Elsevier's general human-subjects/informed-consent language was not retrieved.
- No source found on whether crowd-sourced or student-proxy participants are acceptable for crop-recommendation explanation studies.
