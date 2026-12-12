# Tokenscope startup playbook (working name)

Answers to the 30 startup prompts, applied to one idea: **a human-applied service plus software that finds where a company's AI tokens are wasted, fixes it with approval, and proves the saving.**

Facts about competitors and market come from `reports/AI token cost startups landscape.md`. Numbers marked *assumption* are placeholders. Replace them with what your first 10 calls teach you. Nothing here is a promise of results.

**Check before you commit to the name:** "Tokenscope" is a working name. Check trademarks and domains. A product called TokenWise already exists on Product Hunt.

---

## 1. Idea and validation

1. **Five reasons it could fail:** providers build it (Claude Code `/usage` already recommends fixes); falling token prices shrink the savings pool; trust and security reviews slow sales; free open-source tools (CodeBurn, ccusage) do part of it; funded rivals (PointFive, LiteLLM, Crystil) are moving the same way.
2. **Top 10 problems, by willingness to pay** (hypotheses to test): bills overrun budget; no per-team chargeback; coding-agent spend spikes; no cross-vendor view of seat plans; wrong model for the task; missing prompt caching; context bloat; agent loops and retries; can't prove ROI per task; unclear what data is sent where.
3. **Two-week test:** see `plan.json`. Pass only if all four hold: 10+ calls, 5+ teams share data, 3+ signed paid pilots or letters of intent, 20%+ waste found in 3+ teams.
4. **Ten interview questions:**
   1. Walk me through the last time your AI bill surprised you.
   2. Who owns that bill, and what do they look at each month?
   3. Which AI tools and providers do you pay for right now?
   4. How do you know which team or person drives the spend?
   5. What have you tried to bring it down, and what happened?
   6. How much time did that attempt take?
   7. When did a cost problem last slow or block a project?
   8. How would you decide whether to share usage data with an outside tool?
   9. What do you pay today for anything that touches this, and who approved it?
   10. If this were solved tomorrow, what would change for you?
5. **Market size (India, bottom-up, assumptions):** 15,000 companies spending $5k+/month × $120k/year = $1.8B spend; 20% recoverable = $360M; 15% fee = $54M ceiling; 5% share ≈ $2.7M/year. Global is the real market.
6. **Alternatives:** provider dashboards and `/usage` (one user, one vendor); Ramp (needs Enterprise plans); gateways (LiteLLM, Portkey, OpenRouter: show and cap spend); observability (Langfuse, LangSmith, Datadog: per-run tracing); FinOps tools (Vantage, CloudZero, Finout); closest rivals (PointFive, Crystil, Revenium, Ascerta); open source (CodeBurn, ccusage: one machine, nobody applying fixes).

## 2. Product and MVP

7. **Smallest MVP in 30 days (built already, see `startup/mvp/`)**
   - **Must have:** read Claude Code logs and CSV exports; cost per user, task, model and day; six waste detectors with a suggested fix; HTML report; metadata only by default; every fix marked "needs human approval".
   - **Nice to have:** importers for Cursor and OpenAI exports; baseline-and-savings tracker; hosted team dashboard; Slack alerts; budgets.
8. **User stories**
   - As an engineering manager, I want cost per person and per task, so that I can see who and what drives the bill.
   - As a CTO, I want a ranked list of waste with a suggested fix, so that I can approve the biggest savings first.
   - As a security lead, I want proof that no prompt text leaves our machines, so that I can approve a pilot quickly.
   - As a finance lead, I want spend grouped by team, so that I can do chargeback.
   - As a developer, I want to see my own sessions' waste, so that I can fix habits without being blamed.
9. **User journey and drop-off risks**
   1. Sees outreach → *risk: ignores a cold message.*
   2. Free audit call → *risk: no time.*
   3. Exports data → *risk: security says no. Mitigation: metadata only, read-only.*
   4. Receives audit report → *risk: waste looks small or numbers distrusted.*
   5. Pilot offer → *risk: no budget or "we'll do it ourselves".*
   6. Fixes applied and measured → *risk: can't prove the saving. Mitigation: baseline first.*
   7. Retainer or savings share → *risk: value fades once fixed. Mitigation: monthly review and new tools to cover.*
10. **RICE (judgment, 10 pilot teams)**

    | Feature | Reach | Impact | Confidence | Effort | Score |
    |---|---|---|---|---|---|
    | Per-user/task report from logs and CSV | 10 | 2 | 90% | 1 | 18.0 |
    | Waste findings with fix suggestions | 10 | 3 | 70% | 2 | 10.5 |
    | Importers (Cursor, OpenAI, Anthropic admin) | 8 | 2 | 70% | 2 | 5.6 |
    | Baseline and savings tracker | 6 | 3 | 60% | 2 | 5.4 |
    | Approval workflow | 5 | 1 | 70% | 1 | 3.5 |
    | Hosted team dashboard | 10 | 1 | 50% | 4 | 1.25 |

    The top three: the report, the findings, the importers. Build those. Wait on the dashboard until customers ask.
