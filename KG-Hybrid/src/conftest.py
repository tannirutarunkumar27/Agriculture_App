"""The test_*.py files under KG-Hybrid/src are legacy experiment SCRIPTS (no assertions, need torch + weights).
Keep pytest from collecting/executing them. Real tests live in tests/ and KG-Hybrid/tests/."""

collect_ignore_glob = ["*test_*.py", "*/test_*.py", "*/*/test_*.py"]
