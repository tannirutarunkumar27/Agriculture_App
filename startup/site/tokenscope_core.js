/* Tokenscope core (browser + node). Port of startup/mvp/tokenscope.py.
   Runs entirely in the browser: files are never uploaded.
   Prices are list-price ESTIMATES; keep in sync with mvp/prices.json (a test checks this). */
(function (root) {
  const PRICES = {
    default: { input: 3.0, output: 15.0, cache_read: 0.30, cache_write_5m: 3.75, cache_write_1h: 6.0 },
    models: {
      opus:   { input: 15.0, output: 75.0, cache_read: 1.50, cache_write_5m: 18.75, cache_write_1h: 30.0 },
      sonnet: { input: 3.0,  output: 15.0, cache_read: 0.30, cache_write_5m: 3.75,  cache_write_1h: 6.0 },
      haiku:  { input: 1.0,  output: 5.0,  cache_read: 0.10, cache_write_5m: 1.25,  cache_write_1h: 2.0 }
    }
  };
  const BASELINE_CTX = 100000, TARGET_HIT = 0.90;

  function priceFor(model) {
    const m = (model || "").toLowerCase();
    for (const fam of Object.keys(PRICES.models)) if (m.includes(fam)) return PRICES.models[fam];
    return PRICES.default;
  }
  function family(model) {
    const m = (model || "").toLowerCase();
    for (const f of ["opus", "sonnet", "haiku"]) if (m.includes(f)) return f;
    return "other";
  }
  function costOf(r, asModel) {
    const p = priceFor(asModel || r.model);
    return (r.inp * p.input + r.out * p.output + r.cr * p.cache_read + r.cw5 * p.cache_write_5m + r.cw1 * p.cache_write_1h) / 1e6;
  }
  const rec = (ts, user, session, project, model, inp, out, cr, cw5, cw1, think) =>
    ({ ts, user, session, project, model, inp, out, cr, cw5, cw1, think });

  function parseJSONL(text, user, stem, found) {
    for (const line of text.split("\n")) {
      if (!line.trim()) continue;
      let d; try { d = JSON.parse(line); } catch (e) { continue; }
      const msg = d && d.message;
      if (!msg || typeof msg !== "object") continue;
      const u = msg.usage, model = msg.model || "";
      if (!u || typeof u !== "object" || model.startsWith("<")) continue;
      const cc = u.cache_creation || {};
      const cwTotal = u.cache_creation_input_tokens || 0;
      let cw1 = cc.ephemeral_1h_input_tokens || 0, cw5 = cc.ephemeral_5m_input_tokens || 0;
      if (!Object.keys(cc).length) { cw5 = cwTotal; cw1 = 0; }
      const think = (u.output_tokens_details || {}).thinking_tokens || 0;
      const cwd = d.cwd || "";
      const r = rec(d.timestamp || "", user, d.sessionId || stem, cwd.split("/").filter(Boolean).pop() || "unknown", model,
        u.input_tokens || 0, u.output_tokens || 0, u.cache_read_input_tokens || 0, cw5, cw1, think);
      if (r.inp + r.out + r.cr + r.cw5 + r.cw1 === 0) continue;
      found.set(d.requestId || msg.id || Math.random(), r);
    }
  }
  function csvRows(text) {
    const rows = []; let row = [], cur = "", q = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
      else if (c === '"') q = true;
      else if (c === ",") { row.push(cur); cur = ""; }
      else if (c === "\n" || c === "\r") { if (c === "\r" && text[i + 1] === "\n") i++; row.push(cur); cur = ""; if (row.length > 1 || row[0] !== "") rows.push(row); row = []; }
      else cur += c;
    }
    if (cur !== "" || row.length) { row.push(cur); rows.push(row); }
    return rows;
  }
  function parseCSV(text, defUser) {
    const rows = csvRows(text); if (!rows.length) return [];
    const h = rows[0].map(x => x.trim());
    const out = [];
    for (const r of rows.slice(1)) {
      const g = k => { const i = h.indexOf(k); return i < 0 ? "" : (r[i] || ""); };
      const n = k => { const v = parseFloat(g(k)); return Number.isFinite(v) ? Math.trunc(v) : 0; };
      const x = rec(g("timestamp"), g("user") || defUser, g("task") || "unknown", g("project") || "unknown", g("model"),
        n("input_tokens"), n("output_tokens"), n("cache_read_tokens"), n("cache_write_tokens"), 0, n("thinking_tokens"));
      if (x.inp + x.out + x.cr + x.cw5 + x.cw1 > 0) out.push(x);
    }
    return out;
  }

  function summarize(recs) {
    const blank = () => ({ cost: 0, calls: 0 });
    const by = { user: {}, model: {}, day: {}, session: {} };
    const sessions = new Map(); const total = blank();
    const add = (dim, key, c) => { const a = by[dim][key] || (by[dim][key] = blank()); a.cost += c; a.calls++; };
    for (const r of recs) {
      const c = costOf(r), sk = r.user + "\u0000" + r.session;
      add("user", r.user, c); add("model", r.model || "unknown", c); add("day", (r.ts || "unknown").slice(0, 10), c); add("session", sk, c);
      total.cost += c; total.calls++;
      if (!sessions.has(sk)) sessions.set(sk, []);
      sessions.get(sk).push(r);
    }
    return { total, by, sessions };
  }
  const sum = (a, f) => a.reduce((s, x) => s + f(x), 0);
  function median(a) { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; }
  function sessionStats(rs) {
    const n = rs.length, fresh = sum(rs, r => r.inp + r.cw5 + r.cw1), cr = sum(rs, r => r.cr);
    const ctx = rs.map(r => r.inp + r.cr + r.cw5 + r.cw1), out = sum(rs, r => r.out), think = sum(rs, r => r.think);
    const cnt = {}; rs.forEach(r => cnt[r.model] = (cnt[r.model] || 0) + 1);
    const model = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a])[0];
    return { calls: n, cost: sum(rs, r => costOf(r)), hit: cr + fresh ? cr / (cr + fresh) : 1, avgCtx: sum(ctx, x => x) / n, ctx,
      avgOut: out / n, out, think, model, fresh, cr, project: rs[0].project };
  }
  function detect(summary) {
    const findings = [], stats = new Map();
    for (const [k, rs] of summary.sessions) stats.set(k, sessionStats(rs));
    const costs = [...stats.values()].map(s => s.cost), med = costs.length ? median(costs) : 0;
    for (const [k, s] of stats) {
      const rs = summary.sessions.get(k), p = priceFor(s.model), [user, session] = k.split("\u0000");
      const base = { user, session, project: s.project, sessionCost: s.cost, approval: "Needs human approval" };
      if (s.calls >= 10 && s.avgCtx >= 20000 && s.hit < 0.6) {
        const fr = sum(rs, r => r.inp), c5 = sum(rs, r => r.cw5), c1 = sum(rs, r => r.cw1), all = fr + c5 + c1;
        const blended = all ? (fr * p.input + c5 * p.cache_write_5m + c1 * p.cache_write_1h) / all : 0;
        const shift = Math.max(0, TARGET_HIT * (all + s.cr) - s.cr);
        findings.push({ ...base, kind: "Low cache hit rate", estSaving: shift * (blended - p.cache_read) / 1e6,
          detail: `Only ${Math.round(s.hit * 100)}% of input tokens were cache reads across ${s.calls} calls (avg context ${Math.round(s.avgCtx).toLocaleString("en-US")} tokens).`,
          fix: "Keep the system prompt, tool list and instruction files stable and at the start of the prompt so prompt caching can hit; avoid editing them mid-session. What-if: a 90% hit rate." });
      }
      if (family(s.model) === "opus" && s.calls >= 10 && s.avgOut < 500) {
        const cheaper = sum(rs, r => costOf(r, "sonnet"));
        findings.push({ ...base, kind: "Premium model on light work", estSaving: Math.max(0, s.cost - cheaper),
          detail: `Premium model used for ${s.calls} calls averaging only ${Math.round(s.avgOut).toLocaleString("en-US")} output tokens.`,
          fix: "Route short or routine tasks to a mid-tier model; keep the premium model for hard reasoning. Re-test quality on a few tasks first." });
      }
      if (s.avgCtx >= BASELINE_CTX) {
        const excess = sum(s.ctx, c => Math.max(0, c - BASELINE_CTX));
        findings.push({ ...base, kind: "Bloated context", estSaving: excess * p.cache_read / 1e6,
          detail: `Average context is ${Math.round(s.avgCtx).toLocaleString("en-US")} tokens per call (> ${BASELINE_CTX.toLocaleString("en-US")}).`,
          fix: "Compact or restart long sessions, trim oversized instruction files, load only the tool definitions the task needs, and avoid pasting whole files. Upper-bound estimate." });
      }
      if (s.out > 5000 && s.think / s.out > 0.7 && s.calls >= 10) {
        findings.push({ ...base, kind: "Heavy extended thinking", estSaving: 0.5 * s.think * p.output / 1e6,
          detail: `${Math.round(s.think / s.out * 100)}% of output tokens were thinking tokens over ${s.calls} calls.`,
          fix: "Lower the reasoning effort or thinking budget for routine tasks. Heuristic: assumes half the thinking is avoidable." });
      }
      if (med && s.cost > Math.max(3 * med, 1) && s.calls >= 20) {
        findings.push({ ...base, kind: "Outlier session", estSaving: 0,
          detail: `Costs $${s.cost.toFixed(2)}, about ${(s.cost / med).toFixed(1)}x the median session ($${med.toFixed(2)}) over ${s.calls} calls.`,
          fix: "Review this session for retry loops, repeated tool output, or an agent that should have stopped earlier. No estimate given." });
      }
    }
    const per = new Map();
    findings.forEach(f => per.set(f.user + "\u0000" + f.session, (per.get(f.user + "\u0000" + f.session) || 0) + f.estSaving));
    let potential = 0; for (const [k, v] of per) potential += Math.min(v, 0.8 * stats.get(k).cost);
    findings.sort((a, b) => b.estSaving - a.estSaving);
    return { findings, potential };
  }

  const api = { PRICES, parseJSONL, parseCSV, summarize, detect, costOf };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.Tokenscope = api;
})(typeof window !== "undefined" ? window : globalThis);
