#!/usr/bin/env python3
"""Tokenscope MVP (working name): read-only AI token cost report.

Reads Claude Code session logs (~/.claude/projects/**/*.jsonl) and/or a CSV
usage export, then reports cost per user, per task (session), per model and per
day, and flags likely token waste with a suggested fix. Every fix is a
suggestion that needs a human to approve it.

Privacy: metadata only. Prompt text is never read unless --labels is passed,
and even then only the first 60 characters of each session's first prompt.

Standard library only. Dollar figures are list-price ESTIMATES from prices.json.
"""
import argparse
import csv
import datetime as dt
import html
import json
import os
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREMIUM = "opus"
BASELINE_CTX = 100_000      # context size above which we call a call "bloated"
TARGET_HIT = 0.90           # cache hit rate used for the caching what-if


# ----------------------------------------------------------------- prices
def load_prices(path=None):
    p = Path(path) if path else HERE / "prices.json"
    with open(p) as f:
        return json.load(f)


def price_for(model, prices):
    m = (model or "").lower()
    for fam, table in prices["models"].items():
        if fam in m:
            return table
    return prices["default"]


def family(model):
    m = (model or "").lower()
    for fam in ("opus", "sonnet", "haiku"):
        if fam in m:
            return fam
    return "other"


def cost_of(rec, prices, as_model=None):
    p = price_for(as_model or rec["model"], prices)
    return (
        rec["inp"] * p["input"]
        + rec["out"] * p["output"]
        + rec["cr"] * p["cache_read"]
        + rec["cw5"] * p["cache_write_5m"]
        + rec["cw1"] * p["cache_write_1h"]
    ) / 1_000_000


# ---------------------------------------------------------------- loading
def _rec(ts, user, session, project, model, inp, out, cr, cw5, cw1, think, label=""):
    return {"ts": ts, "user": user, "session": session, "project": project,
            "model": model, "inp": inp, "out": out, "cr": cr,
            "cw5": cw5, "cw1": cw1, "think": think, "label": label}


def _first_text(message):
    c = message.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        for part in c:
            if isinstance(part, dict) and part.get("type") == "text":
                return part.get("text", "")
    return ""


def parse_claude_logs(root, user, labels=False):
    """Parse Claude Code JSONL logs. Streaming partials share a requestId, so
    keep only the last record per request."""
    found = {}
    first_prompt = {}
    for f in sorted(Path(root).expanduser().rglob("*.jsonl")):
        with open(f, errors="replace") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                msg = d.get("message")
                if not isinstance(msg, dict):
                    continue
                sess = d.get("sessionId") or f.stem
                if labels and d.get("type") == "user" and sess not in first_prompt:
                    first_prompt[sess] = " ".join(_first_text(msg).split())[:60]
                u = msg.get("usage")
                model = msg.get("model") or ""
                if not isinstance(u, dict) or model.startswith("<"):
                    continue
                cc = u.get("cache_creation") or {}
                cw_total = u.get("cache_creation_input_tokens", 0) or 0
                cw1 = cc.get("ephemeral_1h_input_tokens", 0) or 0
                cw5 = cc.get("ephemeral_5m_input_tokens", 0) or 0
                if not cc:
                    cw5, cw1 = cw_total, 0
                think = (u.get("output_tokens_details") or {}).get("thinking_tokens", 0) or 0
                r = _rec(d.get("timestamp", ""), user, sess,
                         os.path.basename(d.get("cwd") or "") or "unknown", model,
                         u.get("input_tokens", 0) or 0, u.get("output_tokens", 0) or 0,
                         u.get("cache_read_input_tokens", 0) or 0, cw5, cw1, think)
                if r["inp"] + r["out"] + r["cr"] + r["cw5"] + r["cw1"] == 0:
                    continue
                found[d.get("requestId") or msg.get("id") or id(d)] = r
    recs = list(found.values())
    for r in recs:
        r["label"] = first_prompt.get(r["session"], "")
    return recs


