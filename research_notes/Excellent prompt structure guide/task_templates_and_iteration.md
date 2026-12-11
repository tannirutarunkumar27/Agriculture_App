# Prompt structures by task type, and how to iterate/evaluate prompts (as of Dec 2026)

Research limits: platform.openai.com and developers.openai.com were NOT reachable from this session (network allowlist), so OpenAI points come only from a search-result summary and are flagged. Google guides were not fetched. Templates below are my synthesis from cited principles; they are marked as Inferences, not sourced facts.

## Q1. For each task type, which prompt components matter most and what is a proven template?

### Takeaway
A shared skeleton works across task types: role/context -> long data first -> task + success criteria -> constraints (format, length, uncertainty) -> examples -> query last, with XML tags separating each part. What varies per task is which slot carries the weight: grounding/abstention rules (RAG, domain), schema (SQL), label definitions + examples (classification/extraction), pedagogy rules (tutoring), persona boundaries (role-play).

### Cited Findings
#### Universal structure (Anthropic's current guide covering Claude Sonnet 5.5, Opus 5.5, Fable 5.2, Haiku 5.5 etc.)
- Be explicit; treat the model as a brilliant new employee with no context. "Key test": show the prompt to a colleague with minimal context; if they'd be confused, the model will be too. Specify output format and constraints; use numbered steps when order matters. — [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Give the reason behind a rule (e.g. "read aloud by text-to-speech, so never use ellipses"); the model generalizes from the explanation. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Examples: relevant, diverse (cover edge cases), structured in `<example>`/`<examples>` tags; 3-5 examples recommended; can ask the model to critique/generate more examples. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- XML tags (`<instructions>`, `<context>`, `<input>`, nested `<documents><document index=n><source>/<document_content>`) reduce misinterpretation when mixing instructions, context, examples, inputs; use consistent names. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Role: even one sentence in the system prompt focuses behavior and tone. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Long context (20k+ tokens): put documents at top, query at end (queries at end can improve quality by up to 30% in Anthropic tests); ask the model to extract relevant quotes first, then answer from them. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Format control: say what TO do ("smoothly flowing prose paragraphs") rather than what not to do; match prompt style to desired output style (markdown-free prompt -> less markdown); newer models are more concise so ask explicitly for summaries/verbosity if wanted; some models (e.g. Opus 5) run long and need explicit conciseness instructions. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Technique effects are model-specific; test on your own evals before applying to another model. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Prompt chaining is still useful when you need to inspect intermediate outputs; common pattern is draft -> review against criteria -> refine, one call each so each step can be logged/evaluated. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

#### Research / analysis
- Provide clear success criteria, ask for cross-source verification, and for complex research use a structured approach: competing hypotheses, tracked confidence levels, regular self-critique, persisted notes/hypothesis tree. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Anti-speculation block: `<investigate_before_answering>` "Never speculate about code you have not opened... give grounded and hallucination-free answers" (written for coding but the pattern generalizes to "never claim things about sources you have not read"). — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

