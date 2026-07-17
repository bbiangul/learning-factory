"""Audit the admitted layer-contribution decision for the learning factory."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "layer_metric_integrity": "docs/runs/v126_layer_metric_integrity_audit_20260630.json",
    "selection_integrity": "docs/runs/v120_selection_integrity_audit_20260630.json",
    "selection_policy": "docs/runs/v163_selection_policy_audit_20260630.json",
    "weights_lane_admission": "docs/runs/v99_weights_lane_admission_audit_20260630.json",
    "weights_routing_decision": "docs/runs/v158_weights_routing_decision_audit_20260630.json",
    "weights_selection_provenance": "docs/runs/v193_weights_selection_provenance_audit_20260630.json",
    "user_layer_decision": "docs/runs/v92_user_layer_decision_audit_20260630.json",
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


def _metric(layer_metric_integrity: dict[str, Any], name: str) -> dict[str, Any]:
    return (
        layer_metric_integrity.get("summary", {})
        .get("proof_critical_metrics", {})
        .get(name, {})
    )


def _mean_delta(item: dict[str, Any]) -> float | None:
    value = item.get("mean_delta")
    return float(value) if value is not None else None


def _positive_over_negative(item: dict[str, Any]) -> bool:
    return int(item.get("positive_cases", 0)) > int(item.get("negative_cases", 0))


def _selected_adapter_cases(layer_audit: dict[str, Any]) -> int:
    selected_sources = layer_audit.get("aggregate", {}).get("selected_sources", {})
    return sum(
        int(count)
        for name, count in selected_sources.items()
        if name.startswith("full_with_adapter") or name.startswith("adapter_")
    )


def _layer_decision(name: str, admitted: bool, reason: str, evidence: Any) -> dict[str, Any]:
    return {
        "layer": name,
        "admitted": bool(admitted),
        "decision": "admitted" if admitted else "not_admitted",
        "reason": reason,
        "evidence": evidence,
    }


def _domain_summaries(user_layer_decision: dict[str, Any]) -> list[dict[str, Any]]:
    cards = []
    for card in user_layer_decision.get("decision_cards", []):
        cards.append({
            "domain": card.get("domain"),
            "cases": card.get("cases"),
            "route_families": card.get("route_families", []),
            "selected_sources": card.get("selected_sources", {}),
            "weights_classification": card.get("weights_classification"),
            "adapter_selected_cases": card.get("adapter_selected_cases", 0),
            "user_explanation": card.get("user_explanation", ""),
        })
    return cards


def audit_layer_contribution_decision(
    matrix: dict[str, Any],
    layer_audit: dict[str, Any],
    layer_metric_integrity: dict[str, Any],
    selection_integrity: dict[str, Any],
    selection_policy: dict[str, Any],
    weights_lane_admission: dict[str, Any],
    weights_routing_decision: dict[str, Any],
    weights_selection_provenance: dict[str, Any],
    user_layer_decision: dict[str, Any],
    *,
    eps: float = 0.05,
    min_cases: int = 96,
    min_route_families: int = 5,
) -> dict[str, Any]:
    matrix_agg = matrix.get("aggregate", {})
    layer_agg = layer_audit.get("aggregate", {})
    metric_summary = layer_metric_integrity.get("summary", {})
    selection_integrity_summary = selection_integrity.get("summary", {})
    selection_policy_summary = selection_policy.get("summary", {})
    routing_summary = weights_routing_decision.get("summary", {})
    provenance_summary = weights_selection_provenance.get("summary", {})
    user_summary = user_layer_decision.get("summary", {})
    cases = matrix_agg.get("n_cases")

    source = _metric(layer_metric_integrity, "source_rag_vs_base")
    tools = _metric(layer_metric_integrity, "tools_vs_base")
    adapter_only = _metric(layer_metric_integrity, "adapter_only_vs_base")
    adapter_tools = _metric(layer_metric_integrity, "adapter_tools_vs_tools")
    repair_metric = _metric(layer_metric_integrity, "repair_vs_full")
    selected = _metric(layer_metric_integrity, "selected_vs_base")
    repair_selection = _metric(layer_metric_integrity, "selected_vs_full")
    adapter_selected = _metric(layer_metric_integrity, "adapter_selected_vs_selected")
    selected_adapter_cases = _selected_adapter_cases(layer_audit)

    source_admitted = (
        source.get("present_cases") == cases
        and (_mean_delta(source) or 0.0) >= 0.20
        and _positive_over_negative(source)
    )
    tools_admitted = (
        tools.get("present_cases") == cases
        and (_mean_delta(tools) or 0.0) >= 0.20
        and _positive_over_negative(tools)
        and int(layer_agg.get("tool_selected_cases", 0)) > 0
    )
    repair_admitted = (
        repair_metric.get("present_cases") == cases
        and layer_agg.get("repair_candidate_cases") == cases
        and (_mean_delta(repair_metric) or 0.0) > 0.10
        and int(repair_metric.get("positive_cases", 0)) >= 40
        and int(repair_metric.get("positive_cases", 0)) > int(repair_metric.get("negative_cases", 0))
        and int(repair_metric.get("negative_cases", 0)) <= 2
    )
    selection_admitted = (
        selected.get("present_cases") == cases
        and selected.get("positive_cases") == cases
        and selected.get("negative_cases") == 0
        and matrix_agg.get("user_selected_wins_vs_base") == cases
        and matrix_agg.get("production_clean_cases") == cases
        and bool(selection_integrity.get("passed"))
        and selection_integrity.get("status") == "selection_integrity_verified"
        and selection_integrity_summary.get("records") == cases
        and not selection_integrity_summary.get("issue_counts")
        and bool(selection_policy.get("passed"))
        and selection_policy.get("status") == "selection_policy_verified"
        and selection_policy_summary.get("records") == cases
        and selection_policy_summary.get("matrix_cases") == cases
        and not selection_policy_summary.get("issue_counts")
    )
    weights_admitted = (
        bool(weights_lane_admission.get("passed"))
        and bool(weights_routing_decision.get("passed"))
        and bool(weights_selection_provenance.get("passed"))
        and weights_lane_admission.get("weights_exercised_with_replayable_adapters") is True
        and weights_lane_admission.get("conditional_weight_signal_admitted") is True
        and weights_lane_admission.get("weights_globally_admitted") is False
        and weights_routing_decision.get("status") == "weights_routing_decision_verified"
        and weights_selection_provenance.get("status") == "weights_selection_provenance_verified"
        and routing_summary.get("routing_decision") == "use_weights_selectively_when_same_surface_adapter_leaf_wins"
        and routing_summary.get("selected_adapter_cases_non_tool") == selected_adapter_cases
        and routing_summary.get("selected_adapter_positive_cases") == selected_adapter_cases
        and routing_summary.get("weights_global_promotion") is False
        and provenance_summary.get("production_adapter_count") == selected_adapter_cases
        and provenance_summary.get("same_surface_win_count") == selected_adapter_cases
        and provenance_summary.get("shadow_adapter_count") == cases
        and provenance_summary.get("weights_global_promotion") is False
        and adapter_only.get("present_cases") == cases
        and adapter_tools.get("present_cases") == cases
        and adapter_selected.get("present_cases") == cases
        and (_mean_delta(adapter_only) or 0.0) > eps
        and (_mean_delta(adapter_selected) or 0.0) <= eps
    )

    layer_decisions = [
        _layer_decision(
            "source_rag",
            source_admitted,
            "Source/RAG is admitted when it has complete paired denominators, material positive delta, and more positive than negative cases.",
            source,
        ),
        _layer_decision(
            "tools_execution",
            tools_admitted,
            "Tools are admitted when tool lanes materially beat base and the selected route actually uses tool/execution cases.",
            {"tools_vs_base": tools, "tool_selected_cases": layer_agg.get("tool_selected_cases")},
        ),
        _layer_decision(
            "repair",
            repair_admitted,
            "Repair is admitted when repaired/guarded candidates improve over the unrepaired full/source-tool baseline with complete paired denominators.",
            {
                "repair_vs_full": repair_metric,
                "repair_candidate_cases": layer_agg.get("repair_candidate_cases"),
                "repair_sources": layer_agg.get("repair_sources"),
            },
        ),
        _layer_decision(
            "selection",
            selection_admitted,
            "Selection is admitted when every selected case beats the weak base, every selected output is production-clean, and V120/V163 prove bounded non-oracle selection.",
            {
                "selected_vs_base": selected,
                "selected_vs_full": repair_selection,
                "selected_wins_vs_base": matrix_agg.get("user_selected_wins_vs_base"),
                "production_clean_cases": matrix_agg.get("production_clean_cases"),
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_integrity_summary": selection_integrity_summary,
                "selection_policy_status": selection_policy.get("status"),
                "selection_policy_summary": selection_policy_summary,
            },
        ),
        _layer_decision(
            "lora_weights",
            weights_admitted,
            "LoRA/weights are admitted only as exercised conditional evidence: adapter-only has signal, replayable adapters exist, and same-surface selected evidence blocks global promotion.",
            {
                "weights_admission_status": weights_lane_admission.get("status"),
                "weights_admission_decision": weights_lane_admission.get("admission_decision"),
                "weights_routing_status": weights_routing_decision.get("status"),
                "weights_routing_decision": routing_summary.get("routing_decision"),
                "weights_selection_provenance_status": weights_selection_provenance.get("status"),
                "adapter_only_vs_base": adapter_only,
                "adapter_tools_vs_tools": adapter_tools,
                "adapter_selected_vs_selected": adapter_selected,
                "adapter_selected_cases": selected_adapter_cases,
                "selected_adapter_cases_non_tool": routing_summary.get("selected_adapter_cases_non_tool"),
                "selected_adapter_positive_cases": routing_summary.get("selected_adapter_positive_cases"),
                "selected_adapter_domains": routing_summary.get("selected_adapter_domains"),
                "production_adapter_count": provenance_summary.get("production_adapter_count"),
                "same_surface_win_count": provenance_summary.get("same_surface_win_count"),
                "shadow_adapter_count": provenance_summary.get("shadow_adapter_count"),
                "adapter_artifact_hash_count": provenance_summary.get("adapter_artifact_hash_count"),
                "adapter_artifact_min_model_bytes": provenance_summary.get("adapter_artifact_min_model_bytes"),
                "weights_globally_admitted": weights_lane_admission.get("weights_globally_admitted"),
                "routing_weights_global_promotion": routing_summary.get("weights_global_promotion"),
                "provenance_weights_global_promotion": provenance_summary.get("weights_global_promotion"),
            },
        ),
    ]
    admitted_layers = [item["layer"] for item in layer_decisions if item["admitted"]]

    checks = [
        check(
            "input_audits_passed",
            bool(layer_audit.get("passed"))
            and bool(layer_metric_integrity.get("passed"))
            and bool(selection_integrity.get("passed"))
            and bool(selection_policy.get("passed"))
            and bool(weights_lane_admission.get("passed"))
            and bool(weights_routing_decision.get("passed"))
            and bool(weights_selection_provenance.get("passed"))
            and bool(user_layer_decision.get("passed")),
            {
                "layer_status": layer_audit.get("status"),
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_policy_status": selection_policy.get("status"),
                "weights_lane_status": weights_lane_admission.get("status"),
                "weights_routing_status": weights_routing_decision.get("status"),
                "weights_selection_provenance_status": weights_selection_provenance.get("status"),
                "user_layer_decision_status": user_layer_decision.get("status"),
            },
        ),
        check(
            "paired_denominators_complete",
            not metric_summary.get("denominator_issues")
            and all(_metric(layer_metric_integrity, name).get("present_cases") == cases for name in REQUIRED_METRICS),
            {
                "cases": cases,
                "denominator_issues": metric_summary.get("denominator_issues"),
                "metrics": {name: _metric(layer_metric_integrity, name).get("present_cases") for name in REQUIRED_METRICS},
            },
        ),
        check("source_rag_admitted", source_admitted, source),
        check(
            "tools_execution_admitted",
            tools_admitted,
            {"tools_vs_base": tools, "tool_selected_cases": layer_agg.get("tool_selected_cases")},
        ),
        check(
            "repair_admitted",
            repair_admitted,
            {
                "repair_vs_full": repair_metric,
                "repair_candidate_cases": layer_agg.get("repair_candidate_cases"),
                "repair_sources": layer_agg.get("repair_sources"),
            },
        ),
        check(
            "selection_admitted",
            selection_admitted,
            {
                "selected_vs_base": selected,
                "selected_vs_full": repair_selection,
                "selected_wins_vs_base": matrix_agg.get("user_selected_wins_vs_base"),
                "production_clean_cases": matrix_agg.get("production_clean_cases"),
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_integrity_summary": selection_integrity_summary,
                "selection_policy_status": selection_policy.get("status"),
                "selection_policy_summary": selection_policy_summary,
            },
        ),
        check(
            "weights_admitted_conditionally_not_globally",
            weights_admitted,
            layer_decisions[-1]["evidence"],
            "This admits conditional/replayable weights evidence only when routing and provenance separate production adapter use from shadow measurements.",
        ),
        check(
            "weights_routing_and_provenance_not_conflated",
            routing_summary.get("selected_adapter_cases_non_tool") == selected_adapter_cases
            and routing_summary.get("selected_adapter_positive_cases") == selected_adapter_cases
            and provenance_summary.get("production_adapter_count") == selected_adapter_cases
            and provenance_summary.get("same_surface_win_count") == selected_adapter_cases
            and provenance_summary.get("shadow_adapter_count") == cases
            and selected_adapter_cases > 0,
            {
                "adapter_selected_cases": selected_adapter_cases,
                "routing_selected_adapter_cases_non_tool": routing_summary.get("selected_adapter_cases_non_tool"),
                "routing_selected_adapter_positive_cases": routing_summary.get("selected_adapter_positive_cases"),
                "production_adapter_count": provenance_summary.get("production_adapter_count"),
                "same_surface_win_count": provenance_summary.get("same_surface_win_count"),
                "shadow_adapter_count": provenance_summary.get("shadow_adapter_count"),
                "cases": cases,
            },
            "Production adapter use must remain the small same-surface-winning subset; shadow adapter measurement must remain all cases.",
        ),
        check(
            "user_decision_cards_explain_layers",
            user_summary.get("decision_cards") == matrix_agg.get("n_runs")
            and user_summary.get("cases") == cases
            and len(user_summary.get("route_families", [])) >= min_route_families
            and len(_domain_summaries(user_layer_decision)) == matrix_agg.get("n_runs")
            and all("weights" in (card.get("user_explanation") or "").lower() for card in _domain_summaries(user_layer_decision)),
            {
                "decision_cards": user_summary.get("decision_cards"),
                "runs": matrix_agg.get("n_runs"),
                "cases": user_summary.get("cases"),
                "matrix_cases": cases,
                "route_families": user_summary.get("route_families"),
            },
        ),
        check(
            "minimum_scope_matches_current_goal",
            matrix_agg.get("n_runs", 0) >= 9
            and matrix_agg.get("n_cases", 0) >= min_cases
            and len(admitted_layers) == len(layer_decisions),
            {
                "runs": matrix_agg.get("n_runs"),
                "cases": matrix_agg.get("n_cases"),
                "min_cases": min_cases,
                "admitted_layers": admitted_layers,
                "required_layers": [item["layer"] for item in layer_decisions],
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "layer_contribution_decision_verified" if passed else "layer_contribution_decision_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": {
            "runs": matrix_agg.get("n_runs"),
            "cases": matrix_agg.get("n_cases"),
            "base_mean": matrix_agg.get("base_mean"),
            "selected_mean": matrix_agg.get("user_selected_mean"),
            "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
            "admitted_layers": admitted_layers,
            "source_rag_mean_delta": _mean_delta(source),
            "tools_mean_delta": _mean_delta(tools),
            "repair_mean_delta": _mean_delta(repair_metric),
            "repair_selection_mean_delta": _mean_delta(repair_selection),
            "adapter_only_mean_delta": _mean_delta(adapter_only),
            "adapter_tools_mean_delta": _mean_delta(adapter_tools),
            "adapter_selected_mean_delta": _mean_delta(adapter_selected),
            "tool_selected_cases": layer_agg.get("tool_selected_cases"),
            "repair_candidate_cases": layer_agg.get("repair_candidate_cases"),
            "repair_or_selection_selected_cases": layer_agg.get("repair_or_selection_selected_cases"),
            "adapter_selected_cases": selected_adapter_cases,
            "selected_adapter_cases_non_tool": routing_summary.get("selected_adapter_cases_non_tool"),
            "selected_adapter_positive_cases": routing_summary.get("selected_adapter_positive_cases"),
            "production_adapter_count": provenance_summary.get("production_adapter_count"),
            "shadow_adapter_count": provenance_summary.get("shadow_adapter_count"),
            "same_surface_win_count": provenance_summary.get("same_surface_win_count"),
            "adapter_artifact_hash_count": provenance_summary.get("adapter_artifact_hash_count"),
            "adapter_artifact_min_model_bytes": provenance_summary.get("adapter_artifact_min_model_bytes"),
            "weights_global_promotion": weights_lane_admission.get("weights_globally_admitted"),
            "route_families": user_summary.get("route_families", []),
        },
        "layer_decisions": layer_decisions,
        "domain_summaries": _domain_summaries(user_layer_decision),
        "checks": checks,
        "safe_claim": (
            "The current proof admits source/RAG, tools/execution, repair, final selection, "
            "and conditional LoRA/weights evidence as separately measured layers. Repair is measured "
            "against unrepaired full/source-tool baselines; selection is bounded by integrity and policy "
            "audits. LoRA/weights count "
            "only through selective same-surface routing and production-vs-shadow provenance; the proof "
            "still forbids claiming global LoRA promotion or external validity."
        ),
        "forbidden_claims": [
            "LoRA/weights are globally promoted.",
            "Any single layer explains the entire factory lift.",
            "The layer-contribution proof replaces real/anonymized user material or blind review.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Layer Contribution Decision Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Safe claim: {payload['safe_claim']}",
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Base mean: `{summary['base_mean']}`",
        f"- Selected mean: `{summary['selected_mean']}`",
        f"- Selected delta vs base: `{summary['selected_delta_vs_base']}`",
        f"- Admitted layers: `{summary['admitted_layers']}`",
        f"- Source/RAG mean delta: `{summary['source_rag_mean_delta']}`",
        f"- Tools mean delta: `{summary['tools_mean_delta']}`",
        f"- Repair mean delta: `{summary['repair_mean_delta']}`",
        f"- Repair/selection mean delta: `{summary['repair_selection_mean_delta']}`",
        f"- Adapter-only mean delta: `{summary['adapter_only_mean_delta']}`",
        f"- Adapter+tools mean delta: `{summary['adapter_tools_mean_delta']}`",
        f"- Adapter-selected mean delta: `{summary['adapter_selected_mean_delta']}`",
        f"- Tool-selected cases: `{summary['tool_selected_cases']}`",
        f"- Repair candidate cases: `{summary['repair_candidate_cases']}`",
        f"- Repair/selection-selected cases: `{summary['repair_or_selection_selected_cases']}`",
        f"- Adapter-selected cases: `{summary['adapter_selected_cases']}`",
        f"- Adapter-selected non-tool cases: `{summary['selected_adapter_cases_non_tool']}`",
        f"- Adapter same-surface positive cases: `{summary['selected_adapter_positive_cases']}`",
        f"- Production adapter count: `{summary['production_adapter_count']}`",
        f"- Shadow adapter count: `{summary['shadow_adapter_count']}`",
        f"- Same-surface adapter win count: `{summary['same_surface_win_count']}`",
        f"- Adapter artifact identities: `{summary['adapter_artifact_hash_count']}`",
        f"- Minimum adapter artifact size: `{summary['adapter_artifact_min_model_bytes']}` bytes",
        f"- Weights global promotion: `{summary['weights_global_promotion']}`",
        "",
        "## Layer Decisions",
        "",
        "| layer | admitted | decision | reason |",
        "|---|---:|---|---|",
    ]
    for item in payload["layer_decisions"]:
        lines.append(f"| `{item['layer']}` | `{item['admitted']}` | `{item['decision']}` | {item['reason']} |")
    lines.extend([
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---:|---|---|",
    ])
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 360:
            evidence = evidence[:357] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend([
        "",
        "## Domain Summaries",
        "",
        "| domain | cases | route families | weights |",
        "|---|---:|---|---|",
    ])
    for card in payload["domain_summaries"]:
        lines.append(
            f"| `{card['domain']}` | {card['cases']} | `{card['route_families']}` | `{card['weights_classification']}` |"
        )
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--min-cases", type=int, default=96)
    ap.add_argument("--min-route-families", type=int, default=5)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    paths = {name: Path(getattr(args, name)) for name in DEFAULTS}
    payload = audit_layer_contribution_decision(
        load_json(paths["matrix"]),
        load_json(paths["layer_audit"]),
        load_json(paths["layer_metric_integrity"]),
        load_json(paths["selection_integrity"]),
        load_json(paths["selection_policy"]),
        load_json(paths["weights_lane_admission"]),
        load_json(paths["weights_routing_decision"]),
        load_json(paths["weights_selection_provenance"]),
        load_json(paths["user_layer_decision"]),
        eps=args.eps,
        min_cases=args.min_cases,
        min_route_families=args.min_route_families,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({
        "status": payload["status"],
        "passed": payload["passed"],
        "admitted_layers": payload["summary"]["admitted_layers"],
    }))


if __name__ == "__main__":
    main()