11. **Product-market-fit survey (send after the pilot)**
    1. How would you feel if you could no longer use this? (Very disappointed / Somewhat / Not disappointed)
    2. What is the main benefit you got?
    3. What would you use instead if this didn't exist?
    4. What is missing that would make it much more useful?
    5. Did the savings estimate match what you measured? (Yes / Roughly / No)
    6. Would you recommend it to a peer? Who?
12. **Onboarding fixes (the CLI-to-report flow)**
    1. One command with no setup: `tokenscope report`, with a `demo` command to see a sample first.
    2. Print the headline number (spend and waste flagged) before any detail.
    3. Show exactly which files are read and confirm no prompt text is read.
    4. End the report with the single biggest fix and how to apply it.
    5. Offer an export that the user can send to a teammate, with names optional.

## 3. Marketing and growth

13. **One-line value propositions (pick one after calls)**
    1. We find where your AI tokens are wasted and fix it, with proof.
    2. See who and what drives your AI bill, then cut it.
    3. Your AI bill, explained, then reduced.
    4. A person who fixes your AI spend and shows the receipts.
    5. Stop paying for tokens your team never needed.
14. **30-day LinkedIn plan (one post a day, hooks)**
    1. Why your AI bill grew 5x this year · 2. What a prompt cache miss costs · 3. The same task, 30x the tokens · 4. Three habits that burn tokens in coding agents · 5. I audited my own AI spend · 6. Who owns your AI bill? · 7. Week 1 lessons · 8. Opus for a 200-token reply? · 9. What "cost per task" means · 10. The 100k-token context trap · 11. Why metadata is enough · 12. Seat plans have no dashboard · 13. A free audit, what you get · 14. Week 2 lessons · 15. How we measure a saving · 16. Model routing: when it works · 17. Agent loops: spot them early · 18. A teardown (anonymised) · 19. What not to optimise · 20. FinOps for AI explained · 21. Why prices fall but bills rise · 22. Ask: what is your biggest AI cost? · 23. A fix that saved the most · 24. What I got wrong · 25. Week 3 lessons · 26. Tool search vs tool bloat · 27. Cheap vs smart model: a test · 28. How to read a usage report · 29. What a pilot looks like · 30. 30 days in, what is next.
15. **Ten low-budget growth experiments** (cost / effort)
    1. Free audit offer in 3 engineering communities (free / low) · 2. Publish the open-source report tool (free / medium) · 3. "Where tokens go" teardown post series (free / medium) · 4. Comment helpfully on posts about AI bills (free / low) · 5. Partner with a dev-tools newsletter for one mention ($0–200 / low) · 6. Short screen-recording demo clips (free / low) · 7. Co-host a talk with a FinOps community (free / medium) · 8. Cold outreach to 40 named leads (free / medium) · 9. Ask each pilot for 2 intros (free / low) · 10. A free "AI spend checklist" download (free / low).
16. **Launch announcement**
    - **LinkedIn:** "I'm testing a simple idea: most teams can't see who or what drives their AI bill. I'm offering 10 free, read-only audits (metadata only, never your prompts). If your team spends $2k+/month on Claude, ChatGPT, Cursor or Copilot, message me."
    - **X:** "10 free AI-spend audits. Read-only, metadata only. I'll show who and what drives your bill and what to fix. Teams spending $2k+/mo: DM me."
    - **Email:** "Subject: Free AI spend audit for [Company]. Hi [Name], I'm running 10 free audits of AI tool spend: who uses what, what it costs, and where tokens are wasted. We only read usage metadata, never prompts. Interested?"
17. **Referral programme:** a pilot team that introduces another paying team gets one month free on its retainer; the new team gets its audit first. Keep it simple and written down.
18. **15 search keywords:** AI cost optimization; LLM cost tracking; reduce Claude API cost; Claude Code token usage; Cursor spend per user; AI FinOps; token cost per user; prompt caching savings; LLM cost per task; AI spend management; reduce OpenAI bill; AI budget overrun; coding agent cost; LLM gateway cost control; chargeback for AI usage.

## 4. Sales and customers

19. **Four-step cold email sequence (each under 80 words)**
    1. *Subject: your team's AI bill.* "Hi [Name], teams of your size often can't say who or what drives their AI spend. I'm offering a free, read-only audit (metadata only, never prompts). Would a 20-minute call this week be useful?"
    2. *(3 days later)* "Following up. Here's what the audit shows: spend per person and task, plus the top waste with a fix. Happy to send a sample report first."
    3. *(4 days later)* "One example: a premium model used for short replies, or a cache that never hits, can be a large share of a bill. Want me to check yours?"
    4. *(5 days later)* "Last note from me. If AI cost isn't a priority now, no problem. If it is, reply 'audit' and I'll send the steps."
