# Venue and format research for Paper 4 (economics of crop recommendation: contextual bandits + off-policy evaluation, simulation-only)

Research date: 2026-12-05. IMPORTANT ACCESS LIMITATION: in this session every direct fetch (sciencedirect.com, elsevier.com, jmlr.org, arxiv.org, crossref.org, export.arxiv.org) failed with DNS/"host not in allowed network domains". Only WebSearch snippets were available. Therefore NOTHING below is a verified read of an official Guide for Authors page; everything is snippet-level and labelled. Items marked UNVERIFIED must be re-checked on the official page before submission. Recommend allowing sciencedirect.com, elsevier.com, jmlr.org, arxiv.org, api.crossref.org, academic.oup.com, onlinelibrary.wiley.com, ieeeauthorcenter.ieee.org, link.springer.com in the session network settings and re-running a fetch pass. No impact factors or quartiles are reported here (none verified); do not add them from aggregator sites (those sites gave conflicting values, e.g. COMPAG 10.3 vs 7.7).

Legend: [S] = seen in a search-result snippet from an official/primary domain; [3P] = third-party aggregator/blog (low reliability); [BG] = my background knowledge, not verified this session; UNVERIFIED = no evidence found.

---

## Key question A: Which journals accept simulation-based decision-support/economics methods papers with an honest negative-results framing?

### Takeaway
No guide for authors could be read directly, so no journal's explicit stance on "simulation-only" or "negative results" is confirmed. The best-supported signals are: TMLR reviews on correctness/claims rather than novelty [BG, not confirmed by snippet], COMPAG explicitly demands technical novelty and rejects "existing technology applied to a new crop" [S/3P shop page], and AJAE says papers should be "problem oriented" with originality in "analysis, methods, or application" [S snippet, aggregator-sourced]. Best-fit tier for a simulation-only, honest-negative methods paper (my inference): TMLR, Decision Support Systems, EJOR, IEEE Access, Smart Agricultural Technology; Agricultural Systems is plausible if framed as a decision-support/modelling paper; the agricultural-economics journals (AJAE, Agricultural Economics, ERAE, Food Policy) are low fit without real farmer data.

### Cited Findings

#### Per-journal profiles (publisher, scope, OA/APC, template, format, policies)

