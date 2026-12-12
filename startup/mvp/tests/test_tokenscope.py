import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tokenscope as t

PRICES = t.load_prices()


def line(req, model, inp, out, cr, cw, sess="s1", ts="2026-12-01T10:00:00Z", think=0):
    return json.dumps({"type": "assistant", "sessionId": sess, "requestId": req,
        "timestamp": ts, "cwd": "/x/proj",
        "message": {"model": model, "usage": {"input_tokens": inp, "output_tokens": out,
            "cache_read_input_tokens": cr, "cache_creation_input_tokens": cw,
            "cache_creation": {"ephemeral_5m_input_tokens": cw, "ephemeral_1h_input_tokens": 0},
            "output_tokens_details": {"thinking_tokens": think}}}})


class Tests(unittest.TestCase):
    def test_cost_math_sonnet(self):
        r = t._rec("", "u", "s", "p", "claude-sonnet-x", 1_000_000, 1_000_000, 1_000_000, 1_000_000, 0, 0)
        self.assertAlmostEqual(t.cost_of(r, PRICES), 3 + 15 + 0.30 + 3.75)

    def test_unknown_model_uses_default(self):
        self.assertEqual(t.price_for("mystery-9", PRICES), PRICES["default"])

    def test_parse_dedupes_streaming_partials_and_skips_synthetic(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.jsonl").write_text("\n".join([
                line("r1", "claude-sonnet-5", 2, 10, 0, 500),
                line("r1", "claude-sonnet-5", 2, 99, 0, 500),   # later partial wins
                line("r2", "<synthetic>", 5, 5, 0, 0),
                "not json",
                line("r3", "claude-sonnet-5", 2, 20, 500, 0),
            ]))
            recs = t.parse_claude_logs(d, "me")
        self.assertEqual(len(recs), 2)
        self.assertEqual(sorted(r["out"] for r in recs), [20, 99])
        self.assertEqual(recs[0]["project"], "proj")

    def test_labels_off_by_default_never_reads_prompt_text(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.jsonl").write_text("\n".join([
                json.dumps({"type": "user", "sessionId": "s1", "message": {"content": "SECRET plan"}}),
                line("r1", "claude-sonnet-5", 2, 10, 0, 500)]))
            self.assertEqual(t.parse_claude_logs(d, "me")[0]["label"], "")
            self.assertEqual(t.parse_claude_logs(d, "me", labels=True)[0]["label"], "SECRET plan")

    def _summ(self, recs):
        s = t.summarize(recs, PRICES)
        return t.detect(s, PRICES)

    def test_flags_low_cache_and_premium(self):
        recs = [t._rec("2026-12-01", "bob", "s1", "p", "claude-opus-4", 10, 100, 5_000, 40_000, 0, 0)
                for _ in range(12)]
        findings, potential, _ = self._summ(recs)
        kinds = {f["kind"] for f in findings}
        self.assertIn("Low cache hit rate", kinds)
        self.assertIn("Premium model on light work", kinds)
        self.assertTrue(all(f["approval"] == "Needs human approval" for f in findings))
        self.assertGreater(potential, 0)

    def test_healthy_session_not_flagged(self):
        recs = [t._rec("2026-12-01", "al", "s1", "p", "claude-sonnet-5", 5, 800, 38_000, 2_000, 0, 0)
                for _ in range(15)]
        findings, potential, _ = self._summ(recs)
        self.assertEqual(findings, [])

    def test_potential_capped_below_total_cost(self):
        recs = [t._rec("2026-12-01", "bob", "s1", "p", "claude-opus-4", 10, 100, 5_000, 200_000, 0, 0)
                for _ in range(12)]
        s = t.summarize(recs, PRICES)
        _, potential, _ = t.detect(s, PRICES)
        self.assertLessEqual(potential, 0.8 * s["total"]["cost"] + 1e-9)

    def test_csv_and_since_filter(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "u.csv"
            p.write_text("timestamp,user,task,model,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens\n"
                         "2026-12-01T00:00:00Z,a,t1,claude-haiku,10,5,0,0\n"
                         "2026-12-05T00:00:00Z,a,t1,claude-haiku,10,5,0,0\n")
            recs = t.parse_csv(p, "x")
        self.assertEqual(len(recs), 2)
        self.assertEqual(len(t.filter_since(recs, "2026-12-03")), 1)

    def test_html_report_escapes(self):
        recs = [t._rec("2026-12-01", "<b>x</b>", "s1", "p", "claude-opus-4", 10, 100, 5_000, 40_000, 0, 0, "<script>")
                for _ in range(12)]
        s = t.summarize(recs, PRICES)
        f, pot, _ = t.detect(s, PRICES)
        out = t.html_report(s, f, pot, PRICES, None)
        self.assertNotIn("<script>", out)
        self.assertNotIn("<b>x</b>", out)


if __name__ == "__main__":
    unittest.main()
