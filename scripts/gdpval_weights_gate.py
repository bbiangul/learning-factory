"""Promotion gate for GDPval LoRA/weights contribution runs.

This gate is stricter than a lane-vs-base table. It asks whether the adapter
adds value on the same user-visible surface:

  - adapter_tools > tools_only
  - full_with_adapter > full

It also folds in artifact validation and task-specific validators.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def load_judge_scores(run_dir: Path) -> dict[str, dict[str, float]]:
    scores: dict[str, dict[str, float]] = defaultdict(dict)
    for row in load_jsonl(run_dir / "judge.jsonl"):
        scores[row["held_out_task_id"]][row["lane"]] = row["score"]
    return scores


def load_task_validator_failures(run_dir: Path, lanes: set[str]) -> dict[tuple[str, str], list[str]]:
    path = run_dir / "task_validation_summary.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    failures: dict[tuple[str, str], list[str]] = {}
    for row in data.get("rows", []):
        task_id = row["held_out_task_id"]
        for validator_name, lane_results in row.get("validators", {}).items():
            for lane, result in lane_results.items():
                if lane not in lanes or result.get("passed", True):
                    continue
                issues = result.get("issues") or ["failed"]
                failures.setdefault((task_id, lane), []).append(
                    f"{validator_name}: {', '.join(issues)}"
                )
    return failures


def artifact_issues(record: dict[str, Any], lane: str) -> list[str]:
    validation = record.get("lanes", {}).get(lane, {}).get("artifact_validation")
    if not validation:
        return []
    return [] if validation.get("passed") else list(validation.get("issues") or ["artifact_validation_failed"])


def summarize_delta(values: list[float], eps: float) -> dict[str, Any]:
    if not values:
        return {
            "n": 0,
            "mean": None,
            "wins": 0,
            "losses": 0,
            "ties": 0,
        }
    wins = sum(value > eps for value in values)
    losses = sum(value < -eps for value in values)
    return {
        "n": len(values),
        "mean": round(sum(values) / len(values), 3),
        "wins": wins,
        "losses": losses,
        "ties": len(values) - wins - losses,
    }


def evaluate(run_dir: Path, *, eps: float = 0.05, allow_losses: int = 0) -> dict[str, Any]:
    records = load_jsonl(run_dir / "records.jsonl")
    scores = load_judge_scores(run_dir)
    validator_failures = load_task_validator_failures(run_dir, {"adapter_tools", "full_with_adapter"})
    rows = []
    adapter_tool_deltas: list[float] = []
    full_adapter_deltas: list[float] = []
    missing = []

    for record in records:
        task_id = record["held_out_task_id"]
        task_scores = scores.get(task_id, {})
        required = ["base", "tools_only", "adapter_only", "adapter_tools", "full", "full_with_adapter"]
        absent = [lane for lane in required if lane not in task_scores]
        if absent:
            missing.append({"held_out_task_id": task_id, "missing_lanes": absent})
            continue

        adapter_tool_delta = round(task_scores["adapter_tools"] - task_scores["tools_only"], 3)
        full_adapter_delta = round(task_scores["full_with_adapter"] - task_scores["full"], 3)
        adapter_only_delta = round(task_scores["adapter_only"] - task_scores["base"], 3)
        adapter_tool_deltas.append(adapter_tool_delta)
        full_adapter_deltas.append(full_adapter_delta)

        artifact_failures = {
            lane: artifact_issues(record, lane)
            for lane in ["adapter_tools", "full_with_adapter"]
            if artifact_issues(record, lane)
        }
        task_validator_failures = {
            lane: validator_failures.get((task_id, lane), [])
            for lane in ["adapter_tools", "full_with_adapter"]
            if validator_failures.get((task_id, lane), [])
        }
        rows.append({
            "occupation": record["occupation"],
            "held_out_task_id": task_id,
            "tools_only": task_scores["tools_only"],
            "adapter_tools": task_scores["adapter_tools"],
            "adapter_tools_delta_vs_tools": adapter_tool_delta,
            "full": task_scores["full"],
            "full_with_adapter": task_scores["full_with_adapter"],
            "full_with_adapter_delta_vs_full": full_adapter_delta,
            "adapter_only_delta_vs_base": adapter_only_delta,
            "artifact_failures": artifact_failures,
            "task_validator_failures": task_validator_failures,
        })

    adapter_tools_summary = summarize_delta(adapter_tool_deltas, eps)
    full_adapter_summary = summarize_delta(full_adapter_deltas, eps)
    artifact_failure_count = sum(bool(row["artifact_failures"]) for row in rows)
    validator_failure_count = sum(bool(row["task_validator_failures"]) for row in rows)
    large_regressions = [
        row for row in rows
        if row["adapter_tools_delta_vs_tools"] < -eps
        or row["full_with_adapter_delta_vs_full"] < -eps
    ]
    adapter_tools_gate = (
        adapter_tools_summary["mean"] is not None
        and adapter_tools_summary["mean"] > eps
        and adapter_tools_summary["losses"] <= allow_losses
    )
    full_adapter_gate = (
        full_adapter_summary["mean"] is not None
        and full_adapter_summary["mean"] > eps
        and full_adapter_summary["losses"] <= allow_losses
    )
    hygiene_gate = artifact_failure_count == 0 and validator_failure_count == 0 and not missing
    regression_gate = len(large_regressions) <= allow_losses

    return {
        "run_dir": str(run_dir),
        "eps": eps,
        "allow_losses": allow_losses,
        "n_cases": len(rows),
        "missing": missing,
        "adapter_tools_vs_tools": adapter_tools_summary,
        "full_with_adapter_vs_full": full_adapter_summary,
        "artifact_failure_count": artifact_failure_count,
        "task_validator_failure_count": validator_failure_count,
        "large_regression_count": len(large_regressions),
        "adapter_tools_gate_passed": adapter_tools_gate,
        "full_with_adapter_gate_passed": full_adapter_gate,
        "hygiene_gate_passed": hygiene_gate,
        "regression_gate_passed": regression_gate,
        "promotion_gate_passed": (
            adapter_tools_gate
            and full_adapter_gate
            and hygiene_gate
            and regression_gate
        ),
        "rows": rows,
    }


def write_markdown(gate: dict[str, Any], path: Path) -> None:
    at = gate["adapter_tools_vs_tools"]
    fa = gate["full_with_adapter_vs_full"]
    lines = [
        "# GDPval Weights Promotion Gate",
        "",
        f"Run: `{gate['run_dir']}`",
        "",
        "## Aggregate",
        "",
        f"- Cases: `{gate['n_cases']}`",
        f"- Adapter+tools vs tools mean delta: `{at['mean']:+.3f}`" if at["mean"] is not None else "- Adapter+tools vs tools mean delta: `pending`",
        f"- Adapter+tools wins/losses/ties: `{at['wins']}/{at['losses']}/{at['ties']}`",
        f"- Full+adapter vs full mean delta: `{fa['mean']:+.3f}`" if fa["mean"] is not None else "- Full+adapter vs full mean delta: `pending`",
        f"- Full+adapter wins/losses/ties: `{fa['wins']}/{fa['losses']}/{fa['ties']}`",
        f"- Artifact failure count: `{gate['artifact_failure_count']}`",
        f"- Task-validator failure count: `{gate['task_validator_failure_count']}`",
        f"- Large regression count: `{gate['large_regression_count']}`",
        f"- Adapter-tools gate passed: `{gate['adapter_tools_gate_passed']}`",
        f"- Full-adapter gate passed: `{gate['full_with_adapter_gate_passed']}`",
        f"- Hygiene gate passed: `{gate['hygiene_gate_passed']}`",
        f"- Regression gate passed: `{gate['regression_gate_passed']}`",
        f"- Promotion gate passed: `{gate['promotion_gate_passed']}`",
        "",
        "## Rows",
        "",
        "| task | occupation | adapter+tools vs tools | full+adapter vs full | adapter-only vs base | artifact failures | validator failures |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for row in gate["rows"]:
        artifact = "; ".join(
            f"{lane}: {', '.join(issues)}"
            for lane, issues in row["artifact_failures"].items()
        ) or "-"
        validator = "; ".join(
            f"{lane}: {'; '.join(issues)}"
            for lane, issues in row["task_validator_failures"].items()
        ) or "-"
        lines.append(
            f"| `{row['held_out_task_id']}` | {row['occupation']} | "
            f"{row['adapter_tools_delta_vs_tools']:+.3f} | "
            f"{row['full_with_adapter_delta_vs_full']:+.3f} | "
            f"{row['adapter_only_delta_vs_base']:+.3f} | {artifact} | {validator} |"
        )
    if gate["missing"]:
        lines.extend(["", "## Missing Judgements", ""])
        for item in gate["missing"]:
            lines.append(f"- `{item['held_out_task_id']}`: {', '.join(item['missing_lanes'])}")
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--allow-losses", type=int, default=0)
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    gate = evaluate(run_dir, eps=args.eps, allow_losses=args.allow_losses)
    (run_dir / "weights_gate.json").write_text(json.dumps(gate, indent=2))
    write_markdown(gate, run_dir / "weights_gate.md")
    print(json.dumps({key: value for key, value in gate.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