**1. Agricultural Systems** (Elsevier, ISSN 0308-521X)
- Publisher: Elsevier. Scope per CIRAD listing: interactions among agricultural system components and related land-use systems. — [CIRAD Ou Publier](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3256) [3P]
- OA model: hybrid; "author-paid optional open access"; optional OA fee listed as $3,820 by CIRAD with a warning it may be out of date; no mandatory publishing cost. — [CIRAD](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3256) [3P]; APC UNVERIFIED against Elsevier.
- Graphical abstract: "required at submission" and uploaded as a separate file; AI-assisted production must follow Elsevier GenAI policy. — [Elsevier guide for authors (search snippet)](https://www.elsevier.com/journals/agricultural-systems/0308-521X/guide-for-authors) [S]
- Data statement: guide asks authors to state data availability at submission; if data cannot be shared, a reason can be given. — same [S]
- Highlights: listed as a section in the guide TOC; the "3-5 bullets, 85 characters each incl. spaces" rule is from Elsevier-standard guidance and third-party blogs, not confirmed in this journal's excerpt. — [S/3P]
- Abstract: a SciSpace template page claims "250-word structured abstract, Harvard referencing" — [SciSpace](https://scispace.com/templates/agricultural-systems-template-7yxuh6e6ny0kxsb) [3P, unofficial; treat as unverified].
- LaTeX: Elsevier `elsarticle` class (see Elsevier common section). Keyword count: UNVERIFIED (Elsevier journals commonly 1-7 keywords [BG]).
- Simulation-only acceptance / ethics for decision-support claims: UNVERIFIED; scope text (system interactions, models) suggests model-based work is in scope [inference].

**2. Computers and Electronics in Agriculture (COMPAG)** (Elsevier, ISSN 0168-1699)
- Scope: computer hardware, software, electronic instrumentation, control systems for agricultural problems; novelty emphasised; "applying existing technology to a particular crop for the first time does not qualify as an innovation." — [Elsevier shop page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) [S]
- OA model: hybrid; CASRAI guide cites $3,870 Gold OA APC (single third-party source, unverified; a different figure is quoted for Smart Agricultural Technology, so confirm). — [CASRAI guide](https://casrai.org/guides/computers-and-electronics-in-agriculture) [3P]
- Submission package (title page, anonymised manuscript, graphical abstract, highlights, author agreements); highlights 3-5 bullets, max 85 characters including spaces — [CASRAI guide](https://casrai.org/guides/computers-and-electronics-in-agriculture) [3P]
- Abstract word limit and keyword count: UNVERIFIED (no COMPAG-specific rule found). Elsevier's Crop Protection guide shows 250-word abstract, but that is a different journal. — [Crop Protection guide](https://www.elsevier.com/journals/crop-protection/0261-2194/guide-for-authors) [S]
- Impact factor conflict (10.3 vs 7.7) in aggregators; unresolved, not reported. — [CASRAI](https://casrai.org/guides/computers-and-electronics-in-agriculture) vs [X-MOL](https://x-mol.com/8Paper/1201710383790624768) [3P]

**3. Smart Agricultural Technology (SAT)** (Elsevier, ISSN 2772-3755)
- OA: fully open access; Elsevier abstracting/indexing page lists $1,800 APC; DOAJ says "up to 1800 USD" with waiver policy; licences CC BY / CC BY-NC-ND / CC BY-NC. — [Elsevier A&I page](https://www.elsevier.com/journals/smart-agricultural-technology/2772-3755/abstracting-indexing) [S]; [DOAJ](https://doaj.org/toc/2772-3755) [S]
- Scope: practical smart systems combining advanced computing with electronic instrumentation; applications in agronomy, horticulture, forestry, aquaculture, livestock. — [Elsevier shop](https://shop.elsevier.com/journals/smart-agricultural-technology/2772-3755) [S]; [CIRAD](https://ou-publier.cirad.fr/api/notice-revue/docx?nids=6307) [3P]
- Indexed in DOAJ [S]; Scopus/Web of Science status UNVERIFIED.
- Abstract/keywords/highlights/data policy: UNVERIFIED (assume Elsevier standard).

**4. Decision Support Systems (DSS)** (Elsevier, ISSN 0167-9236)
- Guide URL: sciencedirect.com/journal/decision-support-systems/publish/guide-for-authors (could not be fetched). — [Elsevier shop page](https://shop.elsevier.com/journals/decision-support-systems/0167-9236) [S]
- OA: hybrid ("author-paid optional open access" per CIRAD); APC about USD 3,500 per academicjobs.com [3P], unverified. — [CIRAD](https://ou-publier.cirad.fr/api/notice-revue/docx?nids=3891) [3P]
- Issues per year conflict (12 vs 8) — irrelevant to submission.
- Abstract/keywords/highlights: UNVERIFIED for DSS specifically (Elsevier standard: Highlights + Abstract + Keywords are standard components — [Journal of Public Economics guide](https://www.elsevier.com/journals/journal-of-public-economics/0047-2727/guide-for-authors) [S] for the pattern only).

**5. European Journal of Operational Research (EJOR)** (Elsevier, ISSN 0377-2217; EURO-affiliated)
- Official guide located; excerpt covers editorial policies only: immediate decisions (desk reject/reviewer invitation) usually under a week; submitting authors and co-authors expected to be willing to review. — [Elsevier guide](https://www.elsevier.com/journals/european-journal-of-operational-research/0377-2217/guide-for-authors) [S]
- OA: hybrid; EURO page says authors have a choice and some may be reimbursed for fees. CASRAI quotes $3,290 APC (unreliable page, odd formatting). — [EURO page](https://euro-online.org/web/pages/518/european-journal-of-operational-research-ejor) [S]; [CASRAI](https://casrai.org/guides/european-journal-of-operational-research) [3P]
- EURO publishes "Guidelines for EURO Journals" (not read). — [EURO guidelines](https://www.euro-online.org/web/pages/1678/guidelines) [S]
- Abstract/keywords/highlights/data: UNVERIFIED.

**6. Expert Systems with Applications (ESWA)** (Elsevier, ISSN 0957-4174)
- Scope: expert and intelligent systems applied in industry, government, universities; no longer considers military/defence applications. — [Elsevier shop](https://shop.elsevier.com/journals/expert-systems-with-applications/0957-4174) [S]
- OA: CIRAD says optional author-paid (about $3,040 as of Jan 2021); Manusights blog says USD 3,630 excl. taxes. Conflicting; unverified. — [CIRAD](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=4751) [3P]; [Manusights](https://manusights.com/blog/expert-systems-with-applications-submission-guide) [3P]
- Highlights mandatory; editors have rejected/returned papers for highlights exceeding the character limit. — [Manusights](https://manusights.com/blog/expert-systems-with-applications-submission-guide) [3P]; [Peeref](https://peeref.com/journals/2799) [3P]

**7. IEEE Access** (IEEE; fully OA)
- APC: IEEE's page lists $2,075 for IEEE Access; a 2026 IEEE APC list PDF exists (contents not retrieved, so check it). — [IEEE OA page](https://open.ieee.org/publishing-options/ieee-access/) [S]; [APC list PDF](https://journals.ieeeauthorcenter.ieee.org/wp-content/uploads/sites/7/2026-07-30-IEEE-Article-Processing-Charges-List.pdf) [S, not read]
- No page limit and therefore no overlength charge; IEEE recommends staying under 20 pages. — [IEEE Access authors info](https://ieeeaccess.ieee.org/about/article-processing-charges/) [S]
- Member discounts and LMIC programme exist (amounts not seen). — same [S]
- Template: IEEE LaTeX (IEEEtran) [BG, UNVERIFIED]; abstract limit (commonly 250 words) [BG, UNVERIFIED]; index terms count UNVERIFIED.

**8. Transactions on Machine Learning Research (TMLR)** (JMLR-affiliated; run on OpenReview; no APC known [BG, UNVERIFIED])
- Official LaTeX stylefile and template are mandatory (`tmlr.sty`, `tmlr.bst`, shell `tmlr.tex`); changes to formatting may lead to rejection without review; double-blind; appendix after references allowed; reviewing via OpenReview; action editors check camera-ready compliance. — [TMLR author guide](https://jmlr.org/tmlr/author-guide.html) [S]; [TMLR submissions](https://www.jmlr.org/tmlr/submissions.html) [S]; [Overleaf TMLR template](https://www.overleaf.com/latex/templates/tmlr-journal-submission/fcjxjtfqrsqb) [S]
- Page limit, abstract limit, keyword count: no figure found; my background belief that submissions are "expected" to be <12 pages for a regular submission is UNVERIFIED. — see [author guide](https://jmlr.org/tmlr/author-guide.html)
- Review philosophy (claims supported by evidence, not novelty/significance) [BG], UNVERIFIED this session; editorial policy page: [TMLR editorial policies](https://www.jmlr.org/tmlr/editorial-policies.html) [S, not read].

**9. Journal of Machine Learning Research (JMLR)**
- Submissions must be typeset with the official JMLR LaTeX style; papers not using it are rejected before review; style file should not be modified; must compile with pdflatex; main .tex named after paper ID at final stage. — [JMLR author info](https://www.jmlr.org/author-info.html) [S]; [JMLR final-preparation guide](https://jmlr.org/format/authors-guide.html) [S]
- CTAN `jmlr` class documentation is for the PMLR proceedings option; for journal submission use the jmlr2e/official style per the JMLR site. — [CTAN jmlr](https://ctan.csail.mit.edu/macros/latex2e/contrib/jmlr/jmlr.pdf) [S]
- Page limit: none found (UNVERIFIED). JMLR has a separate Open Source Software track [S snippet, content not read].
- JMLR is long-form theory-leaning; a simulation-only applied economics paper is likely a poor fit [inference].

**10. Machine Learning (Springer, journal id 10994)** — Specific guidelines not retrieved. Springer Nature recommends its LaTeX template (sn-jnl family); Springer journals typically include "Availability of data and material" and "Code availability" statements, mandatory status varies by journal. — [Springer guidelines example](https://link.springer.com/journal/10618/submission-guidelines) [S, other journal; pattern only]. APC/abstract/keywords for Machine Learning: UNVERIFIED.

**11. American Journal of Agricultural Economics (AJAE)** (AAEA)
- Scope: "economics of agriculture and food, natural resources and the environment, and rural and community development"; problem-oriented; originality in analysis, methods, or application; interdisciplinary work with significant economic component encouraged. — [Researcher.life listing](https://researcher.life/journal/american-journal-of-agricultural-economics/8973?openScopeMatch=true) [3P]; [OUP About page](https://academic.oup.com/ajae/pages/About) [S]
- Publisher conflict: OUP About page says it moves to Wiley beginning 2020; Peeref still says OUP. Treat Wiley as current, verify. — [OUP About](https://academic.oup.com/ajae/pages/About) [S] vs [Peeref](https://peeref.com/journals/396) [3P]
- Data policy: AJAE author checklist (dated Jan 2019) expects data (plus code/readme) to be supplied as supplementary replication material unless an exemption was requested at initial submission. — [AJAE author checklist](https://academic.oup.com/DocumentLibrary/ajae/author%20checklist.pdf) [S]
- OA/APC/abstract/keywords/LaTeX: UNVERIFIED.

**12. Agricultural Economics** (IAAE; publisher believed Wiley [BG, UNVERIFIED])
- Current Wiley author guidelines not found. Elsevier-era IAAE guides (1995-2002) had 400-word abstracts, 3-6 keywords, JEL codes: outdated. — [AgEcon Search example](https://ageconsearch.umn.edu/record/177771/files/agec2002v027i002a008.pdf) [S, outdated]
- Peer journal pattern (Cambridge ARER): 200-word abstract, at most 8 keywords, Data Availability Statement on title page. — [ARER preparing materials](https://www.cambridge.org/core/journals/agricultural-and-resource-economics-review/information/author-instructions/preparing-your-materials) [S]

**13. European Review of Agricultural Economics (ERAE)** (Oxford University Press / EAAE)
- OA: CIRAD lists author-paid optional OA at EUR 3,970 (updated 01/01/2022; may be stale), with discount for Global South. Scope: wide range of agricultural-economics topics. — [CIRAD](https://ou-publier.cirad.fr/index.php/en/api/notice-revue/docx?nids=3400) [3P]
- LaTeX: only an unofficial CTAN class `erae.cls`/`erae-ex` by Arne Henningsen (v1.3, 2009), pointing to an old oxfordjournals URL; not an official template. — [CTAN erae-ex](https://ctan.csail.mit.edu/biblio/bibtex/contrib/economic/erae-ex.pdf) [S]
- Official OUP instructions page for ERAE not retrieved (search returned European Review of Economic History instead; do not apply that page's terms).

**14. Food Policy** (Elsevier, ISSN 0306-9192)
- Hybrid OA per CIRAD; fee figure EUR 3,090 (~USD 3,500) from aggregator, unverified; scope includes technological/institutional innovation affecting food systems, access, environmental sustainability. — [CIRAD](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3409) [3P]; [Elsevier shop](https://shop.elsevier.com/journals/food-policy/0306-9192) [S]
- Peeref says "Open Access NO" which conflicts with hybrid; not reliable. — [Peeref](https://www.peeref.com/journals/2896/food-policy) [3P]

**Elsevier common template/metadata (applies to items 1-6, 14)**
- LaTeX class: `elsarticle` (CTAN package, v3.5 dated 2026-01-09, LPPL; uses natbib). — [CTAN elsarticle](https://ctan.org/pkg/elsarticle) [S]
- Bibliography files `elsarticle-harv.bst` (author-year) and `elsarticle-num.bst` (numeric) ship with the class [BG]; this session's snippets did NOT show them, so UNVERIFIED. Each journal's reference style (e.g., Harvard for Agricultural Systems per 3P template page) must be read from the guide.
- Elsevier standard components: Highlights (3-5 bullets, <=85 characters incl. spaces), graphical abstract, abstract, keywords [3P/BG pattern above]; confirm per journal.

**Amrita-associated / India-commonly-used venues**
- I did not find evidence of specific journals that Amrita agriculture-ML authors favour. Search returned only Amrita conference papers (e.g., 2019 ICISC survey by Sakthiprasad K M and Rajesh Kannan Megalingam) and funded projects (e.g., 2024-2027 IoT/ML crop-planning project in Kerala, Amritapuri). No verified list of Amrita-targeted venues. — [India S&T portal](https://www.indiascienceandtechnology.gov.in/node/170618) [S]; [Amrita news](https://www.amrita.edu/news/advancing-ai-in-agriculture-dr-sakthiprasad-k-m-completes-doctoral-research/) [S]
- Reasonable Indian-community candidates (from [BG], UNVERIFIED this session): Springer/Elsevier hybrid journals and IEEE Access/IEEE conferences are the common routes; Amrita-hosted conferences (ICISC, ICCCNT-style) publish via IEEE Xplore/Springer. Do not cite without checking.

### Inferences
- COMPAG is the riskiest Elsevier agriculture venue for a simulation-only paper because of its explicit novelty stance and (by common practice, [BG]) preference for real data; SAT is a lower-barrier OA alternative from the same publisher with a published APC of $1,800 [S].
- Decision Support Systems and EJOR are methodologically natural for bandit/OPE economics, but both are likely to require a clear managerial/decision contribution; the honest-negative framing ("OPE fails to certify gains under hidden-confounder compliance, here is when/why") should be positioned as a methodological finding about evaluation reliability.
- TMLR is the best fit for the OPE/negative-result methodological core if the agriculture framing is reduced; agricultural economics journals (AJAE, Agricultural Economics, ERAE, Food Policy) will probably expect real farmer or market data and empirical identification [inference from scope statements and AJAE data policy].
- IEEE Access has no page limit and a published APC of $2,075 [S]; it is a pragmatic fallback but lower prestige.

### Gaps
- No official Guide for Authors page was readable (network blocked); all abstract limits, keyword counts, and highlight/graphical-abstract specifics other than those flagged are unverified.
- No journal explicitly confirmed to accept simulation-only studies or negative results.
- Scopus/SCIE quartiles not verified for any journal (Scimago not reachable); aggregator impact factors conflict and are omitted.
- Official APCs for Agricultural Systems, COMPAG, DSS, EJOR, ESWA, Food Policy, ERAE, AJAE need confirmation on publisher pages.
- Amrita-associated venue list not found.

---

## Key question B: Which require real-world validation or farmer ethics approval for decision-support claims?

### Takeaway
No guide read confirms a hard requirement for real-world validation or farmer ethics approval for simulation-only methods papers. Ethics statements typically apply to human-subject/primary data collection; a pure synthetic/semi-synthetic simulation with no human participants normally needs only a statement that no human subjects were involved [inference/BG]. The real risk is reviewer expectation of empirical validation for decision-support claims, especially at COMPAG, Agricultural Systems, and agricultural-economics journals.

### Cited Findings
- Agricultural Systems asks for a data-availability statement at submission; non-shareable data can be explained. — [Elsevier guide](https://www.elsevier.com/journals/agricultural-systems/0308-521X/guide-for-authors) [S]
- AJAE expects data/code/readme as replication material unless exempted at first submission. — [AJAE checklist](https://academic.oup.com/DocumentLibrary/ajae/author%20checklist.pdf) [S]
- Cambridge ARER (peer agri-econ journal) requires a Data Availability Statement on the title page. — [ARER](https://www.cambridge.org/core/journals/agricultural-and-resource-economics-review/information/author-instructions/preparing-your-materials) [S]
- AEA-style Data and Code Availability Policy (README + data availability statement, deposit encouraged) is the economics norm; AJAE adoption is not confirmed. — [AEA policy](https://www.aeaweb.org/journals/policies/data-code/) [S]
- Springer journals commonly ask for "Availability of data and material" and "Code availability" statements, mandatory status varies. — [Springer example](https://link.springer.com/journal/10618/submission-guidelines) [S, other journal]
- TMLR is double-blind, requires official style and anonymisation; code/ethics/reproducibility specifics not retrieved. — [TMLR author guide](https://jmlr.org/tmlr/author-guide.html) [S]
- COMPAG: novelty required; applying existing technology to a new crop does not qualify. — [Elsevier shop](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) [S]

### Inferences
- Because Paper 4 uses no farmer response data, an ethics-approval requirement is unlikely to be triggered; include an explicit statement ("no human participants, no personal data; synthetic and semi-synthetic simulation") and a code/data availability statement pointing to a public repository with seeds and configs.
- Journals with replication-package norms (AJAE, ARER, AEA-style) mean the simulation code and generated data must be archived; this is actually easy for a simulation-only paper.
- When farmer-response data later exist (an eventual field study), ethics/IRB approval and informed consent statements will be needed at most venues.
- Claim wording should be restricted to "simulation evidence"; avoid claiming deployment benefit to reduce reviewer demands for field validation.

### Gaps
- No snippet from any guide stated an explicit ethics/consent requirement for simulation-only agricultural decision-support studies.
- No source verified whether any listed journal desk-rejects simulation-only decision-support papers.

---

## Key question C (core references): citation metadata

### Takeaway
Nine of eleven references have publisher/proceedings metadata confirmed from search-result snippets of primary domains (arXiv, PMLR, NeurIPS, JMLR, Springer/Biometrika DOI listing). Two items need a decision: which Kallus & Uehara paper is meant, and which version of the Garivier-Moulines paper to cite. Page numbers differ across sources for Russac et al.

### Cited Findings
- Li, Chu, Langford, Schapire (2010), "A contextual-bandit approach to personalized news article recommendation", WWW 2010 (19th Int. Conf. on World Wide Web), Raleigh NC, pp. 661-670, ACM; arXiv:1003.0146 (v1 28 Feb 2010; v2 1 Mar 2012). ACM DOI not seen -> DOI UNVERIFIED. — [arXiv](https://arxiv.org/abs/1003.0146?context=cs); [Microsoft PDF p661](https://microsoft.com/en-us/research/wp-content/uploads/2016/02/p661.pdf)
- Garivier & Moulines (2011), "On Upper-Confidence Bound Policies for Switching Bandit Problems", ALT 2011, Springer LNCS vol 6925, DOI 10.1007/978-3-642-24412-4_16 (DOI as given in unpaywall listing; pages not seen -> pages UNVERIFIED). arXiv:0805.3415 is the earlier version titled "On Upper-Confidence Bound Policies for Non-Stationary Bandit Problems" (22 May 2008). Cite SW-UCB/D-UCB via the ALT paper. — [arXiv](https://www.arxiv.org/abs/0805.3415); [Unpaywall DOI listing](https://unpaywall.org/10.1007%2F978-3-642-24412-4_16); [mlanthology](https://mlanthology.org/alt/2011/garivier2011alt-upperconfidence)
- Russac, Vernade, Cappe (2019), "Weighted Linear Bandits for Non-Stationary Environments", NeurIPS 2019 (Advances in Neural Information Processing Systems 32); arXiv:1909.09146. Page numbers CONFLICT: NeurIPS metadata gives 12040-12049, DBLP gives 12017-12026; use the NeurIPS proceedings page or omit pages. — [NeurIPS abstract](https://proceedings.neurips.cc/paper/2019/hash/263fc48aae39f219b4c71d9d4bb4aed2-Abstract.html); [NeurIPS metadata](https://proceedings.neurips.cc/paper_files/paper/2019/file/263fc48aae39f219b4c71d9d4bb4aed2-Metadata.json); [DBLP](https://dblp.uni-trier.de/rec/conf/nips/RussacVC19.html); [arXiv](https://arxiv.org/pdf/1909.09146). Proposes D-LinUCB; regret O(d B_T^{1/3} T^{2/3}).
- Dudik, Langford, Li (2011), "Doubly Robust Policy Evaluation and Learning", ICML 2011 (28th ICML, Bellevue WA); arXiv:1103.4601 (v1 23 Mar 2011, v2 6 May 2011). Pages not seen -> UNVERIFIED. Extended version: Dudik, Erhan, Langford, Li (2014), "Doubly Robust Policy Evaluation and Optimization", Statistical Science 29(4), DOI 10.1214/14-STS500 (DOI visible in URL; pages not seen). Note arXiv:1503.02834 is the Stat. Sci. version, not the ICML one. — [arXiv](https://www.arxiv.org/abs/1103.4601); [Project Euclid](https://projecteuclid.org/journals/statistical-science/volume-29/issue-4/Doubly-Robust-Policy-Evaluation-and-Optimization/10.1214/14-STS500.pdf)
- Swaminathan & Joachims (2015), "The Self-Normalized Estimator for Counterfactual Learning", NIPS 2015 (Advances in Neural Information Processing Systems 28), pp. 3231-3239; no arXiv id seen (UNVERIFIED if one exists). — [NeurIPS abstract](https://papers.nips.cc/paper/2015/hash/39027dfad5138c9ca0c474d71db915c3-Abstract.html); [metadata](https://papers.nips.cc/paper_files/paper/2015/file/39027dfad5138c9ca0c474d71db915c3-Metadata.json)
- Wang, Agarwal, Dudik (2017), "Optimal and Adaptive Off-policy Evaluation in Contextual Bandits" (Switch-DR / SWITCH estimator), ICML 2017, PMLR 70:3589-3597; arXiv:1612.01205. — [PMLR](https://proceedings.mlr.press/v70/wang17a.html); [arXiv](https://arxiv.org/abs/1612.01205?context=cs)
- Su, Dimakopoulou, Krishnamurthy, Dudik (2020), "Doubly Robust Off-Policy Evaluation with Shrinkage", ICML 2020, PMLR 119:9167-9176; arXiv:1907.09623 (v1 July 2019, v2 Sept 2020). Estimators: weight clipping, shrinkage (optimistic), combinatorial actions; tuning procedure never worse than DR. — [PMLR](https://proceedings.mlr.press/v119/su20a.html); [arXiv](https://arxiv.org/abs/1907.09623)
- Thomas & Brunskill (2016), "Data-Efficient Off-Policy Policy Evaluation for Reinforcement Learning", ICML 2016, PMLR 48:2139-2148; arXiv:1604.00923. — [PMLR](https://proceedings.mlr.press/v48/thomasa16.html); [arXiv](https://arxiv.org/abs/1604.00923)
- Kallus & Uehara DR OPE (two candidates; the task statement is ambiguous): (a) "Double Reinforcement Learning for Efficient Off-Policy Evaluation in Markov Decision Processes", JMLR 21(167):1-63, 2020; submitted 10/19, published 7/20; arXiv:1908.08526 — [JMLR](https://www.jmlr.org/papers/v21/19-827.html); [arXiv v2](https://arxiv.org/abs/1908.08526v2). (b) "Intrinsically Efficient, Stable, and Bounded Off-Policy Evaluation for Reinforcement Learning", NeurIPS 2019 (Advances in NIPS 32), pp. 3325-3334; arXiv:1906.03735 — [NeurIPS](https://proceedings.neurips.cc/paper/2019/hash/59bcda7c438bad7d2afffe9e2fed00be-Abstract.html); [arXiv](https://arxiv.org/pdf/1906.03735). For a contextual-bandit DR/efficiency claim, (b) discusses DR vs IS/SNIS stability and may be the more relevant; (a) is the MDP efficiency-bound paper. Confirm which one the draft's bib entry means.
- Page, E. S. (1954), "Continuous Inspection Schemes", Biometrika 41(1-2):100-115, DOI 10.1093/biomet/41.1-2.100 (June 1954, OUP). Some bibliographies give pages 100-114; DOI record says 100-115. — [Scilit record](https://scilit.com/publications/d0055158852ec43caf186df91923e688); [Biometrika issue page](https://academic.oup.com/biomet/issue/41/1-2)
- Saito, Aihara, Matsutani, Narita, "Open Bandit Dataset and Pipeline: Towards Realistic and Reproducible Off-Policy Evaluation", NeurIPS 2021 Datasets and Benchmarks Track; arXiv:2008.07146 (v5 26 Oct 2021; v2 was titled "Large-scale Open Dataset, Pipeline, and Benchmark for Bandit Algorithms"); code github.com/st-tech/zr-obp (ZOZOTOWN data; Bernoulli TS and uniform random logging policies). Proceedings page numbers not applicable/not seen. — [arXiv v5 PDF](https://arxiv.org/pdf/2008.07146v5); [arXiv abs v2](https://arxiv.org/abs/2008.07146v2)

### Inferences
- Keep arXiv ids in the .bib `eprint` fields and PMLR/NeurIPS proceedings URLs as primary pointers; use DOIs only where seen (Garivier-Moulines Springer DOI, Page 1954, Stat. Sci. 14-STS500).
- If using the Springer ALT paper, cite LNCS 6925 with the DOI; pages need checking.

### Gaps
- No Crossref/DOI landing page was reachable; DOIs for Li et al. 2010 (ACM), Dudik 2011, Swaminathan 2015, Wang 2017, Su 2020, Thomas 2016, Saito 2021 are not verified (most are PMLR/NeurIPS items with no DOI).
- Exact page range of Garivier & Moulines (ALT 2011) and Dudik et al. (ICML 2011) not seen.
- Russac et al. page range conflict unresolved.
- Which Kallus & Uehara paper is intended is unresolved.

---

## Preliminary fit ratings (my judgement from the evidence above; not verified guide content)

| Journal | Fit | Reason |
|---|---|---|
| TMLR | Med-High (methods framing) | Correctness-over-novelty review [BG], mandatory official template, OpenReview, appendix allowed; agri-economics framing must be trimmed |
| Decision Support Systems | Med | Decision-support scope; hybrid OA; needs a clear decision-making contribution |
| EJOR | Med | OR/decision-analysis fit; desk-reject in <1 week [S] is a quick signal |
| Smart Agricultural Technology | Med | Fully OA, $1,800 APC [S], agri-smart-systems scope; likely lower bar |
| Agricultural Systems | Med | System/modelling scope; graphical abstract required [S]; reviewers may want field relevance |
| IEEE Access | Med (fallback) | No page limit, $2,075 APC [S]; broad technical scope |
| Computers and Electronics in Agriculture | Low-Med | Novelty stance, likely wants real data |
| Expert Systems with Applications | Low-Med | Applied-AI scope; APC and highlights strictness unverified |
| Machine Learning (Springer) | Low-Med | ML venue for OPE side; guidelines not retrieved |
| JMLR | Low | Theory-leaning, style rigid |
| AJAE / Agricultural Economics / ERAE / Food Policy | Low | Expect empirical agricultural economics with real data; AJAE needs replication package |

## Recommended next steps for the coordinator
1. Allow the blocked hosts (sciencedirect.com, elsevier.com, jmlr.org, arxiv.org, crossref.org, academic.oup.com, wiley.com, ieee.org, springer.com) and re-run a fetch pass for the shortlisted four to five journals (TMLR, DSS, EJOR, Agricultural Systems, SAT).
2. Fix the Kallus & Uehara reference choice and Russac page numbers before locking the .bib.
3. Add an explicit "no human participants" statement and a code/data availability statement to the paper regardless of venue.
