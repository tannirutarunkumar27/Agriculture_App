# Paper 6 venues and format requirements: federated learning + differential privacy for district-level crop-yield forecasting on Indian DES/UPAg data (as of 2026-12-05)

**Reliability note (read first).** Every WebFetch to publisher, journal, arXiv, OpenReview, Crossref and Scimago hosts failed with "getaddrinfo ENOTFOUND" (www.sciencedirect.com, www.elsevier.com, www.keaipublishing.com, jmlr.org, arxiv.org, openreview.net, api.crossref.org, proceedings.mlr.press, www.scimagojr.com are outside this session's allowed network list; they would have to be allowed to verify anything below at page level). All findings therefore rest on WebSearch result summaries/snippets, never on a full page read. Statements from my own background knowledge are labelled "(background, unverified)". No impact factors or quartiles are given: no official or reliable figure was returned for any of these journals, so all are "unverified". Two earlier notes in this repo (`Paper related work and venue format/venues_and_formats.md` and `Paper novelty and published benchmarks/paper_6_federated_dp.md`) hold overlapping snippet-level evidence; I cite them as "repo note" where I reuse them, and they carry the same snippet-level caveat.

---

## Q1. Which venues publish privacy/federated-learning work with an applied agriculture dataset, accept modest or negative results, and what are their exact formats?

### Takeaway
Best fit for a rigorous, honestly-modest DP + FL + official-statistics paper: **TMLR** (explicitly "correctness not significance"), **Journal of Privacy and Confidentiality (JPC)** (privacy-specific, diamond open access, 300-word abstract; but check its current status), then the applied-agriculture trio **Artificial Intelligence in Agriculture (KeAi)**, **Smart Agricultural Technology (Elsevier)** and **Computers and Electronics in Agriculture (CEA)**, where precedent exists for simulated cross-silo FL on public data (Durrant et al. in CEA per repo note). Elsevier journals' abstract limits, keyword counts, highlights and data policies could not be read from official pages for any of the Elsevier titles in this session; they are marked unverified and must be checked against each Guide for Authors before formatting.

### Cited Findings

#### Cross-cutting facts that apply to several candidates
- Elsevier journals generally list Highlights, Abstract, Keywords, Graphical Abstract and Artwork as separate Guide-for-Authors items; abstract limits vary by Elsevier journal (examples seen: max 250 words; max 150 words) and keyword counts vary (examples: 3-6; 3-10), so no Elsevier number can be assumed for a specific title — [search summary of other Elsevier guides (Borsa Istanbul Review, Ampersand)](https://www.elsevier.com/journals/borsa-istanbul-review/2214-8450/guide-for-authors)
- Elsevier journals use the `elsarticle` class (CTAN) with three bundled bibliography variants: `elsarticle-num.bst` (numbered), `elsarticle-harv.bst` (author-year, natbib) and `elsarticle-num-names.bst`; per-journal choice of style not confirmed for any title below — repo note `venues_and_formats.md` lines ~116-119 (CTAN, snippet level)
- Elsevier guides of other journals ask for competing-interests declaration, CRediT author contributions, data availability section, and a generative-AI statement before the references; applicability to each candidate unconfirmed — repo note `venues_and_formats.md` (lines ~140-152), sourced to [Elsevier guide examples](https://www.elsevier.com/journals/alexandria-engineering-journal/1110-0168/guide-for-authors)
- Precedent for real-data-but-simulated-federation studies in agriculture venues (all via repo note, snippet level): Durrant et al., cross-silo FL for soybean yield with silos formed by US state and DP at participant level (arXiv 2104.07468; CEA 2022 per search summary) — [arXiv](https://arxiv.org/pdf/2104.07468); Li et al., pruning-based FL for yield forecasting (arXiv 2304.09876; Expert Systems with Applications 2023 per repo note) — [arXiv](https://arxiv.org/pdf/2304.09876v1.pdf); Cowlishaw et al., Scientific Reports 15, 10454 (2025), DOI 10.1038/s41598-025-94244-2 (aggregation level in FL on Sentinel-2 crop-type data) — repo note `paper_6_federated_dp.md` line 15. None of the journal pages I could reach states an explicit policy on "real data but simulated (non-deployed) federation"; the precedents are the only evidence.

#### 1. Transactions on Machine Learning Research (TMLR)
- Publisher/host: TMLR (JMLR family), submissions via OpenReview; review is double-blind and evaluates anonymity, scope and completeness first — [TMLR editorial policies and author guide (search summary)](https://jmlr.org/tmlr/editorial-policies.html), [author guide](https://jmlr.org/tmlr/author-guide.html)
- Acceptance criteria: (1) are claims supported by strong, clear evidence, (2) would some part of the TMLR audience care. "Papers should be accepted if they meet the criteria, even if the contribution or significance of the work is modest"; a claim/evidence gap can be fixed by more experiments or by reducing claims — [TMLR acceptance criteria (search summary)](https://www.jmlr.org/tmlr/acceptance-criteria.html). This is the strongest explicit statement found anywhere that modest and negative results are acceptable.
- Template: submissions must be PDFs produced with the TMLR LaTeX style file and template; alterations to font/layout may cause rejection without review; appendices may follow the references in the same PDF; for arXiv use the style file's "preprint" option — [TMLR submissions page and FAQ (search summary)](https://www.jmlr.org/tmlr/submissions.html), [FAQ](https://jmlr.org/tmlr/faq.html). Exact style-file name (`tmlr.sty`) and bundled BibTeX style: (background, unverified).
- Length: over 12 pages of main text is allowed but the normal short review timeline is not guaranteed; appendix after references does not count — repo note `venues_and_formats.md`, sourced to [TMLR FAQ](https://jmlr.org/tmlr/faq.html)
- Rolling submissions, no deadlines; target decision about 9 weeks (not guaranteed) — repo note, same source.
- Abstract word limit, keyword count, highlights/graphical abstract, figure rules, data/code and ethics statement requirements: not found. APC/fees: none found (background: TMLR is free to authors, unverified). Indexing, quartile, impact factor: unverified (new journal).
- Fit: **HIGH** for the honest-negative-results framing; condition: the ML/methodological contribution (one-shot DP release of sufficient statistics, RDP accounting, private quantile clipping, canary audit) must be foregrounded, and agriculture justified as a use case rather than the sole contribution.

#### 2. Journal of Privacy and Confidentiality (JPC)
- Publisher: Labor Dynamics Institute / Cornell hosting of the journal site (journalprivacyconfidentiality.org) — publisher name not confirmed in the results; treat as unverified.
- Open access: diamond open access with no author fees according to DOAJ and a University of Melbourne listing (third-party), but "no explicit 'no APC' statement on the journal's own website" was found — [DOAJ](https://doaj.org/toc/2575-8527), [JPC policies](https://journalprivacyconfidentiality.org/index.php/jpc/policies)
- Format (from the journal's submissions page as summarised by search): single PDF plus ZIP of complete LaTeX source (no later than first revision); LaTeX strongly preferred, Word accepted; use the journal class `jpc.cls` (GitHub and Overleaf); 11 pt serif, single spacing, single column; abstract 300 words or fewer; ORCID IDs in metadata — [JPC submissions page](https://journalprivacyconfidentiality.org/index.php/jpc/about/submissions). Keyword count, reference style/.bst, highlights, figure rules, data/ethics wording: not returned.
- Status warning: a JPC item titled "The Future of the Journal of Privacy and Confidentiality" appears on the journal site (article/view/708); I could not read it. Confirm the journal is currently accepting submissions before investing in formatting — [JPC article 708](https://journalprivacyconfidentiality.org/index.php/jpc/article/view/708)
- Fit: **MEDIUM-HIGH** (DP/auditing audience, technically literate about RDP and canary audits; agriculture is unusual but the empirical-honesty angle suits it); risk: status uncertainty, and a DP-theory audience may expect a stronger privacy result than a one-shot linear-statistics release.

#### 3. Artificial Intelligence in Agriculture (AIA)
- Publisher: KeAi (the Chinese-led open-access imprint associated with Elsevier); ISSN 2589-7217; open access; publishes original research, reviews and perspectives on AI in agriculture, food and biosystem engineering — [CIRAD listing](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=6128)
- Article types: original research, review articles, short communications, technical notes — [KeAi guide (search summary, repo note)](https://www.keaipublishing.com/cn/journals/artificial-intelligence-in-agriculture/guide-for-authors/)
- APC: USD 1,100 plus VAT per repo note, sourced to [KeAi open-access page](https://www.keaipublishing.com/en/journals/artificial-intelligence-in-agriculture/open-access/); I could not re-confirm in this session. Cited CiteScore 2021 = 9.4 (repo note; a 2021 figure, stale; no current quartile verified).
- Other KeAi journals' guides carry Highlights, Abstract and data-availability and generative-AI declaration sections (examples: AI in Food, AgriFood Systems) — [KeAi AI in Food guide](https://www.keaipublishing.com/en/journals/ai-in-food/guide-for-authors/); AIA's own abstract limit, keyword count, highlights, graphical abstract, template and .bst were NOT found.
- Fit: **HIGH** for scope (AI in agriculture, open access, application-centric); negative-result acceptance not stated.

#### 4. Smart Agricultural Technology (SAT)
- Publisher: Elsevier; fully open access (CC BY, CC BY-NC-ND or CC BY-NC licences listed); APC USD 1,800 on the Elsevier journal page — [Elsevier shop page / search summary](https://shop.elsevier.com/journals/smart-agricultural-technology/2772-3755), [DOAJ](https://doaj.org/toc/2772-3755). Confirm current APC at the Guide for Authors.
- Indexing: an Elsevier "abstracting indexing" page exists but its content was not read — [Elsevier indexing page](https://www.elsevier.com/journals/smart-agricultural-technology/2772-3755/abstracting-indexing); Scopus/SCIE quartile: unverified.
- Guide for Authors URL (not opened): https://www.sciencedirect.com/journal/smart-agricultural-technology/publish/guide-for-authors (listed by CIRAD). Abstract limit, keywords, highlights, graphical abstract, reference style: unverified (Elsevier defaults likely, see cross-cutting facts).
- Amrita association: an Amritapuri-campus coconut land-suitability ML paper is listed by Amrita as published in SAT (2025) — [Amrita publication listing](https://www.amrita.edu/publication/enhancing-coconut-yield-potential-a-climate-smart-land-suitability-analysis-using-machine-learning/)
- Fit: **HIGH-MEDIUM** (applied scope; per repo note it accepts applications of off-the-shelf technology, which suits a modest-result paper); negative-result policy not stated.

#### 5. Computers and Electronics in Agriculture (CEA)
- Publisher: Elsevier; hybrid. APC conflicting/stale: USD 3,870 (third-party CASRAI) versus USD 3,760 "as of 2021" (repo note) — treat as unverified — [CASRAI guide](https://casrai.org/guides/computers-and-electronics-in-agriculture)
- Scope (Elsevier shop page): original papers, reviews and application notes on computers or electronics in plant or animal agricultural production; "applying existing technology to a particular crop for the first time does not qualify as an innovation" — [Elsevier shop page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699). This is the key risk for a paper whose agricultural model is a linear ridge-type fit.
- Guide for Authors (not opened): https://www.sciencedirect.com/journal/computers-and-electronics-in-agriculture/publish/guide-for-authors (listed by X-MOL). Abstract limit, keyword count, highlights, graphical abstract, reference style: unverified.
- Precedent: Durrant et al. (FL + DP, soybean, US-state silos) per repo note.
- Fit: **MEDIUM** (best-known ag-AI venue and has FL/DP precedent, but novelty bar; modest-result papers are at risk of desk rejection unless the privacy-methods contribution is emphasised).

#### 6. IEEE Access
- Publisher: IEEE; fully open access (APC amount not seen in this session; unverified).
- Official submission guidelines: own double-column single-spaced template in Word or LaTeX (LaTeX template is a zip); both a source file (Word or LaTeX) and a PDF are required at submission; file size cap 40 MB; keywords 3-10 required; short biographies required for all authors; use of AI-generated text must be disclosed in the acknowledgements — [IEEE Access submission guidelines](https://ieeeaccess.ieee.org/authors/submission-guidelines/), [preparing your article](https://ieeeaccess.ieee.org/authors/preparing-your-article/), [Overleaf IEEE Access template](https://www.overleaf.com/latex/templates/ieee-access-latex-template/cdxrhtbjgszv)
- Abstract: older template text says one paragraph, no displayed equations or tables; no confirmed word count (a 150-250 word range was not confirmed). Reference style: IEEE numeric (`IEEEtran.bst`) (background, unverified).
- Graphical abstract/highlights: not required by the pages I saw (unverified). Data/code/ethics wording: not returned. Journal accepts broad engineering topics; negative-result policy not stated.
- Fit: **MEDIUM** (fast, widely used in India, accepts technically sound work; low prestige signal, and privacy/FL fit is generic).

#### 7. IEEE Transactions on Information Forensics and Security (TIFS)
- Publisher: IEEE Signal Processing Society; covers information forensics, security, biometrics and surveillance; a multimedia graphical abstract may accompany the text; the journal encourages posting data/code needed to reproduce results, and the editorial board has specific reproducibility instructions for deep-learning papers — [IEEE SPS TIFS page (search summary)](https://signalprocessingsociety.org/publications-resources/ieee-transactions-information-forensics-and-security/about-transactions)
- Page limit, abstract limit, keywords, template (IEEEtran, background unverified), APC/hybrid OA: not found.
- Fit: **LOW** (security community expects a stronger attack/defence or privacy-theory contribution; an agricultural linear model with modest gains and a simulated federation is unlikely to clear the bar; the canary audit is the only part aligned with its scope).

#### 8. Future Generation Computer Systems (FGCS)
- Publisher: Elsevier; author-paid optional open access, USD 3,200 as of 2021 (stale) — [CIRAD listing](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=5358)
- Guide checklist asks for Graphical Abstract / Highlights files where applicable; abstract word limit not found; special issues may set 18-page limits and 40% new content over conference versions — [HPC-announce special issue calls](https://lists.mcs.anl.gov/pipermail/hpc-announce/2025-September/011501.html)
- Fit: **LOW-MEDIUM** (distributed/cloud/edge systems scope; FL systems papers fit but a statistics-style one-shot release with no real deployment is not a systems contribution).

#### 9. Expert Systems with Applications (ESWA)
- Publisher: Elsevier; Overleaf ESWA template exists; third-party template says citations follow APA style and that a Highlights list, CRediT statement and data-availability statement are expected (unverified against the official guide) — [Overleaf ESWA template](https://www.overleaf.com/latex/templates/eswa-journal-article-template/xryvqrgpxdvx); a SciSpace template suggests about 250-word abstract (unverified) — [SciSpace](https://scispace.com/templates/elsevier-expert-systems-with-applications-template-20rrumpe72t20l9). One search summary described ESWA's focus as "re-usable scientific software through Original Software Publications", which I regard as unreliable (it resembles another journal's scope) and do not use.
- Precedent: Li et al. 2023 FL for yield forecasting is attributed to ESWA in the repo note (snippet level).
- Fit: **LOW-MEDIUM** (applied-AI generalist; high volume; scope fit for a privacy-statistics paper is weak).

#### 10. Agricultural Systems
- Publisher: Elsevier; author-paid optional OA, USD 3,820 (CIRAD listing, stale) — [CIRAD listing](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3256), [Elsevier shop page](https://shop.elsevier.com/journals/agricultural-systems/0308-521X). A 2020 slide deck lists highlights as a desk-rejection checklist item (dated) — [AESA deck](https://www.aesanetwork.org/wp-content/uploads/2020/07/AboutAgriculturalSystems.pdf). Guide URL (not opened): https://www.sciencedirect.com/journal/agricultural-systems/publish/guide-for-authors.
- Fit: **LOW** (systems analysis journal; repo note says it discourages descriptive work without systems consideration).

#### 11. Information Sciences (Elsevier) and Journal of Machine Learning Research (JMLR)
- Information Sciences: no result from the journal's own guide; everything is unverified (abstract, keywords, highlights, APC, template likely `elsarticle`). Fit: **LOW-MEDIUM** (broad computational-intelligence scope; no evidence either way).
- JMLR: submissions must be LaTeX with the JMLR style file (`jmlr2e.sty`; also on CTAN as `jmlr`), PDF only; non-compliant papers are rejected without review; cover letter and disclosure of overlapping prior publications required; no page limit was stated in results (ICML page limits in results are not JMLR rules) — [JMLR author info](https://www.jmlr.org/author-info.html), [JMLR format](https://jmlr.org/format/authors-guide.html), [CTAN jmlr](https://ctan.csail.mit.edu/macros/latex2e/contrib/jmlr/jmlr.pdf). Free of charge to authors (background, unverified). Fit: **LOW** (expects substantial ML-theory or methods contributions; an applied modest-gain paper is a poor match; TMLR is the better sibling).

#### 12. Amrita-associated and India-commonly-used venues (evidence of Amrita agricultural-ML publishing)
- Amrita (Amritapuri) authors have published agricultural ML in Smart Agricultural Technology (2025) and a crop-yield-forecasting systematic review in Environmental Modeling & Assessment (2024, Springer; 54 selected publications, 70% AI) — [Amrita listing 1](https://www.amrita.edu/publication/enhancing-coconut-yield-potential-a-climate-smart-land-suitability-analysis-using-machine-learning/), [Amrita listing 2](https://amrita.edu/?p=546666). No Amrita paper in CEA was found (absence of search evidence, not proof).
- Earlier repo note records Amrita-authored conference/series venues (Journal of Physics: Conference Series vol. 2466, 2023; Springer chapters) — repo note `amrita_references.md`; these are low-prestige venues and not recommended for Paper 6.
- Fit for Environmental Modeling & Assessment: **MEDIUM-LOW, unverified** (scope, template, fees not checked; listed only because Amrita has used it).

### Inferences
- Recommended submission order: (1) TMLR if the paper is reframed around the DP/FL methodology and its honest negative findings; (2) AIA or SAT as the applied-ag home with open access and lower APC than CEA/Agricultural Systems; (3) CEA only if the paper leads with the privacy-accounting and audit contribution plus the real-data protocol; (4) JPC if it is confirmed active and fee-free.
- A single LaTeX source with natbib/BibTeX and a generic structure can be re-skinned to `tmlr`, `elsarticle`, `jpc.cls` or the IEEE Access template by changing the class and the .bst only (consistent with repo note advice).
- Because no journal page states a policy on "real data, simulated federation", the manuscript should say explicitly that clients are simulated districts, and avoid deployment claims; precedents (Durrant et al., Li et al.) show such studies are publishable.
- Honest negative results (linear federated model barely beats persistence; DP cost small; private pooling loses) are best aligned with TMLR's "claims match evidence" criterion; Elsevier ag journals do not state such a policy, so expect novelty-based pushback there.

### Gaps
- Official Guide for Authors content (abstract word limit, keyword count, highlights, graphical abstract, figure rules, reference style/.bst, data/ethics sections) was NOT readable for CEA, SAT, AIA, Agricultural Systems, FGCS, Information Sciences, ESWA, TIFS (hosts blocked); only IEEE Access (keywords 3-10), JPC (abstract 300 words, jpc.cls) and TMLR/JMLR (templates) have partial concrete requirements.
- No impact factor, Scopus/SCIE quartile, SJR or CiteScore verified for any journal; Scimago and Clouding hosts blocked. Do not put quartiles in the cover letter without checking Scimago/JCR.
- APCs: only SAT (USD 1,800), AIA (USD 1,100 + VAT per repo note), and stale CEA/FGCS/Agricultural Systems figures were seen; IEEE Access, TIFS, JPC (official), TMLR, JMLR, Information Sciences, ESWA fees not verified.
- TMLR `.bst` and exact style-file names, JPC current status, and Information Sciences guide not retrievable.

---

## Q2. What data-availability and ethics wording is needed when using government district statistics (DES/UPAg), with synthetic or simulated federation?

### Takeaway
No journal page I could read gives specific wording for government statistics. The generic requirements found are: a data availability statement (Elsevier-style guides, KeAi guides, Springer Nature, ESWA template), a code-availability/reproducibility expectation (TIFS, TMLR via OpenReview practices), and an AI-use disclosure (IEEE Access in acknowledgements; Elsevier before references). No formal citation format for DES/UPAg was found, so the manuscript should cite the Directorate of Economics and Statistics, the portal and table, reference year and access date, and state the licence/terms of reuse after checking the portal.

### Cited Findings
- Data availability sections appear in Elsevier and KeAi guides of other journals and in Springer Nature policy; a "Data availability" section is also described for ESWA via a third-party template — [KeAi AI in Food guide](https://www.keaipublishing.com/en/journals/ai-in-food/guide-for-authors/), [Springer Nature research data policy](https://www.springernature.com/gp/authors/research-data-policy), [Overleaf ESWA template](https://www.overleaf.com/latex/templates/eswa-journal-article-template/xryvqrgpxdvx)
- Elsevier points authors to recommended repositories for data linking (CEA journal page via CIRAD) — [CIRAD listing](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3342)
- TIFS encourages posting code/data to reproduce figures and tables and publishes reproducibility instructions for deep-learning papers — [IEEE SPS TIFS page](https://signalprocessingsociety.org/publications-resources/ieee-transactions-information-forensics-and-security/about-transactions)
- IEEE Access: AI-generated text must be disclosed in acknowledgements — [IEEE Access guidelines](https://ieeeaccess.ieee.org/authors/submission-guidelines/)
- DES publishes annual "Agricultural Statistics at a Glance" and a "District Wise Crop Production Statistics" report path; DES web addresses in the 2020 edition were agricoop.nic.in and eands.dacnet.nic.in; the UPAg portal (upag.gov.in) did not appear in any search result, so its terms of use and citation format are unconfirmed — [DES RTI reply](https://desagri.gov.in/wp-content/uploads/2021/05/RTI-ES.pdf), [At a Glance 2020](https://desagri.gov.in/wp-content/uploads/2021/09/At-a-Glance-2020-Eng.pdf)
- District data caveats useful for the data statement: ICRISAT VDSA district series (1966-2011) derive from DES/state sources, with apportioned values and district renames/splits that complicate panels; users are told to read its anomalies/missing-data sections — repo note `p6_federated_yield_dp.md` line 25, sourced to ICRISAT VDSA [documentation](https://vdsa.icrisat.org/Include/document/all-apportioned-web-document.pdf)

### Inferences
Suggested wording (drafting aid, not from any journal; adapt after reading the target guide):
- **Data availability.** "The district-level crop area, production and yield series were obtained from the Directorate of Economics and Statistics, Ministry of Agriculture and Farmers Welfare, Government of India (UPAg portal / DES district statistics; tables [table names], accessed [date]). The raw series are publicly available from the portal under its terms of use [verify licence]; we do not redistribute them beyond [derived files]. The preprocessed panel, the clipped sufficient statistics, all random seeds and the run records are available at [repository, commit hash / DOI]."
- **Code availability.** "All code for the one-shot DP release, RDP accountant, private quantile clipping, canary audit and baselines is available at [repository, licence], with the exact commit and run records that regenerate every table and figure."
- **Ethics statement.** "This study uses only publicly released, aggregated administrative statistics at district level. No human or animal subjects, personal or farm-level records were used; no ethical approval or informed consent was required. The federation is simulated: districts are treated as clients to evaluate the privacy mechanism; no real institution shared data and no deployment is claimed. The reported privacy parameters are formal guarantees of the mechanism on the simulated clients; the canary audit is an empirical lower bound, not a certificate."
- **Data-quality disclosure** (to pre-empt reviewers): state the series span and districts retained, how district boundary changes and apparent carried-forward values were handled, and that persistence is the benchmark.
- Add competing-interests, funding, CRediT and generative-AI declarations as listed in the cross-cutting section; place the AI statement before references for Elsevier and in acknowledgements for IEEE Access.

### Gaps
- No official DES/UPAg citation format, reuse licence or terms-of-use text was found; upag.gov.in itself was not surfaced. (Background, unverified: Government of India open data is usually released under the Government Open Data License - India; verify before use.)
- No journal-specific ethics wording for government statistics was retrievable.
- Whether any candidate journal requires a statement distinguishing simulated from real federation is unknown.

---

## Q3. Confirmed citation metadata for the core references (only what was actually seen in search results)

### Takeaway
Most conference/proceedings items were matched in search results (PMLR, USENIX, NeurIPS pages, arXiv ids), so volume/pages/arXiv ids are given where seen. DOIs were seen only for Abadi et al. (arXiv record), Dong-Roth-Su (one source, with a page-range conflict) and Clopper-Pearson (two DOIs). Dwork & Roth, Mironov's CSF venue and several page ranges were not verified.

### Cited Findings
| Reference | What was seen (source) | Status |
|---|---|---|
| McMahan, Moore, Ramage, Hampson, Agüera y Arcas 2017, "Communication-Efficient Learning of Deep Networks from Decentralized Data" | AISTATS 2017, PMLR 54:1273-1282; arXiv 1602.05629 (separate preprint) — [PMLR](https://proceedings.mlr.press/v54/mcmahan17a.html), [arXiv](https://arxiv.org/abs/1602.05629) | VERIFIED (snippet); no DOI |
| Abadi, Chu, Goodfellow, McMahan, Mironov, Talwar, Zhang 2016, "Deep Learning with Differential Privacy" | ACM CCS 2016, pp. 308-318; DOI 10.1145/2976749.2978318 per arXiv record; arXiv 1607.00133 — [arXiv](https://arxiv.org/abs/1607.00133), [DBLP](https://dblp.org/rec/conf/ccs/AbadiCGMMT016.html) | VERIFIED (snippet); note Google Research page omits Abadi/McMahan from authors, use arXiv/DBLP |
| Mironov 2017, "Rényi Differential Privacy" | arXiv 1702.07476, v3 dated 25 Aug 2017 — [arXiv PDF](https://arxiv.org/pdf/1702.07476.pdf) | arXiv id VERIFIED; IEEE CSF 2017 venue/pages/DOI UNVERIFIED (background: CSF 2017, pp. 263-275) |
| Dwork and Roth 2014, "The Algorithmic Foundations of Differential Privacy" | not returned in any search | UNVERIFIED (background: Foundations and Trends in TCS 9(3-4):211-407) |
| Balle and Wang 2018, "Improving the Gaussian Mechanism for Differential Privacy: Analytical Calibration and Optimal Denoising" | ICML 2018, PMLR 80:394-403; arXiv 1805.06530 (submitted 16 May 2018) — [PMLR](https://proceedings.mlr.press/v80/balle18a.html), [arXiv](https://arxiv.org/abs/1805.06530) | VERIFIED (snippet) |
| Dong, Roth, Su 2022, "Gaussian Differential Privacy" | JRSS Series B 84(1):3-37, Feb 2022 (EconPapers, IDEAS, NSF PAR); DOI 10.1111/rssb.12454 given by one source, which gives pages 3-36 (conflict) — [IDEAS](https://ideas.repec.org/a/bla/jorssb/v84y2022i1p3-37.html), [NSF PAR](https://par.nsf.gov/biblio/10215709-gaussian-differential-privacy) | Volume/issue/pages VERIFIED (3-37); DOI single-source, check at publisher; arXiv id not seen |
| Andrew, Thakkar, McMahan, Ramaswamy 2021, "Differentially Private Learning with Adaptive Clipping" | NeurIPS 34 (2021); arXiv 1905.03871 — [NeurIPS page](https://papers.nips.cc/paper/2021/hash/91cff01af640a24e7f9f7a5ab407889f-Abstract.html), [arXiv](https://arxiv.org/abs/1905.03871) | VERIFIED (snippet); proceedings page range not seen |
| Kairouz, McMahan, Song, Thakkar, Thakurta, Xu 2021, "Practical and Private (Deep) Learning without Sampling or Shuffling" (DP-FTRL) | ICML 2021, PMLR 139:5213-5225; arXiv 2103.00039 — [PMLR](https://proceedings.mlr.press/v139/kairouz21b.html) | VERIFIED (snippet) |
| Nasr, Hayes, Steinke, Balle, Tramèr, Jagielski, Carlini, Terzis 2023, "Tight Auditing of Differentially Private Machine Learning" | USENIX Security 2023, pp. 1631-1648 (distinguished paper); arXiv 2302.07956 — [USENIX](https://www.usenix.org/conference/usenixsecurity23/presentation/nasr), [arXiv](https://arxiv.org/pdf/2302.07956) | VERIFIED (snippet) |
| Jagielski, Ullman, Oprea 2020, "Auditing Differentially Private Machine Learning: How Private is Private SGD?" | NeurIPS 33 (2020); arXiv 2006.07709; the page range 22205-22216 was NOT confirmed — [NeurIPS page](https://papers.nips.cc/paper/2020/hash/fc4ddc15f9f4b4b06ef7844d6bb53abf-Abstract.html), [arXiv](https://arxiv.org/pdf/2006.07709) | Venue/arXiv VERIFIED; pages UNVERIFIED |
| Clopper and Pearson 1934, "The use of confidence or fiducial limits illustrated in the case of the binomial" | Biometrika 26(4):404-413; DOI 10.1093/biomet/26.4.404 (Oxford) and 10.2307/2331986 (JSTOR), canonical choice not stated — [Scilit](https://www.scilit.net/publications/db65b7b21348fddd8a4297389dc98cf3), [BibBase](https://bibbase.org/network/publication/clopper-pearson-theuseofconfidenceorfiduciallimitsillustratedinthecaseofthebinomial-1934) | VERIFIED (snippet); prefer the Oxford DOI after checking |
| Li, Sahu, Zaheer, Sanjabi, Talwalkar, Smith, "Federated Optimization in Heterogeneous Networks" (FedProx) | arXiv 1812.06127 (v1 14 Dec 2018, v5 21 Apr 2020); MLSys 2020 per arXiv comment; v3 title was "Federated Optimization for Heterogeneous Networks" — [arXiv](https://arxiv.org/abs/1812.06127) | arXiv id and venue VERIFIED; MLSys proceedings pages UNVERIFIED |
| Andrew, Kairouz, Oh, Oprea, McMahan, Suriyakumar, "One-shot Empirical Privacy Estimation for Federated Learning" (canary audit method most relevant to Paper 6) | ICLR 2024, arXiv 2302.03098 — repo note `paper_6_federated_dp.md` line 131 | seen at snippet level in an earlier session, not re-verified here |

#### Agriculture federated-learning surveys
- Žalik and Žalik, "A Review of Federated Learning in Agriculture", Sensors 23(23):9566, December 2023 (DOI inferred from the Crossref URL path as 10.3390/s23239566) — [MDPI](https://www.mdpi.com/1424-8220/23/23/9566), [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10708617/). Author names come from my search summary and should be re-checked.
- "A Comprehensive Overview of Federated Learning for Next-Generation Smart Agriculture", Informatica vol. 49 (2025), article 6764, received 23 July 2024 — authors not seen — [Informatica](https://www.informatica.si/index.php/informatica/article/view/6764)
- A Journal of Agriculture and Food Research article (October 2025) on FL in agriculture appeared as a DOAJ record; title and authors not seen — [DOAJ](https://doaj.org/article/3187f82e2c474fecb7d40e83a493c441)
- A Springer review with DOI 10.1007/S10462-023-10417-3 (Artificial Intelligence Review pattern) appeared among results; its title/topic was NOT confirmed, do not cite — [DOI link](https://doi.org/10.1007/S10462-023-10417-3)
- A Brunel review on FL + blockchain for intrusion detection in fog-enabled smart agriculture is a security-oriented review, not yield forecasting — [Brunel](https://bura.brunel.ac.uk/bitstream/2438/31556/1/FullText.pdf)
- Other agriculture-FL items from the repo note (snippet level): Mukherjee and Buyya arXiv 2408.02998; Abouaomar et al. hierarchical FL arXiv 2510.12727 (Oct 2025); no DES/APY/UPAg FL paper found in earlier searches — repo note `paper_6_federated_dp.md` lines 13-28.

#### Indian DES/UPAg data portal citation
- No formal citation from DES/UPAg was found. Elements to cite: Directorate of Economics and Statistics, Department of Agriculture and Farmers Welfare, Ministry of Agriculture and Farmers Welfare, Government of India; portal name (UPAg) and URL as seen on the portal; table/report title (e.g. "District Wise Crop Production Statistics" or the UPAg table); reference years; access date. Use the 2020-21 "Agricultural Statistics at a Glance" (DES) as a secondary citable publication for national context — [At a Glance 2021](https://desagri.gov.in/wp-content/uploads/2021/07/Agricultural-Statistics-at-a-Glance-2021-English-version.pdf)

### Inferences
- Safe to place in BibTeX now (marked "verified at snippet level"): McMahan 2017 (PMLR), Abadi 2016 (CCS + DOI), Balle & Wang 2018 (PMLR), Kairouz 2021 (PMLR), Nasr 2023 (USENIX), Dong-Roth-Su 2022 (volume/pages; DOI after check), Clopper-Pearson (Oxford DOI after check), FedProx (arXiv + MLSys 2020).
- Must be looked up before the BibTeX is final: Dwork & Roth, Mironov CSF 2017 pages/DOI, NeurIPS page ranges for Andrew 2021 and Jagielski 2020, MLSys pages for FedProx, UPAg table URLs and licence.
- FedProx is cited as Li et al. (first author Tian Li), not "Li et al." with another first name.

### Gaps
- No 2026 agriculture-FL survey was found (searches returned 2023-2025 items); a 2026 survey may exist but was not surfaced.
- Crossref/DOI landing pages were unreachable, so every DOI above is from a search snippet and not a landing page.
