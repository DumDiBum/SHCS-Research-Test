"""Generate a small public feed of exclusively fictional test records."""
import argparse
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write_csv(path, fieldnames, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def generate(out, run_id, generated_at, run_number, run_attempt):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    candidates = [
        {"run_id": run_id, "ticker": "TEST_ALPHA", "candidate_score": 82, "recommendation": "CONSIDER_ENTRY"},
        {"run_id": run_id, "ticker": "TEST_BETA", "candidate_score": 64, "recommendation": "WATCH"},
        {"run_id": run_id, "ticker": "TEST_GAMMA", "candidate_score": 51, "recommendation": "WATCH"},
    ]
    lifecycle = [
        {"run_id": run_id, "ticker": "TEST_ALPHA", "entry_state": "ENTRY_SETUP", "eligibility": "SETUP_ONLY", "reason": "FUNDAMENTAL_GATE_PENDING"},
        {"run_id": run_id, "ticker": "TEST_BETA", "entry_state": "ENTRY_WATCH", "eligibility": "SETUP_ONLY", "reason": "TECHNICAL_CONFIRMATION_PENDING"},
        {"run_id": run_id, "ticker": "TEST_GAMMA", "entry_state": "ENTRY_WATCH", "eligibility": "BLOCKED", "reason": "SYNTHETIC_GATE_BLOCK"},
    ]
    sources = [
        {"run_id": run_id, "source": source, "required": required, "status": status}
        for source, required, status in (
            ("Stock", "Yes", "SUCCESS"), ("SEC", "Yes", "SUCCESS"),
            ("Fundamental", "Yes", "SUCCESS"), ("Congress", "No", "SUCCESS"),
            ("Reddit", "No", "DEGRADED"),
        )
    ]
    write_csv(out / "market_candidates.csv", list(candidates[0]), candidates)
    write_csv(out / "entry_lifecycle.csv", list(lifecycle[0]), lifecycle)
    write_csv(out / "source_health.csv", list(sources[0]), sources)
    snapshot = {
        "schema_version": 1,
        "synthetic": True,
        "message": "Hello World - SHCS Research connectivity test",
        "run_id": run_id,
        "generated_at_utc": generated_at,
        "github_run_number": run_number,
        "github_run_attempt": run_attempt,
        "data_status": "SYNTHETIC_READY" if generated_at else "INITIAL_FIXTURE",
        "source_gate": "DEGRADED",
        "candidate_count": len(candidates),
        "entry_setup_count": 1,
        "entry_ready_count": 0,
        "capital_actions": "DISABLED",
        "broker_execution": "DISABLED",
        "files": ["market_candidates.csv", "entry_lifecycle.csv", "source_health.csv"],
    }
    (out / "latest_run.json").write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    (out / "latest_run.md").write_text(
        "# Latest synthetic run\n\n"
        "**SYNTHETIC TEST DATA ONLY. No real SHCS data.**\n\n"
        f"- Run marker: `{run_id}`\n"
        f"- Generated UTC: {generated_at or 'Not run yet (initial fixture)'}\n"
        f"- GitHub run number / attempt: {run_number} / {run_attempt}\n"
        f"- Data status: {snapshot['data_status']}\n"
        "- Source gate: DEGRADED (optional Reddit degraded; required sources healthy)\n"
        "- Candidates: 3\n- ENTRY_SETUP: 1\n- ENTRY_READY: 0\n"
        "- Capital actions: DISABLED\n- Broker execution: DISABLED\n\n"
        "| Ticker | Candidate score | Recommendation | Entry state |\n"
        "|---|---:|---|---|\n"
        + "".join(f"| {c['ticker']} | {c['candidate_score']} | {c['recommendation']} | {e['entry_state']} |\n" for c, e in zip(candidates, lifecycle))
        + "\nCheck the GitHub Actions conclusion separately. This is a generated data snapshot, not a workflow status.\n",
        encoding="utf-8",
    )
    print(f"SYNTHETIC_FEED_READY run_id={run_id} candidates=3 entry_ready=0")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "feed")
    parser.add_argument("--initial", action="store_true", help="Write the baseline fixture")
    args = parser.parse_args()
    if args.initial:
        generate(args.out, "HELLO-WORLD-000", None, 0, 0)
    else:
        run = os.environ.get("GITHUB_RUN_ID", "")
        number = os.environ.get("GITHUB_RUN_NUMBER", "")
        attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "")
        if not all(value.isascii() and value.isdecimal() and int(value) > 0 for value in (run, number, attempt)):
            parser.error("Valid GitHub run ID, number and attempt are required")
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        generate(args.out, f"HELLO-WORLD-{run}-A{attempt}", stamp, int(number), int(attempt))


if __name__ == "__main__":
    main()
