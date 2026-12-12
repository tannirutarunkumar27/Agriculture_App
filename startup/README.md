# Tokenscope startup kit (working name)

Everything for the two-week validation sprint. Start with the website.

## Deployed links
- Daily tracker: https://tokenscope-sprint.vercel.app/
- Report tool (MVP, runs in your browser, nothing is uploaded): https://tokenscope-sprint.vercel.app/mvp

These are on Vercel with login protection on, so you must be signed in to the owning Vercel account to open them.
The deployment is not connected to Git: after changing `startup/site/` or `startup/plan.json`, redeploy it.

| Folder | What it is |
|---|---|
| `site/index.html` | Daily tracker: today's tasks, what to study and why, a research question, what you should have by tonight, numbers to log, streaks, scorecard. Open the file in a browser (works on a phone). Progress stays on your device. |
| `plan.json` | The 14-day plan. Edit this, then run `python3 startup/build_site.py` to refresh the site. |
| `reminders/` | Daily reminders: calendar file, one-tap WhatsApp, and an automatic Twilio sender. See its README for limits. |
| `mvp/` | The read-only report tool. `python3 startup/mvp/tokenscope.py demo` for a sample, or `report --out report.html` on your own Claude Code logs. |
| `deck/` | 10-slide pitch deck (`Tokenscope_pitch_deck.pptx`). Rebuild with `python3 startup/deck/build_deck.py`. |
| `docs/STARTUP_PLAYBOOK.md` | Answers to the 30 startup prompts applied to this idea. |

Run all tests:
```bash
python3 -m unittest discover -s startup/mvp/tests && python3 -m unittest discover -s startup/reminders
```

Rules this kit follows: metadata only (never prompt text), every fix needs human approval, dollar figures are list-price
estimates, and nothing about traction is claimed until you have real results.
