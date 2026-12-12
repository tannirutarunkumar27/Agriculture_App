import datetime as dt, subprocess, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import send_whatsapp as w

class T(unittest.TestCase):
    def setUp(self): self.plan = w.load_plan()
    def test_day_number(self):
        self.assertEqual(w.day_number("2026-12-01", dt.date(2026, 12, 1)), 1)
        self.assertEqual(w.day_number("2026-12-01", dt.date(2026, 12, 14)), 14)
    def test_every_day_fits_whatsapp_limit(self):
        for n in range(1, 15):
            m = w.build_message(self.plan, n, "https://example.com/x")
            self.assertLessEqual(len(m), w.MAX_BODY); self.assertIn(f"Day {n}/14", m)
    def test_before_and_after_sprint(self):
        self.assertIn("starts in", w.build_message(self.plan, 0))
        self.assertIn("finished", w.build_message(self.plan, 15))
    def test_missing_env_fails_loudly(self):
        r = subprocess.run([sys.executable, str(Path(w.__file__)), "--day", "1"], capture_output=True,
                           text=True, env={"PATH": ""})
        self.assertEqual(r.returncode, 2); self.assertIn("Missing", r.stderr)
    def test_dry_run_prints(self):
        r = subprocess.run([sys.executable, str(Path(w.__file__)), "--dry-run", "--day", "3"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0); self.assertIn("Day 3/14", r.stdout)

if __name__ == "__main__": unittest.main()