def parse_csv(path, default_user):
    """CSV columns: timestamp,user,task,model,input_tokens,output_tokens,
    cache_read_tokens,cache_write_tokens[,thinking_tokens,project]"""
    recs = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            def n(k):
                try:
                    return int(float(row.get(k) or 0))
                except ValueError:
                    return 0
            r = _rec(row.get("timestamp", ""), row.get("user") or default_user,
                     row.get("task") or "unknown", row.get("project") or "unknown",
                     row.get("model", ""), n("input_tokens"), n("output_tokens"),
                     n("cache_read_tokens"), n("cache_write_tokens"), 0,
                     n("thinking_tokens"), row.get("task") or "")
            if r["inp"] + r["out"] + r["cr"] + r["cw5"] > 0:
                recs.append(r)
    return recs


def filter_since(recs, since):
    if not since:
        return recs
    return [r for r in recs if (r["ts"] or "")[:10] >= since]


# -------------------------------------------------------------- aggregation
def summarize(recs, prices):
    def blank():
        return {"cost": 0.0, "calls": 0, "inp": 0, "out": 0, "cr": 0, "cw": 0}
    by = {k: defaultdict(blank) for k in ("user", "model", "day", "session", "project")}
    sess_recs = defaultdict(list)
    total = blank()
    for r in recs:
        c = cost_of(r, prices)
        keys = {"user": r["user"], "model": r["model"] or "unknown",
                "day": (r["ts"] or "unknown")[:10], "session": (r["user"], r["session"]),
                "project": r["project"]}
        for dim, key in keys.items():
            a = by[dim][key]
            a["cost"] += c
            a["calls"] += 1
            a["inp"] += r["inp"]
            a["out"] += r["out"]
            a["cr"] += r["cr"]
            a["cw"] += r["cw5"] + r["cw1"]
        total["cost"] += c
        total["calls"] += 1
        total["inp"] += r["inp"]
        total["out"] += r["out"]
        total["cr"] += r["cr"]
        total["cw"] += r["cw5"] + r["cw1"]
        sess_recs[(r["user"], r["session"])].append(r)
    return {"total": total, "by": by, "sessions": sess_recs}


# --------------------------------------------------------------- detectors
def session_stats(rs, prices):
    n = len(rs)
    fresh = sum(r["inp"] + r["cw5"] + r["cw1"] for r in rs)
    cr = sum(r["cr"] for r in rs)
    ctx = [r["inp"] + r["cr"] + r["cw5"] + r["cw1"] for r in rs]
    out = sum(r["out"] for r in rs)
    think = sum(r["think"] for r in rs)
    models = Counter(r["model"] for r in rs)
    return {
        "calls": n, "cost": sum(cost_of(r, prices) for r in rs),
        "hit": cr / (cr + fresh) if (cr + fresh) else 1.0,
        "avg_ctx": statistics.mean(ctx), "ctx": ctx,
        "avg_out": out / n, "out": out, "think": think,
        "model": models.most_common(1)[0][0], "fresh": fresh, "cr": cr,
        "project": rs[0]["project"], "label": rs[0].get("label", ""),
    }


