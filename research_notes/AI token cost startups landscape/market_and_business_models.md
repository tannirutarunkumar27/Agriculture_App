# Market size, funding, demand signals and business models: startups that reduce or govern enterprise AI/LLM spend (as of 2026-12-12)

Method note: WebFetch was blocked for every host tried (siliconangle, ramp.com, linuxfoundation.org: DNS not allowed in this session), so every finding below comes from WebSearch result summaries, not from full pages. Treat the exact figures as "as reported in search summaries" and verify against the primary URL before publication. Items marked [UNVERIFIED] or [CONFLICT] are flagged for the report writer.

## 1. What do surveys and analysts say about AI spend, cost visibility and overruns?

### Takeaway
Enterprise AI spend is growing very fast (Menlo: about $177B annualized run rate by Sept 2026; Gartner: about $2.67T total AI spending in 2026 including infrastructure). Spend is also routinely above budget, and cost-management maturity is low. Both support demand for cost visibility and governance tooling, but no source found sizes the "AI cost governance software" category itself.

### Cited Findings
- Menlo Ventures, 2026 State of Enterprise AI (published Nov 3, 2026): enterprise AI deployment spending reached a $176.8B annualized run rate by Sept 2026, up 5.4x from $33B in 2025. The $176.8B is a run rate, not cash spent YTD. Split reported as $99.5B infrastructure and $77.3B applications. — [HPCwire](https://www.hpcwire.com/aiwire/2026/11/03/menlo-venturest-enterprise-ai-spending-hits-177b-up-5-4x-in-one-year-as-agents-take-over/); [Menlo PDF](https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf)
- Same Menlo report: companies budgeted nearly 2x their 2025 spend for 2026 but ultimately spent 2.5x what they had budgeted (quote attributed to Derek Xiao in a secondary summary). Frontier labs (Anthropic, OpenAI, Google) capture 69% ($122.7B). Share of enterprises paying for AI rose from 55% to 65%. Survey of about 400 US decision-makers. Menlo is an Anthropic investor and the 2025 baseline differs between editions ($37B in the 2025 report vs $33B in the 2026 report). — [HPCwire](https://www.hpcwire.com/aiwire/2026/11/03/menlo-venturest-enterprise-ai-spending-hits-177b-up-5-4x-in-one-year-as-agents-take-over/); [Menlo 2025 report coverage](https://markets.financialcontent.com/dowtheoryletters/article/gnwcq-2025-12-9-menlo-ventures-2025-state-of-generative-ai-report-enterprise-investment-hit-37b-in-2025-tripling-in-one-year)
- Menlo mid-2025 update: enterprise LLM API spend rose from $3.5B (Nov 2024) to $8.4B (mid-2025). — [HPCwire, Aug 2025](https://www.hpcwire.com/aiwire/2025/08/01/menlo-ventures-report-enterprise-llm-spend-reaches-8-4b-as-anthropic-overtakes-openai/)
- Gartner: worldwide AI spending about $2.5T in 2026 (Jan 15, 2026 forecast), raised to 47% growth (May 19) and then to 49.5% growth, about $2.67T (Sept 16, 2026). Enterprises are looking to providers to help manage costs and embed usage tracking. — [Gartner Jan](https://www.gartner.com/en/newsroom/press-releases/2026-1-15-gartner-says-worldwide-ai-spending-will-total-2-point-5-trillion-dollars-in-2026); [Gartner Sept](https://gartner.com/en/newsroom/press-releases/2026-09-16-gartner-forecasts-worldwide-ai-spending-to-grow-49-point-5-percent-in-2026)
- Gartner (Aug 2026): inference spend on AI-optimized IaaS to surpass training in 2026 ($23.3B vs $19B); 55% of that spend supports inference in 2026, rising to 59% in 2027. — [Gartner Aug 10, 2026](https://www.gartner.com/en/newsroom/press-releases/2026-08-10-gartner-forecasts-worldwide-artificial-intelligence-optimized-iaas-spending-to-grow-96-percent-in-2026)
- Gartner "10 Best Practices for Optimizing Generative and Agentic AI Costs": "Through 2028, at least 50% of GenAI projects will overrun their budgeted costs due to poor architectural choices and lack of operational know-how"; inference expected to be at least 70% of a model's lifetime cost; workflow design, rework and inconsistent execution often drive more cost than tokens. — [Campus Technology, Jun 22, 2026](https://campustechnology.com/articles/2026/06/22/gartner-half-of-gen-ai-projects-could-exceed-budget-by-2028.aspx); [Gartner abstract](https://www.gartner.com/en/documents/8121829)
- Gartner CIO survey (for 2027 planning): 58% of CIOs face pressure to deliver AI-driven cost savings; 51% expect AI to increase TCO. A Sept 2026 Gartner abstract says 67% of enterprises hold only 1-10% contingency buffers despite consumption-based costs. Only 13% of CIOs report significant AI value (Oct 19, 2026). — [Gartner CIO planning](https://www.gartner.com/en/articles/cio-planning-for-2027); [eWeek](https://www.eweek.com/news/gartner-cio-ai-value-rules/)
- FinOps Foundation State of FinOps 2026 (released Feb 19, 2026; 1,192 respondents, $83B+ annual cloud spend represented): 98% manage AI spend, up from 31% two years earlier; "FinOps for AI" is the top forward-looking priority; AI value management is the top skill teams want to add. — [Linux Foundation press release](https://www.linuxfoundation.org/press/state-of-finops-survey-ai-value-and-skills-top-priorities-as-finops-matures-across-technology-value-98-manage-ai-90-saas-64-licensing-48-data-center-1); [SiliconANGLE](https://siliconangle.com/2026/02/23/finops-ai-technology-value-finopsx/)
- Vendor surveys: Harness State of AI in FinOps 2026: only 21% call AI cost management fully mature; 26% have a robust way to measure business value of AI spend. CloudZero 2026 survey (475 leaders): FinOps maturity improved while cost efficiency declined. — [Harness](https://www.harness.io/state-of-ai-in-finops-2026); [CloudZero](https://www.cloudzero.com/guide/finops-in-the-ai-era-2026-survey-report/). Vendor-sponsored, so potential bias.
- Benchmarkit/Mavvrik survey (2025, not 2026): about 85% of organizations misestimate AI costs by more than 10%; nearly a quarter off by 50%+. — [CIO.com](https://www.cio.com/article/4064319/ai-cost-overruns-are-adding-up-with-major-implications-for-cios.html)
- Ramp AI Index: Sept 2026 AI adoption 55.9% of US businesses on Ramp (crossed 50% in March 2026); AI is 5.8% of Ramp business spend ex-payroll vs 0.8% in July 2023; median business spends $16 per employee per month; Anthropic about 58.7% of token spend (week ending Nov 15, 2026). Ramp data covers its own customer base only. — [Ramp AI Index](https://ramp.com/data/ai-index)
- Ramp (Jul 2026): AI token spend across Ramp customers up 20.7x since June 2025. — [Ramp AI token spend launch](https://ramp.com/blog/ai-token-spend-launch)
- The FinOps Foundation published "State of Tokenomics: September 2026" under its FinOps-for-AI work (content not read). — [FinOps.org](https://www.finops.org/wg/finops-for-ai-overview/?preview=true)

### Inferences
- Budget-vs-actual gaps (Menlo 2.5x, Gartner 50% overrun) are the clearest willingness-to-pay driver. Buyers feel forecasting pain, not just high prices.
- The 98% "managing AI spend" stat is broad (it includes spreadsheets and cloud-bill tags), so it signals attention, not purchase of dedicated tools.

### Gaps
- No independent TAM for "AI cost management/governance software". Any figure would be a bottom-up estimate by the report writer.
- Not found: a16z or IDC-specific stats on AI cost overruns or cost visibility; the share of companies lacking cost visibility has only the Harness, CloudZero and Benchmarkit proxies above.
- Primary pages could not be fetched, so exact survey wording is unchecked.

## 2. Funding rounds and acquisitions (AI cost, observability, gateway)

### Takeaway
Gateway/router and spend-control companies are raising real money in 2026 (OpenRouter $113M; LiteLLM $24.7M with $25M+ ARR; Portkey $15M), while LLM observability has largely been consolidated by incumbents. Pure "AI cost" seed rounds are small ($3-13.5M).

### Cited Findings
- LiteLLM: $24.7M Series A led by Kleiner Perkins, announced about Dec 8-9, 2026; ARR above $25M (6x YoY per one report); says it plans to move from tracking AI spend to actively reducing it. — [SiliconANGLE](https://siliconangle.com/2026/12/09/litellm-raises-24-7m-to-help-companies-control-ai-access-and-spending/); [AI Weekly](https://aiweekly.co/alerts/litellm-raises-247m-led-by-kleiner-perkins-tops-25m-arr)
- OpenRouter: $113M Series B (May 26, 2026) led by CapitalG; NYT reported about $1.3B valuation (not disclosed by company). Earlier $40M round (2025). — [TechCrunch](https://techcrunch.com/2026/05/26/openrouter-more-than-doubles-valuation-to-1-3b-in-a-year); [SiliconANGLE](https://siliconangle.com/2026/05/26/openrouter-raises-113m-bring-order-enterprise-ai-inference-routing/)
- Portkey: $15M Series A led by Elevation Capital with Lightspeed (about Feb 2026). — [Entrepreneur India](https://india.entrepreneur.com/news-and-trends/portkey-raises-usd-15-mn-in-series-a-led-by-elevation/502850)
- Crystil (Austin): $6M seed led by Moonshots Capital for enterprise AI spend tracking tied to outcomes (reported about Dec 8, 2026). — [CFO Dive](https://www.cfodive.com/news/ai-cost-management-startup-crystil-raises-6m/876647/); [Dealroom](https://dealroom.co/news/179967-crystil-raises-6m-seed-to-help-enterprises-track-ai-spending/)
- Weave (SF): $13.5M reported as Series A led by Standard Capital with Y Combinator (Business Insider); Startup Fortune headline calls it seed [CONFLICT on stage]; focus on controlling LLM token spend. — [Startup Fortune](https://startupfortune.com/?p=17195)
- StitcherAI (Seattle): $3M pre-seed, out of stealth 2026. — [GeekWire](https://www.geekwire.com/2026/stitcherai-emerges-from-stealth-with-3m-and-a-different-take-on-the-ai-spending-problem/)
- Concentrate AI: $5M pre-seed (multi-model routing and token cost management), True Ventures and RRE, Jun 12, 2026. TrustedRouter: $1.25M (Axios; URL suggests $125M, amount ambiguous). — [Dealroom](https://dealroom.co/news/134592-concentrate-ai-raises-5m-in-pre-seed-funding/); [Axios](https://axios.com/2026/08/31/exclusive-ai-startup-trustedrouter-raises-125-million)
- Exits, observability layer: ClickHouse acquired Langfuse (announced Jan 16, 2026); Dynatrace completed Arize acquisition (one law-firm source says $915M cash and stock; Dynatrace's release did not repeat it); Cisco/Splunk announced Galileo acquisition Apr 9, 2026, completed by May 22; Elastic to acquire HoneyHive; Helicone acquired (buyer reported inconsistently: Experiential Labs vs Mintlify, Mar 3, 2026, described as maintenance mode) [CONFLICT]. — [Orrick/Langfuse](https://www.orrick.com/en/news/2026/01/open-source-llm-observability-langfuse-acquired-by-clickhouse-inc); [Towards AI roundup](https://pub.towardsai.net/the-llm-observability-land-grab-of-2026-477ac3624389); [Dealroom/Helicone](https://dealroom.co/news/179168-experiential-labs-acquires-llm-observability-startup-helicone/); [HPCwire/Dynatrace-Arize](https://www.hpcwire.com/bigdatawire/this-just-in/dynatrace-completes-acquisition-of-arize-extending-ai-observability-across-full-development-lifecycle/)
- Incumbent feature entry: Kong GA of AI cost management in its AI Gateway (Nov 4, 2026). — [Kong](https://konghq.com/company/press-room/press-release/kong-introduces-ai-cost-management-to-help-enterprises-attribute-and-control-ai-spend)
- Cloud FinOps precedents: ProsperOps $72M (Feb 2023, H.I.G. Growth); CloudZero $32M Series B; Vantage $21M Series A (dates not confirmed). — [TechCrunch ProsperOps](https://techcrunch.com/2023/02/23/cloud-optimization-startup-prosperops-lands-72m-investment/)
- [UNVERIFIED] One aggregator (tamradar.com) claimed Stripe acquired OpenRouter for $7B+ (Nov 2026) and Palo Alto Networks acquired Portkey for about $117M. An HN post mentions "possible OpenRouter acquisition news". Not corroborated by any primary source found; do not state as fact. A Towards AI article lists Portkey among Palo Alto acquisitions, also not confirmed.

### Inferences
- Exit pattern: observability/eval startups sell to data and monitoring platforms (ClickHouse, Dynatrace, Splunk, Elastic). Gateways attract growth capital and may be acquired by security/API incumbents. Small pure-play cost tools have no disclosed large exits yet.
- Strategic buyers appear to value the data/traffic position more than the savings feature itself.

### Gaps
- No disclosed price for Langfuse, Galileo, HoneyHive or Helicone. Funding for Vantage, Finout and Pay-i-type tools was not found in this pass. Amounts for Crystil and Weave rely on secondary coverage.

## 3. Per-token price vs total spend: are bills falling or rising?

### Takeaway
Unit prices fall, total bills rise sharply. Agentic workloads multiply tokens per task, so a pure "we cut your per-token price" savings pitch is eroded by price declines but the governance/attribution need grows.

### Cited Findings
- Gartner: token costs expected to fall about 95% by 2030, while inference costs for agentic workflows rise more than 5x over the next two years; agents use 5-30x more tokens than chatbots (as relayed by secondary coverage). — [HPCwire, Aug 19, 2026](https://hpcwire.com/aiwire/2026/08/19/the-enterprise-ai-cost-reckoning-why-falling-per-token-prices-arent-saving-you)
- Vercel AI Gateway data: average price per token fell 47% while spend rose about 13x (Dec 2025 to Sept 2026). Ramp: enterprise token spend up about 13x Jan 2025 to early 2026; 20.7x since June 2025 (see section 1). — [HPCwire](https://hpcwire.com/aiwire/2026/08/19/the-enterprise-ai-cost-reckoning-why-falling-per-token-prices-arent-saving-you); [Ramp](https://ramp.com/blog/ai-token-spend-launch)
- Hidden costs (RAG, embeddings, retries, context) add 40-60% to raw inference per one analysis; a preprint found that in 32% of model-pair comparisons the lower-priced model had higher total cost. — [HPCwire](https://hpcwire.com/aiwire/2026/08/19/the-enterprise-ai-cost-reckoning-why-falling-per-token-prices-arent-saving-you) (secondary; verify the preprint)
- Other commentary: [Elastic blog "AI bill tripled while token prices fell 75%"](https://www.elastic.co/blog/token-costs-ai-bills); [TechTarget](https://www.techtarget.com/it-strategy/opinion/AI-tokens-got-cheaper-but-the-deployment-bill-didnt); [Computing UK "era of cheap AI is ending"](https://www.computing.co.uk/research/2026/the-era-of-cheap-ai-is-ending). Not read in full; the "$700B subsidy" framing on dev.to is opinion.
- Microsoft reportedly updated internal guidance in Aug 2026 to curb AI token spend (ITPro "tokenmaxxing to valuemaxxing"). — [ITPro](https://www.itpro.com/technology/artificial-intelligence/from-tokenmaxxing-to-valuemaxxing)
- Dev.to budget figures ($1.2M in 2024 to $7M in 2026, inference about 85%) could not be traced to an original source [UNVERIFIED].

### Inferences
- Percent-of-savings revenue is a share of a rising base, but vendor-controlled price cuts and provider caching/batch discounts can erase savings "baselines" and create attribution disputes.
- Savings come mostly from architecture (model tiering, caching, prompt hygiene, workflow design) per Gartner, which favors services-plus-software over pure dashboards.

### Gaps
- No clean independent time series of enterprise per-token price vs spend beyond Vercel/Ramp (both platform-specific).

## 4. Services-led / forward-deployed and savings-share pricing examples

### Takeaway
Savings-share pricing is proven in cloud FinOps (ProsperOps). I found no verified AI-cost startup using forward-deployed engineers with outcome pricing; freelance marketplaces show the demand for fixed-fee audits.

### Cited Findings
- ProsperOps charges a small percentage of savings generated, not of spend, in contrast to spend-based FinOps platforms. — [ProsperOps pricing](https://prosperops.com/pricing). Usage.ai lists a share-of-savings, no-upfront model for cloud commitments; Amnic charges roughly 0.25-1% of monitored cloud spend (percent-of-spend). — [Amnic](https://amnic.com/blogs/ai-cost-optimization-tools-for-startups); [G2 ProsperOps](https://www.g2.com/products/prosperops/pricing)
- Ramp Router is free for the rest of 2026 (inference still billed), launched Aug 19-20, 2026; claims range 30% (Ramp's own AI costs), 40% (CEO claim), and 12% potential savings of monthly AI spend for average business. Router is limited to US teams at launch; 2027 pricing unstated. — [TechCrunch](https://techcrunch.com/2026/08/20/ramp-launches-its-own-ai-model-router-called-router/); [Ramp AI token spend launch](https://ramp.com/blog/ai-token-spend-launch). Company-reported, unverified.
- Gateway vendors tout up to 50% (Bifrost) or 30% average (Auriko) savings: vendor marketing. — [Product Hunt Auriko](https://www.producthunt.com/products/auriko)
- Upwork shows fixed-price "LLM cost audit" gigs claiming 40-70% reductions, evidence of demand for a services wedge but self-reported. — [Upwork example](https://www.upwork.com/services/product/development-it-ai-cost-optimization-that-cuts-your-llm-bill-by-60-2056805657255167888)
- Sacra characterizes Kong's buyer as CIO/security teams wanting caps, audit logs, PII stripping and routing. — [Sacra](https://sacra.com/chat/h/872a1707-06d4-4961-a63d-39cf7c882c96/)
- LiteLLM (open-source core, enterprise tier) reached $25M+ ARR, suggesting open-source-led, usage/seat-based enterprise licensing works. — [AI Weekly](https://aiweekly.co/alerts/litellm-raises-247m-led-by-kleiner-perkins-tops-25m-arr)

### Inferences
- Models in play: (a) SaaS/seat or platform fee, (b) percent of spend (Amnic-style), (c) percent of savings (ProsperOps-style, needs verifiable baseline, which is easier with a routing layer in the request path), (d) free routing as a loss leader for payment/finance products (Ramp), (e) fixed-fee audits or FDE engagements.
- Free bundling by Ramp, Vercel and Kong caps pricing for pure gateway/visibility tools.

### Gaps
- No evidence found of FDE-led AI cost startups, their ACVs, or margins. Pricing for Portkey, Weave, Crystil not found. FinOps Foundation or practitioner data on % of savings contract terms for AI not found.

## 5. Risks: platform risk, commoditization, privacy/security

### Takeaway
Platform and incumbent bundling is the strongest risk (Ramp, Vercel, Kong, OpenRouter, observability acquirers). Proxying objections are addressable (self-hosting, masking) but real.

### Cited Findings
- Bundling/free competition: Ramp Router free through 2026; Vercel AI Gateway; Kong AI cost management GA Nov 2026; a Show HN self-hosted router (Millwright) was motivated by hosted routers from Ramp and Vercel and "possible OpenRouter acquisition"; a commenter on another HN launch argued open source/no markup is the right default for gateways. — [HN item](https://hn.svelte.dev/item/49471407); [TechCrunch Ramp](https://techcrunch.com/2026/08/20/ramp-launches-its-own-ai-model-router-called-router/)
- Gartner says enterprises look to providers themselves to manage costs and embed usage tracking, i.e. provider-native tooling is a substitute. — [Gartner Sept 2026](https://gartner.com/en/newsroom/press-releases/2026-09-16-gartner-forecasts-worldwide-ai-spending-to-grow-49-point-5-percent-in-2026)
- Frontier labs capture 69% of enterprise AI spend, concentrating buyer leverage and platform risk. — [HPCwire/Menlo](https://www.hpcwire.com/aiwire/2026/11/03/menlo-venturest-enterprise-ai-spending-hits-177b-up-5-4x-in-one-year-as-agents-take-over/)
- Technical risks: semantic caching can serve wrong answers; learned routers add cost and can misroute; simple prompt-hygiene fixes (e.g., cache-busting timestamps in system prompts) can beat gateway optimizations. — [daily.dev/SitePoint summary](https://daily.dev/posts/untitled-m9iztiroa); [DEV](https://dev.to/nazar-boyko/llm-gateways-routing-fallbacks-and-semantic-caching-1n2b)
- Privacy mitigations in market: self-hosted gateways (Stacklok), in-gateway PII masking and blocking (Zuplo), pre-call data-protection rules (Pydantic). — [Stacklok](https://docs.stacklok.com/ai-gateway/); [Zuplo](https://zuplo.com/ai-gateway); [Pydantic](https://pydantic.dev/logfire/ai-gateway)
- Consolidation risk for observability standalone vendors: Helicone described as maintenance mode post-deal; Galileo brand did not survive. — [Towards AI](https://pub.towardsai.net/the-llm-observability-land-grab-of-2026-477ac3624389)

### Inferences
- A standalone cost tool is most defensible if it owns a cross-provider, finance-grade system of record (attribution, chargeback, forecasting) or provable savings, which single-provider consoles will not cover.
- Security-sensitive buyers will require self-hosted/VPC or metadata-only (no prompt capture) deployment, which narrows the proxy model.

### Gaps
- No independent evidence found comparing OpenAI/Anthropic native admin/budget controls to third-party tools. No survey data found specifically on enterprise objections to proxying prompts. No Reddit practitioner threads were retrieved; HN evidence is thin.
