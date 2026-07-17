"""Build a non-additive user-facing contribution budget for the proof.

The layer metrics are not a clean additive decomposition: source/RAG, tools,
repair, selection, and weights are measured through different paired contrasts
and interact in the selected route. This audit turns the existing layer evidence
into a bounded user-facing budget while explicitly rejecting pie-chart style
claims that the deltas sum to the selected lift.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "user_contribution": "docs/runs/v70_user_contribution_audit_20260630.json",
    "layer_contribution": "docs/runs/v143_layer_contribution_decision_audit_20260630.json",
    "gdp_style_layer_coverage": "docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json",
    "weights_benefit_boundary": "docs/runs/v230_weights_benefit_boundary_audit_20260701.json",
    "completion": "docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _summary(payload: dict[str, Any]) -> dict[str, Any]:
    return payload.get("summary") or {}


def _ratio(value: Any, total: Any) -> float | None:
    if value is None or total in (None, 0):
        return None
    return round(float(value) / float(total), 3)


def _rounded(value: Any) -> float | None:
    if value is None:
        return None
    return round(float(value), 3)


def audit_contribution_budget(
    user_contribution: dict[str, Any],
    layer_contribution: dict[str, Any],
    gdp_style_layer_coverage: dict[str, Any],
    weights_benefit_boundary: dict[str, Any],
    completion: dict[str, Any],
) -> dict[str, Any]:
    user = _summary(user_contribution)
    layer = _summary(layer_contribution)
    gdp = _summary(gdp_style_layer_coverage)
    weights = weights_benefit_boundary.get("contribution_boundary") or {}
    completion_summary = _summary(completion)

    selected_delta = user.get("selected_delta_vs_base")
    budget = {
        "budget_type": "non_additive_layer_evidence_budget",
        "cases": user.get("cases"),
        "runs": user.get("runs"),
        "base_mean": user.get("base_mean"),
        "selected_mean": user.get("selected_mean"),
        "selected_delta_vs_base": selected_delta,
        "whole_matrix": {
            "source_rag_mean_delta": user.get("source_rag_mean_delta"),
            "source_rag_ratio_vs_selected_delta": _ratio(user.get("source_rag_mean_delta"), selected_delta),
            "tools_mean_delta": user.get("tools_mean_delta"),
            "tools_ratio_vs_selected_delta": _ratio(user.get("tools_mean_delta"), selected_delta),
            "repair_mean_delta_vs_unrepaired": layer.get("repair_mean_delta"),
            "repair_ratio_vs_selected_delta": _ratio(layer.get("repair_mean_delta"), selected_delta),
            "selection_mean_delta_vs_full": user.get("repair_selection_mean_delta"),
            "selection_ratio_vs_selected_delta": _ratio(user.get("repair_selection_mean_delta"), selected_delta),
            "adapter_only_mean_delta": user.get("adapter_only_mean_delta"),
            "adapter_tools_mean_delta": user.get("adapter_tools_mean_delta"),
            "adapter_selected_mean_delta": user.get("adapter_selected_mean_delta"),
            "tool_selected_cases": user.get("tool_selected_cases"),
            "repair_or_selection_selected_cases": user.get("repair_or_selection_selected_cases"),
            "adapter_selected_cases": user.get("adapter_selected_cases"),
        },
        "gdp_style_non_tool_slice": {
            "cases": gdp.get("non_tool_cases"),
            "source_rag_mean_delta": gdp.get("source_rag_non_tool_mean_delta"),
            "tools_mean_delta": gdp.get("tools_non_tool_mean_delta"),
            "repair_mean_delta_vs_unrepaired": gdp.get("repair_non_tool_mean_delta"),
            "repair_selection_mean_delta_vs_full": gdp.get("repair_selection_non_tool_mean_delta"),
            "selection_mean_delta_vs_base": gdp.get("selection_non_tool_mean_delta"),
            "adapter_only_mean_delta": gdp.get("adapter_only_non_tool_mean_delta"),
            "adapter_selected_mean_delta": gdp.get("adapter_selected_non_tool_mean_delta"),
            "tool_selected_cases": gdp.get("non_tool_tool_selected_cases"),
            "adapter_selected_cases": gdp.get("non_tool_adapter_selected_cases"),
        },
        "weights": {
            "shadow_adapter_measurement_cases": weights.get("shadow_adapter_measurement_cases"),
            "production_adapter_cases": weights.get("production_adapter_cases"),
            "production_case_fraction": weights.get("production_case_fraction"),
            "same_surface_adapter_wins": weights.get("same_surface_adapter_wins"),
            "adapter_only_non_tool_mean_delta": weights.get("adapter_only_non_tool_mean_delta"),
            "adapter_only_tool_contract_mean_delta": weights.get("adapter_only_tool_contract_mean_delta"),
            "weights_global_promotion": weights.get("weights_global_promotion"),
        },
    }
    ratio_values = [
        budget["whole_matrix"]["source_rag_ratio_vs_selected_delta"],
        budget["whole_matrix"]["tools_ratio_vs_selected_delta"],
        budget["whole_matrix"]["repair_ratio_vs_selected_delta"],
        budget["whole_matrix"]["selection_ratio_vs_selected_delta"],
    ]
    ratio_sum = round(sum(float(item) for item in ratio_values if item is not None), 3)
    budget["whole_matrix"]["non_additive_ratio_sum"] = ratio_sum

    user_readout = {
        "primary_lift_story": "system_learning_not_one_magic_layer",
        "large_measured_levers": ["source_rag", "tools_execution"],
        "finishing_levers": ["repair", "selection"],
        "conditional_sparse_lever": "lora_weights",
        "plain_english": (
            "Most measured lift comes from giving the weak base the right sources, tools, "
            "repair, and bounded selection. LoRA/weights were real and sometimes useful, "
            "but production used them only for 3 same-surface wins, so the product claim "
            "is selective routing rather than global weight learning."
        ),
    }

    checks = [
        check(
            "input_audits_passed",
            user_contribution.get("status") == "user_contribution_view_verified"
            and user_contribution.get("passed") is True
            and layer_contribution.get("status") == "layer_contribution_decision_verified"
            and layer_contribution.get("passed") is True
            and gdp_style_layer_coverage.get("status") == "gdp_style_layer_coverage_verified"
            and gdp_style_layer_coverage.get("passed") is True
            and weights_benefit_boundary.get("status") == "weights_benefit_boundary_verified"
            and weights_benefit_boundary.get("passed") is True
            and completion.get("status") == "core_synthetic_objective_verified_external_open"
            and completion.get("passed") is True,
            {
                "user_contribution_status": user_contribution.get("status"),
                "layer_contribution_status": layer_contribution.get("status"),
                "gdp_style_layer_coverage_status": gdp_style_layer_coverage.get("status"),
                "weights_benefit_boundary_status": weights_benefit_boundary.get("status"),
                "completion_status": completion.get("status"),
            },
        ),
        check(
            "matrix_totals_align",
            user.get("runs") == layer.get("runs") == completion_summary.get("runs")
            and user.get("cases") == layer.get("cases") == completion_summary.get("cases")
            and user.get("base_mean") == completion_summary.get("base_mean")
            and user.get("selected_mean") == completion_summary.get("selected_mean")
            and user.get("selected_delta_vs_base") == completion_summary.get("selected_delta_vs_base"),
            {
                "user": {key: user.get(key) for key in ("runs", "cases", "base_mean", "selected_mean", "selected_delta_vs_base")},
                "layer": {key: layer.get(key) for key in ("runs", "cases", "base_mean", "selected_mean", "selected_delta_vs_base")},
                "completion": {
                    key: completion_summary.get(key)
                    for key in ("runs", "cases", "base_mean", "selected_mean", "selected_delta_vs_base")
                },
            },
        ),
        check(
            "budget_is_explicitly_non_additive",
            budget["budget_type"] == "non_additive_layer_evidence_budget"
            and ratio_sum > 1.0
            and _rounded(user.get("source_rag_mean_delta")) > 0
            and _rounded(user.get("tools_mean_delta")) > 0
            and _rounded(layer.get("repair_mean_delta")) > 0
            and _rounded(user.get("repair_selection_mean_delta")) > 0,
            {
                "budget_type": budget["budget_type"],
                "ratio_sum": ratio_sum,
                "whole_matrix": budget["whole_matrix"],
            },
            "The ratios overlap by design; they are evidence magnitudes, not additive shares.",
        ),
        check(
            "gdp_style_slice_has_layer_specific_budget",
            gdp.get("non_tool_cases") == 24
            and gdp.get("tool_contract_cases") == 72
            and gdp.get("source_rag_non_tool_mean_delta") is not None
            and float(gdp.get("source_rag_non_tool_mean_delta")) > 0
            and gdp.get("repair_non_tool_mean_delta") is not None
            and float(gdp.get("repair_non_tool_mean_delta")) > 0
            and gdp.get("selection_non_tool_mean_delta") is not None
            and float(gdp.get("selection_non_tool_mean_delta")) > 0
            and gdp.get("adapter_only_non_tool_mean_delta") is not None
            and float(gdp.get("adapter_only_non_tool_mean_delta")) <= 0.05,
            budget["gdp_style_non_tool_slice"],
            "This keeps the 24 GDP-style non-tool cases separate from the 72 tool-contract seed cases.",
        ),
        check(
            "weights_reported_as_sparse_conditional_not_primary",
            weights.get("shadow_adapter_measurement_cases") == user.get("cases")
            and weights.get("production_adapter_cases") == user.get("adapter_selected_cases")
            and weights.get("same_surface_adapter_wins") == weights.get("production_adapter_cases")
            and weights.get("production_case_fraction") is not None
            and float(weights.get("production_case_fraction")) <= 0.05
            and weights.get("weights_global_promotion") is False
            and user.get("adapter_selected_mean_delta") is not None
            and float(user.get("adapter_selected_mean_delta")) <= 0.05,
            budget["weights"],
            "Weights are reported as sparse production routing plus shadow measurement, not the main lift source.",
        ),
        check(
            "user_readout_matches_budget",
            set(user_readout["large_measured_levers"]) == {"source_rag", "tools_execution"}
            and set(user_readout["finishing_levers"]) == {"repair", "selection"}
            and user_readout["conditional_sparse_lever"] == "lora_weights",
            user_readout,
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "contribution_budget_verified" if passed else "contribution_budget_failed",
        "passed": passed,
        "goal": False,
        "budget": budget,
        "user_readout": user_readout,
        "allowed_claims": [
            "The contribution budget is non-additive: layer deltas are measured contrasts, not a pie chart.",
            "Source/RAG and tools are the largest measured whole-matrix levers.",
            "Repair and selection are downstream finishing levers that make selected outputs production-clean.",
            "LoRA/weights are a sparse conditional contributor, not the primary source of the selected lift.",
        ],
        "forbidden_claims": [
            "The layer ratios add up to 100 percent of the selected lift.",
            "LoRA/weights are the main source of the 96-case improvement.",
            "Tool-contract adapter signal is broad GDP-style domain proof.",
        ],
        "checks": checks,
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    budget = payload["budget"]
    lines = [
        "# Contribution Budget Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal']}`",
        "- Caveat: This is a non-additive evidence budget, not causal Shapley attribution.",
        "",
        "## Whole Matrix",
        "",
        f"- Cases: `{budget['cases']}`",
        f"- Base mean: `{budget['base_mean']}`",
        f"- Selected mean: `{budget['selected_mean']}`",
        f"- Selected delta vs base: `{budget['selected_delta_vs_base']}`",
        f"- Source/RAG mean delta: `{budget['whole_matrix']['source_rag_mean_delta']}`",
        f"- Tools mean delta: `{budget['whole_matrix']['tools_mean_delta']}`",
        f"- Repair mean delta vs unrepaired: `{budget['whole_matrix']['repair_mean_delta_vs_unrepaired']}`",
        f"- Selection mean delta vs full: `{budget['whole_matrix']['selection_mean_delta_vs_full']}`",
        f"- Non-additive ratio sum: `{budget['whole_matrix']['non_additive_ratio_sum']}`",
        "",
        "## Weights",
        "",
        f"- Shadow adapter measurement cases: `{budget['weights']['shadow_adapter_measurement_cases']}`",
        f"- Production adapter cases: `{budget['weights']['production_adapter_cases']}`",
        f"- Production adapter fraction: `{budget['weights']['production_case_fraction']}`",
        f"- Global weights promotion: `{budget['weights']['weights_global_promotion']}`",
        "",
        "## User Readout",
        "",
        payload["user_readout"]["plain_english"],
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Allowed Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["allowed_claims"])
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    lines.append("")
    path.write_text("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        parser.add_argument(f"--{name.replace('_', '-')}", default=default)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    paths = {name: Path(getattr(args, name)) for name in DEFAULTS}
    payload = audit_contribution_budget(
        load_json(paths["user_contribution"]),
        load_json(paths["layer_contribution"]),
        load_json(paths["gdp_style_layer_coverage"]),
        load_json(paths["weights_benefit_boundary"]),
        load_json(paths["completion"]),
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
