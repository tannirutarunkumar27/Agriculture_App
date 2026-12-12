# Provider-native usage/cost tooling and community projects (as of 2026-12-12)

Research limits: this session could only reach some hosts. platform.claude.com, code.claude.com, github.com and WebSearch worked. docs.anthropic.com, platform.openai.com, developers.openai.com, cookbook.openai.com, help.openai.com, blog.google, github.blog and docs.cloud.google.com did not resolve. OpenAI, Google and GitHub findings therefore come from search-result summaries, not full page reads. They are marked (search-snippet) or (unverified) where relevant.

## Anthropic: Admin/analytics APIs, Console, Claude Code telemetry, spend controls

### Takeaway
Anthropic offers fairly deep native attribution. The new Usage and Cost Analytics API (beta) groups by user/service-account "actor", API key, workspace, model, service tier, speed, geo and more. Claude Code OpenTelemetry gives per-request events with cost and tokens. Native tooling stops at the request or session level: it does not tie spend to tasks, repos, tickets or waste. Real-time per-user spend caps for API (non-seat) orgs are mostly workspace-level or via a self-hosted gateway.

### Cited Findings
- The Usage and Cost Analytics API is in beta (header `anthropic-beta: analytics-usage-cost-2026-08-24`). Endpoints are `GET /v1/organizations/analytics/usage` (tokens, requests) and `/analytics/cost` (USD). It serves both Claude Console and Claude Enterprise orgs. — [Usage and Cost Analytics API](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api)
- Dimensions include model, workspace, API key, service_tier, context_window, inference_geo, speed, cost_type, token_type and `actor`. Up to 5 `group_by` dimensions per request. Time buckets can be daily, hourly or per-minute. Lookback is 365 days and a request spans at most 31 days. — [same](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api)
- `actor` is a user, a service account, a federated cloud identity, or the API key itself when no identity is behind the request. Personal and service-account keys report as the linked identity. Legacy workspace keys report as the key. Claude Code sign-ins attribute to the member. — [same](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api)
- Freshness: data typically refreshes within 4 hours and can take up to 24 hours. Values can change later. — [same](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api)
- The new API counts usage the legacy endpoints omit, such as Cowork, text chats in Claude and Claude Code in the terminal (Enterprise). Parent-organization reporting works across child orgs via a `read:analytics` key. — [same](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api)
- Legacy Usage and Cost API (`/v1/organizations/usage_report/messages`, `/cost_report`) is labelled legacy. Usage can be filtered or grouped by API key, workspace, model, service tier, context window, geo and speed, at 1m/1h/1d buckets. Usage appears in about 30 minutes. Cost is daily only (1d) and grouped by workspace_id or description. Priority Tier costs are not in the cost endpoint. Playground usage has `api_key_id` null. Not available to Enterprise orgs. — [Usage and Cost API (legacy)](https://platform.claude.com/docs/en/manage-claude/usage-cost-api)
- The Admin API is not available on the claude.ai Team plan, and an individual Console account cannot create an Admin key. — [Usage and Cost API](https://platform.claude.com/docs/en/manage-claude/usage-cost-api)
- Anthropic lists partner integrations for cost/usage: CloudZero, Datadog, Grafana Cloud, Harness, Honeycomb, Tempo (attribution to Jira work items), Vantage. — [Usage and Cost API](https://platform.claude.com/docs/en/manage-claude/usage-cost-api)
- Claude Code Analytics API (`/v1/organizations/usage_report/claude_code`) is free and gives daily, per-actor (user email or API key name) records: sessions, lines added/removed, commits, PRs, tool accept/reject, plus per-model tokens (input/output/cache read/cache creation) and estimated cost in cents. Data lags up to 1 hour. It covers only Claude API usage authenticated to a Console org. Subscription (Pro/Max/Team/Enterprise) sign-ins are not returned. Bedrock, Vertex and Foundry are not covered. — [Claude Code Analytics API](https://platform.claude.com/docs/en/manage-claude/claude-code-analytics-api)
- Claude Code OpenTelemetry exports metrics (`claude_code.cost.usage`, `token.usage`, `session.count`, `lines_of_code.count`, `active_time.total`, etc.). Cost metric attributes include model, query_source (main/subagent/auxiliary), speed, effort, and agent/skill/plugin/MCP names (redacted to "custom"/"third-party" unless `OTEL_LOG_TOOL_DETAILS=1`). Standard attributes include session.id, user.account_uuid, organization.id, user.email. — [Claude Code monitoring](https://code.claude.com/docs/en/monitoring-usage)
- OTel events give per-request detail (`api_request` with model, cost_usd, token counts, request_id, duration; `api_error`; `api_refusal`; `tool_result`; `user_prompt`). Events carry `prompt.id` linking all events from one prompt. Raw API bodies can be logged only by explicit opt-in. — [Claude Code monitoring](https://code.claude.com/docs/en/monitoring-usage)
- Claude Code docs call OTel "the only option that streams per-user token and cost metrics into your own observability stack in near real time". It works on every setup, including Bedrock, Vertex and Foundry. — [Manage costs](https://code.claude.com/docs/en/costs)
- Cost figures are computed locally at list price. Admins can set a `modelPricing` managed setting to show contracted rates (Claude Code v2.1.242+). The figures remain estimates. — [Manage costs](https://code.claude.com/docs/en/costs)
- Teams/Enterprise (seat plans): the spend report in org analytics shows estimated spend per user and per model (CSV export, updated daily). It covers usage-credit spend only, because "usage inside the seat allowance isn't metered in dollars". Spend limits can be set at org, group or member level. The Enterprise Analytics API gives per-user usage and cost. Teams uses the CSV only. — [Manage costs](https://code.claude.com/docs/en/costs)
- Console (API) orgs: workspace spend limits; a Console dashboard shows spend and lines accepted per member. Claude Code auto-creates a "Claude Code" workspace. Rate-limit (TPM/RPM) guidance is per team size. — [Manage costs](https://code.claude.com/docs/en/costs)
- Cloud providers (Bedrock/Vertex/Foundry): Anthropic analytics do not cover this usage. Per-user attribution needs OTel, a self-hosted "Claude apps gateway" (per-user spend limits) or an LLM gateway such as LiteLLM. — [Manage costs](https://code.claude.com/docs/en/costs)
- Usage-credit spend limits on Teams/Enterprise can be set per org, group or individual. — [Manage costs](https://code.claude.com/docs/en/costs)

### Inferences
- Anthropic attributes spend to user, key, workspace and model. It does not attribute to task, repo, PR, team (beyond RBAC group dimension, name only), or business unit. Customers must join Anthropic data with their own metadata. Only OTel `prompt.id` and `session.id` get close to per-task.
- Seat-plan usage is not metered in dollars. Anyone on Pro/Max/Team seats is invisible to dollar-based FinOps outside OTel or the dashboards.
- Anthropic is moving from a "legacy" fragmented set of APIs to one API with finer attribution. That signals investment and platform-risk for thin dashboards over Admin API data.

### Gaps
- Exact Console UI features (budgets/alerts) were not read directly; only the docs pages above.
- Plan availability and rate limits of the new beta API were not fully read (only the first part of a ~72 KB page).

## Anthropic: native waste and optimization advice

### Takeaway
Anthropic is already shipping first-party optimization advice inside Claude Code (`/usage` recommendations with a one-key fix, `/insights`, prompt-cache stats) and Console prompt-cache-miss diagnostics. This is the clearest platform-risk signal for "token waste recommendation" startups, but it works on local session history and is single-user, not fleet-wide.

### Cited Findings
- `/usage` on Pro/Max/Ultra/Team/Enterprise shows attribution of recent usage to skills, subagents, plugins and individual MCP servers, and "Recommendations" rows (for example "Trim ~/code/api/CLAUDE.md · 49k tokens per request", "Switch from max to high effort · /effort high", "Compact before you step away"). Each row shows its share of recent usage, with a minimum of 10%. — [Manage costs](https://code.claude.com/docs/en/costs)
- Pressing `f` in `/usage` makes Claude Code apply some recommendations (v2.1.305+). A "Loops" section lists the heaviest `/loop`/scheduled tasks by tokens. Figures are computed from local session history on one machine and exclude other devices and claude.ai. — [Manage costs](https://code.claude.com/docs/en/costs)
- The `/usage` Session block includes a `Prompt cache (main)` line: cache hit share, misses, likely cause for the last miss, expected rebuilds, warm/cold status (v2.1.251+; likely-cause text v2.1.260+). — [Manage costs](https://code.claude.com/docs/en/costs)
- `/insights` analyzes up to 200 recent local sessions and writes an HTML report on friction points and suggestions. — [Manage costs](https://code.claude.com/docs/en/costs)
- The docs say the `/usage` breakdown "recommends a change for behaviors behind 10% or more of your recent usage", including long context and cache misses. — [Manage costs](https://code.claude.com/docs/en/costs)
- Per search-result summaries, an Anthropic September 2026 blog post ("Reducing cost and improving performance with Claude Platform") says the Console offers prompt cache diagnostics that compare consecutive requests and show where the prefix diverged. The guidance is also bundled in the `claude-api` skill. (search-snippet; page not fetched) — [Anthropic blog](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform)

### Inferences
- First-party tools already cover common waste classes (bloated CLAUDE.md, unused MCP servers, cache misses, wrong effort/model, loops) for individual Claude Code users. A startup would need cross-provider coverage, fleet-level aggregation, savings validation and governance to differentiate.

### Gaps
- Whether the Console has a general (non-cache) "cost insights" feature: not confirmed.
- Did not verify the Anthropic blog post text directly.

## OpenAI: Usage and Costs API, project/key reporting, ChatGPT/Codex enterprise analytics

### Takeaway
OpenAI has a mature organization Usage and Costs API with project, user and API-key grouping, plus a Codex analytics dashboard/API with per-user credits for enterprise workspaces. Details here are from search summaries because OpenAI hosts were unreachable.

### Cited Findings
- Usage endpoints (`/organization/usage/...`) document `group_by` values including project_id, user_id, api_key_id, model. The costs endpoint (`/organization/costs`) documents project_id, user_id, line_item, and (per the current reference) api_key_id and api_source. (search-snippet; sources inconsistent) — [OpenAI usage reference (search result)](https://developers.openai.com/api/reference/resources/organization/subresources/usage/methods/get_completions), [costs reference](https://developers.openai.com/api/reference/resources/organization/subresources/audit_logs/methods/get_costs)
- `group_by=batch` is documented as a usage grouping. I found no evidence of a `service_tier` grouping. (search-snippet) — [OpenAI usage reference](https://developers.openai.com/api/reference/resources/organization/subresources/usage/methods/get_completions)
- Community reports: the Costs `project_ids` filter returning wrong results; a request for `api_key_name` because only key IDs are returned (customers need a lookup table); a 404 report. (user reports, unverified by OpenAI) — [project_ids filter](https://community.openai.com/t/cost-api-project-ids-filter-not-working/1387697), [api key name request](https://community.openai.com/t/feature-request-include-api-key-name-or-group-by-api-key-name-in-the-usage-costs-api-responses/1385288)
- OpenAI publishes a cookbook on using the Usage and Cost APIs to monitor usage. — [OpenAI cookbook](https://cookbook.openai.com/examples/completions_usage_api)
- Codex analytics dashboard (workspace admins/analytics viewers) shows per-user daily threads, turns and credits, with an Analytics API for programmatic aggregate reporting and optional per-user breakdowns. The Compliance API gives audit exports retained up to 30 days and does not include API-key-authenticated Codex usage. (search-snippet) — [Codex governance](https://developers.openai.com/codex/enterprise/governance)
- ChatGPT Enterprise has workspace/user analytics and spend controls pages. (existence only; contents not read) — [user analytics](https://help-lb.openai.com/en/articles/10875114-user-analytics-for-chatgpt-enterprise-and-edu), [spend controls](https://www.openai.com/index/chatgpt-enterprise-spend-controls)

### Inferences
- OpenAI per-key/per-project/per-user API reporting is roughly equivalent to Anthropic's. Gaps are likely the same: no per-task or per-feature attribution, key names, or waste analysis.

### Gaps
- Exact bucket widths, retention, admin-key requirement, budget/alert features, and ChatGPT Enterprise credit mechanics were not verified (OpenAI hosts blocked).
- No evidence found either way on OpenAI native token-waste recommendations; not specifically searched beyond the above.

## Google: Gemini API, Vertex AI, Gemini Enterprise

### Takeaway
Google's attribution is coarse on the Gemini Developer API (per project) and workable on Vertex AI only via labels plus detailed billing export to BigQuery, which requires app-side effort. Google has also released an AI cost summary agent and AI Studio spend caps. Mostly search-snippet evidence.

### Cited Findings
- Per forum replies, Cloud Billing aggregates Gemini Developer API usage at project level, and request labels are not exported to billing on the Developer API. These are community/Google-rep forum posts, not official docs. — [Google AI forum: unique id cost](https://discuss.ai.google.dev/t/can-i-send-some-unique-id-and-sort-costs-by-it-on-google-cloud/133215), [per-user cost attribution thread](https://discuss.ai.google.dev/t/per-user-cost-attribution-with-the-gemini-developer-api-s-interactions-api/195120)
- Google blog (via search snippet): AI Studio billing dashboard has a daily cost breakdown graph with per-project and per-model filtering, and project owners can set monthly spend caps in AI Studio. — [Google blog](https://blog.google/innovation-and-ai/technology/developers-tools/more-control-over-gemini-api-costs/)
- Vertex AI: request-body labels reach Cloud Billing and inference logs, but only for PayGo (Provisioned Throughput ignores them). Header labels do not reach billing. — [Vertex custom metadata labels](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/multimodal/add-labels-to-api-calls)
- Vertex AI request-response logging can write to BigQuery. A community thread describes labels plus detailed usage cost export to BigQuery for per-user breakdown, which requires each caller to pass labels. — [request-response logging](https://cloud.google.com/vertex-ai/generative-ai/docs/multimodal/request-response-logging), [forum thread](https://discuss.google.dev/t/how-to-track-user-wise-llm-usage-in-vertex-ai/242658)
- Google Cloud documents an "AI Cost Summary Agent" for analyzing AI spend; an example prompt is "Break down my total spend by API Key". Whether it truly supports per-key breakdown is conflicting with forum replies and unverified. (search-snippet) — [AI Cost Summary Agent](https://docs.cloud.google.com/billing/docs/how-to/gemini/ai-cost-summary)

### Inferences
- Google offers the weakest turnkey per-user/per-key visibility of the three; BigQuery export provides the data but customers build the analytics. Gap for third-party tools is largest here, though Google's AI cost agent shows intent to close it.

### Gaps
- Gemini Enterprise analytics: nothing found. Gemini CLI/Code Assist admin analytics not researched.
- AI Cost Summary Agent availability (preview vs GA) not verified.

## Seat-based coding tools: Cursor, GitHub Copilot, Claude Code

### Takeaway
Cursor exposes per-user spend and per-request usage events via an Admin API. GitHub Copilot moved to usage-based billing on 1 June 2026 with credits. Claude Code seat plans meter usage by allowance, not dollars. Vendors give per-user visibility but each in its own silo and units.

### Cited Findings
- Cursor Admin API (search-snippet): `POST /teams/spend` per-member spend for the billing cycle; `POST /teams/filtered-usage-events` per-event data with user, model, token usage and chargedCents; `POST /teams/daily-usage-data` per-user daily activity (max 30 days per call). Data aggregated hourly; polling guidance is at most hourly. — [Cursor Admin API](https://cursor.com/docs/account/teams/admin-api), [forum](https://forum.cursor.com/t/how-to-get-cost-and-usage-data-using-cursor-api/172967)
- Cursor Analytics API is Enterprise-only with per-user endpoints. I found no spend fields in it. Per-user hard spend limits on Teams were deprecated on 5 Dec 2025 and replaced by spend alerts. (search-snippet) — [Cursor analytics API](https://cursor.com/docs/account/teams/analytics-api)
- GitHub Copilot: as of 1 June 2026, request-based billing was replaced by usage-based billing with monthly GitHub AI Credits, where cost depends on model and tokens. Usage reports can identify high-usage users. (search-snippet) — [GitHub blog](https://github.blog/news-insights/enterprise-news/github-copilot-is-moving-to-usage-based-billing/), [Copilot billing docs](https://docs.github.com/en/copilot/reference/copilot-billing/request-based-billing-legacy)
- Claude Code seat usage draws on a per-seat allowance (5-hour and weekly windows) shared with chat and Cowork. Admin dashboard shows daily active users, sessions and contribution metrics. — [Manage costs](https://code.claude.com/docs/en/costs)

### Inferences
- Each seat vendor has per-user data but incompatible units (cents, credits, allowance windows). A cross-vendor normalization layer is a plausible third-party opportunity, and the vendors' billing model changes (Copilot, Cursor) show the data model is unstable.

### Gaps
- Copilot usage metrics API fields and per-user budget controls not verified. Cursor official pages were not read directly.

## Open-source and community projects

### Takeaway
Local-log analyzers are popular and already cross-tool. ccusage (about 19.8k stars) supports 20 agent CLIs, and CodeBurn (about 12.1k stars) goes further by flagging waste with `optimize`. Both are single-developer and local; neither is a fleet or governance product.

### Cited Findings
- ccusage: 19.8k stars, 973 forks, MIT, 3,523 commits. It "analyzes coding (agent) CLI token usage and costs from local data" with daily/weekly/monthly/session reports, via `npx ccusage@latest`. It lists 20 supported tools (Claude Code, Codex, OpenCode, Amp, Droid, Cline, Goose, GitHub Copilot CLI, Gemini CLI, Antigravity and others). Page did not show last commit date or release. — [ccusage on GitHub](https://github.com/ccusage/ccusage) (fetched via ryoppippi/ccusage, which redirects)
- CodeBurn (getagentseal/codeburn): 12.1k stars, 939 forks, MIT, 2,773 commits. Local tool reading session files, breaking spend down by model, project, branch and task, with terminal/web/desktop/menu bar/VS Code UIs and an MCP server. Page says 37 tools in About and 42 in body. Last-commit date not shown. — [CodeBurn on GitHub](https://github.com/getagentseal/codeburn)
- CodeBurn `optimize` flags files re-read each turn, MCP servers installed but never called, and CLAUDE.md long enough to bloat every request. Each finding has a grade, fix and estimated saving. `--apply` makes changes, with undo and a report command that checks whether savings materialized. — [CodeBurn on GitHub](https://github.com/getagentseal/codeburn)
- Other tools surfaced (stars not verified): tokenmaxxing (builds on ccusage; leaderboard), Vibe Coding Tracker (`vct`, Rust), tokenusage (`tu`, Rust), AI Usage Tracker (wraps ccusage), Codex Usage Tracker (early alpha). — [AlternativeTo ccusage alternatives](https://alternativeto.net/software/ccusage/), [vibe_coding_tracker](https://docs.rs/crate/vibe_coding_tracker/0.5.8), [tokenusage](https://docs.rs/crate/tokenusage/1.4.0), [codex-usage-tracker](https://pypi.org/project/codex-usage-tracker/)
- LiteLLM is cited by Anthropic's docs as an open-source gateway that tracks spend by key (not audited by Anthropic). — [Manage costs](https://code.claude.com/docs/en/costs)

### Inferences
- Large star counts show strong developer demand for free, local cost visibility. The monetizable gap is likely team-level aggregation, normalization to real billing, governance, and validated savings, not single-user reporting. CodeBurn already occupies waste recommendation on the open-source side.

### Gaps
- Stars/activity for Claude-Code-Usage-Monitor (404 on guessed URL), tokenmaxxing, vct, tokenusage not verified.
- Last-commit dates for ccusage and CodeBurn not shown on fetched pages.
- LiteLLM, Langfuse and other gateways/observability stars not researched (likely covered by another researcher).
