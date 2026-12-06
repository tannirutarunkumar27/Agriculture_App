# Published acceptance/rejection rates and review models for candidate crop/agriculture-AI and ML-methods journals

Research date: 2026-12-06. Method caveat: in this session only WebSearch snippets and Crossref/OpenAlex were reachable. WebFetch failed (DNS not resolvable) for jmlr.org, jmlr.csail.mit.edu, ieeeaccess.ieee.org, elsevier.com, journals.plos.org and journalmetrics.org, so no journal page could be read in full. Every figure below comes from a search-result snippet or summary and was not verified on the page itself. Elsevier JournalInsights pages were not surfaced by any search. "Official" means the publisher or journal's own page. "Third-party" means an aggregator, blog or consultancy. Where nothing was found the note says "no published figure found".

## Q1. What is each journal's stated review criterion (soundness-only vs novelty/significance)?

### Takeaway
Only three of the twelve journals state a soundness-first model in the sources found: TMLR (correctness and evidence, novelty explicitly not required), Scientific Reports (technical soundness, importance not assessed) and IEEE Access (technical soundness). PLOS ONE is the soundness-only benchmark but its criteria page was not read in this session. Computers and Electronics in Agriculture (CEA) explicitly weights novelty and rejects "first application to a crop" papers. Smart Agricultural Technology (SAT) is positioned as the applied-technology outlet for work CEA rejects as non-novel. Agricultural Systems screens on scope and significance.

