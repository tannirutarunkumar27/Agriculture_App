window.PLAN = {
 "name": "Tokenscope 14-day validation sprint",
 "hypothesis": "Engineering teams of 20-200 people on seat plans (Claude, ChatGPT, Cursor, Copilot) overspend on AI, can't see who or what drives it, and will pay for a human-applied, measured fix.",
 "pass_rule": "PASS only if ALL four hold by day 14: 10+ calls held, 5+ teams shared usage data, 3+ signed a paid pilot or written letter of intent, and 20%+ waste found in 3+ teams. Any miss = fail: pivot or stop.",
 "targets": {
  "outreach_sent": 40,
  "calls_done": 10,
  "data_shared": 5,
  "audits_done": 5,
  "pilots_signed": 3
 },
 "metric_labels": {
  "outreach_sent": "Outreach sent",
  "replies": "Replies",
  "calls_done": "Calls held",
  "data_shared": "Teams that shared data",
  "audits_done": "Audits delivered",
  "pilots_asked": "Pilots asked",
  "pilots_signed": "Pilots / LOIs signed",
  "study_minutes": "Study minutes"
 },
 "days": [
  {
   "day": 1,
   "title": "Scope the customer and run the tool on yourself",
   "goal": "Write one sentence on who you sell to, and see your own AI spend in Tokenscope.",
   "tasks": [
    "Write the hypothesis in one paragraph: who, what pain, what you fix, how you charge.",
    "Run: python3 startup/mvp/tokenscope.py report --out my_report.html on your own machine.",
    "List what each vendor reports (Claude, OpenAI, Cursor, Copilot): per user? per task? which units?"
   ],
   "study": [
    {
     "t": "Claude Code: manage costs",
     "u": "https://code.claude.com/docs/en/costs",
     "why": "How cost is shown and where waste comes from."
    },
    {
     "t": "Claude Code: monitoring usage (OpenTelemetry)",
     "u": "https://code.claude.com/docs/en/monitoring-usage",
     "why": "The per-user data you can collect without a proxy."
    },
    {
     "t": "ccusage (open source usage tracker)",
     "u": "https://github.com/ryoppippi/ccusage",
     "why": "What free tools already do, so you don't rebuild it."
    }
   ],
   "research": "What exactly can a company see today about who uses which AI tool, and where does visibility stop?",
   "deliverable": "Your own first Tokenscope report + a one-paragraph hypothesis.",
   "metrics": [
    "study_minutes"
   ]
  },
  {
   "day": 2,
   "title": "Competitor deep dive",
   "goal": "Know exactly what PointFive, Crystil, Revenium, Ascerta, LiteLLM and CodeBurn do, and where they stop.",
   "tasks": [
    "Open the research report in this repo: reports/AI token cost startups landscape.md.",
    "Fill a table: company, who they sell to, price, what they fix, what they leave undone.",
    "Find 1 customer complaint or review for each (Reddit, Hacker News, G2, LinkedIn)."
   ],
   "study": [
    {
     "t": "Datadog: AI cost docs",
     "u": "https://docs.datadoghq.com/cloud_cost_management/ai_costs/",
     "why": "How an incumbent presents AI cost."
    },
    {
     "t": "LiteLLM enterprise docs",
     "u": "https://docs.litellm.ai/docs/enterprise",
     "why": "Budgets per key/team and how it is sold."
    },
    {
     "t": "Search: PointFive DeepWaste AI cost",
     "u": "https://www.google.com/search?q=PointFive+AI+cost+waste+remediation",
     "why": "The closest funded competitor."
    },
    {
     "t": "Search: Crystil AI spend seed",
     "u": "https://www.google.com/search?q=Crystil+AI+spend+context+trimming",
     "why": "Newest seed-stage rival."
    }
   ],
   "research": "What does nobody on your table do? Write it as one sentence: that is your wedge.",
   "deliverable": "Competitor table (8+ rows) and a one-sentence wedge.",
   "metrics": [
    "study_minutes"
   ]
  },
  {
   "day": 3,
   "title": "Build the prospect list and sharpen the questions",
   "goal": "40 real people to contact and 10 questions that don't lead the answer.",
   "tasks": [
    "List 40 people: engineering managers, CTOs, platform leads at teams of 20-200 engineers using Cursor/Claude Code/Copilot.",
    "Finalise the 10 interview questions (use the ones in docs/STARTUP_PLAYBOOK.md).",
    "Write the 4-step cold email sequence (playbook prompt 19) with each email under 80 words."
   ],
   "study": [
    {
     "t": "The Mom Test (how to ask without leading)",
     "u": "http://momtestbook.com/",
     "why": "Stops you collecting polite lies."
    },
    {
     "t": "Paul Graham: Do Things That Don't Scale",
     "u": "http://paulgraham.com/ds.html",
     "why": "Why doing the first audits by hand is the right start."
    },
    {
     "t": "Y Combinator Startup Library",
     "u": "https://www.ycombinator.com/library",
     "why": "Search 'customer interviews' and 'cold email'."
    }
   ],
   "research": "Where do these buyers hang out online (communities, newsletters, Slack groups) so you can reach them in more places than email?",
   "deliverable": "Spreadsheet of 40 prospects + final question list + 4 emails drafted.",
   "metrics": [
    "study_minutes"
   ]
  },
  {
   "day": 4,
   "title": "Outreach batch 1",
   "goal": "Send 20 messages offering a free, read-only AI spend audit.",
   "tasks": [
    "Send 20 personalised messages (email or LinkedIn). Mention one specific thing about their team.",
    "Say clearly: read-only, metadata only, we never see prompts.",
    "Log every send and reply in the tracker below."
   ],
   "study": [
    {
     "t": "Claude: reducing cost and improving performance",
     "u": "https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform",
     "why": "The fixes you will be recommending (caching, batching, model choice)."
    }
   ],
   "research": "Which subject lines and openers get replies? Note the first 5 responses word for word.",
   "deliverable": "20 messages sent; reply log started.",
   "metrics": [
    "outreach_sent",
    "replies",
    "study_minutes"
   ]
  },
  {
   "day": 5,
   "title": "First discovery calls",
   "goal": "Hold 2-3 calls and learn who owns the AI bill and what hurts.",
   "tasks": [
    "Run the 8-question discovery script (playbook prompt 20). Listen, don't pitch.",
    "After each call, write: who owns the bill, monthly spend, tools used, what they tried, what they'd pay for.",
    "Ask each for one intro to someone with the same problem."
   ],
   "study": [
    {
     "t": "CIO: shadow tokens and AI blowouts",
     "u": "https://cio.com/article/4199599/getting-a-grip-on-shadow-tokens-and-ai-blowouts.html",
     "why": "How buyers describe the problem in their own words."
    }
   ],
   "research": "Is the pain 'we can't see it', 'we can't control it' or 'we can't prove it is worth it'? Count which one you hear most.",
   "deliverable": "Call notes for each call + the dominant pain written in one line.",
   "metrics": [
    "calls_done",
    "replies",
    "study_minutes"
   ]
  },
  {
   "day": 6,
   "title": "Make the tool fit what calls revealed",
   "goal": "Make it easy for one more real data source to flow into Tokenscope.",
   "tasks": [
    "Pick the source buyers use most (Cursor, Anthropic Admin API, OpenAI Usage API) and map its fields to the CSV format.",
    "Export a sample and run it through Tokenscope.",
    "Write the 5-line instructions a customer follows to export their data."
   ],
   "study": [
    {
     "t": "Cursor Admin API",
     "u": "https://cursor.com/docs/account/teams/admin-api",
     "why": "Per-member spend and usage events."
    },
    {
     "t": "OpenAI Usage API (completions)",
     "u": "https://developers.openai.com/api/reference/resources/organization/subresources/usage/methods/get_completions",
     "why": "Group by project, user, key and model."
    },
    {
     "t": "Claude admin visibility and spend",
     "u": "https://claude.com/blog/giving-admins-more-visibility-and-control-over-claude-usage-and-spend",
     "why": "What Anthropic admins already get."
    }
   ],
   "research": "Which data export can a customer do in under 10 minutes without involving security?",
   "deliverable": "A working import for one more source + customer export instructions.",
   "metrics": [
    "calls_done",
    "study_minutes"
   ]
  },
  {
   "day": 7,
   "title": "Week 1 review",
   "goal": "Look at the numbers honestly and adjust.",
   "tasks": [
    "Count: outreach, replies, calls, data shared. Compare with the targets.",
    "Reply rate under 10%? Change the offer or the audience, not just the wording.",
    "Post one short LinkedIn post about what you learned (playbook prompt 14)."
   ],
   "study": [
    {
     "t": "Anthropic: enterprise spend analytics and alerts",
     "u": "https://claude.com/changelog/enterprise-spend-analytics-and-alerts",
     "why": "Platform risk: what providers add and how fast."
    }
   ],
   "research": "What is the single strongest signal so far that someone would pay? What is the strongest signal they won't?",
   "deliverable": "One-page week-1 review with 3 changes for week 2.",
   "metrics": [
    "study_minutes"
   ]
  },
  {
   "day": 8,
   "title": "Outreach batch 2 and follow-ups",
   "goal": "Send 20 more messages and follow up on every open thread.",
   "tasks": [
    "Send the next 20 messages with whatever you improved on day 7.",
    "Follow up with everyone who didn't reply to batch 1 (email 2 of the sequence).",
    "Ask your calls for intros."
   ],
   "study": [
    {
     "t": "Stanford: How do AI agents spend your money?",
     "u": "https://digitaleconomy.stanford.edu/publication/how-do-ai-agents-spend-your-money",
     "why": "The best evidence on why agent token use varies so much."
    }
   ],
   "research": "Which of the 6 waste patterns (cache misses, wrong model, bloated context, loops, heavy thinking, outliers) do prospects recognise first?",
   "deliverable": "20 more sent; follow-ups sent; replies logged.",
   "metrics": [
    "outreach_sent",
    "replies",
    "study_minutes"
   ]
  },
  {
   "day": 9,
   "title": "Run free audits on real data",
   "goal": "Deliver 2 audits using volunteers' metadata.",
   "tasks": [
    "Get a CSV/log export from 2 volunteers. Confirm in writing: metadata only, deleted after.",
    "Run Tokenscope and write a 1-page summary: spend, per-user, per-task, top 3 findings, estimated savings.",
    "Label every estimate as an estimate. Never promise a number you can't measure."
   ],
   "study": [
    {
     "t": "Analysis of 4,788 coding sessions",
     "u": "https://dev.to/psycgod/i-analyzed-4788-ai-coding-sessions-heres-where-your-tokens-actually-go-lem",
     "why": "Practitioner data on where tokens go (vendor-style claims, verify)."
    },
    {
     "t": "OpenAI prompt caching guide",
     "u": "https://developers.openai.com/api/docs/guides/prompt-caching",
     "why": "How caching works, to explain fixes credibly."
    }
   ],
   "research": "How big is the waste in real data compared with your synthetic demo? Be ready to be disappointed and write it down.",
   "deliverable": "2 audit one-pagers.",
   "metrics": [
    "data_shared",
    "audits_done",
    "study_minutes"
   ]
  },
  {
   "day": 10,
   "title": "Show findings and test willingness to pay",
   "goal": "Walk 2-3 teams through their audit and ask what it is worth.",
   "tasks": [
    "Present: here is your spend, here is the waste, here is the fix, here is who would apply it.",
    "Ask: what would you pay to have this fixed and verified? Don't offer a number first.",
    "Practise the objection replies: too expensive, not now, we use a competitor (playbook prompt 21)."
   ],
   "study": [
    {
     "t": "Cloudflare AI Gateway: spend limits",
     "u": "https://blog.cloudflare.com/ai-gateway-spend-limits/",
     "why": "A free alternative buyers may compare you with."
    }
   ],
   "research": "What objection came up most? Does a rewrite of the offer remove it?",
   "deliverable": "Notes on price reactions + objection log.",
   "metrics": [
    "calls_done",
    "audits_done",
    "study_minutes"
   ]
  },
  {
   "day": 11,
   "title": "Write the pilot offer",
   "goal": "A one-page paid pilot offer a manager can approve.",
   "tasks": [
    "Scope: 30 days, apply up to 3 fixes with their approval, measure against a baseline.",
    "Price: flat (for example $500) or a share (for example 15% of verified savings). Offer both.",
    "Data terms: metadata only, read-only access, deletion on request."
   ],
   "study": [
    {
     "t": "FinOps Foundation",
     "u": "https://www.finops.org/",
     "why": "Language buyers already use: showback, chargeback, unit economics."
    },
    {
     "t": "Vertex AI: labels on API calls",
     "u": "https://docs.cloud.google.com/vertex-ai/generative-ai/docs/multimodal/add-labels-to-api-calls",
     "why": "How per-task attribution works on Google."
    }
   ],
   "research": "How do cloud FinOps firms charge and prove savings? What baseline method will your customers accept?",
   "deliverable": "1-page pilot offer + data-handling note.",
   "metrics": [
    "study_minutes"
   ]
  },
  {
   "day": 12,
   "title": "More audits and calls",
   "goal": "Reach 5 audits delivered in total.",
   "tasks": [
    "Run the remaining audits.",
    "Hold more calls with warm leads.",
    "Update the competitor table with anything you learned."
   ],
   "study": [
    {
     "t": "RouteLLM paper (model routing)",
     "u": "https://arxiv.org/html/2406.18665v3",
     "why": "Evidence behind the 'wrong model' fix."
    }
   ],
   "research": "Which fix saved the most in real data? That is your first product feature.",
   "deliverable": "5 audits total; ranked list of fixes by savings.",
   "metrics": [
    "data_shared",
    "audits_done",
    "calls_done",
    "study_minutes"
   ]
  },
  {
   "day": 13,
   "title": "Ask for the paid pilot",
   "goal": "Every audited team gets a clear yes/no request.",
   "tasks": [
    "Send the pilot offer to everyone you audited and ask for a decision by day 14.",
    "Accept a signed letter of intent if they can't pay yet.",
    "Record the reason for every no."
   ],
   "study": [
    {
     "t": "Datadog LLM Observability: cost",
     "u": "https://docs.datadoghq.com/llm_observability/investigate/cost/",
     "why": "Know what they'd get for free from tools they may already own."
    }
   ],
   "research": "What was the real reason behind each no: budget, trust, timing, or not enough value?",
   "deliverable": "Pilot requests sent; decisions pending or logged.",
   "metrics": [
    "pilots_asked",
    "pilots_signed",
    "study_minutes"
   ]
  },
  {
   "day": 14,
   "title": "Decision day",
   "goal": "Score the sprint against the pass rule and decide.",
   "tasks": [
    "Fill the scorecard on the Progress tab: calls, data shared, pilots, waste found.",
    "Write a one-page decision memo: GO (weeks 3-6 plan), PIVOT (change the customer or offer) or STOP.",
    "Tell everyone who helped what you found."
   ],
   "study": [
    {
     "t": "Y Combinator Startup School",
     "u": "https://www.startupschool.org/",
     "why": "Free lessons for the next stage if you go on."
    }
   ],
   "research": "If you had to bet money, would you? What evidence changed your mind most?",
   "deliverable": "Scorecard + decision memo.",
   "metrics": [
    "pilots_asked",
    "pilots_signed",
    "study_minutes"
   ]
  }
 ],
 "later": [
  {
   "phase": "Weeks 3-6 (only if 3+ teams pay)",
   "items": [
    "Do the fixes by hand with a person approving each change.",
    "Log every fix you repeat: caching, model switches, context trimming.",
    "Measure each saving against the baseline and keep the evidence."
   ]
  },
  {
   "phase": "Months 2-3",
   "items": [
    "Turn the 3 most repeated fixes into software; keep human approval on each change.",
    "Move from one-off audits to a monthly retainer or savings share.",
    "Add a dashboard only when customers ask for it."
   ]
  }
 ]
};
