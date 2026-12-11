# Core anatomy and named frameworks of an excellent text-LLM prompt

Access note: in this session only platform.claude.com, tech.gov.sg-type search results and arXiv/search snippets were reachable. docs.anthropic.com, platform.openai.com, developers.openai.com, ai.google.dev and docs.cloud.google.com failed DNS (outside allowed network domains). OpenAI and Google claims below therefore rest on search-result snippets, not full-page reads. Items from my own background knowledge are in Gaps, not Cited Findings.

## What do official guides from Anthropic, OpenAI and Google recommend as prompt structure?

### Takeaway
Anthropic's current guide (covers Claude Sonnet 5.5, Opus 5.5, Fable/Mythos 5.x, Haiku 5.5) says: be clear and direct, give context and motivation, use 3-5 relevant/diverse/tagged examples, wrap content types in XML tags, set a one-line role, put long documents at the top and the query at the end, and state the output format positively. Google's Gemini 3 guidance (via secondary snippets) matches the context-first/question-last ordering and prefers short, direct prompts. OpenAI guidance (snippets only) stresses that GPT-5-class models follow instructions closely, so vague or conflicting instructions hurt.

### Cited Findings
- Anthropic's guide is a single reference for current models, organized as model-specific guidance, then general techniques (clarity, output/formatting, tools, thinking, agentic), then migration. Technique advice that names a model was measured on that model and should be tested on your own evals before transfer. — [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Be clear and direct. Treat the model as "a brilliant but new employee who lacks context"; key test: show the prompt to a colleague with minimal context, and if they would be confused, the model will be too. Be specific about output format and constraints; use numbered steps when order or completeness matters. — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- If you want more than the task strictly requires, ask explicitly rather than relying on inference (example: "Include as many relevant features and interactions as possible. Go beyond the basics"). — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Give context/motivation, not bare rules. "NEVER use ellipses" is weaker than explaining the output is read aloud by a text-to-speech engine that cannot pronounce ellipses; the model generalizes from the explanation. — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Examples are "one of the most reliable ways" to steer format, tone and structure. Make them relevant, diverse (cover edge cases, avoid unintended patterns) and structured in `<example>` / `<examples>` tags. Recommended 3-5 examples. — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- XML tags reduce misinterpretation when a prompt mixes instructions, context, examples and variable inputs (e.g. `<instructions>`, `<context>`, `<input>`). Use consistent, descriptive tag names and nest for natural hierarchy (`<documents><document index="n">`). — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Role: set it in the system prompt; "even a single sentence makes a difference" in focusing behavior and tone. — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Long context (20k+ tokens): put long-form data at the top, above query, instructions and examples ("improves performance across all models"); queries at the end can improve quality "by up to 30 percent in tests", especially for complex multi-document inputs. Wrap each document in `<document>` with `<source>` and `<document_content>` subtags. Asking the model to first extract relevant quotes into `<quotes>` tags and then answer is shown as a technique. — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Output format control: say what to do instead of what not to do ("smoothly flowing prose paragraphs" rather than "do not use markdown"); use XML format indicators; match prompt style to desired output style (removing markdown from the prompt can reduce markdown in output); give detailed guidance for specific formatting needs. — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Prefilled assistant responses are unsupported (400 error) from Claude 4.6 models onward; migrate to direct instructions, structured outputs, or XML output tags. — [same](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Google (Vertex AI Gemini 3 guide, via search snippet): for large inputs (books, codebases, long video) place specific instructions or questions at the end, after the data; outline order is context/source material, then main task instructions, then negative/formatting/quantitative constraints. Gemini 3 may over-analyze verbose or complex prompt-engineering techniques built for older models, so keep prompts concise and direct. — [Gemini 3 prompting guide (search result)](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/gemini-3-prompting-guide); secondary summaries: [Tom's Guide](https://www.tomsguide.com/ai/youre-prompting-gemini-3-wrong-according-to-googles-new-user-guide-heres-what-to-do-instead), [Philschmid](https://www.philschmid.de/gemini-3-prompt-practices)
- Gemini 3: anchor the question to supplied data with a phrase like "Based on the information above..." (secondary source). Role and behavioral constraints go in the system instruction or very top of the prompt; Philschmid shows XML tags (`<role>`, `<context>`, `<task>`, `<output_format>`, `<error_handling>`). This is a practitioner pattern, not a stated Google requirement. — [Philschmid](https://www.philschmid.de/gemini-3-prompt-practices)
- OpenAI (search snippets of GPT-5 cheatsheet/guide): GPT-5 models follow instructions better than earlier ones, but "can struggle when asked to follow vague or conflicting instructions"; GPT-5 works well with structured context such as XML-like tags for rules; lower `reasoning_effort` helps efficiency, and GPT-5.5 guidance warns that with conflicting instructions, weak stopping criteria or open-ended tool access, higher effort can cause overthinking and regressions. — [GPT-5 for coding cheatsheet](https://cdn.openai.com/API/docs/gpt-5-for-coding-cheatsheet.pdf), [GPT-5 prompting guide](https://developers.openai.com/cookbook/examples/gpt-5/gpt-5_prompting_guide)

### Inferences
- All three vendors converge on: explicit task and constraints, supplied context, examples for format, visible delimiters, bulk context before the question. They differ mainly in tag syntax preference (Anthropic: XML explicitly) and in how much scaffolding newer models tolerate.
- "Role" is the lightest-weight component officially; vendors put more weight on clarity, context and examples than on persona.

### Gaps
- Could not read OpenAI's canonical "Identity / Instructions / Examples / Context" message-structure section or its markdown/XML delimiter guidance, nor the Gemini API "prompting strategies" page (prefix/suffix, few-shot count). Hosts blocked. Report writer should not assert exact OpenAI wording from here.
- No official Google statement on XML vs markdown found.

## What are the named prompt frameworks, their components, and when does each fit?

### Takeaway
Named frameworks are practitioner mnemonics, not research-validated standards; letter expansions vary between sources. They all reduce to the same slots: role, context, task/objective, constraints, format, plus occasionally audience/tone, steps, or "experiment" (variants). Pick by task complexity: RTF/TAG for quick asks, CO-STAR for audience/tone-sensitive writing, RISEN for multi-step procedures, CRISPE for option generation.

### Cited Findings
- Sources disagree on exact expansions; frameworks are practitioner-derived, have no single academic source, and a named framework does not guarantee better output. Shared slots: role, task/objective, context, constraints, output format. — [search synthesis: wvsom.edu, PromptLayer, Parloa, AWS Builder Center etc.](https://wvsom.edu/node/1344); [PromptLayer](https://blog.promptlayer.com/mastering-ai-prompt-mini-frameworks/); [Parloa](https://www.parloa.com/knowledge-hub/prompt-engineering-frameworks/)
- RTF: Role, Task, Format (one variant says Request, Task, Format); for quick everyday requests. — [wvsom.edu](https://wvsom.edu/node/1344)
- TAG: Task, Action, Goal; short goal-oriented instructions. — [wvsom.edu](https://wvsom.edu/node/1344)
- RISEN: variants are Role, Input, Steps, Expectation, Narrowing, or Role, Instructions, Steps, End goal, Narrowing (constraints). Fits procedural, multi-step tasks. — [wvsom.edu](https://wvsom.edu/node/1344)
- CO-STAR: Context, Objective, Style, Tone, Audience, Response. Developed by GovTech Singapore's Data Science & AI team; credited to Sheila Teo, winner of Singapore's GPT-4 prompt engineering competition (2023); featured in GovTech's Prompt Engineering Playbook. Sources disagree on competition name (GPT-4 competition vs Prompt Royale 2023). — [GovTech](https://www.tech.gov.sg/technews/mastering-the-art-of-prompt-engineering-with-empower/); [GovInsider](https://govinsider.asia/intl-en/article/can-a-prompting-competition-unlock-public-sector-ai-literacy-govtech-shows-how)
- CRISPE: Capacity/Role, Insight (context), Statement (task), Personality (tone/style), Experiment (ask for multiple variants). One source says it was created by Matt Nigh (GitHub README, 7 Feb 2023); another attributes it to OpenAI but unverified. Best for open-ended work wanting options; one source says it gives less concrete structural guidance than alternatives like RACE. — [Complete AI Training](https://completeaitraining.com/course/crispe-prompt-framework/); [AI Prompts Hub](https://aipromptshub.co/blog/crispe-prompt-framework-guide); [InMotion](https://inmotionmktg.com/blog/chatgpt-prompt-frameworks/)

### Inferences
- Frameworks are best treated as checklists for completeness (did I state audience, format, context?) rather than ordered templates; official vendor guides do not endorse any one by name.
- Mapping to canonical components: Role = R/Capacity; Context = C(O-STAR)/Insight/Input; Task = T/Objective/Statement/Instructions; Constraints = Narrowing; Output format = F/Response/Expectation; Audience/Tone/Style = CO-STAR/Personality; Examples and success criteria are absent from most frameworks, which is a notable omission versus vendor guides.

### Gaps
- Did not verify RACE, CRAFT, APE, RODES, SPAR, etc. expansions; only named in one blocked/unfetched source title (CRAFT appendix).
- No controlled study comparing frameworks found.

## What ordering, delimiter and length conventions are recommended; which parts matter most?

### Takeaway
Recommended order (Anthropic/Google): role/system instruction at top, long reference material next, then instructions, examples and constraints, with the specific question or task last. Delimit sections with consistent XML tags (Claude) or equivalent clear markers. Evidence says format and position choices can swing results a lot and do not transfer across models, so test on your own evals.

### Cited Findings
- Long data first, query last (Anthropic, up to 30% quality gain in their tests; Google concurs). — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices); [Gemini 3 guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/gemini-3-prompting-guide)
- Position effect research: Liu et al. "Lost in the Middle" reports a U-shaped curve; performance is best when relevant information is at the start or end of context, even for base models. Later work (Counting-Stars) could not strongly corroborate it, suggesting it depends on task, length and model. — [arXiv 2307.03172](https://arxiv.org/abs/2307.03172v3); [TACL](https://aclanthology.org/2024.tacl-1.9/); [Counting-Stars](https://arxiv.org/pdf/2403.11802)
- Format sensitivity: Sclar et al. (ICLR 2024) found meaning-preserving formatting changes in few-shot prompts (separators, casing, spacing) changed accuracy by up to 76 points for LLaMA-2-13B; sensitivity persisted with larger models, more shots and instruction tuning; format performance correlates only weakly across models. The "up to 40%" figure I was seeking was not supported; 76 points is the reported figure for open-source models. — [arXiv 2310.11324](https://arxiv.org/abs/2310.11324v1); [ICLR version](https://par.nsf.gov//servlets/purl/10520219)
- Delimiters: Anthropic recommends consistent descriptive XML tags and nesting; document tags with source metadata for multi-doc. Prompt style leaks into output style. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Length/scaffolding by model generation: on Claude 4.6+ models, reduce anti-laziness and aggressive prompting ("CRITICAL: You MUST...") because they overtrigger; prefer general instructions ("think thoroughly") over hand-written step-by-step plans because reasoning often exceeds what a human would prescribe. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Sonnet 5.5 specifics: effort level (not asking the model to "think less") is the control for thinking depth; for JSON-answer tasks needing working-out, append "Think the problem through before you answer." at the end of the system prompt; open-ended requests can trigger unrequested building, so state "give ideas/plan and stop"; instruction to include reasoning in the response invites `reasoning_extraction` refusals. Existing Sonnet 5 prompts should work unchanged. — [Prompting Claude Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Gemini 3: shorter, direct prompts preferred; verbose old-style techniques can cause over-analysis. — [Gemini 3 guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/gemini-3-prompting-guide)
- OpenAI GPT-5.x: conflicting instructions and weak stopping criteria degrade quality, more so at high reasoning effort. — [GPT-5 guide](https://developers.openai.com/cookbook/examples/gpt-5/gpt-5_prompting_guide)

### Inferences
- Which parts matter most (judgment from vendor emphasis, not a ranked study): (1) a clear, unambiguous task with explicit success/format requirements, (2) relevant context and the why behind constraints, (3) examples for format/style, (4) correct placement of long inputs and the question, (5) delimiters; persona is lowest priority. No source I found quantifies component-level ablations.
- Suggested canonical skeleton: system: role (1 line) + stable rules/constraints and format; user: `<documents>` first, then `<instructions>`/task with success criteria, `<examples>`, output-format spec, final question last.
- For reasoning models/high-effort modes, less step-by-step scaffolding; spend words on goal, constraints, stop criteria and context instead.

### Gaps
- No ablation study ranking role vs context vs examples vs format found.
- No authoritative token-length guideline beyond Anthropic's "20k+ tokens" long-context threshold and the concise-prompt advice for Gemini 3.
- Could not verify OpenAI's markdown vs XML recommendation or Google's few-shot count directly.

## What common anti-patterns degrade prompts?

### Takeaway
Vague or underspecified asks, conflicting instructions, bare prohibitions without reasons, shouting/aggressive emphasis on newer models, over-prescriptive step plans, reasoning-extraction requests, inconsistent formatting, and burying the question mid-document.

### Cited Findings
- Vague requests ("Create an analytics dashboard") underdeliver on current Claude models; spell out expectations. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Negative-only instructions ("Do not use markdown"); prefer positive framing. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Over-prompting: aggressive "CRITICAL: You MUST use this tool" and "If in doubt, use [tool]" cause overtriggering on 4.5/4.6+ models; soften and use effort as fallback. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Over-prescriptive step plans often underperform a general "think thoroughly". — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Prefilling, and (Sonnet 5.5) instructing the model not to think while using `between_tools`, or discouraging tool use ("minimize tool calls") when search is needed, cause failures. — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices); [Sonnet 5.5 guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Narrow or unrepresentative examples cause unintended pattern copying (hence "diverse"). — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Conflicting or vague instructions in GPT-5; verbose legacy techniques in Gemini 3. — [OpenAI cheatsheet](https://cdn.openai.com/API/docs/gpt-5-for-coding-cheatsheet.pdf); [Gemini 3 guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/gemini-3-prompting-guide)
- Treating one prompt format as universal: format effects barely correlate across models. — [arXiv 2310.11324](https://arxiv.org/abs/2310.11324v1)
- Unofficial claim (not OpenAI): GPT models burn reasoning tokens reconciling conflicting instructions while Claude "picks one"; no official source. — [OpenCode skill file](https://cdn.jsdelivr.net/npm/opencode-vscode@0.1.2/.opencode/skill/prompting/openai.md)

### Inferences
- A good pre-flight: single objective, no contradictions, positive phrasing, reasons given, question last, delimiters consistent, examples diverse, then evaluate on a test set.

### Gaps
- No quantified anti-pattern effect sizes beyond the format-sensitivity paper.
