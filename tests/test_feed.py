import csv
import json
from pathlib import Path
import tempfile
import unittest

from scripts.generate_feed import generate

ROOT = Path(__file__).resolve().parents[1]


class FeedTests(unittest.TestCase):
    def check_feed(self, root):
        snapshot = json.loads((root / "latest_run.json").read_text(encoding="utf-8"))
        self.assertTrue(snapshot["synthetic"])
        self.assertEqual(snapshot["capital_actions"], "DISABLED")
        self.assertEqual(snapshot["broker_execution"], "DISABLED")
        self.assertIn(snapshot["run_id"], (root / "latest_run.md").read_text(encoding="utf-8"))
        tables = {}
        for name in snapshot["files"]:
            with (root / name).open(encoding="utf-8", newline="") as handle:
                tables[name] = list(csv.DictReader(handle))
            self.assertTrue(tables[name])
            self.assertTrue(all(row["run_id"] == snapshot["run_id"] for row in tables[name]))
        candidates = tables["market_candidates.csv"]
        lifecycle = tables["entry_lifecycle.csv"]
        self.assertEqual(snapshot["candidate_count"], len(candidates))
        self.assertTrue(all(row["ticker"].startswith("TEST_") for row in candidates))
        self.assertEqual({row["ticker"] for row in candidates}, {row["ticker"] for row in lifecycle})
        self.assertEqual(snapshot["entry_setup_count"], sum(row["entry_state"] == "ENTRY_SETUP" for row in lifecycle))
        self.assertEqual(snapshot["entry_ready_count"], sum(row["entry_state"] == "ENTRY_READY" for row in lifecycle))
        self.assertEqual(snapshot["entry_ready_count"], 0)
        sources = tables["source_health.csv"]
        self.assertTrue(all(row["status"] == "SUCCESS" for row in sources if row["required"] == "Yes"))
        self.assertTrue(any(row["required"] == "No" and row["status"] == "DEGRADED" for row in sources))
        self.assertEqual(snapshot["source_gate"], "DEGRADED")
        return snapshot

    def test_repository_feed(self):
        self.check_feed(ROOT / "feed")

    def test_sequential_updates(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            generate(out, "HELLO-WORLD-101-A1", "2026-01-01T00:00:00Z", 1, 1)
            first = self.check_feed(out)
            generate(out, "HELLO-WORLD-102-A1", "2026-01-02T00:00:00Z", 2, 1)
            second = self.check_feed(out)
            self.assertNotEqual(first["run_id"], second["run_id"])
            self.assertNotEqual(first["generated_at_utc"], second["generated_at_utc"])
            self.assertEqual(second["github_run_number"], 2)


if __name__ == "__main__":
    unittest.main()
