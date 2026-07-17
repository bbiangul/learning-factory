"""Apply numeric guard lanes to existing tool-call LoRA probe runs."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.tool_call_lora_probe import (
    ALL_LANES,
    NUMERIC_GUARD_LANES,
    aggregate,
    expected_result,
    numeric_guard_lane,
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def case_from_record(rec: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": rec["task_id"],
        "contract_id": rec["contract_id"],
        "prompt": rec["prompt"],
        "input": rec["expected_input"],
    }


def apply_numeric_guards(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    guarded = []
    for rec in records:
        next_rec = json.loads(json.dumps(rec))
        case = case_from_record(next_rec)
        for guard_lane, source_lane in NUMERIC_GUARD_LANES.items():
            if source_lane not in next_rec["lanes"]:
                continue
            lane_rec = dict(next_rec["lanes"][source_lane])
            lane_rec["lane"] = source_lane
            next_rec["lanes"][guard_lane] = numeric_guard_lane(case, lane_rec)
            next_rec["lanes"][guard_lane]["guarded_from"] = source_lane
        next_rec["expected_result"] = expected_result(case)
        guarded.append(next_rec)
    return guarded


def write_records(records: list[dict[str, Any]], path: Path) -> None:
    path.write_text("\n".join(json.dumps(rec) for rec in records) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records = apply_numeric_guards(load_jsonl(run_dir / "records.jsonl"))
    write_records(records, out_dir / "records.jsonl")

    for filename in ["probe_config.json", "summary.json", "summary.md"]:
        source = run_dir / filename
        if source.exists():
            target = out_dir / filename
            target.write_text(source.read_text())

    class Args:
        model = records[0].get("model", "google/gemma-4-E4B-it") if records else "google/gemma-4-E4B-it"
        contracts = ["all"]

    # Recompute summary with the new lanes.
    aggregate(records, out_dir, Args())
    print(json.dumps({
        "out_dir": str(out_dir),
        "records": len(records),
        "lanes": ALL_LANES,
    }, indent=2))


if __name__ == "__main__":
    main()
