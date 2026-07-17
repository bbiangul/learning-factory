"""Audit LoRA/weights contribution without overpromoting it."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _mean_delta(means: dict[str, float | None], lane: str, baseline: str) -> float | None:
    lane_mean = means.get(lane)
    base_mean = means.get(baseline)
    if lane_mean is None or base_mean is None:
        return None
    return round(float(lane_mean) - float(base_mean), 3)


def _clean_delta(clean: dict[str, int], lane: str, baseline: str) -> int | None:
    if lane not in clean or baseline not in clean:
        return None
    return int(clean[lane]) - int(clean[baseline])


def _comparison(
    aggregate: dict[str, Any],
    lane: str,
    baseline: str,
) -> dict[str, Any]:
    means = aggregate.get("mean_scores", {})
    clean = aggregate.get("clean_cases", {})
    return {
        "lane": lane,
        "baseline": baseline,
        "lane_mean": means.get(lane),
        "baseline_mean": means.get(baseline),
        "mean_delta": _mean_delta(means, lane, baseline),
        "lane_clean_cases": clean.get(lane),
        "baseline_clean_cases": clean.get(baseline),
        "clean_case_delta": _clean_delta(clean, lane, baseline),
    }


def _adapter_selected_sources(layer_audit: dict[str, Any]) -> dict[str, int]:
    selected = layer_audit.get("aggregate", {}).get("selected_sources", {})
    return {
        source: count
        for source, count in selected.items()
        if source.startswith("adapter_") or source.startswith("full_with_adapter")
    }


def _classify_layer(metric: dict[str, Any], *, eps: float) -> str:
    mean_delta = metric.get("mean_delta")
    if mean_delta is None:
        return "missing"
    if mean_delta > eps and metric.get("positive_cases", 0) > metric.get("negative_cases", 0):
        return "positive_signal_not_promotion_safe"
    if mean_delta < -eps:
        return "negative_same_surface_signal"
    return "neutral_or_mixed_signal"


def _conditional_signal(comp: dict[str, Any], *, eps: float) -> bool:
    return (
        comp.get("mean_delta") is not None
        and comp["mean_delta"] > eps
        and (comp.get("clean_case_delta") or 0) > 0
    )


def audit_weights_contribution(
    matrix: dict[str, Any],
    layer_audit: dict[str, Any],
    tool_lora_aggregate: dict[str, Any],
    *,
    eps: float = 0.05,
) -> dict[str, Any]:
    matrix_agg = matrix["aggregate"]
    layer_agg = layer_audit["aggregate"]
    metrics = layer_agg["layer_metrics"]
    adapter_sources = _adapter_selected_sources(layer_audit)

    adapter_only = metrics["adapter_only_vs_base"]
    adapter_tools = metrics["adapter_tools_vs_tools"]
    adapter_selected = metrics["adapter_selected_vs_selected"]

    tool_adapter_only = _comparison(tool_lora_aggregate, "adapter_tool", "base_tool")
    tool_adapter_source = _comparison(tool_lora_aggregate, "adapter_source_tool", "source_tool")
    tool_adapter_source_repaired = _comparison(
        tool_lora_aggregate,
        "adapter_source_tool_repaired",
        "source_tool_repaired",
    )
    tool_adapter_induced_guard = _comparison(
        tool_lora_aggregate,
        "adapter_source_tool_induced_guard",
        "source_tool_induced_guard",
    )

    weights_promoted_runs = int(matrix_agg.get("weights_promoted_runs", 0))
    adapter_leaf_selected_cases = sum(adapter_sources.values())
    checks = [
        check(
            "formal_matrix_exercises_adapter_lanes",
            layer_agg["runs_with_adapter_only"] == layer_agg["n_runs"]
            and layer_agg["runs_with_adapter_tools"] == layer_agg["n_runs"]
            and adapter_only["present_cases"] == layer_agg["n_cases"]
            and adapter_tools["present_cases"] == layer_agg["n_cases"],
            {
                "runs_with_adapter_only": layer_agg["runs_with_adapter_only"],
                "runs_with_adapter_tools": layer_agg["runs_with_adapter_tools"],
                "runs": layer_agg["n_runs"],
                "adapter_only_present_cases": adapter_only["present_cases"],
                "adapter_tools_present_cases": adapter_tools["present_cases"],
                "cases": layer_agg["n_cases"],
            },
        ),
        check(
            "formal_matrix_rejects_global_weight_promotion",
            weights_promoted_runs == 0
            and adapter_tools["mean_delta"] <= eps
            and adapter_selected["mean_delta"] <= eps,
            {
                "weights_promoted_runs": weights_promoted_runs,
                "adapter_tools_vs_tools": adapter_tools,
                "adapter_selected_vs_selected": adapter_selected,
                "adapter_leaf_selected_cases": adapter_leaf_selected_cases,
                "adapter_selected_sources": adapter_sources,
            },
            "Adapter lanes can occasionally be selected, but the same-surface adapter-selected delta is not promotion-grade.",
        ),
        check(
            "weights_only_signal_measured_but_insufficient",
            adapter_only["present_cases"] == layer_agg["n_cases"]
            and adapter_only["positive_cases"] > 0
            and adapter_only["negative_cases"] > 0
            and adapter_tools["mean_delta"] <= eps,
            {
                "adapter_only_vs_base": adapter_only,
                "adapter_tools_vs_tools": adapter_tools,
            },
            "Adapter-only improvement versus base is not enough; promotion requires same-surface controls.",
        ),
        check(
            "conditional_weights_with_sources_tools_signal_exists",
            _conditional_signal(tool_adapter_source, eps=eps),
            {
                "adapter_source_tool_vs_source_tool": tool_adapter_source,
                "adapter_tool_vs_base_tool": tool_adapter_only,
                "seed_cases": tool_lora_aggregate.get("n_seed_cases"),
                "runs": tool_lora_aggregate.get("n_runs"),
            },
            "This is a narrow synthetic tool-contract signal, not a production-wide LoRA claim.",
        ),
        check(
            "deterministic_guard_saturates_adapter_signal",
            tool_adapter_induced_guard.get("mean_delta") is not None
            and abs(tool_adapter_induced_guard["mean_delta"]) <= eps
            and (tool_adapter_induced_guard.get("clean_case_delta") or 0) == 0,
            {
                "adapter_source_tool_repaired_vs_source_tool_repaired": tool_adapter_source_repaired,
                "adapter_source_tool_induced_guard_vs_source_tool_induced_guard": tool_adapter_induced_guard,
            },
            "Once the factory induces the stronger guard, the no-adapter and adapter routes both reach the clean ceiling.",
        ),
    ]

    passed = all(item["passed"] for item in checks)
    contribution_layers = {
        "source_rag_vs_base": metrics["source_rag_vs_base"],
        "tools_vs_base": metrics["tools_vs_base"],
        "repair_selection_vs_full": metrics["selected_vs_full"],
        "adapter_only_vs_base": {
            **adapter_only,
            "classification": _classify_layer(adapter_only, eps=eps),
        },
        "adapter_tools_vs_tools": {
            **adapter_tools,
            "classification": _classify_layer(adapter_tools, eps=eps),
        },
        "adapter_selected_vs_selected": {
            **adapter_selected,
            "classification": _classify_layer(adapter_selected, eps=eps),
        },
        "tool_contract_adapter_source_vs_source": tool_adapter_source,
        "tool_contract_adapter_guard_vs_no_adapter_guard": tool_adapter_induced_guard,
    }

    return {
        "status": "weights_contribution_audited_not_promoted" if passed else "weights_contribution_audit_failed",
        "passed": passed,
        "promotion_decision": "do_not_globally_promote_lora",
        "eps": eps,
        "matrix": {
            "runs": matrix_agg["n_runs"],
            "cases": matrix_agg["n_cases"],
            "weights_promoted_runs": weights_promoted_runs,
        },
        "tool_lora_probe": {
            "runs": tool_lora_aggregate.get("n_runs"),
            "seed_cases": tool_lora_aggregate.get("n_seed_cases"),
            "run_dirs": tool_lora_aggregate.get("run_dirs", []),
        },
        "contribution_layers": contribution_layers,
        "adapter_selected_sources": adapter_sources,
        "checks": checks,
        "allowed_claims": [
            "LoRA/weights were trained, run, and measured across every formal proof-matrix run.",
            "Adapter-only and adapter-with-source tool-contract lanes show conditional synthetic positive signal before stronger deterministic guards.",
            "The current production proof should not globally promote or require LoRA; source/RAG, tools, repair, and selection carry the verified route.",
        ],
        "forbidden_claims": [
            "LoRA/weights are globally promoted.",
            "Weights-only learning is proven reliable across the GDP-style matrix.",
            "The current factory proof depends on adapter promotion.",
        ],
        "next_experiment": (
            "To make weights positive rather than optional, run a fresh held-out domain where deterministic tools do not saturate the task, "
            "then require adapter+same-surface controls to beat no-adapter controls with no large regressions."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Weights Contribution Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Promotion decision: `{payload['promotion_decision']}`",
        f"- Matrix: `{payload['matrix']['runs']}` runs, `{payload['matrix']['cases']}` cases, "
        f"`{payload['matrix']['weights_promoted_runs']}` weights-promoted runs",
        f"- Tool LoRA probe: `{payload['tool_lora_probe']['runs']}` runs, `{payload['tool_lora_probe']['seed_cases']}` seed-cases",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 280:
            evidence = evidence[:277] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")

    lines.extend([
        "",
        "## Contribution Layers",
        "",
        "| layer | present | positive | negative | zero-ish | mean delta | classification |",
        "|---|---:|---:|---:|---:|---:|---|",
    ])
    for name, metric in payload["contribution_layers"].items():
        if "present_cases" in metric:
            lines.append(
                f"| `{name}` | {metric['present_cases']} | {metric['positive_cases']} | "
                f"{metric['negative_cases']} | {metric['zeroish_cases']} | {metric['mean_delta']} | "
                f"{metric.get('classification', '')} |"
            )
        else:
            lines.append(
                f"| `{name}` | - | - | - | - | {metric.get('mean_delta')} | "
                f"clean delta {metric.get('clean_case_delta')} |"
            )

    lines.extend(["", "## Adapter-Selected Sources", ""])
    if payload["adapter_selected_sources"]:
        for source, count in payload["adapter_selected_sources"].items():
            lines.append(f"- `{source}`: `{count}` cases")
    else:
        lines.append("None.")

    lines.extend(["", "## Allowed Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["allowed_claims"])
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    lines.extend(["", "## Next Experiment", "", payload["next_experiment"]])
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--layer-audit", required=True)
    ap.add_argument("--tool-lora-aggregate", required=True)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_weights_contribution(
        load_json(Path(args.matrix)),
        load_json(Path(args.layer_audit)),
        load_json(Path(args.tool_lora_aggregate)),
        eps=args.eps,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
