# Tokenscope startup kit (working name)

Everything for the two-week validation sprint. Start with the website.

## Deployed links
- **Report tool (the product, runs in your browser, nothing is uploaded):** https://tokenscope-mvp.vercel.app/
- **Daily sprint tracker (personal, not part of the product):** https://tokenscope-sprint.vercel.app/

They are separate Vercel projects with login protection on, so you must be signed in to the owning Vercel account to open them.
Neither is connected to Git: after changing `startup/mvp-site/` or `startup/site/`, redeploy.

| Folder | What it is |
|---|---|
| `mvp-site/` | The product page only: the browser report tool (`index.html` + `tokenscope_core.js`). Deployed as the report tool. |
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
