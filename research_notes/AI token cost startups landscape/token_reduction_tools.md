# LLM token and cost reduction: products, open-source projects, evidence (as of 2026-12-12)

Method note: research done 2026-12-12 with web search and fetch. Several hosts (arxiv.org, lmsys.org, fortune.com, openai.com docs, trendingtopics.eu) were not reachable from the sandbox, so claims sourced to them come via search-result summaries and are flagged "secondary". GitHub star counts are as shown on the repo page at fetch time; the pages did not show last-commit dates, so recency is unverified unless stated. Nearly all savings figures are vendor-reported.

## Model routers and cascades (Martian, Not Diamond, Unify, RouteLLM, OpenRouter, gateways)

### Takeaway
Routing is a hot category in 2026 (Fortune, Axios coverage; Stripe reportedly buying OpenRouter; Palo Alto buying Portkey), but funding at the pure "smart router" startups is small, and savings claims are vendor-only: roughly 20-40% (Not Diamond), "up to 30%" in Fortune, versus 85% best-case in the academic RouteLLM benchmark. No independent audit found.

### Cited Findings
- RouteLLM (LMSYS/UC Berkeley, open source, Apache-2.0): README says routers can "reduce costs by up to 85%" while keeping "95% GPT-4 performance" on MT Bench, and are ">40% cheaper" than commercial routers; repo shows 5.8k stars, 175 commits, no visible commit date — [GitHub](https://github.com/lm-sys/RouteLLM)
- The paper itself reports ">2x cost saving" on widely used benchmarks; the 85% figure is a best case on specific benchmarks (search-summary of paper, secondary) — [arXiv 2406.18665](https://arxiv.org/html/2406.18665v3); [LMSYS blog](https://lmsys.org/blog/2024-07-01-routellm/) (could not be fetched)
- Martian: emerged from stealth Nov 2023 with $9M seed led by NEA (also Prosus Ventures, Carya Venture Partners, General Catalyst) — [Maginative](https://www.maginative.com/article/martian-emerges-from-stealth-with-9m-seed-funding-to-bring-model-router-tech-to-enterprises); [TechCrunch 2023](https://techcrunch.com/2023/11/15/martians-tool-automatically-switches-between-llms-to-reduce-costs/)
- CB Insights lists Martian (founded 2022, SF) with about $18M total raised; Caplight lists $9M. These conflict; I found no 2026 Martian round, acquisition, or valuation — [CB Insights](https://www.cbinsights.com/company/martian/); [Caplight](https://www.caplight.com/company/martian)
- Not Diamond: ~$2.3M early funding in mid-2024 (VentureBeat/Taiwan News era), later strategic investment from IBM (IBM Ventures wrote an investment rationale); a 2025 round with SAP.iO is mentioned by one aggregator (low confidence) — [IBM](https://www.ibm.com/think/insights/why-ibm-ventures-invested-in-not-diamond); [Enterprise DNA](https://enterprisedna.co/resources/ai-map/company/not-diamond)
- Not Diamond claims at least 20-40% cost savings "without degradation" (FAQ); older pricing page said 30%+; pay-as-you-go router fee listed at $0.05 per million tokens routed; also sells prompt adaptation and "Not Diamond Code" routing for coding agents — [Not Diamond pricing](https://notdiamond.ai/pricing); [docs](https://docs.notdiamond.ai/); [Not Diamond blog](https://www.notdiamond.ai/blog/launching-prompt-adaptation-3)
- Fortune (Aug 9, 2026, Sharon Goldman): enterprises want routers; vendors claim double-digit percentage savings, "in some cases up to 30%"; quotes Not Diamond CEO Tomas Hernando Kofman saying firms default to the strongest model for everything. Secondary (search snippets only) — [Fortune](https://fortune.com/2026/08/09/why-every-company-wants-an-ai-model-router-right-now/)
- Axios, Aug 25 2026: "Routing is coming for the frontier AI labs" (headline only seen) — [Axios](https://axios.com/2026/08/25/routing-is-coming-for-the-frontier-ai-labs)
- OpenRouter: search results report Stripe acquiring OpenRouter in 2026 at figures ranging from ">$7B" to "~$10B"; one result lists a $113M Series B (Menlo, a16z) in May 2026. Sources conflict on price and I could not open any; status (announced vs closed) unverified — [Dealroom](https://dealroom.co/news/141929-stripe-eyes-openrouter-at-10b-70x-the-startups-revenue/); [Dakota](https://www.dakota.com/resources/blog/top-deal-stripe-acquires-openrouter-for-7-billion); [Trending Topics](https://www.trendingtopics.eu/stripe-openrouter-exits-of-the-week/)
- Portkey (AI gateway with caching/routing/observability): Palo Alto Networks announced intent to acquire Apr 30, 2026 and completed it (press release dated ~May 29, 2026); to become the AI gateway for Prisma AIRS — [PANW press](https://www.paloaltonetworks.com/company/press/2026/palo-alto-networks-completes-acquisition-of-portkey-to-secure-ai-agents.html)
- Helicone (observability/gateway): joined Mintlify March 3, 2026 and went to maintenance mode (security fixes, new model support); an unconfirmed Dealroom item says Experiential Labs later took over — [Mintlify](https://mintlify.com/blog/mintlify-acquires-helicone); [Helicone](https://www.helicone.ai/blog/joining-mintlify); [Dealroom](https://app.dealroom.co/news/note/experiential-labs-acquires-llm-observability-startup-helicone)
- Unify, Requesty, LiteLLM: Unify routes by benchmark/cost/latency, ~80+ models (comparison blog); Requesty claims prompt/semantic caching and "40-80%" savings per a third-party comparison; LiteLLM is open-source self-hosted with no default semantic cache. No measured savings found for any — [Respan comparison](https://www.respan.ai/market-map/compare/requesty-vs-unify-ai); [Ramp](https://ramp.com/blog/best-llm-gateways-for-reducing-spend)
- Competitor critique: Morph argues cross-provider learned routers optimize a different objective than staying within one model family (vendor-biased) — [Morph](https://www.morphllm.com/notdiamond-alternative)

### Inferences
- Pure-play router startups raised little (single-digit to ~$18M disclosed) while gateway/aggregator players (OpenRouter, Portkey) were absorbed by larger firms; the value is being captured as a feature of payments/security/observability platforms.
- A realistic router saving is 20-40% on mixed workloads; 85% only appears on benchmarks where most queries are easy.

### Gaps
- Could not verify Martian/Not Diamond/Unify current funding, headcount, or status in late 2026; Unify status not found at all.
- OpenRouter/Stripe deal price and close status unverified; sources conflict.
- No independent, production-scale measurement of router savings.
- RouteLLM last commit date unknown.

## Prompt/context compression, caching, batch, MCP tool bloat

### Takeaway
Provider-native levers are the most reliable and best documented: cached input reads at ~10% of base price (Anthropic, OpenAI, Gemini), 50% batch discount, and tool-search deferral that Anthropic measured at ~85-89% fewer tool-definition tokens. Compression research (LLMLingua) claims up to 20x on benchmarks; semantic caches (GPTCache) make headline claims with no methodology and look maintenance-limited.

### Cited Findings
- Anthropic prompt caching: 5-min write 1.25x base input price, 1-hour write 2x, cache read 0.1x (0.05x for Opus 5.5 and Sonnet 5.5; 0.025x for Fable/Mythos 5.1/5.2 per the docs page); minimum cacheable prompt 512 to 4,096 tokens depending on model; parallel requests cannot hit the cache until the first response starts — [Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- Anthropic Message Batches API: 50% cost reduction, most batches finish in under 1 hour — [Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/batch-processing)
- OpenAI: cached input discounted 90% (GPT-5 launch: $1.25 input vs $0.125 cached per M tokens), automatic; one secondary source says newer models add a 1.25x cache-write charge (unverified); could not fetch OpenAI's own page — [TechCrunch/summary via search](https://techcrunch.com/?p=3035217); [OpenAI guide](https://developers.openai.com/api/docs/guides/prompt-caching); [Artificial Analysis caching comparison](https://artificialanalysis.ai/models/caching)
- Gemini implicit caching: automatic since May 2025; reported 90% discount on 2.5+ models (75% on 2.0); explicit caching adds storage charges — [TechCrunch](https://techcrunch.com/2025/05/08/google-launches-implicit-caching-to-make-accessing-its-latest-ai-models-cheaper/)
- Anthropic Tool Search Tool: ~72K tokens of definitions for 50+ MCP tools (~77K total context) reduced to ~500 tokens upfront (~8.7K total); accuracy Opus 4 49% to 74%, Opus 4.5 79.5% to 88.1%. Anthropic calls it an 85% reduction though its own numbers imply ~89% — [Anthropic engineering](https://www.anthropic.com/engineering/advanced-tool-use)
- Anthropic Programmatic Tool Calling: average tokens 43,588 to 27,297 (37% reduction) on complex research tasks — same source
- Tool search contested: a Stacklok comparison reportedly found only 34% accuracy at 2,792 tools (secondary, vendor competitor) — [DEV/Stacklok](https://dev.to/stacklok/stackloks-mcp-optimizer-vs-anthropics-tool-search-tool-a-head-to-head-comparison-2f32)
- Other MCP bloat reports (blogs, unaudited): ~55,000 tokens wasted before agent runs; audits of 11 servers at ~22,945 tokens — [WorkOS](https://workos.com/blog/mcp-server-token-cost); [DEV audit](https://dev.to/0coceo/i-audited-11-mcp-servers-22945-tokens-before-a-single-message-31e); [CNCF](https://www.cncf.io/blog/2025/10/31/tool-descriptions-are-eating-up-all-your-ai-tokens-but-they-dont-have-to/)
- LLMLingua (Microsoft): "up to 20x compression with minimal performance loss"; example 2,365 to 211 tokens (11.2x); LongLLMLingua +21.4% RAG performance using 1/4 of tokens; LLMLingua-2 3-6x faster; integrated into LangChain, LlamaIndex; 7.0k stars; blog reports 20x with 1.5-point performance loss — [GitHub](https://github.com/microsoft/LLMLingua); [Microsoft Research](https://www.microsoft.com/en-us/research/blog/llmlingua-innovating-llm-efficiency-with-prompt-compression/)
- GPTCache (Zilliz): 8.2k stars, 515 commits; claims "slash LLM API costs by 10x, boost speed by 100x" with no methodology; README says it no longer adds support for new APIs/models and API is unstable; no releases shown — [GitHub](https://github.com/zilliztech/GPTCache)
- Headroom (context-optimization proxy): claims 60-95% (PyPI title says 50-90%) fewer tokens; project-reported only — [PyPI](https://pypi.org/project/headroom-ai/0.32.0/); [GitHub](https://github.com/chopratejas/headroom)

### Inferences
- Because cache reads cost 0.1x and writes 1.25x, any agent with a stable prefix (system prompt + tools) should break even after roughly one reuse within the TTL; savings are largest for long, repeated prefixes, which describes coding agents.
- Semantic caching has weaker evidence than exact-prefix provider caching (risk of wrong hits; no benchmark).

### Gaps
- OpenAI and Google primary pricing pages unreachable; figures are secondary.
- Real-world adoption numbers for LLMLingua/GPTCache beyond GitHub stars not found; last-commit dates not visible.
- No independent evaluation of Headroom/compression-proxy claims.

## Tools aimed at coding agents

### Takeaway
A large ecosystem of Claude Code/Codex usage analyzers and context-trimming plugins exists. ccusage (19.8k stars) is the de facto analyzer; savings claims for trimming tools (30-90%) are self-reported by authors.

### Cited Findings
- ccusage (ryoppippi): "Analyze coding (agent) CLI token usage and costs from local data"; 19.8k stars, 3,523 commits; now covers Claude Code, Codex, OpenCode, Amp, Gemini CLI, Copilot CLI, Cline, Goose, Kimi, Qwen, and others; reads local JSONL; excludes non-token tool costs such as web search — [GitHub](https://github.com/ryoppippi/ccusage); [npm](https://npmjs.com/package/ccusage)
- claude-code-usage-analyzer (aarora79) and ccusage-rs / cc-token-usage (Rust) are alternatives — [GitHub](https://github.com/aarora79/claude-code-usage-analyzer); [docs.rs](https://docs.rs/crate/ccusage-rs/0.2.0)
- Token Optimizer (alexgreensh): per-component token breakdown, memory-file audit, smart compaction checkpoints; PolyForm Noncommercial (source-available, not OSI) — [GitHub](https://github.com/alexgreensh/token-optimizer)
- claude-context-optimizer (egorfedorov): MIT; blocks redundant file reads; author claims 63% fewer tokens per session, and a post saying 37% of tokens were wasted in his own tracking — [GitHub](https://github.com/egorfedorov/claude-context-optimizer); [DEV](https://dev.to/egorfedorov/i-tracked-where-my-claude-code-tokens-actually-go-37-were-wasted-2gll)
- RTK (Rust Token Killer): filters CLI output (100+ commands, <10ms) via Bash hook; does not cover built-in Read/Grep/Glob tools — [DEV](https://dev.to/stevengonsalvez/rtk-headroom-trim-at-the-shell-compress-on-the-wire-1lol)
- context-mode (mksglu): plugin plus MCP server that keeps heavy output out of context; Governor (0xhimanshu): output filtering and local telemetry — [DEV Governor](https://dev.to/himanshu_hax/i-built-governor-to-reduce-claude-code-token-and-context-waste-15gi)
- Anthropic's own Claude Code defers MCP tool definitions automatically when they exceed a threshold — [VentureBeat](https://venturebeat.com/orchestration/claude-code-just-got-updated-with-one-of-the-most-requested-user-features)
- Session listing in this environment includes a Claude plugin skill named "ai-adoption:token-doctor", showing the "token doctor" pattern exists as a packaged skill; I did not inspect its content or find public docs for it.

### Inferences
- The category is crowded and hobbyist-led; most trimming tools overlap (RTK vs Headroom both touch shell output), and none has independent benchmarks.

### Gaps
- No venture-funded company dedicated solely to coding-agent token reduction identified.
- Cursor-specific usage analyzers not researched in depth.
- Star counts for individual plugins not fetched; last-commit dates unknown.

## Main causes of token waste and achievable savings (credible evidence)

### Takeaway
Best primary evidence: Bai et al. (Stanford Digital Economy Lab / Microsoft Research) found agentic coding uses ~1000x the tokens of chat, input context dominates cost, same-task runs vary up to 30x, and more tokens does not mean higher accuracy. Waste percentages (30% to 97%) come from vendor and individual blogs with different definitions.

### Cited Findings
- "How Do AI Agents Spend Your Money?" (8 frontier models): agentic coding tasks consume ~1000x more tokens than code chat/reasoning; input tokens drive cost; up to 30x token variance across runs of the same task; higher usage not tied to higher accuracy; no single "percent wasted" reported (via search summary) — [Stanford DEL](https://digitaleconomy.stanford.edu/publication/how-do-ai-agents-spend-your-money); [Microsoft Research](https://www.microsoft.com/en-us/research/?p=1170556); [arXiv 2604.22750](https://arxiv.org/pdf/2604.22750v2)
- Single-developer log: ~70% of ~180K tokens in a week irrelevant (author sells a context engine) — [DEV](https://dev.to/nicolalessi/i-tracked-every-token-my-ai-coding-agent-consumed-for-a-week-70-was-waste)
- Claim of 30-40% of tokens spent on exploration across 500 SWE-bench Verified instances (methodology unverified) — [DEV](https://dev.to/kyoma_1234/why-ai-coding-agents-waste-30-of-their-tokens-and-how-to-fix-it-42c1)
- 97.6% of tokens in 4,788 terminal command outputs were noise (command output only, not whole context) — [DEV](https://dev.to/psycgod/i-analyzed-4788-ai-coding-sessions-heres-where-your-tokens-actually-go-lem)
- Sonar: lower per-token price does not cut bills if agents read wrong files, retry, and carry context every step — [Sonar](https://www.sonarsource.com/resources/library/token-optimization/)
- Tool-definition overhead: ~72K tokens for 50+ MCP tools (Anthropic, above).
- Not Diamond CEO: companies default to the strongest model for everything (Fortune, secondary, above).

### Inferences
- Main drivers consistently cited: (1) bloated, repeated input context (tool definitions, file reads, tool output) resent each turn; (2) no caching of stable prefixes; (3) using frontier models for easy steps; (4) retries and exploration; (5) synchronous calls for non-urgent work (batch).
- Stackable levers with documented numbers: caching reads at 0.1x, batch 0.5x, tool search ~85-89% fewer definition tokens, routing 20-40% (vendor). Combined savings are not independently measured; do not multiply them naively.

### Gaps
- No credible, methodologically transparent study giving a standard percent of wasted tokens.
- Could not open the arXiv paper directly to confirm the numbers beyond the search summary.
