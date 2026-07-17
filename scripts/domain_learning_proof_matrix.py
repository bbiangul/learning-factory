"""Aggregate domain-learning runs into a layer-isolation proof matrix."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_gate import artifact_failed, evaluate, executable_failed, load_jsonl
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_gate import artifact_failed, evaluate, executable_failed, load_jsonl


USER_LANE_ORDER = (
    "production_selected",
    "full_selected",
    "full_extracted_decision_tool",
    "full_sql_tool",
    "full_decision_tool",
    "full_constrained_repaired",
    "full_repaired",
    "full",
)
ADAPTER_USER_LANE_ORDER = (
    "full_with_adapter_selected",
    "full_with_adapter_extracted_decision_tool",
    "full_with_adapter_sql_tool",
    "full_with_adapter_decision_tool",
    "full_with_adapter_constrained_repaired",
    "full_with_adapter_repaired",
    "full_with_adapter",
)
MEAN_LANES = (
    "base",
    "source_grounded",
    "skill_only",
    "tools_only",
    "adapter_only",
    "adapter_tools",
    "full",
    "full_repaired",
    "full_constrained_repaired",
    "full_selected",
    "full_with_adapter_selected",
    "production_selected",
)
TOOL_USER_LANE_ORDER = (
    "source_tool_numeric_guard",
    "source_tool_induced_guard",
    "adapter_source_tool_numeric_guard",
    "adapter_source_tool_induced_guard",
    "source_tool_repaired",
    "adapter_source_tool_repaired",
    "source_tool",
    "adapter_source_tool",
)
TOOL_ADAPTER_USER_LANE_ORDER = (
    "adapter_source_tool_numeric_guard",
    "adapter_source_tool_induced_guard",
    "adapter_source_tool_repaired",
    "adapter_source_tool",
    "adapter_tool_repaired",
    "adapter_tool",
)
TOOL_NATIVE_LANES = (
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
)


def mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 3) if values else None


def first_not_none(values: dict[str, Any], choices: tuple[str, ...]) -> Any:
    for choice in choices:
        if values.get(choice) is not None:
            return values[choice]
    return None


def pick_lane(lanes: dict[str, Any], choices: tuple[str, ...]) -> tuple[str, dict[str, Any]]:
    for lane in choices:
        if lane in lanes:
            return lane, lanes[lane]
    raise KeyError(f"missing any of: {', '.join(choices)}")


def lane_passed(lane_rec: dict[str, Any]) -> bool:
    return (
        bool(lane_rec.get("domain_validation", {}).get("passed"))
        and not artifact_failed(lane_rec)
        and not executable_failed(lane_rec)
        and "meta_or_placeholder_language" not in lane_rec.get("domain_validation", {}).get("issues", [])
    )


def trace_selected_source(lanes: dict[str, Any], lane_name: str, lane_rec: dict[str, Any]) -> str:
    selected_leaf = lane_rec.get("selected_leaf_from")
    if selected_leaf:
        return selected_leaf
    selected_from = lane_rec.get("selected_from")
    if selected_from and selected_from in lanes and selected_from != lane_name:
        return trace_selected_source(lanes, selected_from, lanes[selected_from])
    return selected_from or lane_name


def summarize_tool_contract_run(run_dir: Path, records: list[dict[str, Any]]) -> dict[str, Any]:
    config_path = run_dir / "probe_config.json"
    config = json.loads(config_path.read_text()) if config_path.exists() else {}
    domain = records[0].get("domain", run_dir.name) if records else run_dir.name
    seed = config.get("seed")
    if seed is not None:
        domain = f"{domain}_seed{seed}"

    lane_scores: dict[str, list[float]] = {lane: [] for lane in TOOL_NATIVE_LANES}
    for rec in records:
        for lane in TOOL_NATIVE_LANES:
            if lane in rec["lanes"]:
                lane_scores[lane].append(rec["lanes"][lane]["domain_validation"]["score"])
    native_means = {lane: mean(values) for lane, values in lane_scores.items() if values}
    base = native_means["base_tool"]
    user_scores = []
    adapter_scores = []
    user_passes = 0
    user_wins = 0
    selected_from: dict[str, int] = {}
    adapter_selected_from: dict[str, int] = {}

    for rec in records:
        lanes = rec["lanes"]
        selected_lane, user_rec = pick_lane(lanes, TOOL_USER_LANE_ORDER)
        adapter_selected_lane, adapter_rec = pick_lane(lanes, TOOL_ADAPTER_USER_LANE_ORDER)
        user_score = user_rec["domain_validation"]["score"]
        user_scores.append(user_score)
        adapter_scores.append(adapter_rec["domain_validation"]["score"])
        user_passes += lane_passed(user_rec)
        user_wins += user_score > lanes["base_tool"]["domain_validation"]["score"] + 0.05
        selected_from[selected_lane] = selected_from.get(selected_lane, 0) + 1
        adapter_selected_from[adapter_selected_lane] = adapter_selected_from.get(adapter_selected_lane, 0) + 1

    user = mean(user_scores)
    adapter_user = mean(adapter_scores)
    lane_means = {
        "base": native_means.get("base_tool"),
        "source_grounded": native_means.get("source_tool"),
        "tools_only": first_not_none(
            native_means,
            ("source_tool_numeric_guard", "source_tool_induced_guard", "source_tool_repaired"),
        ),
        "adapter_only": native_means.get("adapter_tool"),
        "adapter_tools": first_not_none(
            native_means,
            ("adapter_source_tool_numeric_guard", "adapter_source_tool_induced_guard", "adapter_source_tool"),
        ),
        "full": native_means.get("source_tool_repaired", native_means.get("source_tool")),
        "full_selected": user,
        "full_with_adapter_selected": adapter_user,
        "production_selected": user,
        **{lane: score for lane, score in native_means.items() if score is not None},
    }
    full = lane_means.get("full")
    tools = lane_means.get("tools_only")
    adapter_tools = lane_means.get("adapter_tools")
    full_selected = lane_means.get("full_selected")
    full_adapter = lane_means.get("full_with_adapter_selected")
    production_clean = user_passes == len(records)
    return {
        "run_dir": str(run_dir),
        "domain": domain,
        "n_cases": len(records),
        "lane_means": lane_means,
        "user_selected_mean": user,
        "user_selected_delta_vs_base": round(user - base, 3) if user is not None and base is not None else None,
        "user_selected_wins_vs_base": user_wins,
        "user_selected_strict_passes": user_passes,
        "user_selected_strict_pass_rate": round(user_passes / len(records), 3) if records else 0,
        "selected_from_counts": selected_from,
        "adapter_selected_from_counts": adapter_selected_from,
        "layer_deltas": {
            "source_vs_base": round(lane_means["source_grounded"] - base, 3) if base is not None and lane_means.get("source_grounded") is not None else None,
            "skill_vs_base": None,
            "tools_vs_base": round(tools - base, 3) if base is not None and tools is not None else None,
            "adapter_only_vs_base": round(lane_means["adapter_only"] - base, 3) if base is not None and lane_means.get("adapter_only") is not None else None,
            "adapter_tools_vs_tools": round(adapter_tools - tools, 3) if adapter_tools is not None and tools is not None else None,
            "full_vs_base": round(full - base, 3) if base is not None and full is not None else None,
            "user_selected_vs_full": round(user - full, 3) if user is not None and full is not None else None,
            "full_adapter_selected_vs_full_selected": round(full_adapter - full_selected, 3) if full_adapter is not None and full_selected is not None else None,
        },
        "gate": {
            "system_learning_gate_passed": production_clean and bool(user is not None and base is not None and user - base >= 0.20 and user_wins == len(records)),
            "production_quality_gate_passed": production_clean,
            "weights_gate_passed": False,
            "artifact_failure_tasks": 0,
            "executable_failure_tasks": 0,
            "strict_domain_failure_tasks": len(records) - user_passes,
            "production_strict_failure_tasks": len(records) - user_passes,
            "production_artifact_failure_tasks": 0,
            "production_executable_failure_tasks": 0,
            "production_meta_failure_tasks": 0,
            "meta_failure_tasks": 0,
            "mean_system_delta_full_vs_base": round((full or 0) - base, 3) if base is not None and full is not None else None,
            "mean_production_delta_vs_base": round(user - base, 3) if user is not None and base is not None else None,
            "mean_adapter_tools_delta_vs_tools": round(adapter_tools - tools, 3) if adapter_tools is not None and tools is not None else None,
            "mean_full_with_adapter_delta_vs_full": round(full_adapter - full, 3) if full_adapter is not None and full is not None else None,
        },
    }


def summarize_run(run_dir: Path) -> dict[str, Any]:
    records = load_jsonl(run_dir / "records.jsonl")
    if records and "base_tool" in records[0].get("lanes", {}):
        return summarize_tool_contract_run(run_dir, records)
    gate = evaluate(run_dir)
    domain = records[0].get("domain", run_dir.name) if records else run_dir.name
    lane_scores: dict[str, list[float]] = {lane: [] for lane in MEAN_LANES}
    user_scores: list[float] = []
    user_passes = 0
    user_wins = 0
    selected_from: dict[str, int] = {}
    adapter_selected_from: dict[str, int] = {}

    for rec in records:
        lanes = rec["lanes"]
        for lane in MEAN_LANES:
            if lane in lanes:
                lane_scores[lane].append(lanes[lane]["domain_validation"]["score"])
        user_lane, user_rec = pick_lane(lanes, USER_LANE_ORDER)
        user_scores.append(user_rec["domain_validation"]["score"])
        user_passes += lane_passed(user_rec)
        user_wins += user_rec["domain_validation"]["score"] > lanes["base"]["domain_validation"]["score"] + 0.05
        selected_source = trace_selected_source(lanes, user_lane, user_rec)
        selected_from[selected_source] = selected_from.get(selected_source, 0) + 1
        if any(lane in lanes for lane in ADAPTER_USER_LANE_ORDER):
            adapter_lane, adapter_rec = pick_lane(lanes, ADAPTER_USER_LANE_ORDER)
            adapter_source = trace_selected_source(lanes, adapter_lane, adapter_rec)
            adapter_selected_from[adapter_source] = adapter_selected_from.get(adapter_source, 0) + 1

    lane_means = {lane: mean(values) for lane, values in lane_scores.items() if values}
    base = lane_means.get("base")
    user = mean(user_scores)
    full = lane_means.get("full")
    full_selected = lane_means.get("full_selected")
    full_adapter = lane_means.get("full_with_adapter_selected")
    tools = lane_means.get("tools_only")
    adapter_tools = lane_means.get("adapter_tools")

    return {
        "run_dir": str(run_dir),
        "domain": domain,
        "n_cases": len(records),
        "lane_means": lane_means,
        "user_selected_mean": user,
        "user_selected_delta_vs_base": round(user - base, 3) if user is not None and base is not None else None,
        "user_selected_wins_vs_base": user_wins,
        "user_selected_strict_passes": user_passes,
        "user_selected_strict_pass_rate": round(user_passes / len(records), 3) if records else 0,
        "selected_from_counts": selected_from,
        "adapter_selected_from_counts": adapter_selected_from,
        "layer_deltas": {
            "source_vs_base": round(lane_means["source_grounded"] - base, 3) if base is not None and lane_means.get("source_grounded") is not None else None,
            "skill_vs_base": round(lane_means["skill_only"] - base, 3) if base is not None and lane_means.get("skill_only") is not None else None,
            "tools_vs_base": round(tools - base, 3) if base is not None and tools is not None else None,
            "adapter_only_vs_base": round(lane_means["adapter_only"] - base, 3) if base is not None and lane_means.get("adapter_only") is not None else None,
            "adapter_tools_vs_tools": round(adapter_tools - tools, 3) if adapter_tools is not None and tools is not None else None,
            "full_vs_base": round(full - base, 3) if base is not None and full is not None else None,
            "user_selected_vs_full": round(user - full, 3) if user is not None and full is not None else None,
            "full_adapter_selected_vs_full_selected": round(full_adapter - full_selected, 3) if full_adapter is not None and full_selected is not None else None,
        },
        "gate": {
            key: gate.get(key)
            for key in [
                "system_learning_gate_passed",
                "production_quality_gate_passed",
                "weights_gate_passed",
                "artifact_failure_tasks",
                "executable_failure_tasks",
                "strict_domain_failure_tasks",
                "production_strict_failure_tasks",
                "production_artifact_failure_tasks",
                "production_executable_failure_tasks",
                "production_meta_failure_tasks",
                "meta_failure_tasks",
                "mean_system_delta_full_vs_base",
                "mean_production_delta_vs_base",
                "mean_adapter_tools_delta_vs_tools",
                "mean_full_with_adapter_delta_vs_full",
            ]
        },
    }


def aggregate(summaries: list[dict[str, Any]]) -> dict[str, Any]:
    total_cases = sum(item["n_cases"] for item in summaries)
    base_weighted = sum(item["lane_means"]["base"] * item["n_cases"] for item in summaries) / total_cases
    user_weighted = sum(item["user_selected_mean"] * item["n_cases"] for item in summaries) / total_cases
    clean = [item for item in summaries if item["gate"]["production_quality_gate_passed"]]
    clean_cases = sum(item["n_cases"] for item in clean)
    clean_base = sum(item["lane_means"]["base"] * item["n_cases"] for item in clean) / clean_cases if clean_cases else None
    clean_user = sum(item["user_selected_mean"] * item["n_cases"] for item in clean) / clean_cases if clean_cases else None
    return {
        "n_runs": len(summaries),
        "n_cases": total_cases,
        "base_mean": round(base_weighted, 3),
        "user_selected_mean": round(user_weighted, 3),
        "user_selected_delta_vs_base": round(user_weighted - base_weighted, 3),
        "user_selected_wins_vs_base": sum(item["user_selected_wins_vs_base"] for item in summaries),
        "production_clean_runs": len(clean),
        "production_clean_cases": clean_cases,
        "production_clean_base_mean": round(clean_base, 3) if clean_base is not None else None,
        "production_clean_user_selected_mean": round(clean_user, 3) if clean_user is not None else None,
        "production_clean_delta_vs_base": round(clean_user - clean_base, 3) if clean_user is not None and clean_base is not None else None,
        "weights_promoted_runs": sum(bool(item["gate"]["weights_gate_passed"]) for item in summaries),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    agg = payload["aggregate"]
    lines = [
        "# Domain Learning Proof Matrix",
        "",
        "## Aggregate",
        "",
        f"- Runs: `{agg['n_runs']}`",
        f"- Cases: `{agg['n_cases']}`",
        f"- Base mean: `{agg['base_mean']:.3f}`",
        f"- User-selected mean: `{agg['user_selected_mean']:.3f}`",
        f"- User-selected delta vs base: `{agg['user_selected_delta_vs_base']:+.3f}`",
        f"- User-selected wins vs base: `{agg['user_selected_wins_vs_base']}/{agg['n_cases']}`",
        f"- Production-clean runs: `{agg['production_clean_runs']}/{agg['n_runs']}`",
        f"- Production-clean cases: `{agg['production_clean_cases']}/{agg['n_cases']}`",
        f"- Production-clean delta vs base: `{agg['production_clean_delta_vs_base']:+.3f}`" if agg["production_clean_delta_vs_base"] is not None else "- Production-clean delta vs base: `n/a`",
        f"- Weights-promoted runs: `{agg['weights_promoted_runs']}/{agg['n_runs']}`",
        "",
        "## Runs",
        "",
        "| domain | cases | base | user selected | delta | wins | production clean | weights gate | source delta | tools delta | repair/selection delta | adapter+tools delta | full+adapter delta |",
        "|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for item in payload["runs"]:
        d = item["layer_deltas"]
        gate = item["gate"]

        def fmt(value: float | None) -> str:
            return f"{value:+.3f}" if value is not None else "n/a"

        lines.append(
            f"| `{item['domain']}` | {item['n_cases']} | "
            f"{item['lane_means']['base']:.3f} | {item['user_selected_mean']:.3f} | "
            f"{item['user_selected_delta_vs_base']:+.3f} | "
            f"{item['user_selected_wins_vs_base']}/{item['n_cases']} | "
            f"{gate['production_quality_gate_passed']} | {gate['weights_gate_passed']} | "
            f"{fmt(d['source_vs_base'])} | {fmt(d['tools_vs_base'])} | "
            f"{fmt(d['user_selected_vs_full'])} | {fmt(d['adapter_tools_vs_tools'])} | "
            f"{fmt(d['full_adapter_selected_vs_full_selected'])} |"
        )
    lines.extend([
        "",
        "## Selection Sources",
        "",
    ])
    for item in payload["runs"]:
        lines.append(f"- `{item['domain']}`: user selected from {json.dumps(item['selected_from_counts'], sort_keys=True)}")
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dirs", nargs="+")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    summaries = [summarize_run(Path(run_dir)) for run_dir in args.run_dirs]
    payload = {"aggregate": aggregate(summaries), "runs": summaries}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")


if __name__ == "__main__":
    main()