def detect(summary, prices):
    findings = []
    stats = {k: session_stats(rs, prices) for k, rs in summary["sessions"].items()}
    costs = [s["cost"] for s in stats.values()]
    med = statistics.median(costs) if costs else 0
    for (user, sess), s in stats.items():
        rs = summary["sessions"][(user, sess)]
        p = price_for(s["model"], prices)
        base = dict(user=user, session=sess, project=s["project"], label=s["label"],
                    session_cost=s["cost"], approval="Needs human approval")

        # 1. Caching: lots of context paid at fresh-input / cache-write rates.
        if s["calls"] >= 10 and s["avg_ctx"] >= 20_000 and s["hit"] < 0.6:
            fresh_tok = sum(r["inp"] for r in rs)
            cw5 = sum(r["cw5"] for r in rs)
            cw1 = sum(r["cw1"] for r in rs)
            fresh_all = fresh_tok + cw5 + cw1
            blended = (fresh_tok * p["input"] + cw5 * p["cache_write_5m"]
                       + cw1 * p["cache_write_1h"]) / fresh_all if fresh_all else 0
            total_in = fresh_all + s["cr"]
            shift = max(0.0, TARGET_HIT * total_in - s["cr"])
            saving = shift * (blended - p["cache_read"]) / 1_000_000
            findings.append(dict(base, kind="Low cache hit rate", est_saving=saving,
                detail=f"Only {s['hit']:.0%} of input tokens were cache reads across "
                       f"{s['calls']} calls (avg context {s['avg_ctx']:,.0f} tokens).",
                fix="Keep the system prompt, tool list and instruction files stable and "
                    "at the start of the prompt so prompt caching can hit; avoid editing "
                    "them mid-session. What-if: a 90% hit rate."))

        # 2. Premium model doing light work.
        if family(s["model"]) == PREMIUM and s["calls"] >= 10 and s["avg_out"] < 500:
            cheaper = sum(cost_of(r, prices, as_model="sonnet") for r in rs)
            findings.append(dict(base, kind="Premium model on light work",
                est_saving=max(0.0, s["cost"] - cheaper),
                detail=f"Premium model used for {s['calls']} calls averaging only "
                       f"{s['avg_out']:,.0f} output tokens.",
                fix="Route short or routine tasks to a mid-tier model; keep the premium "
                    "model for hard reasoning. Re-test quality on a few tasks first."))

        # 3. Bloated context.
        if s["avg_ctx"] >= BASELINE_CTX:
            excess = sum(max(0, c - BASELINE_CTX) for c in s["ctx"])
            findings.append(dict(base, kind="Bloated context",
                est_saving=excess * p["cache_read"] / 1_000_000,
                detail=f"Average context is {s['avg_ctx']:,.0f} tokens per call "
                       f"(> {BASELINE_CTX:,}).",
                fix="Compact or restart long sessions, trim oversized instruction files, "
                    "load only the tool definitions the task needs, and avoid pasting "
                    "whole files. Upper-bound estimate."))

        # 4. Thinking-heavy output.
        if s["out"] > 5000 and s["think"] / s["out"] > 0.7 and s["calls"] >= 10:
            findings.append(dict(base, kind="Heavy extended thinking",
                est_saving=0.5 * s["think"] * p["output"] / 1_000_000,
                detail=f"{s['think'] / s['out']:.0%} of output tokens were thinking "
                       f"tokens over {s['calls']} calls.",
                fix="Lower the reasoning effort or thinking budget for routine tasks. "
                    "Heuristic: assumes half the thinking is avoidable."))

        # 5. Runaway session (review only, no savings estimate).
        if med and s["cost"] > max(3 * med, 1.0) and s["calls"] >= 20:
            findings.append(dict(base, kind="Outlier session", est_saving=0.0,
                detail=f"Costs ${s['cost']:.2f}, about {s['cost'] / med:.1f}x the median "
                       f"session (${med:.2f}) over {s['calls']} calls.",
                fix="Review this session for retry loops, repeated tool output, or an "
                    "agent that should have stopped earlier. No estimate given."))

    # Cap overlapping estimates at 80% of each session's cost.
    per = defaultdict(float)
    for f in findings:
        per[(f["user"], f["session"])] += f["est_saving"]
    potential = sum(min(v, 0.8 * stats[k]["cost"]) for k, v in per.items())
    findings.sort(key=lambda f: -f["est_saving"])
    return findings, potential, stats


# ----------------------------------------------------------------- outputs
def money(x):
    return f"${x:,.2f}"


def console_report(summary, findings, potential, prices):
    t = summary["total"]
    print(f"\nTOKENSCOPE  (list-price estimates, see prices.json)")
    print(f"  Calls: {t['calls']:,}   Estimated spend: {money(t['cost'])}")
    print(f"  Potential waste flagged: {money(potential)} "
          f"({potential / t['cost']:.0%} of spend)" if t["cost"] else "  No spend found.")
    for title, dim in (("By user", "user"), ("By model", "model")):
        print(f"\n  {title}")
        for k, a in sorted(summary["by"][dim].items(), key=lambda kv: -kv[1]["cost"])[:8]:
            print(f"    {str(k):<34} {money(a['cost']):>10}  {a['calls']:>6} calls")
    print("\n  Top findings (each needs human approval before any change)")
    for f in findings[:8]:
        print(f"    - {f['kind']}: {f['user']} / {f['label'] or f['session'][:12]} "
              f"-> save ~{money(f['est_saving'])}")
        print(f"        {f['detail']}")