#### RAG / grounded answers with citations
- Practitioner consensus: tell model to answer only from provided context, give an exact fallback phrase when context lacks the answer, require per-claim citations, cap citations; validate in code that cited IDs exist in retrieved chunks; a verbatim-substring check on quoted evidence reportedly eliminated fabricated quotes in one write-up; drop unsupported sentences rather than the whole answer; test abstention with known-answer and out-of-corpus questions. Mostly blogs/course pages. — [search summary: DEV Community, Educative, others](https://www.educative.io/courses/ai-workflow-engineer/write-a-rag-prompt-that-cites-and-refuses); [DEV example](https://dev.to/member_2e5ba30f/0-vs-50-making-a-rag-agent-refuse-to-hallucinate-13ba) (single anecdote: ~50% -> 0% out-of-corpus hallucination)
- Caution: a 2024 arXiv paper found fine-tuning on "I don't know" examples did not reliably reduce hallucinations in RAG — [arXiv 2411.06037](https://arxiv.org/html/2411.06037v3)
- Amazon Nova has a RAG prompting page (not read in detail) — [AWS Nova docs](https://docs.aws.amazon.com/nova/latest/userguide/prompting-tools-rag.md)

#### Data / SQL / analytics
- Include CREATE TABLE schema for only relevant tables (retrieve schema chunks by embedding if many); add table/column comments for cryptic names; include foreign keys/join paths explicitly (omitted FKs cause wrong joins); pre-join into views and put metric definitions in views not prompt; few-shot question->SQL in your dialect; include ~3 sample rows per table (one study; others use 10 but need big context); dry-run in read-only sandbox and re-prompt with error; cap result rows (20 in one benchmark runner). — [Oracle Select AI tips](https://blogs.oracle.com/machinelearning+selectai/6-simple-tips-for-better-texttosql-generation-using-oracle-autonomous-database-select-ai); [AWS Builder Center](https://builder.aws.com/content/2oRFLQEJj1RWA8OumcGD9lNv7JY/best-practices-for-text-to-sql-use-cases-with-llms); [survey arXiv 2611.00171](https://arxiv.org/pdf/2611.00171)

#### Extraction / classification
- Eval guidance implies exact-match grading on categorical labels after trim/lowercase, so the prompt should force "output only the label" in a fixed set; test edge cases (sarcasm, mixed sentiment, typos, irrelevant/missing input). — [Anthropic eval docs](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- Anthropic's prompt improver demo claims +30% accuracy on a multi-label classification task and 100% word-count adherence on a summarization task (vendor-reported; The Decoder notes no automated benchmark testing). — [Claude blog / improver summary](https://claude.com/blog/prompt-improver); [The Decoder](https://the-decoder.com/anthropic-adds-claude-powered-prompt-optimizer-to-its-ai-development-console/)

#### Tutoring / education
- Research on prompt-based tutors: single prompts struggle to switch between "informational resource" and "scaffolding tutor"; modular designs separate hint-giving from answer-giving; tutor state across turns; escape hatch (one paper states the correct answer after six unsuccessful tutor replies). Socratic tutoring gave higher learning gains in later sessions but learners found it less efficient. — [ScaffoldLM, ACL 2026](https://aclanthology.org/2026.acl-long.325.pdf); [Scaffolded error correction arXiv 2611.20061](https://arxiv.org/pdf/2611.20061); [arXiv 2406.13919](https://arxiv.org/pdf/2406.13919v4). Practitioner tutor prompt (informal, Patreon): don't give direct answers, treat wrong answers as information, check understanding by having student explain/apply — [post](https://www.patreon.com/posts/153388398)

#### Safety-critical advice pattern (label-grounded dosing)
- Anthropic publishes a drop-in `<medical_guidance>` block for child OTC dosing: applies only when child is explicit; ask for age/weight if missing; defer to prescription label; take dose only from the product label (web search -> confirm vs official copy e.g. DailyMed); if no label available, do NOT give a number from memory, point to label chart/pharmacist/doctor; if label gives no dose or says don't use, say so. Haiku variant adds: if emotional distress accompanies a dose question, address distress, don't give the number. Also notes it adds latency/search cost. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

#### Agriculture domain precedent
- Digital Green's FarmerChat/2026 work: hybrid architecture separating fact retrieval (expert-curated "Golden Facts") from a second layer that makes replies culturally suited and safety-aware; evaluated with DG-Eval (atomic-fact recall, precision, contradiction detection vs expert ground truth); open-sourced prompts (fact extraction, evaluation, stitching) and datasets; earlier system used RAG, "Golden QAs" tests and manual review of 15% of usage logs. Usage numbers conflict between sources (15,000 farmers/300,000 queries in MSR page vs 1.5M queries in a snippet of the 2026 paper) — [arXiv 2603.03294](https://arxiv.org/html/2603.03294v1); [O'Reilly](https://oreilly.com/radar/generative-ai-for-farming); [Microsoft Research](https://microsoft.com/en-us/research/publication/farmer-chat-scaling-ai-powered-agricultural-services-for-smallholder-farmers); [arXiv 2409.08916](https://arxiv.org/html/2409.08916v2)

### Inferences
Proposed templates (synthesis, untested here). Use XML tags; put variable data first, query last.

1. Writing/content: `<role>` + `<audience>` (reader, reading level, locale spelling) + `<goal>` (why it exists, action wanted) + `<voice>` (2-3 style samples in `<examples>`) + `<constraints>` (length, must-include facts, banned claims) + `<source_facts>` (only facts allowed) + format. Ask for draft -> critique vs constraints -> revise if quality matters (chaining).
2. Summarization: `<document>` first; state audience, purpose (decision? skim?), length budget, required sections, "preserve numbers/names/dates verbatim", "flag what the source does not say", faithful-only (no outside knowledge). Optional quote-first step.
3. Extraction/classification: define each label/field with inclusion/exclusion rules; JSON schema or fixed label set; "null if absent, never guess"; 3-5 diverse examples incl. ambiguous and no-match; "output only"; enforce with structured outputs/validators in code; confidence or "needs_review" label.
4. Analysis/decision: state decision, options, criteria + weights, constraints; require assumptions list, evidence-for/against per option, sensitivity ("what would change the recommendation"), confidence, recommendation separate from reasoning.
5. RAG: `<documents>` (id, source, date) -> rules: answer only from documents; cite [doc id] per claim; quote-first; exact fallback sentence + what to suggest next; conflict handling (newer/more authoritative source, state disagreement); no outside knowledge unless labelled as general knowledge; answer in user's language. Post-validate citations in code.
6. SQL/analytics: dialect, relevant schema with comments/FKs, metric definitions, sample rows, few-shot, "SELECT only", row limit, state assumptions on ambiguity, return SQL + one-line explanation; execute read-only, feed errors back; separate step to interpret results without inventing numbers.
7. Customer-facing chatbot: identity/scope, tone, allowed/forbidden topics, knowledge-source rules, escalation triggers and handoff text, privacy, short answers, one clarifying question max when needed, behavior when asked to ignore instructions.
8. Domain expert: see Q2.
9. Tutoring: learner level + goal; pedagogy rules (diagnose first, hint ladder, ask learner to attempt, confirm understanding); never reveal full answer until N failed attempts or learner asks explicitly; correct misconceptions kindly; separate "explain concept" mode from "guide to solution" mode; per-turn length cap.
10. Brainstorming: ask for N divergent ideas across stated dimensions, include wild ones, no self-censoring first pass, then separate selection pass with criteria; vary temperature; use negative-space ("avoid obvious X").
11. Translation: source/target language + locale/register, audience, glossary (do-not-translate terms, brand names), units/date/currency localization policy, preserve markup/placeholders, "translate meaning not word-for-word", flag ambiguities, optional back-translation check.
12. Role-play: persona sheet (traits, knowledge limits, speech style), scenario and goal of the exercise, rules for staying in character, out-of-character signal and safety exit, what the persona must never do; keep persona facts in system prompt, user turns stay in-world.

### Gaps
- No official OpenAI or Google prompt-guide content could be fetched (hosts blocked); OpenAI role/message structure, Gemini guidance not verified.
- No authoritative source found specifically for translation, role-play, brainstorming or content-writing templates; those templates are inference from general principles.
- No peer-reviewed benchmark found comparing RAG abstention prompt wordings; sources are blogs.

## Q2. How should domain-specific assistants specify audience, region, units, uncertainty, and safety escalation?

### Takeaway
Treat these as explicit, separately tagged system-prompt blocks plus per-request context variables (location, crop, units), ground factual/dosage claims in labelled sources, forbid memory-based numbers where harm is possible, and give concrete escalation triggers with what to say. Anthropic's label-grounded dosing block is the best public pattern; FarmerChat shows the agriculture-specific architecture (fact layer separate from localized, safety-aware delivery).

### Cited Findings
- Medication block pattern (condition of applicability, missing-info questions, source hierarchy, no-memory-numbers rule, referral fallback, deference to a professional's prescription) — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Giving the reason behind constraints improves generalization (so state *why* e.g. "wrong pesticide rate can poison workers/crops") — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Research-style prompting: track confidence levels, competing hypotheses — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- FarmerChat: separate fact grounding (expert-verified) from culturally appropriate, safety-aware response generation; expert-reviewed Golden QAs; manual log review — [arXiv 2603.03294](https://arxiv.org/html/2603.03294v1); [O'Reilly](https://oreilly.com/radar/generative-ai-for-farming)

### Inferences
Suggested system-prompt blocks for an agriculture assistant (synthesis):
- `<audience>`: smallholder vs commercial, literacy/reading level, language and dialect, channel (SMS/voice/chat -> length, no tables/markdown for TTS/SMS).
- `<locale>`: inject user's country/region/agro-ecological zone/season and crop as variables; if missing, ask one question before region-dependent advice (planting dates, varieties, pests, regulations); never assume US/EU practice.
- `<units>`: use local units (e.g. hectare/acre/bigha, kg, litre, local currency); convert and show both when unsure; always give rates per area AND per tank/sprayer volume; state the unit in every number; never mix.
- `<uncertainty>`: separate "established practice" vs "depends on local conditions" vs "I don't know"; no invented numbers; cite source/extension service from retrieved docs; ask for photo/symptom detail before diagnosing; give 2-3 differential causes with how to tell apart.
- `<safety>`: pesticide/veterinary/medication doses only from the product label or retrieved local extension doc, never from memory; remind to read the label, PPE, pre-harvest interval, re-entry interval, bee/water protection; only products registered in the user's country; no banned/restricted chemicals; escalation triggers (human or animal poisoning, livestock disease with high mortality or notifiable disease signs, suspected pest outbreak, chemical spill, legal/financial/loan decisions) -> tell user to contact local extension officer/vet/poison centre/emergency number, give a template sentence; for emergencies, first-aid-and-call-for-help first.
- Escape/handoff: provide a defined fallback ("I'm not sure; please check with your local extension office") and log those cases for expert review.
- Verify with evals: expert-written golden Q&A per region/crop, red-team cases for dangerous dosing and banned chemicals, language/unit tests (mirroring FarmerChat's practice).

### Gaps
- No authoritative published agriculture system-prompt text found; the blocks above are my construction.
- No sourced standard for regional poison-centre/escalation wording.

## Q3. How should one measure and iterate on prompt quality?

### Takeaway
Define measurable multi-dimensional success criteria first, build a task-realistic eval set with edge cases (volume over polish, plus a held-out set), grade automatically (code first, LLM judge with a different model, validated against human labels), start from error analysis of real outputs, change one thing at a time, version prompts, and use improver/optimizer tools as drafting aids, not as proof.

### Cited Findings
- Success criteria should be Specific, Measurable, Achievable, Relevant, multidimensional (e.g. F1>=0.85 AND 99.5% non-toxic AND 95% <200ms); examples of "good": "<0.1% of 10,000 outputs flagged for toxicity". — [Anthropic eval docs](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- Eval design: task-specific distribution + edge cases (irrelevant/missing input, very long input, harmful messages, ambiguous cases); automate grading; prefer volume of lower-signal automated evals over few hand-graded; keep a held-out set for final validation. — [Anthropic eval docs](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- Grading methods: exact match, cosine similarity (paraphrase consistency), ROUGE-L, LLM Likert (tone), LLM binary (e.g. contains PHI); use a different model as grader, tell it to "output only" the label; reserve human grading for calibration. — [Anthropic eval docs](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- Error analysis first: domain expert reviews ~20-50 real outputs writing critiques, builds prioritized failure modes; rubric emerges from the data. Binary pass/fail per failure mode preferred over a single averaged 1-5 score; validate LLM judges against human labels with true-positive/true-negative rates; code checks for deterministic failures. (Secondhand summaries of Hamel Husain.) — [Lenny's Newsletter](https://www.lennysnewsletter.com/p/building-eval-systems-that-improve-your-ai-product); [Husain Evals FAQ](https://hamel.dev/blog/posts/evals-faq/); [Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/evals)
- Anthropic Console prompt improver: 4 steps (identify examples, restructure with XML template, add chain-of-thought section, update examples with reasoning); outputs a template with `{{variables}}`; can generate synthetic examples/test cases; works best on complex reasoning tasks; can switch output format (XML->JSON). Vendor-reported gains only (+30% classification accuracy, 100% word-count adherence). — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompt-improver); [summary of docs](https://claude.com/blog/prompt-improver); [The Decoder](https://the-decoder.com/anthropic-adds-claude-powered-prompt-optimizer-to-its-ai-development-console/)
- OpenAI (from search summary only, primary page not fetched): dataset-backed prompt optimizer uses annotations (Good/Bad), text critiques and grader results; needs >=3 rows with at least one grader result or annotation per row; saving creates a new prompt version; multiple tabs compare variants; optimizer quality depends on grader quality and the optimized prompt can do worse on specific inputs. The same summary says OpenAI is deprecating the dataset-backed optimizer / Evals platform (timeline not verified) — check before building on it. — [OpenAI prompt optimizer](https://developers.openai.com/api/docs/guides/prompt-optimizer); [OpenAI cookbook: evaluation flywheel](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel)
- Domain eval precedent: DG-Eval atomic fact verification against expert-curated facts; 15% manual log review. — [arXiv 2603.03294](https://arxiv.org/html/2603.03294v1); [O'Reilly](https://oreilly.com/radar/generative-ai-for-farming)
- RAG evals: build a small known-answer set plus unanswerable questions to measure correct answers and appropriate abstentions. — [Educative](https://www.educative.io/courses/ai-workflow-engineer/write-a-rag-prompt-that-cites-and-refuses)

### Inferences
Practical loop (synthesis):
1. Write criteria + 30-100 starter cases from real/likely inputs (stratified: easy, typical, edge, adversarial, out-of-scope, safety); keep 20-30% held out; grow from production failures.
2. Baseline v0; run all cases; read outputs yourself; tag failure modes; fix the highest-frequency/highest-severity one by editing the prompt (add rule+reason, example, or move to code validation).
3. Change one variable per run; compare versions on the same set; use paired comparison/LLM pairwise judge with position swapped; for small differences run multiple samples (nondeterminism) before declaring a win; confidence matters with small N.
4. A/B in production only after offline pass: shadow or canary traffic, track task success, escalation rate, thumbs, complaint/safety flags; keep guardrail metrics (safety pass rate must not regress).
5. Versioning: store prompts as files in git with semantic version, changelog, model id/snapshot + params, eval scores attached; pin model versions and re-run evals on every model upgrade (Anthropic says techniques are model-specific); roll back via feature flag.
6. Meta-prompting: give the model the prompt, failing cases and desired outputs and ask for diagnosis of why it failed and minimal edits; then verify on the eval set (never accept on faith); use it also to generate diverse examples/test cases.
7. Never let the generator/judge be the only check for safety content; use human expert review for the safety slice.

### Gaps
- Primary OpenAI docs (optimizer, evals, cookbook, prompt versioning/pinning) unreachable; deprecation timeline unverified.
- No sourced guidance found on statistical significance thresholds for prompt A/B tests or on Google's prompt-iteration tooling.
- Husain claims are via secondary summaries; his original posts were not read.
