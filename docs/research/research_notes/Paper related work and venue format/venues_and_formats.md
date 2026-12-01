# Venues, paper formats and submission requirements for an agricultural-AI benchmark-audit + negative-result paper (as of 2026-12-01)

**Method and reliability caveat (read first).** Every direct fetch of publisher or conference pages failed (the session network blocks neurips.cc, jmlr.org, sciencedirect.com, elsevier.com and keaipublishing.com: "getaddrinfo ENOTFOUND"). All findings below therefore come from WebSearch result snippets/summaries only, never from a full page read. Anything not stated in a returned result is marked **unconfirmed**. Metrics (impact factor, CiteScore, quartile) are quoted only where a search result stated a figure, and most are from third-party aggregators that disagree with each other; none is an official JCR/Scopus read. Items labelled "(background, unsourced)" come from general knowledge, not from a result, and must be verified before use. No contact names or e-mails are given.

The paper under consideration: an audit of two crop-recommendation benchmark datasets plus a negative result (independent agronomic knowledge does not help), with all experiments reproducible from committed run records.

---

## Q1. Which venues fit best, and how do the 8-12 candidates compare (ranked)?

### Takeaway
Best fit is **Transactions on Machine Learning Research (TMLR)** (rolling, no deadline, explicitly hospitable to reproducibility/robustness studies, correctness-over-novelty review (the last point is background, unsourced)) and, as the field-specific journal, **Artificial Intelligence in Agriculture (KeAi)** or **Smart Agricultural Technology (Elsevier)**; **Computers and Electronics in Agriculture (CEA)** is the prestige target but its stated scope explicitly downgrades work on previously published datasets, which is a real risk for a dataset audit. The **NeurIPS Evaluations & Datasets track** (renamed from "Datasets & Benchmarks" for 2026) explicitly welcomes negative results and audits, but its 2026 deadlines have passed; the next cycle (NeurIPS 2027) is unconfirmed.

### Cited Findings

#### Ranked comparison table (details per venue follow)

| Rank | Venue | Publisher | Fit | Neg. result / audit welcome? | Template | Ref. style | Review | OA cost |
|---|---|---|---|---|---|---|---|---|
| 1 | TMLR | TMLR / JMLR-OpenReview | ML-method/eval rigour; ag application OK if ML contribution clear (inference) | Reproducibility/robustness studies in scope | TMLR LaTeX style (file name unconfirmed) | unconfirmed | Double-blind, rolling | no fee found (unconfirmed) |
| 2 | Artificial Intelligence in Agriculture | KeAi (journal page also lists as Elsevier-family; hosting unconfirmed) | Direct ag-AI scope | not stated in results | unconfirmed | unconfirmed | unconfirmed | USD 1,100 + VAT |
| 3 | Smart Agricultural Technology | Elsevier | Applied ag tech, accepts off-the-shelf-technology applications | not stated | elsarticle | per-journal (unconfirmed) | unconfirmed | USD 1,800 (stated) |
| 4 | Computers and Electronics in Agriculture | Elsevier | Core ag-AI venue, but novelty bar | Scope text discourages published-dataset prototyping | elsarticle | per-journal (unconfirmed) | unconfirmed | USD 3,760 (as of 2021, stale) |
| 5 | NeurIPS Evaluations & Datasets track | NeurIPS Foundation | Evaluation/audit, negative results | Yes, explicitly | NeurIPS LaTeX style | n/a (unconfirmed) | Double-blind default | n/a; 2026 deadline passed |
| 6 | Scientific Reports | Springer Nature (Nature Portfolio) | Broad, soundness-based | Soundness-based (background, unsourced) | Springer Nature template (sn-jnl family) | unconfirmed | unconfirmed | USD 2,850 |
| 7 | Precision Agriculture | Springer | Precision ag; ML must serve agronomic decisions | not stated | Springer Nature template | unconfirmed | unconfirmed | EUR 2,990 optional OA (Mar 2024 listing) |
| 8 | Expert Systems with Applications / Knowledge-Based Systems | Elsevier | General applied AI | not stated | elsarticle (ESWA template on Overleaf) | ESWA: APA reportedly | unconfirmed | KBS: unconfirmed |
| 9 | Agricultural Systems | Elsevier | Systems analysis; poor fit | Discourages descriptive work without systems consideration | elsarticle | unconfirmed | unconfirmed | USD 3,820 (Cirad listing) |
| 10 | NeurIPS Climate Change AI workshop (Tackling Climate Change with ML) | climatechange.ai / NeurIPS | Workshop; ag has been a topic | workshop; unconfirmed | unconfirmed | unconfirmed | unconfirmed | n/a; 2026 edition passed |
| 11 | AAAI-27 AI for Social Impact (AISI) track | AAAI | Social-impact AI | unconfirmed | AAAI author kit | unconfirmed | unconfirmed | 2027 dates unconfirmed |
| 12 | ACM COMPASS | ACM SIGCAS/SIGCHI | Sustainable-societies computing | unconfirmed | ACM (acmart; unsourced) | unconfirmed | unconfirmed | 2026 deadline passed |
| 13 | KDD / ECML-PKDD / ICDM applied data science tracks | ACM / Springer / IEEE | Applied ML | unconfirmed | varies | varies | varies | dates unconfirmed |