def html_report(summary, findings, potential, prices, since):
    t = summary["total"]
    e = html.escape

    def bars(dim, limit=10, keyfmt=str):
        items = sorted(summary["by"][dim].items(), key=lambda kv: -kv[1]["cost"])[:limit]
        mx = max((a["cost"] for _, a in items), default=1) or 1
        rows = []
        for k, a in items:
            rows.append(
                f"<tr><td>{e(keyfmt(k))}</td><td class=n>{money(a['cost'])}</td>"
                f"<td class=n>{a['calls']:,}</td>"
                f"<td><div class=bar style='width:{a['cost'] / mx * 100:.0f}%'></div></td></tr>")
        return "".join(rows)

    sess_rows = []
    for (user, sess), a in sorted(summary["by"]["session"].items(),
                                  key=lambda kv: -kv[1]["cost"])[:12]:
        label = summary["sessions"][(user, sess)][0].get("label") or sess[:12]
        sess_rows.append(f"<tr><td>{e(user)}</td><td>{e(label)}</td>"
                         f"<td class=n>{money(a['cost'])}</td><td class=n>{a['calls']:,}</td></tr>")

    cards = []
    for f in findings[:15]:
        cards.append(
            f"<div class=card><div class=k>{e(f['kind'])}"
            f"<span class=sav>save ~{money(f['est_saving'])}</span></div>"
            f"<div class=m>{e(f['user'])} &middot; {e(f['label'] or f['session'][:12])}"
            f" &middot; {e(f['project'])} &middot; session cost {money(f['session_cost'])}</div>"
            f"<p>{e(f['detail'])}</p><p><b>Suggested fix:</b> {e(f['fix'])}</p>"
            f"<div class=ap>&#9744; {e(f['approval'])}</div></div>")

    pct = f"{potential / t['cost']:.0%}" if t["cost"] else "n/a"
    return f"""<!doctype html><meta charset=utf-8><title>Tokenscope report</title>
<meta name=viewport content='width=device-width,initial-scale=1'>
<style>
body{{font:15px/1.5 system-ui,sans-serif;max-width:980px;margin:24px auto;padding:0 16px;color:#1b1f23;background:#fafaf7}}
h1{{margin:0}} h2{{margin-top:28px;border-bottom:2px solid #1b1f23;padding-bottom:4px}}
.cards{{display:flex;gap:12px;flex-wrap:wrap}} .stat{{background:#fff;border:1px solid #ddd;border-radius:10px;padding:12px 16px;min-width:180px}}
.stat b{{display:block;font-size:24px}} table{{width:100%;border-collapse:collapse;background:#fff}}
td,th{{border-bottom:1px solid #eee;padding:6px 8px;text-align:left}} .n{{text-align:right;font-variant-numeric:tabular-nums}}
.bar{{height:10px;background:#2f7d4f;border-radius:5px}} .card{{background:#fff;border:1px solid #ddd;border-left:5px solid #c4561a;border-radius:8px;padding:10px 14px;margin:10px 0}}
.k{{font-weight:700}} .sav{{float:right;color:#c4561a}} .m{{color:#666;font-size:13px}} .ap{{color:#666;font-size:13px}}
.note{{background:#fff7e0;border:1px solid #ecd58a;border-radius:8px;padding:8px 12px;font-size:13px}}
</style>
<h1>Tokenscope report</h1>
<p class=m>Read-only, metadata only. {('Since ' + e(since)) if since else 'All dates'}.</p>
<div class=note>Dollar figures are list-price <b>estimates</b> (prices.json), not invoices. Savings are
heuristic what-ifs; measure each fix against a baseline before claiming it.</div>
<div class=cards>
<div class=stat>Estimated spend<b>{money(t['cost'])}</b></div>
<div class=stat>API calls<b>{t['calls']:,}</b></div>
<div class=stat>Waste flagged<b>{money(potential)}</b>{pct} of spend</div>
</div>
<h2>Findings (each needs human approval)</h2>{''.join(cards) or '<p>No waste patterns detected.</p>'}
<h2>Cost per user</h2><table>{bars('user')}</table>
<h2>Cost per task (session)</h2><table><tr><th>User<th>Task<th class=n>Cost<th class=n>Calls</tr>{''.join(sess_rows)}</table>
<h2>Cost per model</h2><table>{bars('model')}</table>
<h2>Cost per day</h2><table>{bars('day', 14)}</table>
"""


