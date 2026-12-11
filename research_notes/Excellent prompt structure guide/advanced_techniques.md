# Advanced prompting techniques that shape prompt structure

Scope note: research run 2026-12-11. arxiv.org, owasp.org (incl. genai/cheatsheetseries), openai.com/developers.openai.com and ai.google.dev were NOT reachable from this session (DNS/network blocked), so OpenAI, Google and OWASP primary pages could not be read directly; paper findings come from search-result summaries (which quote abstracts) and are flagged where that matters. Anthropic docs were read directly and are the strongest primary source here. Anthropic docs list models up to Claude Fable/Mythos 5.2, Opus 5.5, Sonnet 5.5 (current as of this date).

## 1. Few-shot / multishot examples: when they help or hurt, and how to lay them out

### Takeaway
Examples remain one of the most reliable ways to fix format, tone and structure; 3-5 relevant, diverse, tag-wrapped examples is the vendor default. Research suggests demonstrations mostly teach format and label space rather than reasoning, and for dedicated reasoning models the evidence on few-shot is mixed (secondary guidance says "start zero-shot"; independent studies disagree).

### Cited Findings
- Anthropic: examples are "one of the most reliable ways to steer Claude's output format, tone, and structure"; make them relevant (mirror the real use case), diverse (cover edge cases so Claude does not pick up unintended patterns), and structured (wrap each in `<example>`, several in `<examples>`, so they are distinguishable from instructions). Recommends 3-5 examples; Claude can be asked to critique your examples or generate more. — [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Anthropic on thinking models: "Multishot examples work with thinking" — worked examples shape how Claude reasons in its thinking blocks; present each as problem, method to apply, expected answer. — [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Min et al. (EMNLP 2022): randomly replacing labels in demonstrations barely hurt performance across 12 models on classification/multi-choice tasks; gains come from label space, input distribution and overall format of the sequence. — [search summary of Min et al.](https://aclanthology.org/2022.emnlp-main.759); challenged by [Yoo et al., Ground-Truth Labels Matter](https://arxiv.org/pdf/2205.12685), which finds correct input-label mappings matter depending on configuration.
- Many-shot ICL (Google DeepMind, NeurIPS 2024): hundreds-to-thousands of examples in Gemini 1.5 Pro's 1M context gave large gains, esp. on hard non-NL tasks; "Reinforced ICL" (model-generated, answer-filtered rationales) beat few-shot with human rationales on MATH/GPQA/BBH; example order affected results. Caveat: a later paper reports gemini-1.5-pro-002 showed nearly identical many-shot vs few-shot results except marginal GSM8K gain, so the original gains may not carry over to newer models. — [Many-Shot ICL](https://arxiv.org/pdf/2404.11018); [Distilling Many-Shot ICL into a Cheat Sheet](https://arxiv.org/pdf/2509.20820)
- Reasoning-model few-shot: a blog summary attributes to the DeepSeek-R1 paper "few-shot prompting consistently degrades performance" (wording not confirmed from the paper); a physics study found few-shot still helped DeepSeek-R1 (75.9% zero-shot vs 81.3% few-shot); another paper finds for strong recent models traditional CoT exemplars do not beat zero-shot CoT on math. — [secondary blog](https://tnn1t1s.substack.com/p/few-shot-prompting-does-it-really); [Physics reasoning study](https://arxiv.org/pdf/2507.01334); [Revisiting CoT: Zero-shot can be stronger than few-shot](https://arxiv.org/pdf/2506.14641)
- OpenAI guidance (via secondary summaries only): start zero-shot for o-series reasoning models; Microsoft's o1/o3-mini write-up says "less is more". — [Microsoft Tech Community](https://techcommunity.microsoft.com/blog/azure-ai-services-blog/prompt-engineering-for-openai%E2%80%99s-o1-and-o3-mini-reasoning-models/4374010) (official OpenAI page not fetched)

### Inferences
- Layout: put examples in their own `<examples>` block, clearly separated from instructions and from the live input; make format of examples identical to the desired output (since format is what is learned most reliably). Vary content so only the intended pattern repeats.
- For reasoning/thinking models: begin zero-shot with a clear spec; add examples only if output format/style is off, and show method + answer rather than long hand-written reasoning.
- Examples that are too uniform will be copied literally (diversity advice and format-learning evidence point the same way).

### Gaps
- No primary OpenAI/Google doc text on few-shot read. No rigorous 2026 benchmark found isolating few-shot effect on current frontier reasoning models.

## 2. Chain-of-thought, extended/adaptive thinking, and how reasoning models change advice

### Takeaway
CoT prompting helps mainly on math/symbolic tasks and gives marginal gains (sometimes losses, plus cost) on models that already reason; with Claude's current models, prefer a general "think thoroughly"-style nudge plus the effort setting over hand-scripted steps. Thinking is now adaptive or always-on on recent Claude models, and `budget_tokens` is removed on 4.7+.

### Cited Findings
- Sprague et al. (ICLR 2025; 100+ papers meta-analysis + 20 datasets x 14 models): CoT gives strong benefits mainly on math/logic; ~95% of MMLU's CoT gain comes from questions with "="; helps the execution step, falls short of tool/solver use; can be applied selectively to save cost. A HF comment disputes this for some AGIEval tasks (community comment). — [search summary of arXiv 2409.12183](https://arxiv.org/abs/2409.12183)
- Wharton Prompting Science Report 2 (Jun 2025, GPQA Diamond): for reasoning models, CoT prompts give marginal gains (o3-mini +2.9%, o4-mini +3.1%) or loss (Gemini Flash 2.5 -3.3%), raise time/tokens and variability; for non-reasoning models CoT helped on average (Gemini Flash 2.0 +13.5%, Sonnet 3.5 +11.7%). Single benchmark, mid-2025. — [Wharton GAIL report](https://gail.wharton.upenn.edu/research-and-insights/tech-report-chain-of-thought/)
- Anthropic: adaptive thinking (`thinking: {type: "adaptive"}`) on 4.6+ models; on Fable/Mythos 5.x and Opus 5.5 thinking is always on and adaptive is the only mode; "In internal evaluations, adaptive thinking reliably drives better performance than extended thinking." `budget_tokens` returns 400 on 4.7+ models; deprecated-but-accepted on Opus/Sonnet 4.6. Don't translate budget_tokens into an effort level; compare on own evals. — [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Anthropic: "Prefer general instructions over prescriptive steps" ("think thoroughly" often beats a hand-written plan); manual CoT (think first, final answer in `<answer>` tags) is a fallback when thinking is off; some models decline prompts asking them to write reasoning in `<thinking>` tags — rely on thinking instead; "Ask Claude to self-check" ("Before you finish, verify your answer against [criteria]") catches errors especially in code/math, but Opus 5 verifies on its own and carried-over verification instructions cause over-verification. — [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Anthropic: to reduce thinking, lower `effort`; asking in the system prompt to think less is unreliable (on Fable 5.2 an instruction to answer directly did not stop thinking at medium+ effort; on Sonnet 5.5 same). `max_tokens` is the hard ceiling and covers thinking + response. Opus 4.5 is sensitive to the word "think" when thinking is off — use "consider/evaluate/reason through". — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices); [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Anthropic (Sonnet 5.5): requests asking for reasoning to be reproduced in response text can trigger `reasoning_extraction` safeguard refusals; remove "show your reasoning in the response" instructions and read summarized thinking blocks instead; a short explanation of the answer is still fine. — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Anthropic (Sonnet 5.5): with `thinking: between_tools` (lowest setting) and no tools, the model answers without thinking; for multi-step tasks use adaptive thinking; adding "Think the problem through before you answer." at the end of the system prompt raises accuracy (at high effort approaches xhigh). — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Anthropic: to curb over-exploration/over-thinking add a "choose an approach and commit" instruction; remove blanket "if in doubt, use [tool]" over-prompting. — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- OpenAI reasoning guidance (secondary summary only): avoid telling reasoning models to "think step by step" or "explain reasoning"; keep prompts simple. — [Analytics Vidhya summary](https://www.analyticsvidhya.com/blog/2025/02/openais-prompting-guide-for-reasoning-models/) (primary not fetched)

### Inferences
- Structure for a reasoning model: goal, constraints, context, output format; no step scripts; one-line reasoning nudge only if evals show under-thinking; control depth via effort not prose.
- For non-reasoning/thinking-off setups, CoT with a separate `<answer>` tag remains useful for math/logic/multi-step tasks, not for simple extraction/classification.

### Gaps
- Official OpenAI/Google reasoning-model prompt docs not read directly. No independent 2026 evaluation of CoT prompts on current Claude/GPT-5.x models found.

## 3. Structured output: JSON schema, prefill, tags

### Takeaway
Prefer API-enforced structured outputs (or strict tool use) over prefill; prefill on the last assistant turn is removed for Claude 4.6+ models (400 error). Strict formats can hurt reasoning, so give the model room to think (thinking blocks or a reasoning field/step before the answer).

### Cited Findings
- Prefill: from Claude 4.6 models and Mythos Preview, prefilled last-assistant-turn responses return 400; migration: structured outputs/tools with enum for classification; direct instructions ("Respond directly without preamble") or XML tags to avoid preambles; move continuations into the user turn; strip stray preamble in post-processing. Earlier models still support prefill. — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Structured outputs: `output_config.format` with `type: "json_schema"` uses constrained decoding; `additionalProperties` must be false; recursive schemas, `oneOf`, `not` unsupported; numeric/string constraints (min/max/minLength) are stripped from the sent schema by SDK helpers and moved into descriptions; first request incurs grammar compile latency; grammars cached 24h; changing `output_config.format` invalidates the prompt cache; `strict: true` on tools guarantees tool inputs match schema. — [Anthropic structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- Tam et al., "Let Me Speak Freely?" (EMNLP Industry 2024): format restrictions (JSON mode worst, stricter = bigger drops) degraded reasoning tasks; classification sometimes improved under strict formats; later 2026 preprint reports similar degradation in open-weight models and recommends separating free-form reasoning from formatting (abstract-level only checked). — [ACL Anthology](https://aclanthology.org/2024.emnlp-industry.91); [arXiv 2604.03616](https://arxiv.org/pdf/2604.03616)
- Anthropic (Sonnet 5.5): with structured outputs the response text is only JSON so the model can reason only in thinking; use adaptive thinking + "Think the problem through before you answer."; treat `stop_reason: max_tokens` as failed even if JSON valid; if you cannot use structured outputs and ask for JSON in prompt, model often reasons in text then emits JSON — parse the last JSON value (don't take first `{` to last `}`). Splitting into answer request + JSON request was accurate but very costly. — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Formatting steering: tell Claude what to do rather than what not to do; use XML format indicators (e.g. `<smoothly_flowing_prose_paragraphs>`); match prompt style to desired output style (removing markdown from the prompt reduces markdown in output). — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

### Inferences
- Put reasoning before answer fields in schemas (a `reasoning`/`analysis` string ahead of `answer`) when thinking is off; keep schema simple and flat; keep constraint logic in descriptions and validate client-side.
- Tags (`<answer>`, `<analysis>`) remain a good lightweight alternative for parseable output when schema enforcement is unavailable.

### Gaps
- Not verified: OpenAI/Google structured output behavior and schema limits (docs blocked).

## 4. Prompt chaining / decomposition, self-consistency, reflection / self-critique

### Takeaway
Chain only when you need to inspect or branch on intermediate outputs; modern models handle multistep reasoning internally. Self-consistency (sample N, vote) helps on verifiable reasoning but costs N x tokens; intrinsic self-correction without external feedback is unreliable for reasoning, though fine for style/appropriateness; use external checks (tests, quotes, tools).

### Cited Findings
- Anthropic: with adaptive thinking and subagents, Claude handles most multistep reasoning internally; explicit chaining is still useful to inspect intermediate outputs or enforce pipeline structure; most common pattern is draft -> review against criteria -> refine, each a separate call so you can log/evaluate/branch. — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Self-consistency (Wang et al., ICLR 2023): sample diverse reasoning paths and take the most consistent answer; PaLM-540B GSM8K 56.5% -> 74.4% (+17.9 points absolute); unweighted majority vote performs about as well as weighted aggregation. A 2026 preprint argues plurality voting can be a poor use of compute for small models (0.5B-1B). — [Wang et al.](https://arxiv.org/pdf/2203.11171); [When Self-Consistency Hurts](https://arxiv.org/pdf/2611.11201)
- Anthropic: best-of-N (run same prompt multiple times, inconsistencies can indicate hallucination) and iterative refinement are listed hallucination-reduction techniques. — [Anthropic reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- Huang et al. (ICLR 2024): LLMs cannot reliably self-correct reasoning without external feedback; accuracy sometimes drops after self-correction; prior gains relied on oracle labels; self-correction still helps for style/appropriateness; Tyen et al. find models struggle to locate own mistakes. — [search summary of Huang et al.](https://arxiv.org/pdf/2310.01798); [Noisy rationales paper citing Tyen](https://arxiv.org/pdf/2410.23856)
- Anthropic (Sonnet 5.5, Opus 5): add "run a real check that exercises the change before reporting done" for coding at low effort; at xhigh/max the model may launch own review rounds — add "when the work is done and checks pass, stop and report" to curb cost (about one third cost reduction in testing). Opus 5: verification instructions from older prompts cause over-verification. — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5); [best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

### Inferences
- Self-critique prompts should reference concrete criteria or external evidence (tests, source quotes, schema validators); "review your answer" without a rubric is the weak form.
- Use self-consistency only for high-value, answer-checkable tasks (math, classification); cost scales with N and reasoning models already internalize some of it.

### Gaps
- Original CoT (Wei et al. 2022), Self-Refine and Tree-of-Thought papers not fetched; no 2026 evidence on self-consistency with current reasoning models.

## 5. Negative vs positive instructions, and emphasis/style

### Takeaway
Frame instructions positively, and explain the why; negations are less reliable and can prime the unwanted behavior, but there is no general large-benchmark proof, and a few hard "never" rules with reasons are fine.

### Cited Findings
- Anthropic: "Tell Claude what to do instead of what not to do" (e.g., "composed of smoothly flowing prose paragraphs" rather than "Do not use markdown"); give the motivation ("read aloud by TTS so never use ellipses") because Claude generalizes from explanations; latest models are precise instruction followers, so over-emphatic/blanket instructions cause overtriggering ("If in doubt, use [tool]"). — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Research: single-word "do not use X" constraints reduce but weakly suppress the target (suppression 4.4x weaker in failures; Qwen2.5-7B, 2,500 prompts); instruction-tuned models showed ~31% gap vs humans on negated prompts (2022); mentioning an unwanted topic can make models more likely to mention it ("Pink Elephant" problem). — [Semantic Gravity Wells](https://arxiv.org/html/2601.08070v1); [Negated Prompts](https://arxiv.org/pdf/2209.12711); [Pink Elephants](https://arxiv.org/pdf/2402.07896)

### Inferences
- Rewrite "don't X" as "do Y instead" plus reason; reserve explicit prohibitions for safety/format invariants and state them once, near where they apply.
- Findings are on small/older models; unverified on current Claude models.

### Gaps
- No controlled study of negation on current frontier models found.

## 6. Handling uncertainty and hallucination; long-context placement; quote grounding

### Takeaway
Explicitly permit "I don't know", have the model extract word-for-word quotes first for long documents, require claim-level citations with retraction, and restrict to provided documents. Place long documents at the top and the query at the end.

### Cited Findings
- Anthropic's hallucination guide: (1) allow "I don't have enough information to confidently assess this" — "can drastically reduce false information"; (2) for >20k-token documents, extract exact quotes first (state "No relevant quotes found" if none), then base analysis only on quotes, referencing by number; (3) verify with citations — after drafting, find a supporting quote per claim, remove unsupported claims; also best-of-N comparison, iterative refinement, external-knowledge restriction ("only use provided documents"), review summarized thinking. Does not eliminate hallucination; validate high-stakes outputs. — [Anthropic reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- Anthropic long-context: place long data (20k+ tokens) at top above query/instructions/examples; queries at end "can improve response quality by up to 30 percent in tests"; wrap multiple docs as `<documents><document index="n"><source>…</source><document_content>…</document_content></document></documents>`; ask to quote relevant parts first. — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Agentic grounding snippet: `<investigate_before_answering>` — never speculate about code not opened; read referenced files before answering. — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- Sonnet 5.5 tends to answer from training knowledge when search would catch changed details; fix: remove "only use tools when strictly necessary" language and add "use the search tool to check specifics that may have changed… even when you feel confident". — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Liu et al. "Lost in the Middle" (TACL 2024): accuracy highest when relevant info is at start or end of context, degrades in the middle, even for long-context models; adding retrieved docs saturates before retriever recall does. Not checked on newest models. — [search summary](https://aclanthology.org/2024.tacl-1.9/)

### Inferences
- Pattern: docs (tagged, indexed) -> task + "quote first" -> output schema; include an explicit fallback string for "not found" so refusal is a valid, parseable output.
- Keep retrieved context tight: more passages is not better.

### Gaps
- No independent quantification of the quote-first technique found beyond vendor guidance.

## 7. Prompt-caching-friendly structure

### Takeaway
Order prompts static-to-dynamic (tools -> system -> messages, stable content first, variable user input last) and place breakpoints on the last block identical across requests.

### Cited Findings
- Cache prefix order is tools -> system -> messages; a `cache_control` breakpoint caches everything up to that block; up to 4 explicit breakpoints (automatic caching uses one); put breakpoint on last block identical across requests, not on timestamps/per-request context/incoming message; lookback is at most 20 blocks. — [Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- Minimum cacheable lengths: 512 tokens (Fable/Mythos 5.x, Opus 5/5.5, Sonnet 5.5, Haiku 5.5), 1,024 (Opus 4.8, Sonnet 5, Sonnet 4.6), 2,048 (Opus 4.7), 4,096 (Opus 4.6/4.5, Haiku 4.5); shorter prompts silently uncached — check `cache_read_input_tokens`. — [Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- TTL 5 min default (refreshed on read) or 1h; write 1.25x (5m) / 2x (1h); read 0.1x (0.05x on Opus 5.5 and Sonnet 5.5; 0.025x on Fable/Mythos 5.1/5.2). 1h entries must precede 5m entries. — [Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- Invalidators: any change to tool definitions invalidates everything; `tool_choice`, images, thinking config and `effort` changes invalidate message cache; changing `output_config.format` invalidates cache; exact prefix match required; stable JSON key ordering for tool_use; first response must start before parallel requests can hit; `max_tokens: 0` pre-warms. — [Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching); [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- Sonnet 5.5 guide: change effort mid-conversation via per-message effort (beta) to keep cache; append reminders rather than insert/delete to keep cache intact; declare tools in the first request so the tools list doesn't change. — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)

### Inferences
- Layout: [tools] [system: role, rules, static reference docs, few-shot examples] | breakpoint | [dynamic: retrieved docs, user query]. Note this is consistent with "long data first, query last" advice.
- Don't embed dates/user IDs in the system prompt; inject them in the final user turn.

### Gaps
- OpenAI/Google caching semantics (automatic prefix caching) not verified.

## 8. Prompt injection resistance and separating instructions from untrusted data

### Takeaway
No prompt-only defense is reliable. Mark and segregate untrusted content (tags/spotlighting), keep instructions in system/trusted channels, and layer with least privilege, confirmation for risky actions, classifiers and output validation.

### Cited Findings
- OWASP LLM01 (2025/2026 editions, via search summaries): "segregate and identify external content" — separate and clearly denote untrusted content; 2026 edition lists retrieved passages, tool output, emails, database rows, MCP server output, images as injection carriers; pair with output validation/filtering; injection cannot be fully eliminated. — [OWASP LLM01:2026](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) (page not fetched; snippets only); [OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
- Spotlighting (Microsoft; delimiting, datamarking, encoding) reportedly cut attack success from >50% to <2% in the authors' experiments with minimal task impact. StruQ separates prompt and data channels and fine-tunes the model to follow only the prompt channel; instruction hierarchy (Wallace et al.) generalizes to system > user > tool output. Caveat: an independent evaluation found instruction hierarchy ineffective on diverse injected prompts, and structural defenses depend on the model honoring the boundary. — [Spotlighting](https://ar5iv.labs.arxiv.org/html/2403.14720); [StruQ](https://arxiv.org/pdf/2402.06363); [Critical Evaluation of Defenses](https://arxiv.org/pdf/2505.18333)
- Anthropic (browser use, Nov 2025, via search summary): defenses are layered — training on simulated injections, classifiers scanning all untrusted content entering context, site permissions, user confirmation for high-risk actions; attack success reported 23.6% without mitigations, 11.2% with, and 1.4% for Opus 4.5 with improved safeguards; Anthropic states no browser agent is immune and 1% is still meaningful risk. — [Anthropic prompt injection defenses](https://www.anthropic.com/research/prompt-injection-defenses)
- Anthropic (Sonnet 5.5): the model is trained to resist indirect injection, which can cause it to treat genuine user messages placed in/after `tool_result` blocks as injections. Never put user text inside `tool_result`; deliver mid-turn user input as a text block in the user message after the last tool_result; keep harness notices in separate system messages; avoid per-step harness text after every tool result. — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)
- Anthropic: wrap each content type in its own descriptive XML tag (`<instructions>`, `<context>`, `<input>`) to reduce misinterpretation; consistent tag names; nest where hierarchical. — [Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

### Inferences
- Practical template: system prompt states that content inside `<untrusted_document>` is data, never instructions; per-request random delimiter or datamarking; strip/escape closing tags in untrusted text (otherwise an attacker can close your tag — standard injection hygiene, not from a fetched source); put task instructions after the data ("sandwich") and restate the output contract; constrain output with schema; least-privilege tools; human confirmation for irreversible actions.
- Tags help but are not a security boundary; treat them as one layer.

### Gaps
- OWASP and Anthropic injection pages were seen only via search summaries (OWASP hosts unreachable); Anthropic's own prompt-level injection recommendations (beyond the browser-use post) not read. No independent measurement of tag-based delimiting on current Claude models.
