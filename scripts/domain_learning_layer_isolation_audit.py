"""Audit per-case layer isolation for the learning-factory proof matrix."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_proof_matrix import (
        ADAPTER_USER_LANE_ORDER,
        TOOL_ADAPTER_USER_LANE_ORDER,
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        lane_passed,
        pick_lane,
        trace_selected_source,
    )
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_proof_matrix import (  # type: ignore
        ADAPTER_USER_LANE_ORDER,
        TOOL_ADAPTER_USER_LANE_ORDER,
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        lane_passed,
        pick_lane,
        trace_selected_source,
    )


NORMAL_LAYER_LANES = {
    "base": ("base",),
    "source_rag": ("source_grounded",),
    "skill": ("skill_only",),
    "tools": ("tools_only",),
    "adapter_only": ("adapter_only",),
    "adapter_tools": ("adapter_tools",),
    "full": ("full",),
}
TOOL_LAYER_LANES = {
    "base": ("base_tool",),
    "source_rag": ("source_tool",),
    "tools": ("source_tool_induced_guard", "source_tool_numeric_guard", "source_tool_repaired", "source_tool"),
    "adapter_only": ("adapter_tool",),
    "adapter_tools": (
        "adapter_source_tool_induced_guard",
        "adapter_source_tool_numeric_guard",
        "adapter_source_tool_repaired",
        "adapter_source_tool",
    ),
    "full": ("source_tool_repaired", "source_tool"),
}
TOOL_LEAF_MARKERS = (
    "_tool",
    "_guard",
    "sql_tool",
    "decision_tool",
    "extracted_decision_tool",
)
REPAIR_LEAF_MARKERS = (
    "repaired",
    "constrained",
    "sql_tool",
    "decision_tool",
    "extracted_decision_tool",
    "guard",
)
NORMAL_REPAIR_LANES = (
    "full_constrained_repaired",
    "full_repaired",
)
TOOL_REPAIR_LANES = (
    "source_tool_numeric_guard",
    "source_tool_induced_guard",
    "source_tool_repaired",
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def score(lane: dict[str, Any] | None) -> float | None:
    if not lane:
        return None
    value = lane.get("domain_validation", {}).get("score")
    return float(value) if value is not None else None


def first_lane(lanes: dict[str, Any], names: tuple[str, ...]) -> tuple[str, dict[str, Any]] | tuple[None, None]:
    for name in names:
        if name in lanes:
            return name, lanes[name]
    return None, None


def best_lane(lanes: dict[str, Any], names: tuple[str, ...]) -> tuple[str, dict[str, Any]] | tuple[None, None]:
    candidates = [
        (name, lanes[name])
        for name in names
        if name in lanes and score(lanes[name]) is not None
    ]
    if not candidates:
        return None, None
    return max(candidates, key=lambda item: score(item[1]) or 0.0)


def delta(a: float | None, b: float | None) -> float | None:
    return round(a - b, 3) if a is not None and b is not None else None


def is_positive(value: float | None, threshold: float = 0.05) -> bool:
    return value is not None and value > threshold


def is_tool_leaf(name: str) -> bool:
    return any(marker in name for marker in TOOL_LEAF_MARKERS)


def is_repair_or_selection_leaf(name: str) -> bool:
    return any(marker in name for marker in REPAIR_LEAF_MARKERS)


def summarize_case(rec: dict[str, Any], domain: str) -> dict[str, Any]:
    lanes = rec["lanes"]
    is_tool_run = "base_tool" in lanes
    layer_lanes = TOOL_LAYER_LANES if is_tool_run else NORMAL_LAYER_LANES
    user_order = TOOL_USER_LANE_ORDER if is_tool_run else USER_LANE_ORDER
    adapter_user_order = TOOL_ADAPTER_USER_LANE_ORDER if is_tool_run else ADAPTER_USER_LANE_ORDER
    repair_lanes = TOOL_REPAIR_LANES if is_tool_run else NORMAL_REPAIR_LANES
    unrepaired_full_lane_name = "source_tool" if is_tool_run else "full"

    selected_lane, selected_rec = pick_lane(lanes, user_order)
    adapter_selected_lane, adapter_selected_rec = first_lane(lanes, adapter_user_order)
    if not is_tool_run:
        selected_leaf = trace_selected_source(lanes, selected_lane, selected_rec)
        adapter_selected_leaf = (
            trace_selected_source(lanes, adapter_selected_lane, adapter_selected_rec)
            if adapter_selected_lane and adapter_selected_rec
            else None
        )
    else:
        selected_leaf = selected_lane
        adapter_selected_leaf = adapter_selected_lane

    lane_lookup: dict[str, tuple[str | None, dict[str, Any] | None]] = {
        layer: first_lane(lanes, choices)
        for layer, choices in layer_lanes.items()
    }
    scores = {layer: score(lane_rec) for layer, (_, lane_rec) in lane_lookup.items()}
    selected_score = score(selected_rec)
    adapter_selected_score = score(adapter_selected_rec)
    base_score = scores["base"]
    full_score = scores.get("full")
    tools_score = scores.get("tools")
    repair_lane, repair_rec = best_lane(lanes, repair_lanes)
    repair_score = score(repair_rec)
    unrepaired_full_score = score(lanes.get(unrepaired_full_lane_name))

    return {
        "domain": domain,
        "task_id": rec["task_id"],
        "is_tool_contract_run": is_tool_run,
        "repair_lane": repair_lane,
        "repair_baseline_lane": unrepaired_full_lane_name,
        "selected_lane": selected_lane,
        "selected_leaf": selected_leaf,
        "selected_score": selected_score,
        "selected_passed": lane_passed(selected_rec),
        "adapter_selected_lane": adapter_selected_lane,
        "adapter_selected_leaf": adapter_selected_leaf,
        "adapter_selected_score": adapter_selected_score,
        "scores": scores,
        "deltas": {
            "source_rag_vs_base": delta(scores.get("source_rag"), base_score),
            "skill_vs_base": delta(scores.get("skill"), base_score),
            "tools_vs_base": delta(tools_score, base_score),
            "adapter_only_vs_base": delta(scores.get("adapter_only"), base_score),
            "adapter_tools_vs_tools": delta(scores.get("adapter_tools"), tools_score),
            "repair_vs_full": delta(repair_score, unrepaired_full_score),
            "selected_vs_base": delta(selected_score, base_score),
            "selected_vs_full": delta(selected_score, full_score),
            "adapter_selected_vs_selected": delta(adapter_selected_score, selected_score),
        },
    }


def mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 3) if values else None


def metric_summary(cases: list[dict[str, Any]], key: str) -> dict[str, Any]:
    values = [case["deltas"][key] for case in cases if case["deltas"].get(key) is not None]
    return {
        "present_cases": len(values),
        "positive_cases": sum(is_positive(value) for value in values),
        "negative_cases": sum(value < -0.05 for value in values),
        "zeroish_cases": sum(-0.05 <= value <= 0.05 for value in values),
        "mean_delta": mean(values),
    }


def summarize_run(matrix_run: dict[str, Any]) -> dict[str, Any]:
    run_dir = Path(matrix_run["run_dir"])
    cases = [
        summarize_case(rec, matrix_run["domain"])
        for rec in load_jsonl(run_dir / "records.jsonl")
    ]
    selected_sources = Counter(case["selected_leaf"] for case in cases)
    adapter_sources = Counter(case["adapter_selected_leaf"] for case in cases if case["adapter_selected_leaf"])
    repair_sources = Counter(case["repair_lane"] for case in cases if case.get("repair_lane"))
    return {
        "domain": matrix_run["domain"],
        "run_dir": matrix_run["run_dir"],
        "n_cases": len(cases),
        "selected_wins_vs_base": sum(is_positive(case["deltas"]["selected_vs_base"]) for case in cases),
        "selected_clean_cases": sum(case["selected_passed"] for case in cases),
        "selected_sources": dict(sorted(selected_sources.items())),
        "adapter_selected_sources": dict(sorted(adapter_sources.items())),
        "repair_sources": dict(sorted(repair_sources.items())),
        "tool_selected_cases": sum(is_tool_leaf(case["selected_leaf"]) for case in cases),
        "repair_or_selection_selected_cases": sum(is_repair_or_selection_leaf(case["selected_leaf"]) for case in cases),
        "repair_candidate_cases": sum(case["repair_lane"] is not None for case in cases),
        "metrics": {
            key: metric_summary(cases, key)
            for key in [
                "source_rag_vs_base",
                "skill_vs_base",
                "tools_vs_base",
                "adapter_only_vs_base",
                "adapter_tools_vs_tools",
                "repair_vs_full",
                "selected_vs_base",
                "selected_vs_full",
                "adapter_selected_vs_selected",
            ]
        },
        "gate": matrix_run.get("gate", {}),
        "cases": cases,
    }


def aggregate_runs(runs: list[dict[str, Any]]) -> dict[str, Any]:
    cases = [case for run in runs for case in run["cases"]]
    selected_sources = Counter(case["selected_leaf"] for case in cases)
    repair_sources = Counter(case["repair_lane"] for case in cases if case.get("repair_lane"))
    layer_metrics = {
        key: metric_summary(cases, key)
        for key in [
            "source_rag_vs_base",
            "skill_vs_base",
            "tools_vs_base",
            "adapter_only_vs_base",
            "adapter_tools_vs_tools",
            "repair_vs_full",
            "selected_vs_base",
            "selected_vs_full",
            "adapter_selected_vs_selected",
        ]
    }
    return {
        "n_runs": len(runs),
        "n_cases": len(cases),
        "selected_wins_vs_base": sum(is_positive(case["deltas"]["selected_vs_base"]) for case in cases),
        "selected_clean_cases": sum(case["selected_passed"] for case in cases),
        "selected_sources": dict(sorted(selected_sources.items())),
        "repair_sources": dict(sorted(repair_sources.items())),
        "tool_selected_cases": sum(is_tool_leaf(case["selected_leaf"]) for case in cases),
        "repair_or_selection_selected_cases": sum(is_repair_or_selection_leaf(case["selected_leaf"]) for case in cases),
        "repair_candidate_cases": sum(case["repair_lane"] is not None for case in cases),
        "weights_promoted_runs": sum(bool(run["gate"].get("weights_gate_passed")) for run in runs),
        "runs_with_adapter_only": sum(run["metrics"]["adapter_only_vs_base"]["present_cases"] > 0 for run in runs),
        "runs_with_adapter_tools": sum(run["metrics"]["adapter_tools_vs_tools"]["present_cases"] > 0 for run in runs),
        "layer_metrics": layer_metrics,
    }


def audit_matrix(matrix: dict[str, Any]) -> dict[str, Any]:
    runs = [summarize_run(run) for run in matrix["runs"]]
    aggregate = aggregate_runs(runs)
    min_repair_positive_cases = min(40, max(1, int(aggregate["n_cases"] * 0.40)))
    max_repair_negative_cases = max(2, int(aggregate["n_cases"] * 0.03))
    checks = [
        {
            "name": "selected_beats_base_every_case",
            "passed": aggregate["selected_wins_vs_base"] == aggregate["n_cases"],
            "evidence": {
                "wins": aggregate["selected_wins_vs_base"],
                "cases": aggregate["n_cases"],
                "mean_delta": aggregate["layer_metrics"]["selected_vs_base"]["mean_delta"],
            },
        },
        {
            "name": "selected_clean_every_case",
            "passed": aggregate["selected_clean_cases"] == aggregate["n_cases"],
            "evidence": {
                "clean": aggregate["selected_clean_cases"],
                "cases": aggregate["n_cases"],
            },
        },
        {
            "name": "source_rag_isolated",
            "passed": aggregate["layer_metrics"]["source_rag_vs_base"]["positive_cases"] >= 20,
            "evidence": aggregate["layer_metrics"]["source_rag_vs_base"],
        },
        {
            "name": "tools_or_structured_execution_isolated",
            "passed": aggregate["tool_selected_cases"] >= 20 and aggregate["layer_metrics"]["tools_vs_base"]["positive_cases"] >= 20,
            "evidence": {
                "tool_selected_cases": aggregate["tool_selected_cases"],
                **aggregate["layer_metrics"]["tools_vs_base"],
            },
        },
        {
            "name": "repair_isolated",
            "passed": (
                aggregate["repair_candidate_cases"] == aggregate["n_cases"]
                and aggregate["layer_metrics"]["repair_vs_full"]["present_cases"] == aggregate["n_cases"]
                and aggregate["layer_metrics"]["repair_vs_full"]["positive_cases"] >= min_repair_positive_cases
                and aggregate["layer_metrics"]["repair_vs_full"]["negative_cases"] <= max_repair_negative_cases
                and (aggregate["layer_metrics"]["repair_vs_full"]["mean_delta"] or 0.0) > 0.10
            ),
            "evidence": {
                "repair_candidate_cases": aggregate["repair_candidate_cases"],
                "min_repair_positive_cases": min_repair_positive_cases,
                "max_repair_negative_cases": max_repair_negative_cases,
                "repair_sources": aggregate["repair_sources"],
                **aggregate["layer_metrics"]["repair_vs_full"],
            },
            "caveat": "Repair is measured against the unrepaired full/source-tool baseline, separately from the bounded final selection policy.",
        },
        {
            "name": "repair_selection_isolated",
            "passed": aggregate["repair_or_selection_selected_cases"] >= 20 and aggregate["layer_metrics"]["selected_vs_full"]["positive_cases"] >= 20,
            "evidence": {
                "repair_or_selection_selected_cases": aggregate["repair_or_selection_selected_cases"],
                **aggregate["layer_metrics"]["selected_vs_full"],
            },
        },
        {
            "name": "weights_exercised_not_promoted",
            "passed": (
                aggregate["runs_with_adapter_only"] == aggregate["n_runs"]
                and aggregate["runs_with_adapter_tools"] == aggregate["n_runs"]
                and aggregate["weights_promoted_runs"] == 0
            ),
            "evidence": {
                "runs_with_adapter_only": aggregate["runs_with_adapter_only"],
                "runs_with_adapter_tools": aggregate["runs_with_adapter_tools"],
                "weights_promoted_runs": aggregate["weights_promoted_runs"],
                "adapter_only": aggregate["layer_metrics"]["adapter_only_vs_base"],
                "adapter_tools": aggregate["layer_metrics"]["adapter_tools_vs_tools"],
                "adapter_selected": aggregate["layer_metrics"]["adapter_selected_vs_selected"],
            },
            "caveat": "This is weights measurement and rejection, not weights-positive promotion.",
        },
    ]
    return {
        "status": "layer_isolation_verified" if all(check["passed"] for check in checks) else "layer_isolation_failed",
        "passed": all(check["passed"] for check in checks),
        "aggregate": aggregate,
        "checks": checks,
        "runs": runs,
        "caveat": (
            "Layer isolation uses the available lanes in the current synthetic proof matrix. "
            "It verifies attribution and rejection decisions; it does not add real-user or human-review evidence."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    agg = payload["aggregate"]
    lines = [
        "# Domain Layer-Isolation Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Runs: `{agg['n_runs']}`",
        f"- Cases: `{agg['n_cases']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Checks",
        "",
        "| check | passed | evidence |",
        "|---|---|---|",
    ]
    for check in payload["checks"]:
        evidence = json.dumps(check["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{check['name']}` | `{check['passed']}` | `{evidence}` |")

    lines.extend([
        "",
        "## Aggregate Layer Metrics",
        "",
        "| layer comparison | present | positive | negative | zero-ish | mean delta |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for key, metrics in agg["layer_metrics"].items():
        lines.append(
            f"| `{key}` | {metrics['present_cases']} | {metrics['positive_cases']} | "
            f"{metrics['negative_cases']} | {metrics['zeroish_cases']} | {metrics['mean_delta']} |"
        )

    lines.extend([
        "",
        "## Selected Sources",
        "",
    ])
    for source, count in agg["selected_sources"].items():
        lines.append(f"- `{source}`: `{count}` cases")

    lines.extend([
        "",
        "## Runs",
        "",
        "| domain | cases | selected wins | selected clean | source + | tools + | repair/selection + | adapter-tools mean | selected sources |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ])
    for run in payload["runs"]:
        metrics = run["metrics"]
        lines.append(
            f"| `{run['domain']}` | {run['n_cases']} | "
            f"{run['selected_wins_vs_base']}/{run['n_cases']} | "
            f"{run['selected_clean_cases']}/{run['n_cases']} | "
            f"{metrics['source_rag_vs_base']['positive_cases']} | "
            f"{metrics['tools_vs_base']['positive_cases']} | "
            f"{metrics['selected_vs_full']['positive_cases']} | "
            f"{metrics['adapter_tools_vs_tools']['mean_delta']} | "
            f"`{json.dumps(run['selected_sources'], sort_keys=True)}` |"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("matrix")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    matrix = json.loads(Path(args.matrix).read_text())
    payload = audit_matrix(matrix)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