# -------------------------------------------------------------------- demo
def make_demo_csv(path, seed=7):
    rnd = random.Random(seed)
    profiles = {  # user: (model, hit rate, base ctx, out tokens, sessions, thinking share)
        "alice": ("claude-sonnet", 0.92, 30_000, 900, 10, 0.2),
        "bob": ("claude-opus", 0.35, 45_000, 220, 9, 0.2),
        "carol": ("claude-sonnet", 0.88, 150_000, 1100, 7, 0.3),
        "dave": ("claude-haiku", 0.9, 15_000, 400, 8, 0.1),
        "erin": ("claude-sonnet", 0.55, 40_000, 700, 6, 0.8),
    }
    day0 = dt.date(2026, 12, 1)
    rows = []
    for user, (model, hit, ctx0, out0, nsess, think) in profiles.items():
        for s in range(nsess):
            ncalls = rnd.randint(15, 60)
            if user == "carol" and s == 0:
                ncalls = 220  # the runaway session
            task = f"{user}-task-{s + 1}"
            day = day0 + dt.timedelta(days=rnd.randint(0, 9))
            for i in range(ncalls):
                ctx = int(ctx0 * (0.6 + 0.8 * i / ncalls) * rnd.uniform(0.9, 1.1))
                cr = int(ctx * hit * rnd.uniform(0.9, 1.0))
                fresh = ctx - cr
                out = int(out0 * rnd.uniform(0.5, 1.5))
                rows.append([f"{day}T{9 + i // 20:02d}:{(i * 3) % 60:02d}:00Z", user, task,
                             model, rnd.randint(2, 30), out, cr, fresh, int(out * think)])
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["timestamp", "user", "task", "model", "input_tokens", "output_tokens",
                    "cache_read_tokens", "cache_write_tokens", "thinking_tokens"])
        w.writerows(rows)
    return len(rows)


# --------------------------------------------------------------------- cli
def run(args):
    prices = load_prices(args.prices)
    recs = []
    for root in args.logs or []:
        recs += parse_claude_logs(root, args.user, args.labels)
    for c in args.csv or []:
        recs += parse_csv(c, args.user)
    if not args.logs and not args.csv:
        default = Path("~/.claude/projects").expanduser()
        if default.exists():
            recs += parse_claude_logs(default, args.user, args.labels)
    recs = filter_since(recs, args.since)
    if not recs:
        print("No usage records found. Pass --logs DIR and/or --csv FILE (or run: demo).")
        return 1
    summary = summarize(recs, prices)
    findings, potential, _ = detect(summary, prices)
    console_report(summary, findings, potential, prices)
    if args.out:
        Path(args.out).write_text(html_report(summary, findings, potential, prices, args.since))
        print(f"\n  HTML report: {args.out}")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "total": summary["total"], "potential_waste": potential,
            "findings": findings}, indent=2, default=str))
        print(f"  JSON: {args.json}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("report", help="analyse logs and/or CSV")
    r.add_argument("--logs", nargs="*", help="Claude Code log dirs (default ~/.claude/projects)")
    r.add_argument("--csv", nargs="*", help="usage CSV exports")
    r.add_argument("--user", default=os.environ.get("USER", "me"), help="label for log users")
    r.add_argument("--since", help="YYYY-MM-DD")
    r.add_argument("--prices", help="custom prices.json")
    r.add_argument("--labels", action="store_true", help="include first 60 chars of each session's first prompt")
    r.add_argument("--out", help="write HTML report")
    r.add_argument("--json", help="write JSON findings")
    d = sub.add_parser("demo", help="build a sample report from synthetic data")
    d.add_argument("--dir", default=str(HERE / "sample"))
    args = ap.parse_args(argv)
    if args.cmd == "demo":
        out = Path(args.dir)
        out.mkdir(parents=True, exist_ok=True)
        n = make_demo_csv(out / "sample_usage.csv")
        print(f"Wrote {n} synthetic calls to {out / 'sample_usage.csv'}")
        return run(argparse.Namespace(logs=None, csv=[str(out / "sample_usage.csv")],
                                      user="demo", since=None, prices=None, labels=False,
                                      out=str(out / "sample_report.html"),
                                      json=str(out / "sample_findings.json")))
    if args.cmd is None:
        args = ap.parse_args(["report"])
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
