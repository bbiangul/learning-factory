"""Audit layer evidence specifically on GDP-style non-tool held-out cases."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "gdp_style_eval_cases": "docs/runs/v78_gdp_style_eval_case_audit_20260630.json",
    "layer_metric_integrity": "docs/runs/v126_layer_metric_integrity_audit_20260630.json",
    "selection_integrity": "docs/runs/v120_selection_integrity_audit_20260630.json",
    "selection_policy": "docs/runs/v163_selection_policy_audit_20260630.json",
    "weights_lane_admission": "docs/runs/v99_weights_lane_admission_audit_20260630.json",
    "layer_contribution_decision": "docs/runs/v143_layer_contribution_decision_audit_20260630.json",
}

REQUIRED_METRICS = (
    "source_rag_vs_base",
    "tools_vs_base",
    "adapter_only_vs_base",
    "adapter_tools_vs_tools",
    "repair_vs_full",
    "selected_vs_base",
    "selected_vs_full",
    "adapter_selected_vs_selected",
)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def is_tool_contract_domain(domain: str) -> bool:
    return (domain or "").startswith("tool_call_lora_probe_")


def mean_delta(item: dict[str, Any]) -> float | None:
    value = item.get("mean_delta")
    return float(value) if value is not None else None


def selected_adapter_cases(selected_sources: dict[str, int]) -> int:
    return sum(
        int(count)
        for name, count in selected_sources.items()
        if name.startswith("full_with_adapter") or name.startswith("adapter_")
    )


def selected_tool_cases(selected_sources: dict[str, int]) -> int:
    return sum(
        int(count)
        for name, count in selected_sources.items()
        if "tool" in name or "decision_tool" in name or "extracted_decision_tool" in name
    )


def selected_repair_or_selection_cases(selected_sources: dict[str, int]) -> int:
    return sum(
        int(count)
        for name, count in selected_sources.items()
        if any(marker in name for marker in ["tool", "guard", "repaired", "constrained", "decision_tool"])
    )


def route_family(source: str) -> str:
    if "sql_tool" in source:
        return "sql_tool"
    if "extracted_decision_tool" in source:
        return "extracted_decision_tool"
    if "decision_tool" in source:
        return "decision_tool"
    if "guard" in source:
        return "source_guard_tool"
    if "constrained" in source or "repaired" in source:
        return "constrained_repair"
    if "adapter" in source:
        return "adapter_selected"
    return source or "unknown"


def _aggregate_metric(runs: list[dict[str, Any]], metric_name: str) -> dict[str, Any]:
    present = positive = negative = zeroish = 0
    weighted_delta = 0.0
    delta_present = 0
    for run in runs:
        item = run.get("metrics", {}).get(metric_name, {})
        item_present = int(item.get("present_cases", 0))
        present += item_present
        positive += int(item.get("positive_cases", 0))
        negative += int(item.get("negative_cases", 0))
        zeroish += int(item.get("zeroish_cases", 0))
        delta = mean_delta(item)
        if delta is not None and item_present:
            weighted_delta += delta * item_present
            delta_present += item_present
    return {
        "present_cases": present,
        "positive_cases": positive,
        "negative_cases": negative,
        "zeroish_cases": zeroish,
        "mean_delta": round(weighted_delta / delta_present, 3) if delta_present else None,
    }


def _aggregate_selected_sources(runs: list[dict[str, Any]]) -> dict[str, int]:
    counter: Counter[str] = Counter()
    for run in runs:
        counter.update({str(name): int(count) for name, count in run.get("selected_sources", {}).items()})
    return dict(sorted(counter.items()))


def _aggregate_repair_sources(runs: list[dict[str, Any]]) -> dict[str, int]:
    counter: Counter[str] = Counter()
    for run in runs:
        counter.update({str(name): int(count) for name, count in run.get("repair_sources", {}).items()})
    return dict(sorted(counter.items()))


def _case_count(runs: list[dict[str, Any]]) -> int:
    return sum(int(run.get("n_cases", 0)) for run in runs)


def _clean_cases(runs: list[dict[str, Any]]) -> int:
    return sum(int(run.get("selected_clean_cases", 0)) for run in runs)


def _wins_vs_base(runs: list[dict[str, Any]]) -> int:
    return sum(int(run.get("selected_wins_vs_base", 0)) for run in runs)


def _slice_summary(runs: list[dict[str, Any]]) -> dict[str, Any]:
    selected_sources = _aggregate_selected_sources(runs)
    repair_sources = _aggregate_repair_sources(runs)
    metrics = {name: _aggregate_metric(runs, name) for name in REQUIRED_METRICS}
    route_families = sorted({route_family(name) for name in selected_sources})
    return {
        "runs": len(runs),
        "cases": _case_count(runs),
        "domains": [run.get("domain") for run in runs],
        "selected_sources": selected_sources,
        "repair_sources": repair_sources,
        "route_families": route_families,
        "tool_selected_cases": selected_tool_cases(selected_sources),
        "repair_candidate_cases": sum(int(run.get("repair_candidate_cases", 0)) for run in runs),
        "repair_or_selection_selected_cases": selected_repair_or_selection_cases(selected_sources),
        "adapter_selected_cases": selected_adapter_cases(selected_sources),
        "selected_clean_cases": _clean_cases(runs),
        "selected_wins_vs_base": _wins_vs_base(runs),
        "metrics": metrics,
    }


def audit_gdp_style_layer_coverage(
    matrix: dict[str, Any],
    layer_audit: dict[str, Any],
    gdp_style_eval_cases: dict[str, Any],
    layer_metric_integrity: dict[str, Any],
    selection_integrity: dict[str, Any],
    selection_policy: dict[str, Any],
    weights_lane_admission: dict[str, Any],
    layer_contribution_decision: dict[str, Any],
    *,
    eps: float = 0.05,
    min_non_tool_cases: int = 24,
    min_tool_selected_cases: int = 16,
) -> dict[str, Any]:
    matrix_agg = matrix.get("aggregate", {})
    gdp_summary = gdp_style_eval_cases.get("summary", {})
    runs = layer_audit.get("runs", [])
    non_tool_runs = [run for run in runs if not is_tool_contract_domain(run.get("domain", ""))]
    tool_contract_runs = [run for run in runs if is_tool_contract_domain(run.get("domain", ""))]
    non_tool = _slice_summary(non_tool_runs)
    tool_contract = _slice_summary(tool_contract_runs)

    source = non_tool["metrics"]["source_rag_vs_base"]
    tools = non_tool["metrics"]["tools_vs_base"]
    repair = non_tool["metrics"]["repair_vs_full"]
    repair_selection = non_tool["metrics"]["selected_vs_full"]
    selected = non_tool["metrics"]["selected_vs_base"]
    adapter_only = non_tool["metrics"]["adapter_only_vs_base"]
    adapter_tools = non_tool["metrics"]["adapter_tools_vs_tools"]
    adapter_selected = non_tool["metrics"]["adapter_selected_vs_selected"]
    tool_contract_adapter_only = tool_contract["metrics"]["adapter_only_vs_base"]

    source_ok = (
        non_tool["cases"] >= min_non_tool_cases
        and source.get("present_cases") == non_tool["cases"]
        and (mean_delta(source) or 0.0) >= 0.20
        and int(source.get("positive_cases", 0)) > int(source.get("negative_cases", 0))
    )
    tools_ok = (
        tools.get("present_cases") == non_tool["cases"]
        and non_tool["tool_selected_cases"] >= min_tool_selected_cases
        and {"sql_tool", "extracted_decision_tool", "decision_tool"}.issubset(set(non_tool["route_families"]))
    )
    repair_ok = (
        repair.get("present_cases") == non_tool["cases"]
        and non_tool["repair_candidate_cases"] == non_tool["cases"]
        and (mean_delta(repair) or 0.0) > 0.10
        and int(repair.get("positive_cases", 0)) >= 12
        and int(repair.get("positive_cases", 0)) > int(repair.get("negative_cases", 0))
        and int(repair.get("negative_cases", 0)) <= 1
    )
    selection_ok = (
        selected.get("present_cases") == non_tool["cases"]
        and selected.get("positive_cases") == non_tool["cases"]
        and selected.get("negative_cases") == 0
        and non_tool["selected_clean_cases"] == non_tool["cases"]
        and non_tool["selected_wins_vs_base"] == non_tool["cases"]
        and bool(selection_integrity.get("passed"))
        and selection_integrity.get("status") == "selection_integrity_verified"
        and (selection_integrity.get("summary") or {}).get("records") == matrix_agg.get("n_cases")
        and not (selection_integrity.get("summary") or {}).get("issue_counts")
        and bool(selection_policy.get("passed"))
        and selection_policy.get("status") == "selection_policy_verified"
        and (selection_policy.get("summary") or {}).get("records") == matrix_agg.get("n_cases")
        and not (selection_policy.get("summary") or {}).get("issue_counts")
    )
    weights_gdp_ok = (
        adapter_only.get("present_cases") == non_tool["cases"]
        and adapter_tools.get("present_cases") == non_tool["cases"]
        and adapter_selected.get("present_cases") == non_tool["cases"]
        and non_tool["adapter_selected_cases"] > 0
        and weights_lane_admission.get("weights_globally_admitted") is False
        and weights_lane_admission.get("weights_exercised_with_replayable_adapters") is True
    )
    weight_signal_separated = (
        tool_contract["cases"] >= 72
        and tool_contract_adapter_only.get("present_cases") == tool_contract["cases"]
        and (mean_delta(tool_contract_adapter_only) or 0.0) > eps
        and (mean_delta(adapter_selected) or 0.0) <= eps
        and weights_lane_admission.get("weights_globally_admitted") is False
    )

    checks = [
        check(
            "input_audits_passed",
            bool(layer_audit.get("passed"))
            and bool(gdp_style_eval_cases.get("passed"))
            and bool(layer_metric_integrity.get("passed"))
            and bool(selection_integrity.get("passed"))
            and bool(selection_policy.get("passed"))
            and bool(weights_lane_admission.get("passed"))
            and bool(layer_contribution_decision.get("passed")),
            {
                "layer_status": layer_audit.get("status"),
                "gdp_style_status": gdp_style_eval_cases.get("status"),
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_policy_status": selection_policy.get("status"),
                "weights_lane_status": weights_lane_admission.get("status"),
                "layer_contribution_status": layer_contribution_decision.get("status"),
            },
        ),
        check(
            "gdp_style_slice_matches_eval_audit",
            non_tool["cases"] == gdp_summary.get("non_tool_cases") == gdp_summary.get("gdp_style_ready_cases")
            and non_tool["runs"] == gdp_summary.get("non_tool_runs")
            and len(non_tool["domains"]) >= len(gdp_summary.get("families", [])),
            {
                "non_tool_slice": {
                    "runs": non_tool["runs"],
                    "cases": non_tool["cases"],
                    "domains": non_tool["domains"],
                },
                "gdp_style_summary": {
                    "non_tool_runs": gdp_summary.get("non_tool_runs"),
                    "non_tool_cases": gdp_summary.get("non_tool_cases"),
                    "gdp_style_ready_cases": gdp_summary.get("gdp_style_ready_cases"),
                    "families": gdp_summary.get("families"),
                },
            },
            "Domain IDs and family names differ in granularity; the case count is the hard alignment check.",
        ),
        check(
            "non_tool_metrics_have_complete_denominators",
            all(non_tool["metrics"][name].get("present_cases") == non_tool["cases"] for name in REQUIRED_METRICS),
            {
                "cases": non_tool["cases"],
                "metric_present_cases": {
                    name: non_tool["metrics"][name].get("present_cases")
                    for name in REQUIRED_METRICS
                },
            },
        ),
        check("source_rag_material_on_gdp_style_cases", source_ok, source),
        check(
            "tools_execution_used_on_gdp_style_cases",
            tools_ok,
            {
                "tools_vs_base": tools,
                "tool_selected_cases": non_tool["tool_selected_cases"],
                "route_families": non_tool["route_families"],
            },
            "The GDP-style tool claim is selected execution coverage; aggregate tool-only delta is reported but not used as the admission rule.",
        ),
        check(
            "repair_material_on_gdp_style_cases",
            repair_ok,
            {
                "repair_vs_full": repair,
                "repair_candidate_cases": non_tool["repair_candidate_cases"],
                "repair_sources": non_tool["repair_sources"],
            },
            "Repair is measured against unrepaired full/source-tool baselines, separately from bounded selection.",
        ),
        check(
            "selection_wins_clean_on_gdp_style_cases",
            selection_ok,
            {
                "selected_vs_base": selected,
                "selected_vs_full": repair_selection,
                "selected_clean_cases": non_tool["selected_clean_cases"],
                "selected_wins_vs_base": non_tool["selected_wins_vs_base"],
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_integrity_summary": selection_integrity.get("summary", {}),
                "selection_policy_status": selection_policy.get("status"),
                "selection_policy_summary": selection_policy.get("summary", {}),
            },
            "Selected GDP-style outputs must win and stay clean, while the selection mechanism remains bounded by V120/V163.",
        ),
        check(
            "lora_weights_measured_and_gated_on_gdp_style_cases",
            weights_gdp_ok,
            {
                "adapter_only_vs_base": adapter_only,
                "adapter_tools_vs_tools": adapter_tools,
                "adapter_selected_vs_selected": adapter_selected,
                "adapter_selected_cases": non_tool["adapter_selected_cases"],
                "weights_globally_admitted": weights_lane_admission.get("weights_globally_admitted"),
            },
            "This proves GDP-style adapter lanes were measured and gated, not that LoRA is a globally positive GDP-style contributor.",
        ),
        check(
            "tool_contract_weight_signal_is_separated",
            weight_signal_separated,
            {
                "tool_contract_cases": tool_contract["cases"],
                "tool_contract_adapter_only_vs_base": tool_contract_adapter_only,
                "non_tool_adapter_selected_vs_selected": adapter_selected,
                "weights_globally_admitted": weights_lane_admission.get("weights_globally_admitted"),
            },
            "The strongest adapter-only positive signal remains separated from the non-tool GDP-style claim.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "gdp_style_layer_coverage_verified" if passed else "gdp_style_layer_coverage_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": {
            "matrix_runs": matrix_agg.get("n_runs"),
            "matrix_cases": matrix_agg.get("n_cases"),
            "non_tool_runs": non_tool["runs"],
            "non_tool_cases": non_tool["cases"],
            "tool_contract_runs": tool_contract["runs"],
            "tool_contract_cases": tool_contract["cases"],
            "gdp_style_ready_cases": gdp_summary.get("gdp_style_ready_cases"),
            "source_rag_non_tool_mean_delta": mean_delta(source),
            "tools_non_tool_mean_delta": mean_delta(tools),
            "repair_non_tool_mean_delta": mean_delta(repair),
            "repair_selection_non_tool_mean_delta": mean_delta(repair_selection),
            "selection_non_tool_mean_delta": mean_delta(selected),
            "adapter_only_non_tool_mean_delta": mean_delta(adapter_only),
            "adapter_selected_non_tool_mean_delta": mean_delta(adapter_selected),
            "adapter_only_tool_contract_mean_delta": mean_delta(tool_contract_adapter_only),
            "non_tool_tool_selected_cases": non_tool["tool_selected_cases"],
            "non_tool_repair_candidate_cases": non_tool["repair_candidate_cases"],
            "non_tool_repair_or_selection_selected_cases": non_tool["repair_or_selection_selected_cases"],
            "non_tool_adapter_selected_cases": non_tool["adapter_selected_cases"],
            "weights_global_promotion": weights_lane_admission.get("weights_globally_admitted"),
        },
        "non_tool_gdp_style_slice": non_tool,
        "tool_contract_seed_slice": tool_contract,
        "checks": checks,
        "safe_claim": (
            "On the 24 GDP-style non-tool held-out cases, source/RAG and repair are material, "
            "tools are selected for executable workflows, bounded final selection wins and stays clean, and LoRA/weights "
            "are measured and gated without global promotion. The stronger adapter-only signal is reported "
            "separately on the 72 tool-contract seed cases."
        ),
        "forbidden_claims": [
            "The 72 tool-contract seed cases are GDP-style non-tool work samples.",
            "LoRA is globally promoted by the GDP-style non-tool slice.",
            "Aggregate 96-case layer attribution can be quoted without separating the GDP-style and tool-contract slices.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# GDP-Style Layer Coverage Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Safe claim: {payload['safe_claim']}",
        "",
        "## Summary",
        "",
        f"- Matrix cases: `{summary['matrix_cases']}`",
        f"- GDP-style non-tool cases: `{summary['non_tool_cases']}`",
        f"- Tool-contract seed cases: `{summary['tool_contract_cases']}`",
        f"- Source/RAG non-tool mean delta: `{summary['source_rag_non_tool_mean_delta']}`",
        f"- Tools non-tool mean delta: `{summary['tools_non_tool_mean_delta']}`",
        f"- Repair non-tool mean delta: `{summary['repair_non_tool_mean_delta']}`",
        f"- Repair/selection non-tool mean delta: `{summary['repair_selection_non_tool_mean_delta']}`",
        f"- Selection non-tool mean delta: `{summary['selection_non_tool_mean_delta']}`",
        f"- Adapter-only non-tool mean delta: `{summary['adapter_only_non_tool_mean_delta']}`",
        f"- Adapter-selected non-tool mean delta: `{summary['adapter_selected_non_tool_mean_delta']}`",
        f"- Adapter-only tool-contract mean delta: `{summary['adapter_only_tool_contract_mean_delta']}`",
        f"- Non-tool tool-selected cases: `{summary['non_tool_tool_selected_cases']}`",
        f"- Non-tool repair candidate cases: `{summary['non_tool_repair_candidate_cases']}`",
        f"- Non-tool adapter-selected cases: `{summary['non_tool_adapter_selected_cases']}`",
        f"- Weights global promotion: `{summary['weights_global_promotion']}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---:|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 360:
            evidence = evidence[:357] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend([
        "",
        "## Forbidden Claims",
        "",
    ])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--min-non-tool-cases", type=int, default=24)
    ap.add_argument("--min-tool-selected-cases", type=int, default=16)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    paths = {name: Path(getattr(args, name)) for name in DEFAULTS}
    payload = audit_gdp_style_layer_coverage(
        load_json(paths["matrix"]),
        load_json(paths["layer_audit"]),
        load_json(paths["gdp_style_eval_cases"]),
        load_json(paths["layer_metric_integrity"]),
        load_json(paths["selection_integrity"]),
        load_json(paths["selection_policy"]),
        load_json(paths["weights_lane_admission"]),
        load_json(paths["layer_contribution_decision"]),
        eps=args.eps,
        min_non_tool_cases=args.min_non_tool_cases,
        min_tool_selected_cases=args.min_tool_selected_cases,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({
        "status": payload["status"],
        "passed": payload["passed"],
        "summary": payload["summary"],
    }))


if __name__ == "__main__":
    main()
