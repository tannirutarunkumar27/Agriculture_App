#!/usr/bin/env python3
"""Send today's sprint task to your WhatsApp through Twilio.

  python3 send_whatsapp.py --dry-run            # print the message, send nothing
  python3 send_whatsapp.py                      # send (needs the env vars below)

Environment variables (never commit them):
  SPRINT_START          first day of the sprint, YYYY-MM-DD
  WHATSAPP_TO           your number with country code, digits only, e.g. 919876543210
  TWILIO_ACCOUNT_SID    from the Twilio console
  TWILIO_AUTH_TOKEN     from the Twilio console
  TWILIO_WHATSAPP_FROM  the Twilio WhatsApp sender, e.g. +14155238886 (sandbox)
  TWILIO_CONTENT_SID    optional: an approved template SID (needed for daily messages
                        outside WhatsApp's 24-hour window)
  SITE_URL              optional: link to your tracker, added to the message

Standard library only. Verified with --dry-run only; sending needs your own Twilio account.
"""
import argparse
import base64
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

PLAN = Path(__file__).resolve().parents[1] / "plan.json"
MAX_BODY = 1500   # WhatsApp via Twilio allows 1600 characters


def load_plan():
    return json.loads(PLAN.read_text())


def day_number(start, today=None):
    today = today or dt.date.today()
    return (today - dt.date.fromisoformat(start)).days + 1


def build_message(plan, n, site_url=""):
    total = len(plan["days"])
    if n < 1:
        return f"Your sprint starts in {1 - n} day(s). Get ready: re-read the plan."
    if n > total:
        return (f"Sprint finished ({total} days). Fill the scorecard and write your "
                f"GO / PIVOT / STOP memo.")
    d = plan["days"][n - 1]
    lines = [f"Day {n}/{total}: {d['title']}", f"Goal: {d['goal']}", "", "Today:"]
    lines += [f"{i}) {t}" for i, t in enumerate(d["tasks"], 1)]
    lines += ["", "Study: " + "; ".join(s["t"] for s in d["study"]),
              "", "By tonight: " + d["deliverable"]]
    if site_url:
        lines += ["", "Log your day: " + site_url]
    msg = "\n".join(lines)
    return msg if len(msg) <= MAX_BODY else msg[:MAX_BODY - 3] + "..."


def send(msg, to, sid, token, sender, content_sid=None):
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    data = {"From": f"whatsapp:+{sender.lstrip('+')}", "To": f"whatsapp:+{to.lstrip('+')}"}
    if content_sid:
        data["ContentSid"] = content_sid
        data["ContentVariables"] = json.dumps({"1": msg})
    else:
        data["Body"] = msg
    req = urllib.request.Request(url, urllib.parse.urlencode(data).encode())
    auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
    req.add_header("Authorization", "Basic " + auth)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--day", type=int, help="override the day number")
    a = ap.parse_args(argv)
    start = os.environ.get("SPRINT_START", dt.date.today().isoformat())
    n = a.day or day_number(start)
    msg = build_message(load_plan(), n, os.environ.get("SITE_URL", ""))
    if a.dry_run:
        print(msg)
        return 0
    need = ["WHATSAPP_TO", "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_WHATSAPP_FROM"]
    missing = [k for k in need if not os.environ.get(k)]
    if missing:
        print("Missing environment variables: " + ", ".join(missing), file=sys.stderr)
        return 2
    try:
        res = send(msg, os.environ["WHATSAPP_TO"], os.environ["TWILIO_ACCOUNT_SID"],
                   os.environ["TWILIO_AUTH_TOKEN"], os.environ["TWILIO_WHATSAPP_FROM"],
                   os.environ.get("TWILIO_CONTENT_SID"))
    except Exception as e:  # report the failure, never swallow it
        print(f"Send failed: {e}", file=sys.stderr)
        return 1
    print("Queued:", res.get("sid"), res.get("status"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
