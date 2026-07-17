"""Gate a user-domain learning trial.

The gate separates three claims:

1. system learning signal: full factory beats base on held-out tasks,
2. weights contribution: adapter improves the same tool/full surfaces,
3. production quality: artifacts and domain validators pass strictly.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def artifact_failed(lane_rec: dict[str, Any]) -> bool:
    validation = lane_rec.get("artifact_validation")
    return bool(validation and validation.get("passed") is False)


def executable_failed(lane_rec: dict[str, Any]) -> bool:
    checks = lane_rec.get("domain_validation", {}).get("checks", [])
    executable_checks = [
        check
        for check in checks
        if check.get("name", "").startswith(("sql_", "decision_", "spreadsheet_"))
    ]
    return bool(executable_checks and any(not check.get("passed") for check in executable_checks))


def meta_failed(lane_rec: dict[str, Any]) -> bool:
    return "meta_or_placeholder_language" in lane_rec.get("domain_validation", {}).get("issues", [])


def lane_strictly_passed(lane_rec: dict[str, Any]) -> bool:
    return (
        bool(lane_rec.get("domain_validation", {}).get("passed"))
        and not artifact_failed(lane_rec)
        and not executable_failed(lane_rec)
        and not meta_failed(lane_rec)
    )


def selection_rank(lane_rec: dict[str, Any]) -> tuple[int, int, float]:
    score = lane_rec.get("domain_validation", {}).get("score", 0.0) or 0.0
    clean = not artifact_failed(lane_rec) and not executable_failed(lane_rec) and not meta_failed(lane_rec)
    return (int(lane_strictly_passed(lane_rec)), int(clean), float(score))


def select_validated_lane(lanes: dict[str, Any], candidates: tuple[str, ...], selected_alias: str) -> tuple[str, str, dict[str, Any]]:
    available = [lane for lane in candidates if lane in lanes]
    if not available:
        if selected_alias in lanes:
            selected_from = lanes[selected_alias].get("selected_from", selected_alias)
            return selected_alias, selected_from, lanes[selected_alias]
        raise KeyError(f"missing candidate lanes: {', '.join(candidates)}")
    best = available[0]
    best_rank = selection_rank(lanes[best])
    for lane in available[1:]:
        rank = selection_rank(lanes[lane])
        if rank > best_rank:
            best = lane
            best_rank = rank
    if selected_alias in lanes:
        return selected_alias, best, lanes[best]
    return best, best, lanes[best]


def evaluate(run_dir: Path, *, eps: float = 0.05, min_system_delta: float = 0.20) -> dict[str, Any]:
    records = load_jsonl(run_dir / "records.jsonl")
    rows = []
    system_deltas = []
    production_deltas = []
    adapter_tool_deltas = []
    full_adapter_deltas = []
    artifact_failures = 0
    executable_failures = 0
    strict_domain_failures = 0
    production_strict_failures = 0
    production_artifact_failures = 0
    production_executable_failures = 0
    production_meta_failures = 0
    meta_failures = 0

    for rec in records:
        lanes = rec["lanes"]
        full_lane, full_selected_from, full_rec = select_validated_lane(
            lanes,
            (
                "full",
                "full_repaired",
                "full_constrained_repaired",
                "full_sql_tool",
                "full_decision_tool",
                "full_extracted_decision_tool",
            ),
            "full_selected",
        )
        full_adapter_lane, full_adapter_selected_from, full_adapter_rec = select_validated_lane(
            lanes,
            (
                "full_with_adapter",
                "full_with_adapter_repaired",
                "full_with_adapter_constrained_repaired",
                "full_with_adapter_sql_tool",
                "full_with_adapter_decision_tool",
                "full_with_adapter_extracted_decision_tool",
            ),
            "full_with_adapter_selected",
        )
        base = lanes["base"]["domain_validation"]["score"]
        full = full_rec["domain_validation"]["score"]
        tools = lanes.get("tools_only", {}).get("domain_validation", {}).get("score")
        adapter_tools = lanes.get("adapter_tools", {}).get("domain_validation", {}).get("score")
        full_adapter = full_adapter_rec["domain_validation"]["score"] if full_adapter_rec else None
        production_rec = lanes.get("production_selected")
        production_lane = "production_selected" if production_rec else full_lane
        production_selected_from = production_rec.get("selected_from", production_lane) if production_rec else full_selected_from
        production_eval_rec = production_rec if production_rec else full_rec
        production_score = production_rec["domain_validation"]["score"] if production_rec else full
        system_delta = round(full - base, 3)
        production_delta = round(production_score - base, 3)
        adapter_tool_delta = round(adapter_tools - tools, 3) if adapter_tools is not None and tools is not None else None
        full_adapter_delta = round(full_adapter - full, 3) if full_adapter is not None else None
        system_deltas.append(system_delta)
        production_deltas.append(production_delta)
        if adapter_tool_delta is not None:
            adapter_tool_deltas.append(adapter_tool_delta)
        if full_adapter_delta is not None:
            full_adapter_deltas.append(full_adapter_delta)

        lane_artifact_failures = [
            lane for lane in ["tools_only", "adapter_tools", full_lane, full_adapter_lane]
            if (
                (lane == full_lane and artifact_failed(full_rec))
                or (lane == full_adapter_lane and artifact_failed(full_adapter_rec))
                or (lane in lanes and artifact_failed(lanes[lane]))
            )
        ]
        artifact_failures += bool(lane_artifact_failures)
        executable_failed_lanes = []
        if executable_failed(full_rec):
            executable_failed_lanes.append(full_lane)
        if full_adapter_rec and executable_failed(full_adapter_rec):
            executable_failed_lanes.append(full_adapter_lane)
        executable_failures += bool(executable_failed_lanes)
        strict_failed_lanes = []
        if not full_rec["domain_validation"].get("passed"):
            strict_failed_lanes.append(full_lane)
        if full_adapter_rec and not full_adapter_rec["domain_validation"].get("passed"):
            strict_failed_lanes.append(full_adapter_lane)
        strict_domain_failures += bool(strict_failed_lanes)
        if production_rec:
            production_strict_failures += not production_rec["domain_validation"].get("passed")
        else:
            production_strict_failures += bool(strict_failed_lanes)
        production_artifact_failures += artifact_failed(production_eval_rec)
        production_executable_failures += executable_failed(production_eval_rec)
        production_meta_failures += meta_failed(production_eval_rec)
        meta_failed_lanes = []
        if "meta_or_placeholder_language" in full_rec["domain_validation"].get("issues", []):
            meta_failed_lanes.append(full_lane)
        if full_adapter_rec and "meta_or_placeholder_language" in full_adapter_rec["domain_validation"].get("issues", []):
            meta_failed_lanes.append(full_adapter_lane)
        meta_failures += bool(meta_failed_lanes)
        rows.append({
            "task_id": rec["task_id"],
            "title": rec["title"],
            "full_lane": full_lane,
            "full_selected_from": full_selected_from,
            "full_adapter_lane": full_adapter_lane,
            "full_adapter_selected_from": full_adapter_selected_from,
            "production_lane": production_lane,
            "production_selected_from": production_selected_from,
            "base": base,
            "full": full,
            "production": production_score,
            "system_delta": system_delta,
            "production_delta": production_delta,
            "adapter_tools_delta_vs_tools": adapter_tool_delta,
            "full_with_adapter_delta_vs_full": full_adapter_delta,
            "artifact_failed_lanes": lane_artifact_failures,
            "executable_failed_lanes": executable_failed_lanes,
            "strict_failed_lanes": strict_failed_lanes,
            "meta_failed_lanes": meta_failed_lanes,
        })

    n = len(rows)
    system_wins = sum(delta > eps for delta in system_deltas)
    system_losses = sum(delta < -eps for delta in system_deltas)
    mean_system_delta = round(sum(system_deltas) / n, 3) if n else None
    mean_production_delta = round(sum(production_deltas) / n, 3) if n else None
    mean_adapter_tool_delta = round(sum(adapter_tool_deltas) / len(adapter_tool_deltas), 3) if adapter_tool_deltas else None
    mean_full_adapter_delta = round(sum(full_adapter_deltas) / len(full_adapter_deltas), 3) if full_adapter_deltas else None
    system_score_gate = (
        mean_system_delta is not None
        and mean_system_delta >= min_system_delta
        and system_wins >= max(1, int(0.75 * n))
        and system_losses == 0
    )
    system_learning_gate = (
        system_score_gate
        and artifact_failures == 0
        and executable_failures == 0
        and meta_failures == 0
    )
    weights_gate = (
        mean_adapter_tool_delta is not None
        and mean_full_adapter_delta is not None
        and mean_adapter_tool_delta > eps
        and mean_full_adapter_delta > eps
        and all((row["adapter_tools_delta_vs_tools"] or 0) >= -eps for row in rows)
        and all((row["full_with_adapter_delta_vs_full"] or 0) >= -eps for row in rows)
    )
    production_quality_gate = (
        production_strict_failures == 0
        and production_artifact_failures == 0
        and production_executable_failures == 0
        and production_meta_failures == 0
    )

    return {
        "run_dir": str(run_dir),
        "n_cases": n,
        "eps": eps,
        "min_system_delta": min_system_delta,
        "mean_system_delta_full_vs_base": mean_system_delta,
        "mean_production_delta_vs_base": mean_production_delta,
        "system_wins": system_wins,
        "system_losses": system_losses,
        "mean_adapter_tools_delta_vs_tools": mean_adapter_tool_delta,
        "mean_full_with_adapter_delta_vs_full": mean_full_adapter_delta,
        "full_lane": rows[0]["full_lane"] if rows and all(row["full_lane"] == rows[0]["full_lane"] for row in rows) else "per_case_selected",
        "full_adapter_lane": (
            rows[0]["full_adapter_lane"]
            if rows and all(row["full_adapter_lane"] == rows[0]["full_adapter_lane"] for row in rows)
            else "per_case_selected"
        ),
        "artifact_failure_tasks": artifact_failures,
        "executable_failure_tasks": executable_failures,
        "strict_domain_failure_tasks": strict_domain_failures,
        "production_strict_failure_tasks": production_strict_failures,
        "production_artifact_failure_tasks": production_artifact_failures,
        "production_executable_failure_tasks": production_executable_failures,
        "production_meta_failure_tasks": production_meta_failures,
        "meta_failure_tasks": meta_failures,
        "system_score_gate_passed": system_score_gate,
        "system_learning_gate_passed": system_learning_gate,
        "weights_gate_passed": weights_gate,
        "production_quality_gate_passed": production_quality_gate,
        "rows": rows,
    }


def write_markdown(gate: dict[str, Any], path: Path) -> None:
    lines = [
        "# Domain Learning Gate",
        "",
        f"Run: `{gate['run_dir']}`",
        "",
        "## Aggregate",
        "",
        f"- Cases: `{gate['n_cases']}`",
        f"- Lead full lane: `{gate['full_lane']}`",
        f"- Lead full+adapter lane: `{gate['full_adapter_lane']}`",
        f"- Full vs base mean delta: `{gate['mean_system_delta_full_vs_base']:+.3f}`",
        f"- Production-selected vs base mean delta: `{gate['mean_production_delta_vs_base']:+.3f}`",
        f"- Full wins/losses: `{gate['system_wins']}/{gate['system_losses']}`",
        f"- Adapter+tools vs tools mean delta: `{gate['mean_adapter_tools_delta_vs_tools']:+.3f}`",
        f"- Full+adapter vs full mean delta: `{gate['mean_full_with_adapter_delta_vs_full']:+.3f}`",
        f"- Artifact failure tasks: `{gate['artifact_failure_tasks']}`",
        f"- Executable failure tasks: `{gate['executable_failure_tasks']}`",
        f"- Strict domain failure tasks: `{gate['strict_domain_failure_tasks']}`",
        f"- Production strict failure tasks: `{gate['production_strict_failure_tasks']}`",
        f"- Production artifact failure tasks: `{gate['production_artifact_failure_tasks']}`",
        f"- Production executable failure tasks: `{gate['production_executable_failure_tasks']}`",
        f"- Production meta failure tasks: `{gate['production_meta_failure_tasks']}`",
        f"- Meta failure tasks: `{gate['meta_failure_tasks']}`",
        f"- System score gate passed: `{gate['system_score_gate_passed']}`",
        f"- System learning gate passed: `{gate['system_learning_gate_passed']}`",
        f"- Weights gate passed: `{gate['weights_gate_passed']}`",
        f"- Production quality gate passed: `{gate['production_quality_gate_passed']}`",
        "",
        "## Rows",
        "",
        "| task | selected full | selected full+adapter | production selected | base | full | production | full-base | production-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|",
    ]
    for row in gate["rows"]:
        lines.append(
            f"| `{row['task_id']}` | `{row['full_selected_from']}` | `{row['full_adapter_selected_from']}` | "
            f"`{row['production_selected_from']}` | "
            f"{row['base']:.3f} | {row['full']:.3f} | {row['production']:.3f} | "
            f"{row['system_delta']:+.3f} | "
            f"{row['production_delta']:+.3f} | "
            f"{row['adapter_tools_delta_vs_tools']:+.3f} | "
            f"{row['full_with_adapter_delta_vs_full']:+.3f} | "
            f"{', '.join(row['artifact_failed_lanes']) or '-'} | "
            f"{', '.join(row['executable_failed_lanes']) or '-'} | "
            f"{', '.join(row['strict_failed_lanes']) or '-'} | "
            f"{', '.join(row['meta_failed_lanes']) or '-'} |"
        )
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--min-system-delta", type=float, default=0.20)
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    gate = evaluate(run_dir, eps=args.eps, min_system_delta=args.min_system_delta)
    (run_dir / "domain_gate.json").write_text(json.dumps(gate, indent=2))
    write_markdown(gate, run_dir / "domain_gate.md")
    print(json.dumps({k: v for k, v in gate.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
