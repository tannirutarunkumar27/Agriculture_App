# LLM observability, proxy and gateway products tracking token usage and cost (state as of 2026-12-12)

Method note: ~15 tool calls, mostly web search summaries. Several hosts (siliconangle.com, vercel.com, braintrust.dev) were not fetchable from this session (outside network allowlist), so I could not read those pages directly. Many facts rest on search-result summaries of primary or secondary pages; items are flagged where only secondary/aggregator sources were seen.

## Which products exist, and what are their business status (pricing, funding, acquisitions)?

### Takeaway
The 2026 market consolidated fast: Langfuse (ClickHouse, Jan), Helicone (Mintlify, Mar), Portkey (Palo Alto Networks, closed May), Arize (Dynatrace, closed ~Q3), and OpenRouter (Stripe, announced Aug) were all acquired. Independent players still standing include LiteLLM ($24.7M Series A, Dec 2026), Braintrust ($80M Series B, Feb 2026), LangChain/LangSmith ($300M at $3B, Nov 2026 per secondary sources), Cloudflare and Vercel (platform-owned gateways), and Datadog (incumbent).

### Cited Findings
**Acquisitions (all 2026)**
- Langfuse: ClickHouse announced it acquired Langfuse on 2026-01-16 alongside a $400M Series D at a $15B valuation; price undisclosed; core stays MIT-licensed, Langfuse Cloud continues standalone; Langfuse already ran on ClickHouse — [Langfuse announcement](https://langfuse.com/blog/announcing-acquisition), [ClickHouse blog](https://clickhouse.com/fr/blog/clickhouse-acquires-langfuse-open-source-llm-observability), [Orrick](https://www.orrick.com/en/news/2026/01/open-source-llm-observability-langfuse-acquired-by-clickhouse-inc), [SiliconANGLE](https://siliconangle.com/2026/01/16/database-maker-clickhouse-raises-400m-acquires-ai-observability-startup-langfuse/)
- Helicone: acquired by Mintlify, announced 2026-03-03; team joined Mintlify in San Francisco — [Mintlify](https://mintlify.com/blog/mintlify-acquires-helicone), [Helicone](https://www.helicone.ai/blog/joining-mintlify). Secondary sources say Helicone is in maintenance mode (security patches, new model support; roadmap frozen; signups closed) — [DEV Community migration post](https://dev.to/spanlens/helicone-was-acquired-by-mintlify-here-is-a-migration-checklist-if-you-are-moving-off-41m3), [Langfuse migration FAQ (competitor-authored)](https://langfuse.com/faq/all/migrate-from-helicone). A Dealroom item claims "Experiential Labs" acquired Helicone — [Dealroom](https://dealroom.co/news/179168-experiential-labs-acquires-llm-observability-startup-helicone/) — contradicted by the Mintlify/Helicone primary posts; treat as erroneous.
- Portkey: raised $15M Series A (Elevation Capital, Lightspeed) announced 2026-02-19 ([Portkey blog](https://portkey.ai/blog/series-a-funding/), [YourStory](https://yourstory.com/2026/02/ai-application-infra-startup-portkey-raises-series-a-round-elevation-capital)); open-sourced its Production Gateway 2026-03-24 and made the core enterprise gateway free (secondary summary of the funding coverage; see [Entrepreneur India](https://india.entrepreneur.com/news-and-trends/portkey-raises-usd-15-mn-in-series-a-led-by-elevation/502850)). Palo Alto Networks announced intent to acquire on 2026-04-30 and completed the deal 2026-05-29; Portkey becomes the AI gateway in Prisma AIRS (security positioning) — [PANW press release (completion)](https://www.paloaltonetworks.com/company/press/2026/palo-alto-networks-completes-acquisition-of-portkey-to-secure-ai-agents.html), [PANW announcement](https://www.paloaltonetworks.com/company/press/2026/palo-alto-networks-to-acquire-portkey-to-secure-the-rise-of-ai-agents)
- Arize (Phoenix, AX): Dynatrace agreed in Aug 2026 to buy Arize for $915M (~$815M cash + replacement equity); Dynatrace later reported completion; Phoenix (open source) and AX continue — [Dynatrace completion post](https://dynatrace.com/news/blog/dynatrace-completes-acquisition-of-arize), [ITPro](https://www.itpro.com/uk/business/acquisition/dynatrace-acquires-observability-firm-arize-in-usd915m-deal), [Goodwin](https://www.goodwinlaw.com/en/news-and-events/news/2026/08/announcement-technology-ma-goodwin-advises-dynatrace-915-million-agreement-acquire-arize), [Arize blog](https://arize.com/blog/a-new-chapter-with-dynatrace/). Prior funding ~$131M total, $70M Series C Feb 2025 (aggregators: [CB Insights](https://www.cbinsights.com/company/arize-ai)).
- OpenRouter: raised $113M Series B led by CapitalG at ~$1.3B valuation (May 2026; valuation per press, not company-disclosed) — [TechCrunch](https://techcrunch.com/2026/05/26/openrouter-more-than-doubles-valuation-to-1-3b-in-a-year), [OpenRouter blog](https://openrouter.ai/blog/series-b). Then Stripe announced agreement to acquire OpenRouter on 2026-08-19; terms undisclosed, press reports ~$7B+ (up to ~$7.5-8B); OpenRouter says product unchanged; closing not confirmed by a primary source I saw — [Stripe newsroom](https://stripe.com/in/newsroom/news/stripe-agrees-to-acquire-openrouter), [Fortune](https://fortune.com/2026/08/16/stripe-7-billion-deal-ai-firm-openrouter-acquisition/), [TechCrunch](https://techcrunch.com/2026/08/19/stripe-didnt-really-buy-openrouter-because-of-the-singularity/), [Forrester](https://www.forrester.com/blogs/stripe-is-acquiring-openrouter-to-control-the-ai-consumption-layer/)
- W&B Weave: Weights & Biases was acquired by CoreWeave (closed May 2025, reportedly ~$1.7B), so Weave sits inside CoreWeave — secondary only ([search-result summary citing The Information](https://www.theinformation.com/articles/coreweave-in-talks-to-buy-ai-startup-weights-biases-for-around-1-7-billion?rc=mf8uqd)). Older than 2026; no 2026 Weave update found.

**Still independent / platform-owned**
- LiteLLM (BerriAI): $24.7M Series A led by Kleiner Perkins (First Harmonic, YC, Gravity Fund, Pioneer Fund), reported 2026-12-09; reportedly >$25M ARR; stated aim to move "from tracking AI spend toward reducing it" (observability, autorouting, evals) — [SiliconANGLE](https://siliconangle.com/2026/12/09/litellm-raises-24-7m-to-help-companies-control-ai-access-and-spending/), [AI Weekly](https://aiweekly.co/alerts/litellm-raises-247m-led-by-kleiner-perkins-tops-25m-arr). OSS gateway (GitHub [BerriAI/litellm](https://github.com/BerriAI/litellm)): virtual keys, spend tracking, budgets, load balancing; enterprise adds tag-based budgets, SSO/SCIM, audit logs; enterprise priced by gateway request capacity/deployment/support, not per token — [LiteLLM enterprise docs](https://docs.litellm.ai/docs/enterprise), [pricing](https://www.litellm.ai/pricing). (Star count not verified.)
- Braintrust: $80M Series B, Feb 2026, ICONIQ-led, reported $800M valuation (Axios); total raised reported $121M-$124M (inconsistent); Sept 2026 launched Patterns, Debugger, Loop upgrades in preview — [SiliconANGLE](https://siliconangle.com/2026/02/17/braintrust-lands-80m-series-b-funding-round-become-observability-layer-ai), [Axios Pro](https://www.axios.com/pro/enterprise-software-deals/2026/02/17/ai-observability-braintrust-80-million-800-million), [Braintrust](https://www.braintrust.dev/blog/announcing-series-b)
- LangChain / LangSmith: reported $300M Series C led by CapitalG at $3B (2026-11-13), >7,000 orgs on LangSmith — secondary sources only ([CryptoBriefing](https://cryptobriefing.com/langchain-raises-300-million-3-billion-valuation/), [LangChain blog](https://www.langchain.com/blog/series-c)); prior: $1.25B, Oct 2025 ([TechCrunch](https://techcrunch.com/2025/10/21/open-source-agentic-startup-langchain-hits-1-25b-valuation)). One ValueAdd VC page still says $1.25B (predates the round). LangSmith pricing meters traces and seats ([Arize pricing explainer, competitor-authored](https://arize.com/resources/ai-observability-pricing/)).
- Langfuse pricing is unit-based (trace/observation/score), not seat-based — [Arize pricing explainer](https://arize.com/resources/ai-observability-pricing/); exact tier prices not verified.
- Datadog LLM Observability (now branded "Agent Observability" per Langfuse comparison): bills on count of LLM spans only; free plan reportedly 40k LLM spans/15-day retention (third-party; unverified) — [Langfuse vs Datadog (competitor-authored)](https://langfuse.com/compare/datadog), [Datadog product page](https://datadoghq.com/product/llm-observability).
- Cloudflare AI Gateway: per-request cost is an estimate from token counts; custom costs via `cf-aig-custom-cost` header (negotiated rates, cache read/write); cache hits cost 0; custom metadata (since Jul 2024); spend limits by model, provider, or custom attributes; Unified Billing carries a 5% fee on credits — [costs docs](https://developers.cloudflare.com/ai-gateway/observability/costs), [custom costs](https://developers.cloudflare.com/ai-gateway/configuration/custom-costs/), [unified billing](https://developers.cloudflare.com/ai-gateway/features/unified-billing/), [spend limits blog](https://blog.cloudflare.com/ai-gateway-spend-limits/)
- Vercel AI Gateway: could not fetch docs; Vercel MCP in this environment exposes AI Gateway budgets, rules, usage and virtual-model tools (tool names only, not a citation of features).

### Inferences
- Independent, standalone LLM-observability startups are now scarce; buyers (database, security, APM, payments vendors) have absorbed the category, so the remaining pure-play positions are LiteLLM, Braintrust, LangSmith. Product direction at acquired firms (Helicone especially) is risky for new adoption.
- Gateway/observability value is migrating into adjacent budgets: security (Portkey), APM (Arize/Dynatrace), payments/billing (OpenRouter/Stripe).

### Gaps
- Not verified: Vercel AI Gateway pricing/markup; Langfuse and LangSmith current tier prices; LiteLLM/Langfuse/Phoenix GitHub star counts; whether Stripe-OpenRouter has closed; Weave 2026 status; Datadog official pricing page.
- Other products not researched: Traceloop/OpenLLMetry, Lunary, Opik (Comet), HoneyHive, Galileo, TrueFoundry, Kong/Apigee/Azure APIM AI gateways, AWS Bedrock application inference profiles.

## How well do they do per-user and per-task cost attribution?

### Takeaway
Attribution is generally tag/metadata-based: it works well only if the app passes user, feature and run identifiers (headers, trace user IDs, tags, virtual keys). Gateways (LiteLLM, Cloudflare, Helicone/Portkey) can enforce per-key/user/tag budgets; observability SDK tools (Langfuse, LangSmith, Braintrust) aggregate by user/session/trace. No source showed automatic attribution without instrumentation.

### Cited Findings
- Langfuse: attach user ID to traces and aggregate cost per user; tags for per-feature; alerts are background, do not block calls — [DEV Community comparison via search summary](https://dev.to/scorpion4ik26lang/llm-cost-tracking-per-request-feature-and-user-2026-4kdb)
- Helicone (pre-acquisition): user-ID header and property headers; cost-based rate limits per user/property — same DEV source.
- LiteLLM: per-virtual-key spend/budget, enforcement blocks requests over budget; enterprise tag-based budgets, project grouping with owners, rate limits, model allowlists, isolated spend view — [LiteLLM enterprise docs](https://docs.litellm.ai/docs/enterprise), [search summary of litellm.ai](https://litellm.ai)
- Cloudflare: attribution depends on the app passing metadata; the gateway trusts what it receives; verified identity possible via Cloudflare Access — [Cloudflare spend limits blog](https://blog.cloudflare.com/ai-gateway-spend-limits/)
- Provider consoles (OpenAI/Anthropic/Google) attribute only via separate keys/projects/workspaces — [DEV Community](https://dev.to/scorpion4ik26lang/llm-cost-tracking-per-request-feature-and-user-2026-4kdb)
- Practitioner guidance: tag every request with user/feature/model; track full multi-call agent DAG to avoid double attribution; tail users matter (mean $0.05 vs p99 $5 per user in one example) — [Braintrust guide (via search summary)](https://www.braintrust.dev/articles/how-to-track-llm-costs-2026), [Future AGI](https://futureagi.com/blog/llm-cost-tracking-best-practices-2026/)
- Cost numbers are list-price estimates (Cloudflare says check provider dashboard for accuracy; Claude Code cost is computed at list API prices) — [Cloudflare docs](https://developers.cloudflare.com/ai-gateway/observability/costs), [Claude Code monitoring docs](https://docs.anthropic.com/en/docs/claude-code/monitoring-usage)

### Inferences
- Per-user: strong for API-backed apps that pass IDs; per-task/agent-run: strongest in trace-based tools (Langfuse, LangSmith, Braintrust, Phoenix), weaker in pure proxies unless the app sends a run/trace header.
- Per-feature attribution is a discipline problem (tagging), not a product feature, so it is only as good as customer instrumentation.

### Gaps
- No independent benchmark comparing attribution accuracy across tools; ratings above are my synthesis from docs/summaries, mostly vendor-authored or blog sources.

## Do any go beyond showing cost to recommending or applying cost-reduction fixes (waste detection)?

### Takeaway
Mostly no among the majors: they show, alert and cap spend, and some route/cache. Recommendation/auto-apply exists mainly in small tools and in roadmap statements (LiteLLM's autorouting pivot). Evidence is thin.

### Cited Findings
- LiteLLM Series A messaging: next steps include observability, autorouting, evals, moving "from tracking AI spend toward reducing it" — [SiliconANGLE](https://siliconangle.com/2026/12/09/litellm-raises-24-7m-to-help-companies-control-ai-access-and-spending/) (roadmap claim, not shipped-feature evidence).
- Stripe frames OpenRouter deal as helping businesses "optimize model selection and token spending" — [Stripe newsroom](https://stripe.com/in/newsroom/news/stripe-agrees-to-acquire-openrouter) (intent).
- TokenWise (Product Hunt): tests a cheaper model on recent traffic, switches if quality holds, rolls back automatically, tracks savings — closest "apply fixes" product found; small/early — [Product Hunt](https://www.producthunt.com/posts/tokenwise)
- Open-source CLIs flag retries, context bloat, over-sized models for short outputs (hobby-scale) — [DEV Community](https://dev.to/buildwithabid/how-i-found-1240month-in-wasted-llm-api-costs-and-built-a-tool-to-find-yours-3041)
- Braintrust shipped "Patterns" and "Debugger" (Sept 2026, preview) — focus is quality/debugging, not shown to be cost waste — [search summary](https://www.braintrust.dev/blog/announcing-series-b). Unverified for cost.
- Routing/caching/batching named as the main savings levers by cost guides; PostHog suggests manual breakdown by model/feature — [CloudZero](https://www.cloudzero.com/blog/llm-cost-optimization/), [PostHog](https://posthog.com/handbook/customer-success/shareable-guides/llm-cost-optimization)
- Cloudflare gateway offers caching (cache hit = $0 cost) and spend limits — [Cloudflare docs](https://developers.cloudflare.com/ai-gateway/observability/costs)

### Inferences
- Open space for waste detection tied to user/task attribution; incumbents are positioning (LiteLLM, Stripe/OpenRouter) but appear not yet to ship closed-loop recommendations. Not exhaustively verified.

### Gaps
- Did not verify whether Datadog, LangSmith, Portkey, or Vercel ship any "recommendations" feature. Absence of evidence only.

## What are the gaps (seat-based tools, subscription chats, no-proxy setups)?

### Takeaway
All of these tools assume programmatic API calls routed through an SDK or proxy. Per-seat subscription products (Claude Code on a plan, ChatGPT/Claude chat seats, Copilot) fall outside them; coverage there comes from vendor telemetry/APIs, which are partial and often Enterprise-only.

### Cited Findings
- Claude Code emits OpenTelemetry cost/token metrics with attributes like user.email and model; cost is computed at list API prices (estimate) — [Anthropic monitoring docs](https://docs.anthropic.com/en/docs/claude-code/monitoring-usage), [Claude Code docs](https://code.claude.com/docs/en/monitoring-usage.md)
- Org-level actual cost, seat and governance data requires the Claude Usage & Compliance APIs, Enterprise only; Enterprise Analytics API gives per-user usage — same Anthropic docs (via search summary).
- Reported averages: ~$13 per developer per active day, $150-250 per developer per month; 90% of users under $30/active day — [Anthropic cost docs](https://code.claude.com/docs/en/costs?ref=t01.li) (via search summary)
- Case study: New Relic reported 71% lower cost per million tokens using OpenTelemetry-based analysis — [New Relic](https://newrelic.com/blog/observability/how-we-cut-claude-code-costs-by-71-with-opentelemetry-and-newrelic) (levers not itemized)
- Cloudflare/trust gap: client-supplied metadata is not verified — [Cloudflare blog](https://blog.cloudflare.com/ai-gateway-spend-limits/)
- Neutrality concern: Stripe owning OpenRouter creates provider-relationship conflicts — [The Stack/TheNextWeb coverage via search summary](https://thenextweb.com/news/stripe-openrouter-acquisition-confirmed)
- Acquisition risk for adopters: Helicone maintenance mode — see first section.

### Inferences
- Gaps: (1) seat-priced subscriptions where tokens are not billed per call (no per-token cost to attribute, only usage/limits); (2) no-proxy/no-SDK shops using vendor consoles only; (3) unverified metadata; (4) cost = list-price estimate, not invoice-reconciled; (5) multi-call agents risk double counting; (6) vendor consolidation/neutrality risk. Cross-vendor per-person view (Claude + ChatGPT + Cursor + Copilot) was not found in any surveyed product.

### Gaps
- Did not research Cursor/Copilot/ChatGPT Enterprise usage APIs, or tools aimed at coding-agent spend specifically (e.g., ccusage-type OSS); no source found for a product unifying seat-based subscription tools.
