// Reads {data, requests} JSON on stdin, prints the in-browser engine's result for each request (or {"error": msg}). Used by tests/test_engine_js_parity.py.
import { Advisor } from "../../app/web/engine.js";
let s = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => (s += c));
process.stdin.on("end", () => {
  const { data, requests } = JSON.parse(s);
  const adv = new Advisor(data);
  const out = requests.map((r) => { try { return adv.advise(r); } catch (e) { return { error: String(e.message) }; } });
  process.stdout.write(JSON.stringify(out));
});