20. **Discovery call script (8 questions):** Who owns the AI bill? What did you spend last month, roughly? Which tools and vendors? How do you attribute it today? What happened the last time it surprised you? What have you tried? What would fixing it be worth? What would have to be true for you to share usage data?
21. **Objection replies**
    - *Too expensive:* "Fair. The audit is free, and a pilot is priced as a share of savings we measure, so you only pay if it works."
    - *Not now:* "Understood. Spend tends to grow. Can I send the report format so you can see it when it matters, and check back next quarter?"
    - *We use [competitor]:* "Good, then you have data. Those tools show the spend. We apply and measure the fixes. Can I check what yours doesn't tell you?"
22. **One-page sales deck outline:** the problem in one number; what we do; how it works (read-only, metadata only); a sample finding; how a pilot runs; price (flat or savings share); data handling; next step (send your export).
23. **Onboarding emails:** (1) welcome and what to export; (2) your first report and the top finding; (3) the fix we recommend and how approval works; (4) results versus baseline after 2 weeks; (5) monthly review invite.
24. **Churn analysis:** needs real customer reasons, so there is nothing to analyse yet. Track from day 1: reason for each no and each cancellation, one word each. Common ones to watch: value faded after the fix, free alternatives, security concerns, budget cuts.

## 5. Fundraising and finance

25. **10-slide pitch outline:** see `startup/deck/Tokenscope_pitch_deck.pptx`.
26. **Two-minute founder pitch**
    > Companies now spend real money on Claude, ChatGPT, Cursor and Copilot, and most can't say who or what drives the bill. Existing tools show the spend; very few fix it, and none that I found fix it across vendors with a person applying and proving each change. We start as a services-led audit: read-only, metadata only, never prompts. We find the waste, apply fixes with approval, and measure the saving. I'm running a two-week test with 10 teams. Traction so far: [fill in after the sprint]. I'm looking for [intros to engineering leaders / a small pre-seed cheque] to run the first paid pilots.
27. **12-month forecast: template, all figures *assumptions* to replace**

    | Quarter | Pilots | Price | Revenue (assumption) |
    |---|---|---|---|
    | Q1 | 3 | $500 flat | $1,500 |
    | Q2 | 6 | $500 + share | $6,000 |
    | Q3 | 8 retainers | $1,000/mo | $24,000 |
    | Q4 | 15 retainers | $1,000/mo | $45,000 |

    Costs: your time plus tools (assumption: $200–500/month). Replace with real prices after the pilot.
28. **Burn and runway:** needs your real figures. Formula: runway (months) = cash ÷ monthly burn; burn = costs − revenue. Three ways to extend it: sell pilots before building more; keep delivery services-led so costs stay low; take a savings-share contract with a minimum fee.
29. **Cold email to an angel**
    > Subject: Quick note on AI spend (pre-seed). Hi [Name], I saw your investments in [dev tools / FinOps]. I'm testing a services-led way to cut AI tool spend for engineering teams (read-only, measured savings). After a two-week test, [N] teams shared data and [N] signed pilots. May I send a one-page summary?
30. **15 hardest investor questions, with honest answers**
    1. *Why won't Anthropic or OpenAI build this?* They may for one vendor. Customers use several, and a neutral layer is what a single provider won't build for rivals.
    2. *Token prices are falling.* Unit price falls; total spend rises. We sell governance and measured fixes, not price.
    3. *Why you?* [Fill in your real edge. Be specific.]
    4. *Who else does this?* PointFive, Crystil, Revenium, Ascerta, LiteLLM, CodeBurn. None that I found fix it across vendors with human delivery and savings-share pricing; my search was light.
    5. *Is services a business?* It's the way to learn fast; we productise the three repeated fixes.
    6. *How do you prove savings?* A baseline before, a measurement after, evidence kept.
    7. *Will customers share data?* Metadata only, read-only. We test this first on the calls.
    8. *Market size?* No independent source sizes this category. Bottom-up: see section 5.
    9. *Why now?* Enterprise AI spend and agent token use are growing fast; budgets overrun.
    10. *Moat?* A library of verified fixes and savings data across vendors and customers.
    11. *What if free tools improve?* They show one machine's data. The company-wide view and applied fixes remain.
    12. *Unit economics?* [Fill in after pilots: hours per audit, price, margin.]
    13. *What do you need money for?* [Fill in: first hires or tooling, with milestones.]
    14. *What would make you stop?* Fewer than 3 paid pilots after the sprint.
    15. *What have you learned?* [Fill in after the sprint, with real quotes.]