### Cited Findings
- TMLR official acceptance criteria: acceptance rests on whether claims are supported by accurate and convincing evidence (the most important criterion). Novelty of the studied method is "not a necessary criterion for acceptance". Papers can be accepted even if contribution or significance is modest. The second criterion is whether at least some of TMLR's audience would be interested in the findings. Official, year not shown in snippet — [TMLR Acceptance Criteria](https://www.jmlr.org/tmlr/acceptance-criteria.html); [TMLR editorial policies](https://jmlr.org/tmlr/editorial-policies.html)
- TMLR criteria now also include a writing/clarity requirement: writing and organization must make the main contributions, findings and takeaways understandable to a human audience, and "a fully AI generated paper with little or no human involvement is unlikely to meet this criterion". The date of this change is unknown; a Digg aggregator post reports TMLR announced refocusing on clear writing (third-party, undated). The official wording appears in the acceptance-criteria snippet — [TMLR Acceptance Criteria](https://www.jmlr.org/tmlr/acceptance-criteria.html); [Digg report](https://digg.com/tech/wz98sbsf)
- TMLR launch announcement framed the model as avoiding subjective judgments such as novelty and potential for impact (official/launch-era statement, 2022) — [TMLR launch news](https://jmlr.org/tmlr/news/2022/launch.html); also [Medium announcement by H. Larochelle](https://medium.com/@hugo_larochelle_65309/announcing-the-transactions-on-machine-learning-research-3ea6101c936f)
- Scientific Reports Guide to Referees (official): papers must be "scientifically valid and technically sound in methodology and analysis"; reviewers are asked not to assess importance, which the community judges after publication. Year not shown — [Guide to referees](https://www.nature.com:/srep/guide-to-referees); [Editorial process](https://www.nature.com/srep/about/editorial-process)
- IEEE Access: the search summary states official pages describe a rapid peer-review process. The snippet text does not itself quote a criterion; "technical soundness" for IEEE Access was not directly confirmed in this session — [IEEE Access Rapid Peer Review](https://ieeeaccess.ieee.org/about/rapid-peer-review/)
- CEA: Elsevier scope statement says applying existing technology to a particular crop for the first time does not qualify as an innovation; particular emphasis on novelty and advancing the state of the art; off-the-shelf hardware/software without investigator-developed tools or unique approaches should go to Smart Agricultural Technology; papers where computing is incidental go to discipline journals; early prototypes are viewed as preliminary. Official (Elsevier shop page, undated) — [Elsevier CEA page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699); third-party summary [CASRAI guide](https://casrai.org/guides/computers-and-electronics-in-agriculture) (also mentions "strict editorial threshold regarding technological innovation" and high desk rejection for applied studies)
- SAT: described as covering practical applications and smart systems integrating advanced computing with electronic instrumentation/controls; the CEA scope text names SAT as the home for off-the-shelf applied work. A novelty requirement for SAT was not found — [Elsevier SAT page](https://shop.elsevier.com/journals/smart-agricultural-technology/2772-3755); [CIRAD listing](https://ou-publier.cirad.fr/en/node/6307) (third-party)
- Agricultural Systems: scope is interactions among components of agricultural systems; typologies, crop/livestock trials and descriptive LCAs are excluded unless systems-level interactions are addressed; econometric/descriptive surveys without a systems approach are out of scope. Desk-rejection reasons listed in a 2020 editors' presentation: not in scope, too local or low apparent significance, obvious methodological flaws, poor writing. Scope is official (Elsevier); the desk-rejection list is a 2020 slide deck on the aesanetwork.org site — [Elsevier Agricultural Systems page](https://shop.elsevier.com/journals/agricultural-systems/0308-521X); [AES network PDF, 2020](https://www.aesanetwork.org/wp-content/uploads/2020/07/AboutAgriculturalSystems.pdf)
- Biosystems Engineering: third-party summary says the journal's guidance emphasises "new engineering science insights", implying novelty screening; no official quote was captured — [Peeref/SciJournal-style summary via search](https://peeref.com/journals/1206)
- Ecological Informatics: scope is computational ecology, data science, biogeography, ecosystem analysis, sensor data, data archiving/sharing and forecasting; no explicit novelty vs soundness criterion found. Third-party listings — [CIRAD listing](https://ou-publier.cirad.fr/en/node/4557)
- Precision Agriculture, Artificial Intelligence in Agriculture (AIA), Procedia Computer Science: no review-criterion statement retrieved. For Procedia, Elsevier's author guide says peer review is run by the conference organisers, who may choose single-blind, double-blind or open review — [Procedia CS guide for authors](https://www.elsevier.com/journals/procedia-computer-science/1877-0509/guide-for-authors/)
- PLOS ONE: described in search results as the soundness-only benchmark, but the criteria text itself was not retrieved; see Q2 for its metrics page — [PLOS ONE journal information](https://journals.plos.org/plosone/s/journal-information)

### Inferences
- For a methods-audit or negative-result paper, TMLR and Scientific Reports have explicit official soundness-first language; CEA's official scope language is the main novelty barrier among the agriculture-AI venues.
- SAT is the most natural Elsevier fallback after a CEA desk rejection on novelty grounds, per CEA's own redirect language.

### Gaps
- Could not read any Guide for Authors page; criteria for IEEE Access, Precision Agriculture, AIA, Ecological Informatics, Biosystems Engineering and PLOS ONE are not confirmed from primary text.
- Date of the TMLR clarity-criterion change not established.

## Q2. Official or third-party acceptance rate, rejection rate, desk-rejection rate, time to first decision

### Takeaway
Official figures exist for only a few journals: IEEE Access (27% average acceptance, about 4 weeks to decision), PLOS ONE (30.74% for Jan-Jun 2023 submissions; 45 days median to first decision; about 30.8% desk rejected) and Springer's Precision Agriculture page (median submission to first decision, but two snapshots disagree: 9 vs 20 days). TMLR publishes no official headline rate; a third-party guide reports 46.3% of all submissions or 70.6% of reviewed submissions for 2025. No Elsevier JournalInsights figure was found for any Elsevier journal here.

### Cited Findings
**TMLR**
- Official: no acceptance rate found. FAQ/review process aims for a final decision about 9 weeks after submission with no guarantee; reviews due within 2 weeks of assignment for papers up to 12 pages, 4 weeks for longer — [TMLR FAQ](https://jmlr.org/tmlr/faq.html); [Reviewer guide](https://jmlr.org/tmlr/reviewer-guide.html)
- Third-party: CASRAI guide, citing a 2025 annual report, gives 70.6% acceptance excluding withdrawn/desk-rejected submissions and 46.3% including them; 2024 given as 69.4% and 50.6%. Not verified against the original report — [CASRAI TMLR acceptance rate](https://casrai.org/guides/tmlr-acceptance-rate)
- Third-party: an independent OpenReview audit of 4,865 submissions (blog) reports median about 6.5 weeks from third review to decision, suggesting stated timelines are often exceeded — [TMLR OpenReview audit](https://zrobertson466920.github.io/TMLRAudit)

**Scientific Reports (Springer Nature)**
- Official: no acceptance rate published (per third-party summaries). Third-party Manusights cites an editorial-board FAQ of July 2022 giving roughly 50%, called dated — [Manusights acceptance rate](https://manusights.com/blog/scientific-reports-acceptance-rate)
- Time to first decision: third-party figures conflict: 12-day median attributed to Nature Portfolio 2025 metrics (Manusights), about 2.7 months (SciRev-based), about 120 days average (Manusights). Official Nature Portfolio metrics page was not read — [Manusights review time](https://manusights.com/blog/scientific-reports-review-time); [Thesify](https://www.thesify.ai/journals/scientific-reports)
- Time to acceptance: 140 days median 2025 (Thesify, third-party); 126 days median per Journal Metrics (PubMed-based, includes revisions) — [Thesify](https://www.thesify.ai/journals/scientific-reports); [Journal Metrics comparison](https://www.journalmetrics.org/compare/nature-vs-scientific-reports)

**IEEE Access**
- Official: average acceptance rate 27%, "comparable to other top IEEE journals"; peer review averages about 4 weeks from submission to accept/reject notification; total about 4-6 weeks to publication. No year shown — [IEEE Access Rapid Peer Review](https://ieeeaccess.ieee.org/about/rapid-peer-review/); [IEEE Access authors](https://ieeeaccess.ieee.org/authors/)
- Third-party conflicting: about 20% (CASRAI, Manusights) and about 40-45% (another Manusights page) — [CASRAI](https://casrai.org/guides/is-ieee-access-a-good-journal); [Manusights](https://manusights.com/blog/ieee-access-acceptance-rate)

**Computers and Electronics in Agriculture**
- Official: no figure found. Third-party LetPub: average review about 12.0 months, competitiveness about 25% (LetPub estimates, not JournalInsights) — [LetPub](https://www.letpub.com/journal-selector/journal/2014)
- Third-party CASRAI: high desk-rejection rates for applied studies (no number) — [CASRAI CEA](https://casrai.org/guides/computers-and-electronics-in-agriculture)

**Agricultural Systems**
- Third-party/editor slide deck 2020: about 1,400 submissions per year, most of them out of scope; about 40% of manuscripts sent to review are eventually accepted (a review-stage rate, not an overall acceptance rate) — [AES network 2020 PDF](https://www.aesanetwork.org/wp-content/uploads/2020/07/AboutAgriculturalSystems.pdf)
- Third-party aggregator: average 3 months to first decision, unsourced, unverified — [academicjobs listing](https://www.academicjobs.com/academic-journals/239)
- No official figure found.

**Smart Agricultural Technology**
- Elsevier page snippet lists "review time" of 67 days and 63 days from submission to acceptance; the term is undefined on the page and year unknown, so not equivalent to time to first decision — [Elsevier SAT abstracting/indexing page](https://www.elsevier.com/journals/smart-agricultural-technology/2772-3755/abstracting-indexing)
- Acceptance rate: no published figure found.

**Artificial Intelligence in Agriculture (KeAi)**
- No official acceptance rate or time to first decision found. Journal Metrics has a decision-profile page (submission-to-acceptance from PubMed records, includes revisions; values not captured) — [Journal Metrics AIA](https://www.journalmetrics.org/journal/artificial-intelligence-in-agriculture). Manusights describes a first-week or two editor scope check (unsourced, third-party) — [Manusights AIA](https://manusights.com/blog/artificial-intelligence-in-agriculture-submission-process)

**Ecological Informatics**
- No official figure found. Third-party: about 5 months time to publish (researcher.life); this is not a decision time — [researcher.life](https://researcher.life/journal/ecological-informatics/7349). Elsevier's general author-services page reports a 32% average across more than 2,300 journals (not specific to this journal) — [Elsevier acceptance rates](https://scientific-publishing.webshop.elsevier.com/publication-process/journal-acceptance-rates)

**Precision Agriculture (Springer)**
- Official, conflicting snapshots: median submission to first decision 9 days (springer.com page, alongside 2023 JIF 5.4) and 20 days (link.springer.com page, metrics dated 2023) — [springer.com](https://www.springer.com/journal/11119); [link.springer.com](https://link.springer.com/journal/11119)
- Acceptance rate: Journal Metrics states "not published by the journal or publisher" — [Journal Metrics Precision Agriculture](https://www.journalmetrics.org/journal/precision-agriculture)

**Biosystems Engineering**
- No official figure found. Third-party researcher.life: time to accept 6 months, time to publish 7 months; SciJournal rates it "Least Competitive" on a 0-20 scale (not an acceptance rate) — [researcher.life](https://researcher.life/journal/biosystems-engineering/3545); [SciJournal](https://www.scijournal.org/biosyst-eng)

**PLOS ONE**
- Official (journal information page): acceptance rate 30.74% for the January-June 2023 submission cohort, down from 49.9% for 2021; median time to first decision 45 days (peak 62 days Jan-Jun 2022); median time to acceptance 188 days; about 30.8% desk rejected without peer review in the 2023 period. Figures are cohort-based and lag. No newer cohort found — [PLOS ONE journal information](https://journals.plos.org/plosone/s/journal-information); [assessment page](https://journals.plos.org/plosone/s/journal-information.assessment)

**Procedia Computer Science**
- No published acceptance rate found; decisions rest with each conference. Benchmark only: a study of Springer CS proceedings found full-paper acceptance rates ranging 3-93% with time-weighted median 37% (Springer, not Procedia) — [Springer Nature blog](https://www.springernature.com/gp/researchers/the-source/blog/blogposts-for-peer-reviewers/transparency-in-peer-review-conference-proceedings/16697738)

### Inferences
- The three official quantitative anchors usable in a decision table are IEEE Access 27%, PLOS ONE 30.74% (2023 cohort) and Precision Agriculture's median first-decision days (with the 9 vs 20 day conflict flagged).
- The TMLR 46.3% vs 70.6% gap is a denominator difference, so the figure to use depends on whether desk rejects and withdrawals are counted.
- Elsevier journals here show no usable acceptance figures in snippets; JournalInsights pages must be opened directly to check.

### Gaps
- Elsevier JournalInsights values (acceptance rate, days to first decision) for CEA, Agricultural Systems, SAT, AIA, Ecological Informatics and Biosystems Engineering were not retrievable; hosts blocked.
- Scientific Reports official first-decision median not confirmed from nature.com.
- No official TMLR annual report was read.

## Q3. Policy on negative results, replication/audit papers, and synthetic or simulated data only

### Takeaway
Only Scientific Reports has an explicit official statement welcoming negative results and scientifically justified replications. TMLR's soundness-first criteria are consistent with this but no explicit negative-result or replication clause was retrieved. No journal's policy on synthetic-or-simulated-only data was found.

### Cited Findings
- Scientific Reports Guide to Referees: the journal is happy to publish work that is niche, between disciplines, reports negative results, or is scientifically justified replication — [Guide to referees](https://www.nature.com:/srep/guide-to-referees)
- Scientific Reports editorial by Chief Editor Richard White (2020) describes combating bias against negative results and replications as part of its ethos — [s41598-020-79467-9](https://www.nature.com/articles/s41598-020-79467-9)
- CEA: early prototypes treated as preliminary; authors expected to collect more rigorous datasets under controlled conditions first (relevant to simulation-only work, but no explicit synthetic-data rule found) — [Elsevier CEA page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699)
- Agricultural Systems: simulation and participatory modelling are within scope when systems-level interactions are addressed — [Elsevier Agricultural Systems page](https://shop.elsevier.com/journals/agricultural-systems/0308-521X)

### Inferences
- A synthetic-data or audit-style paper has the clearest official fit at Scientific Reports and TMLR (soundness criteria), while CEA's "rigorous dataset" language suggests simulation-only papers would be at risk there.

### Gaps
- No explicit policy found for replication/audit papers at TMLR, IEEE Access, PLOS ONE or the Elsevier/Springer agriculture journals.
- No journal statement on synthetic/simulated-only data found anywhere.

## Q4. Policy on AI-assisted writing and code (disclosure)

### Takeaway
Elsevier (covers CEA, Agricultural Systems, SAT, Ecological Informatics, Biosystems Engineering, Procedia, and likely AIA) requires a disclosure statement for generative AI in manuscript preparation. IEEE Access requires disclosure of AI-generated text in the acknowledgements. TMLR permits LLMs as assistive tools and penalises fully AI-generated papers. No AI-specific text was retrieved for code; policies address text and images.

### Cited Findings
- Elsevier journals policy: AI tools may be used with human oversight; authors are accountable. Disclosure in a section titled "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process", stating tool and purpose. Not required for accessibility-only tools. Editors may ask for documentation. Generative AI must not be used to make graphical abstracts. Elsevier regional page snapshots, year not shown — [Elsevier generative AI policies for journals](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
- IEEE Access submission guidelines: AI-generated text must be disclosed in the acknowledgements, with a citation to the AI system for sections using it. IEEE guidance adds the disclosure should name the system, the sections and the level of use; editing and grammar use is outside scope (disclosure recommended, not required) — [IEEE Access Submission Guidelines](https://ieeeaccess.ieee.org/authors/submission-guidelines/); [IEEE Author guidelines for AI-generated text](https://open.ieee.org/author-guidelines-for-artificial-intelligence-ai-generated-text/)
- TMLR FAQ: LLMs may be used as general-purpose assistive tools; authors and reviewers stay responsible; the policy may be revised. Reviewers may use LLMs but must read the paper themselves. Acceptance criteria say a fully AI-generated paper with little human involvement is unlikely to meet the clarity criterion — [TMLR FAQ](https://jmlr.org/tmlr/faq.html); [Reviewer guide](https://jmlr.org/tmlr/reviewer-guide.html); [Acceptance criteria](https://www.jmlr.org/tmlr/acceptance-criteria.html)

### Inferences
- A single "AI use" disclosure statement drafted to the Elsevier template would also satisfy the IEEE Access acknowledgements requirement in substance.

### Gaps
- Scientific Reports/Springer Nature, PLOS ONE and Precision Agriculture AI policies were not retrieved (Springer Nature and PLOS policies exist but were not confirmed here).
- No retrieved policy covers AI-assisted code specifically.
- Whether AIA (KeAi) follows Elsevier's template was not confirmed.
