"""Aggregate multiple tool-call LoRA probe runs."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


DEFAULT_LANES = [
    "base_tool",
    "base_tool_repaired",
    "source_tool",
    "source_tool_repaired",
    "adapter_tool",
    "adapter_tool_repaired",
    "adapter_source_tool",
    "adapter_source_tool_repaired",
    "source_tool_induced_guard",
    "adapter_source_tool_induced_guard",
    "source_tool_numeric_guard",
    "adapter_source_tool_numeric_guard",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def aggregate_runs(run_dirs: list[Path]) -> dict[str, Any]:
    records: list[tuple[Path, dict[str, Any]]] = []

    for run_dir in run_dirs:
        for rec in load_jsonl(run_dir / "records.jsonl"):
            records.append((run_dir, rec))

    found_lanes = {
        lane
        for _, rec in records
        for lane in rec.get("lanes", {})
    }
    lanes = [lane for lane in DEFAULT_LANES if lane in found_lanes]
    vals = {lane: [] for lane in lanes}
    clean = {lane: 0 for lane in lanes}
    wins = {lane: 0 for lane in lanes if lane != "base_tool"}
    by_contract: dict[str, dict[str, Any]] = {}
    failures: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for run_dir, rec in records:
        contract_id = rec["contract_id"]
        if contract_id not in by_contract:
            by_contract[contract_id] = {
                "scores": {lane: [] for lane in lanes},
                "clean": {lane: 0 for lane in lanes},
            }
        base_score = rec["lanes"]["base_tool"]["domain_validation"]["score"]
        for lane in lanes:
            if lane not in rec["lanes"]:
                continue
            validation = rec["lanes"][lane]["domain_validation"]
            score = validation["score"]
            vals[lane].append(score)
            clean[lane] += int(validation["passed"])
            by_contract[contract_id]["scores"][lane].append(score)
            by_contract[contract_id]["clean"][lane] += int(validation["passed"])
            if lane != "base_tool" and score > base_score + 0.05:
                wins[lane] += 1
            if lane == "adapter_source_tool" and not validation["passed"]:
                failures[rec["task_id"]].append({
                    "run": run_dir.name,
                    "contract_id": contract_id,
                    "score": score,
                    "parsed_plan": validation["parsed_plan"],
                    "failed_checks": [
                        check for check in validation["checks"]
                        if not check["passed"]
                    ],
                })

    n_records = len(records)
    return {
        "run_dirs": [str(path) for path in run_dirs],
        "n_runs": len(run_dirs),
        "n_seed_cases": n_records,
        "lanes": lanes,
        "mean_scores": {
            lane: round(sum(scores) / len(scores), 3) if scores else None
            for lane, scores in vals.items()
        },
        "clean_cases": {lane: clean[lane] for lane in lanes},
        "clean_case_totals": {lane: f"{clean[lane]}/{len(vals[lane])}" for lane in lanes},
        "wins_vs_base_tool": wins,
        "by_contract": {
            contract_id: {
                "n_seed_cases": len(data["scores"]["base_tool"]),
                "mean_scores": {
                    lane: round(sum(scores) / len(scores), 3) if scores else None
                    for lane, scores in data["scores"].items()
                },
                "clean_cases": data["clean"],
                "clean_case_totals": {
                    lane: f"{data['clean'][lane]}/{len(data['scores'][lane])}"
                    for lane in lanes
                },
            }
            for contract_id, data in sorted(by_contract.items())
        },
        "adapter_source_failures": dict(sorted(failures.items())),
    }


def write_markdown(summary: dict[str, Any], path: Path) -> None:
    lines = [
        "# Tool-Call LoRA Probe Aggregate",
        "",
        f"Runs: `{summary['n_runs']}`",
        f"Seed-cases: `{summary['n_seed_cases']}`",
        "",
        "## Aggregate",
        "",
        "| lane | mean | clean cases | wins vs base_tool |",
        "|---|---:|---:|---:|",
    ]
    for lane in summary["lanes"]:
        wins = "-" if lane == "base_tool" else str(summary["wins_vs_base_tool"].get(lane, 0))
        lines.append(
            f"| `{lane}` | {summary['mean_scores'][lane]:.3f} | "
            f"{summary['clean_case_totals'][lane]} | {wins} |"
        )
    lines.extend(["", "## By Contract", ""])
    for contract_id, data in summary["by_contract"].items():
        lines.extend([
            f"### {contract_id}",
            "",
            "| lane | mean | clean cases |",
            "|---|---:|---:|",
        ])
        for lane in summary["lanes"]:
            lines.append(
                f"| `{lane}` | {data['mean_scores'][lane]:.3f} | "
                f"{data['clean_case_totals'][lane]} |"
            )
        lines.append("")
    lines.extend(["## Adapter+Source Failures", ""])
    if not summary["adapter_source_failures"]:
        lines.append("None.")
    for task_id, failures in summary["adapter_source_failures"].items():
        lines.append(f"### {task_id}")
        lines.append("")
        for failure in failures:
            lines.append(
                f"- `{failure['run']}` score `{failure['score']}` failed "
                + ", ".join(check["name"] for check in failure["failed_checks"])
            )
        lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dirs", nargs="+")
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-md", required=True)
    args = ap.parse_args()

    summary = aggregate_runs([Path(path) for path in args.run_dirs])
    Path(args.out_json).write_text(json.dumps(summary, indent=2) + "\n")
    write_markdown(summary, Path(args.out_md))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