#### TMLR
- Submissions must be PDFs generated with the TMLR LaTeX style file and template; review is double-blind and submissions must be anonymised; arXiv posting is allowed provided the TMLR submission does not link to a version naming the authors — [TMLR author guide / editorial policies (search summary)](https://www.jmlr.org/tmlr/editorial-policies.html)
- Submissions are rolling year-round with no deadlines; target final decision roughly 9 weeks after submission (not guaranteed) — [TMLR FAQ (search summary)](https://jmlr.org/tmlr/faq.html)
- Main text over 12 pages is allowed but the normal short review timeline is not guaranteed; appendix after references does not count — [TMLR FAQ](https://jmlr.org/tmlr/faq.html)
- Reproducibility studies are in scope: a report that systematically studies robustness/generalisability of a published method with actionable lessons can qualify; a separate "Reproducibility Certification" exists for papers whose primary purpose is reproducing published work — [TMLR editorial policies](https://www.jmlr.org/tmlr/editorial-policies.html)
- Submissions run through OpenReview — [TMLR home](https://www.jmlr.org/tmlr)
- No standing impact factor found; TMLR is a new journal (standing: not confirmed).

#### Artificial Intelligence in Agriculture (KeAi)
- Accepts original research papers, review articles, short communications and technical notes — [KeAi guide for authors (search summary)](https://www.keaipublishing.com/cn/journals/artificial-intelligence-in-agriculture/guide-for-authors/)
- Open-access fee USD 1,100 plus VAT; a best-paper-award invitation carries a one-year APC waiver — [KeAi open access page](https://www.keaipublishing.com/en/journals/artificial-intelligence-in-agriculture/open-access/)
- CiteScore 2021 = 9.4 (rank 34/269 in Artificial Intelligence; 64/747 in Computer Science Applications) — [KeAi news](https://www.keaipublishing.com/en/journals/artificial-intelligence-in-agriculture/news/artificial-intelligence-in-agriculture-citescore-2021-announced-94/); this is stale (2021); current value not confirmed.
- Template, reference style, blinding and declaration list: not returned (unconfirmed).

#### Smart Agricultural Technology (Elsevier)
- Open access with APC listed as USD 1,800 on Elsevier's page and by DOAJ ("up to 1800 USD"), with a waiver policy — [DOAJ listing](https://doaj.org/toc/2772-3755)
- The CEA scope text routes work built on off-the-shelf hardware/software to this companion journal — [Elsevier shop listing for CEA / agri computer systems](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) (via search summary).
- Guide for authors lives at sciencedirect.com/journal/smart-agricultural-technology/publish/guide-for-authors (not fetched) — [Cirad listing](https://ou-publier.cirad.fr/en/node/6307)
- Metrics: not confirmed.

#### Computers and Electronics in Agriculture (Elsevier)
- Scope: computer hardware, software, electronic instrumentation and control systems for agriculture; original papers, reviews, application notes; AI, sensors, machine vision, robotics listed — [Elsevier shop listing](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699)
- Novelty is central; applying existing technology to a new crop is not innovation; ML prototyping on previously published datasets is treated as preliminary, with authors urged to generate a rigorous dataset under controlled, reported conditions — same source (via search summary). **This is the key risk for a benchmark-audit paper.**
- Research data policy listed as "Deposit recommended" (not mandatory per that listing) — [Cirad listing](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3342)
- Open-access fee: USD 3,760 as of 2021 (stale; current unconfirmed) — same listing.
- Metrics (third-party, inconsistent): CiteScore 11.8, Q1 — [Researcher.Life](https://researcher.life/amp/journal/computers-and-electronics-in-agriculture/6996); 2-year impact 8.1 (2024: 8.061) — [Exaly](https://exaly.com/journal/15087/computers-and-electronics-in-agriculture/2-year-impact); impact factor 8.9 (2024) and 10.3 (2025) — [BioxBio](https://www.bioxbio.com/journal/COMPUT-ELECTRON-AGR). Official JCR/Scopus values: not confirmed; the sources conflict.

#### Agricultural Systems (Elsevier)
- Focus on systems analysis (modelling, farm or landscape decisions); discourages descriptive studies without systems considerations and trials not addressing systems issues — [Elsevier shop listing](https://shop.elsevier.com/journals/agricultural-systems/0308-521X)
- Hybrid OA, author-paid option USD 3,820 — [Cirad listing](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3256)
- CiteScore 11.90, Q1 (Peeref) vs 9.7 (Editage); sources disagree — [Peeref](https://www.peeref.com/journals/334/agricultural-systems), [Editage](https://www.editage.com/research-solutions/journal/agricultural-systems/9464). Confirmed standing: not confirmed.

#### Precision Agriculture (Springer)
- Optional author-paid OA, EUR 2,990 (listing updated 04/03/2024); article types: research articles, reviews, short articles, research notes — [Cirad listing](https://ou-publier.cirad.fr/index.php/en/api/notice-revue/docx?nids=3566) (Peeref lists it as not OA: conflicting).
- Springer's own template PDF: no strict manuscript-preparation rule; asks for an impact statement and 4-6 keywords — [Springer 11119 PRAG template 2024](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/11119_PRAG%20Template_2024.pdf)
- Median submission-to-first-decision 9 days (journal homepage snippet) — [Springer journal 11119](https://link.springer.com/journal/11119)
- Metrics: not confirmed.

#### Scientific Reports (Springer Nature)
- APC up to USD 2,850 / EUR 2,490 / GBP 2,290, waiver policy exists — [DOAJ](https://doaj.org/toc/2045-2322); USD 2,850 checked Oct 2026 per a third-party page — [Manusights](https://manusights.com/journals/scientific-reports)
- Data availability statement is mandatory (Springer Nature research-data policy: all original articles must include one) — [Nature submission guidelines](https://www.nature.com/srep/publish/guidelines), [Springer Nature research data policy](https://www.springernature.com/gp/authors/research-data-policy)
- Formats: "Article" (one capture also lists "Registered Report"); one capture states main text <= 4,500 words; the two captures disagree — [Nature submission guidelines](https://www.nature.com/srep/publish/guidelines)
- Claim that data deposition is required for all articles comes only from a third-party page: unconfirmed.
- Metrics: not confirmed.

#### Expert Systems with Applications (ESWA) / Knowledge-Based Systems (KBS), Elsevier
- ESWA: an Overleaf ESWA LaTeX template exists and (third-party) indicates APA reference style and a "Data availability" section — [Overleaf ESWA template](https://www.overleaf.com/latex/templates/eswa-journal-article-template/xryvqrgpxdvx); reference-style claim unverified against the official guide.
- KBS: CiteScore 13.7 (2025 Scopus data per aggregator) or 12 (another); impact factor 8.038 (2020, stale); APC unconfirmed — [Researcher.Life](https://researcher.life/journal/knowledge-based-systems/6239), [Wikipedia](https://en.wikipedia.org/wiki/Knowledge-Based_Systems_(journal))
- ESWA metrics: not confirmed (no figure returned).

#### NeurIPS 2026 Evaluations & Datasets (E&D) track (formerly Datasets & Benchmarks)
- Track renamed for 2026; welcomes negative results, critical analyses and use-case-inspired evaluations; a blog post says a paper need not beat a baseline and lists rigorous reproduction, auditing and stress-testing of prior evaluations — [NeurIPS E&D call](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets), [NeurIPS blog, 23 Mar 2026](https://blog.neurips.cc/2026/03/23/introducing-the-evaluations-datasets-track-at-neurips-2026/)
- 2026 dates: abstract 4 May, full paper 6 May (AoE), notification 24 Sep, camera-ready 6 Nov 2026 — all passed as of 1 Dec 2026. Next cycle: unconfirmed (typically spring; background, unsourced).
- Blinding: main call says default double-blind LaTeX format; one fragment mentions choosing single-blind on the submission form; unresolved — [NeurIPS E&D call](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets)
- Datasets must use Croissant machine-readable metadata; datasets/code must be accessible and documented at submission — same source (search summary).
- Main-track page limit: 9 content pages (references, checklist, acknowledgements and appendices do not count); LaTeX style file only, no Word, no format modification — [NeurIPS E&D reviewing guidelines](https://nips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines) and [Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook). The E&D-specific page limit was not found (unconfirmed).
- NeurIPS 2026 has a "Negative Results" contribution type with a high significance bar — [NeurIPS reviewer guidelines](https://neurips.cc/Conferences/2026/ReviewerGuidelines) (via search summary).

#### Workshops and application tracks
- NeurIPS 2026 Tackling Climate Change with ML workshop: submission deadline 29 Aug 2026, decisions 29 Sep, workshop 11 Dec 2026 in Sydney; 2026 pages found did not mention agriculture, 2025 call listed "Agriculture and food" — [Climate Change AI event page](https://www.climatechange.ai/events/neurips2026), [2025 page](https://climatechange.ai/events/neurips2025). Late-December 2026 submissions are not possible for this edition; ICLR/other 2027 climate workshops: unconfirmed.
- An "Agri AI 2026" workshop at AAAI-26 exists — [Agri AI 2026](https://agriai-workshop.github.io/aaai2026); a 2027 edition: unconfirmed.
- AAAI-27 (Montréal, 16-23 Feb 2027) continues an AI for Social Impact track; its deadline and page limit were not retrieved; main-track camera-ready 14 Dec 2026 shown, which implies the AISI submission window has already closed — [AAAI-27 AISI call](https://aaai.org/conference/aaai/aaai-27/aisi-call/), [main track call](https://aaai.org/conference/aaai/aaai-27/main-technical-track-call/). Deadline unconfirmed.
- ACM COMPASS 2026: papers deadline 21 Mar 2026 (extended from 7 Mar); posters 27 Mar and 15 May 2026; held online 27-31 Jul 2026; sponsored by ACM SIGCAS and SIGCHI; no 2027 call found — [COMPASS call](https://compass.acm.org/?p=7231), [SIGCHI event page](https://sigchi.org/events/compass-2026/)
- KDD 2026 (Jeju, 9-13 Aug 2026) has two cycles and separate Research / Applied Data Science tracks (a paper cannot go to both); ADS deadlines and page limit not retrieved; the mirrored page's 2025 date looks wrong — [KDD research-track CFP mirror](https://websnapshot.pages.dev/html/readit.plus_a_CCqVB_research-track-call-for-papers.html). ECML-PKDD 2026 and ICDM 2026 applied tracks exist (Naples 7-11 Sep 2026) — [ECML-PKDD ADS](https://ecmlpkdd.org/2026/submissions-ads-track/); 2027 dates unconfirmed.

### Inferences
- A dataset audit plus negative result is an *evaluation* contribution. Venues that judge soundness and rigour (TMLR, Scientific Reports, NeurIPS E&D) fit better than venues that require technological novelty (CEA). AI in Agriculture and Smart Agricultural Technology are the realistic ag-specific tier-1/high-Q1 options; CEA is possible only if framed around new method/protocol contributions (e.g. a leakage-aware evaluation protocol and reproducible record format) rather than the audit alone.
- The two best fits are therefore (1) TMLR, if the authors can frame an ML-evaluation contribution that generalises beyond crop recommendation, and (2) Artificial Intelligence in Agriculture (or Smart Agricultural Technology as a backup) for the domain audience. NeurIPS E&D 2027 is the top conference option once a call appears.
- Every named conference deadline for 2026 has passed as of 2026-12-01; the practical submission path now is a rolling journal (TMLR, Elsevier/KeAi/Springer journals).

### Gaps
- No official impact factor/quartile could be confirmed for any venue; only third-party aggregator figures that conflict.
- TMLR APC/fee, reference style and exact template file name not returned.
- AI in Agriculture blinding, template, reference style, declarations not returned.
- NeurIPS 2027 E&D dates and E&D page limit, AAAI-27 AISI deadline/page limit, KDD ADS deadlines, COMPASS 2027, ICTD: all unconfirmed. ICTD as a separate current venue was not found (merged into/associated with COMPASS in these results is unconfirmed).
- Submission-cycle details for 2027 conferences generally unconfirmed.

---

## Q2. What is the exact template/class for each, and is it available via Overleaf or the publisher?

### Takeaway
Elsevier journals (CEA, SAT, Agricultural Systems, ESWA, KBS) use the `elsarticle` class (CTAN; Overleaf gallery has Elsevier templates), Springer/Springer Nature journals use the Springer Nature LaTeX template (`sn-jnl.cls`, sample `sn-article.tex`, Overleaf, version 3.1 Dec 2024), NeurIPS uses its official LaTeX style (Overleaf copies exist), and TMLR requires its own LaTeX style (file name not confirmed by results).

### Cited Findings
- `elsarticle` is on CTAN; three templates ship: `elsarticle-template-num.tex` (numbered), `elsarticle-template-harv.tex` (author-year), `elsarticle-template-num-names.tex` (numbered with author names), with matching `elsarticle-num.bst`, `elsarticle-harv.bst`, `elsarticle-num-names.bst`; author-year uses natbib (`\citep`, `\citet`) and `biboptions`; one source gives CTAN version 3.5 (2026-01-09), an Overleaf listing mentions v3.4c — [CASRAI summary](https://casrai.org/guides/elsevier-latex-template), [CTAN elsarticle](https://ctan.org/tex-archive/macros/latex2e/contrib/elsarticle/?lang=en), [Overleaf Elsevier template](https://www.overleaf.com/latex/templates/elsevier-article-elsarticle-template/vdzfjgjbckgz), [Elsevier LaTeX page](https://www.elsevier.com/latex)
- Elsevier says some journals require a specific reference style, so the journal's guide governs — [CASRAI summary](https://casrai.org/guides/elsevier-latex-template)
- Springer Nature template: class `sn-jnl.cls`, sample `sn-article.tex`, reference-style options in `\documentclass` such as `sn-basic`, `sn-mathphys-num`, `sn-mathphys-ay` (author-year), `sn-aps`, each with a matching `.bst`; usable for any Springer Nature journal; Overleaf versions "3.1 December 2024" — [Overleaf Springer Nature template](https://www.overleaf.com/latex/templates/springer-nature-latex-template/myxmhdsbzkyd), [sn-jnl.cls copy](https://h1dp.desy.de/psfiles/papers/sn-jnl.cls). The "sn-article.cls" name was not confirmed; the class is `sn-jnl.cls`.
- Precision Agriculture: Springer provides a journal-specific template PDF (2024) — [Springer PRAG template](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/11119_PRAG%20Template_2024.pdf)
- ESWA has an Overleaf LaTeX template (based on Elsevier) — [Overleaf ESWA template](https://www.overleaf.com/latex/templates/eswa-journal-article-template/xryvqrgpxdvx)
- NeurIPS: Overleaf hosts NeurIPS templates (e.g. 2018, 2022 versions) and the 2026 reviewing guidelines say only the official LaTeX style file is accepted and formatting must not be modified — [Overleaf NeurIPS 2022](https://www.overleaf.com/latex/templates/neurips-2022/kxymzbjpwsqx), [Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook). The NeurIPS 2026 Overleaf template specifically: not confirmed.
- TMLR: must use TMLR LaTeX stylefile and template — [TMLR editorial policies](https://www.jmlr.org/tmlr/editorial-policies.html). File name and download location not returned.
- AAAI uses an Author Kit (not Overleaf-checked) — [AAAI-27 call](https://aaai.org/conference/aaai/aaai-27/aisi-call/) (mention only).

### Inferences
- Practical path for the authors: build the manuscript as a generic article with a clean bibliography (natbib, BibTeX), then re-skin to `elsarticle` (Elsevier), `sn-jnl` (Springer/Scientific Reports) or the TMLR/NeurIPS style. Moving between `elsarticle-num` and `elsarticle-harv` only changes the `.bst` and cite commands.
- (Background, unsourced) TMLR's style files (`tmlr.sty`) are distributed in the TMLR GitHub repository and on Overleaf; ACM venues use `acmart`; KeAi journals typically accept `elsarticle`-based or Word submissions. All unverified.

### Gaps
- Official KeAi LaTeX policy for Artificial Intelligence in Agriculture, Smart Agricultural Technology's template statement, TMLR file name, NeurIPS 2026 E&D page limit and checklist file, AAAI/ACM template details: not returned.

---

## Q3. What are the mandatory declarations and the generative-AI disclosure policy of each?

### Takeaway
Elsevier journals require a generative-AI statement placed before the references; Springer Nature journals require LLM use to be documented in Methods (with an AI-use declaration pointer at the end, per newer guidance) and exempt pure copy-editing; AI cannot be an author anywhere. Competing-interests and author-contribution (CRediT) statements are expected for Elsevier journals; a data availability statement is mandatory at Springer Nature. Per-journal text for CEA, SAT, AI in Agriculture, TMLR and NeurIPS E&D was not retrieved.

### Cited Findings
- Elsevier: statement in a section "Declaration of generative AI and AI-assisted technologies in the writing process" (journal policy wording varies: "...in the manuscript preparation process") placed at the end, just above the references; template sentence: "During the preparation of this work, the author(s) used [TOOL/SERVICE] to [REASON]. After using this tool/service, the author(s) reviewed and edited the content as needed and take(s) full responsibility for the content of the publication." (second sentence from background; verify). Basic grammar/spelling/punctuation tools exempt; substantive rewriting not exempt; AI used in the research process itself belongs in the Methods; AI cannot be listed as author; authors must verify AI-generated references — [Elsevier writing policy](https://www.elsevier.com/en-gb/about/policies-and-standards/the-use-of-generative-ai-and-ai-assisted-technologies-in-writing-for-elsevier), [Elsevier journal GenAI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
- Elsevier guides (examples from other journals) require a competing-interests declaration even when none, often CRediT author-contribution statement, highlights and graphical abstract as separate files, and a data availability section — [Elsevier guide examples](https://www.elsevier.com/journals/alexandria-engineering-journal/1110-0168/guide-for-authors), [Biochemical Engineering Journal guide](https://www.elsevier.com/journals/biochemical-engineering-journal/1369-703X/guide-for-authors). These are different journals; the CEA/SAT/Agricultural Systems guides themselves were not retrieved, so applicability is an inference. CEA research data policy: "deposit recommended" — [Cirad](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3342)
- Springer Nature: LLMs are not authors; LLM use documented in Methods (or equivalent); AI-assisted copy-editing needs no declaration; newer guidance asks for an "AI Use Declaration" at the end pointing to Methods and confirming accountability; generative-AI images not permitted; reviewers should not upload manuscripts to AI tools — [Springer AI policy](https://www.springer.com/de/editorial-policies/artificial-intelligence--ai-/25428500), [Springer Nature AI guidance](https://group.springernature.com/gp/group/ai/ai-guidance-for-our-researchers-and-communities) (Scientific Reports page itself not confirmed)
- Springer Nature: data availability statement mandatory for original articles — [Springer Nature research data policy](https://www.springernature.com/gp/authors/research-data-policy)
- KeAi: multiple KeAi guides carry a data availability section and a generative-AI declaration (examples from other KeAi journals, not AI in Agriculture) — [KeAi AI in Food guide](https://www.keaipublishing.com/en/journals/ai-in-food/guide-for-authors/). Applicability to AI in Agriculture: unconfirmed.
- NeurIPS 2026: a paper checklist is part of the submission but outside the page limit; the "Author Use of Agents and Large Language Models" policy sits in the Main Track Handbook (text not retrieved) — [NeurIPS reviewing guidelines](https://nips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines), [Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook). E&D track requires code/datasets accessible and documented, Croissant metadata for datasets — [NeurIPS E&D call](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets)
- TMLR: double-blind anonymisation requirements; generative-AI policy and mandatory statements: not returned.

### Inferences
- Common-denominator declarations to prepare once and reuse: data availability, code availability (repository and commit/run-record identifiers), ethics statement (no human/animal subjects; datasets are public tabular data), competing interests, funding, CRediT author contributions, generative-AI declaration, acknowledgements. Place the AI statement before references (Elsevier) and also describe any AI used in analysis in Methods (Elsevier and Springer Nature).
- Because the paper stresses reproducibility from committed run records, deposit the record bundle in a DOI-issuing archive and cite it in the data/code availability statements; for TMLR/NeurIPS, anonymise the link at submission (anonymous mirror).

### Gaps
- Exact CEA, SAT, Agricultural Systems, AI in Agriculture, Precision Agriculture, TMLR and NeurIPS E&D declaration lists not retrieved. Single/double-blind status for all journals except TMLR and NeurIPS unconfirmed (Elsevier journals commonly offer single-blind; background, unsourced).

---

## Q4. What is the standard section structure, contribution-list convention and figure/table caption convention?

### Takeaway
Search results returned no authoritative statement of an agricultural-AI section norm, so the structure below is the common convention (background, unsourced) and should be treated as a recommendation, not a verified rule; elements that the results do support are the Elsevier/Springer title-page and declaration items.

### Cited Findings
- Elsevier guides list "Essential title page information" and "Highlights" as distinct requirements and take graphical abstracts and highlights as separate uploads — [Elsevier guide examples](https://www.elsevier.com/journals/biochemical-engineering-journal/1369-703X/guide-for-authors) (other journals; applicability to CEA inferred)
- Springer's Precision Agriculture template asks for an impact statement and 4-6 keywords — [Springer PRAG template](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/11119_PRAG%20Template_2024.pdf)
- Scientific Reports limits main text (one capture: 4,500 words) — [Nature submission guidelines](https://www.nature.com/srep/publish/guidelines)
- NeurIPS counts Introduction through Limitations as the nine "main content" pages — [NeurIPS reviewing guidelines](https://nips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)

### Inferences
- Recommended structure for Elsevier/Springer ag-AI journals (background, unsourced): Title; Abstract (structured prose, 150-250 words); Keywords; Highlights (Elsevier, 3-5 bullets, <= 85 characters each); 1 Introduction; 2 Related work; 3 Materials and methods (datasets, audit protocol, models, knowledge-prior construction, evaluation, reproducibility record format); 4 Results; 5 Discussion (including limitations and threats to validity); 6 Conclusion; Declarations (data availability, code availability, ethics, generative AI, competing interests, funding, CRediT, acknowledgements); References. For TMLR/NeurIPS: Introduction, Related work, Method/Audit protocol, Experiments, Discussion/Limitations, Broader impact, checklist; negative result placed in the abstract and introduction explicitly.
- Contribution lists: ML venues (TMLR, NeurIPS) commonly use 3-4 bullet contributions; agricultural journals typically close the Introduction with a prose paragraph ("The main contributions of this study are..."), sometimes numbered inline (i)-(iii). Choose prose with inline numbering for the Elsevier/Springer ag journals and bullets for TMLR/NeurIPS (background, unsourced).
- Caption convention: self-contained caption = (1) a bold one-sentence title stating what is shown, (2) the setup in one line (dataset, split, metric, n of seeds, interval type), (3) the take-away sentence ("X does not improve over Y; differences lie within the 95% interval"), (4) abbreviations defined, and tables with captions above and figures with captions below, colour-blind-safe palettes with markers/line styles distinct in greyscale. Every figure/table is referenced in text and the numbers regenerate from the committed run records (background, unsourced; consistent with the reproducibility claim).

### Gaps
- No search result documented section norms or caption rules for CEA, SAT, AI in Agriculture or Precision Agriculture; verify against each journal's Guide for Authors and 2-3 recent published papers per journal before final formatting.
- Maximum length (words/pages) for CEA, SAT, AI in Agriculture, Precision Agriculture, ESWA, KBS: not returned (unconfirmed).

---

## Sources note
Because only search summaries were available, treat the entries marked "unconfirmed" as to-do items for the authors to verify on each venue's official Guide for Authors / Call for Papers page (these hosts need to be allowed in the session network settings for a direct fetch).
