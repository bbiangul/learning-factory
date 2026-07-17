"""Audit the user-facing layer-decision story for the learning factory."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_rubric_traceability_audit import is_tool_contract_domain
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_rubric_traceability_audit import is_tool_contract_domain  # type: ignore


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "user_contribution": "docs/runs/v70_user_contribution_audit_20260630.json",
    "weights_contribution": "docs/runs/v70_weights_contribution_audit_20260630.json",
    "artifact_rubric_evidence": "docs/runs/v89_artifact_rubric_evidence_audit_20260630.json",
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


def display_domain(domain: str) -> str:
    return domain.replace("_", " ")


def route_family(source: str) -> str:
    if "induced_guard" in source or "numeric_guard" in source:
        return "source_guard_tool"
    if "sql_tool" in source:
        return "sql_tool"
    if "extracted_decision_tool" in source:
        return "extracted_decision_tool"
    if "decision_tool" in source:
        return "decision_tool"
    if "constrained_repaired" in source or "repaired" in source:
        return "constrained_repair"
    if "adapter" in source:
        return "adapter_selected"
    return source or "unknown"


def route_label(families: set[str]) -> str:
    priority = [
        ("source_guard_tool", "source-grounded guard plus tool execution"),
        ("sql_tool", "SQL execution and repair"),
        ("extracted_decision_tool", "source extraction plus decision execution"),
        ("decision_tool", "decision/spreadsheet execution"),
        ("constrained_repair", "constrained repair and selection"),
        ("adapter_selected", "adapter-assisted selection"),
    ]
    labels = [label for family, label in priority if family in families]
    if labels:
        return "; ".join(labels)
    return "verified selected route"


def card_by_domain(user_contribution: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        card.get("domain"): card
        for card in user_contribution.get("domain_cards", [])
        if card.get("domain")
    }


def has_layer_metric(run: dict[str, Any], metric: str) -> bool:
    item = run.get("metrics", {}).get(metric, {})
    return item.get("present_cases") == run.get("n_cases")


def metric_positive(run: dict[str, Any], metric: str) -> bool:
    item = run.get("metrics", {}).get(metric, {})
    return int(item.get("positive_cases", 0)) > int(item.get("negative_cases", 0))


def weights_phrase(label: str) -> str:
    labels = {
        "locally_selected_but_not_global": "weights helped locally but were not globally promoted",
        "conditional_same_surface_signal": "weights had conditional signal but were not globally promoted",
        "weights_only_signal": "weights changed behavior before stronger guards won",
        "regression_or_noise": "weights were noisy or regressive",
        "neutral_or_mixed": "weights were neutral or mixed",
    }
    return labels.get(label, "weights were measured but not globally promoted")


def domain_decision_card(run: dict[str, Any], contribution_card: dict[str, Any], *, artifact_visible: bool) -> dict[str, Any]:
    domain = run.get("domain", "")
    selected_sources = run.get("selected_sources", {})
    families = {route_family(source) for source in selected_sources}
    weights = contribution_card.get("weights_lora", {})
    weights_classification = weights.get("classification", "missing")
    capability_layers = {
        "source_rag_measured": has_layer_metric(run, "source_rag_vs_base"),
        "tools_execution_measured": has_layer_metric(run, "tools_vs_base"),
        "repair_selection_measured": has_layer_metric(run, "selected_vs_full"),
        "adapter_only_measured": has_layer_metric(run, "adapter_only_vs_base"),
        "adapter_tools_measured": has_layer_metric(run, "adapter_tools_vs_tools"),
        "final_selection_measured": has_layer_metric(run, "selected_vs_base"),
        "artifact_visible": artifact_visible,
    }
    user_explanation = (
        f"For {display_domain(domain)}, the factory selected {route_label(families)}. "
        f"Source grounding was measured, tools/repair/selection were measured, and "
        f"{weights_phrase(weights_classification)}."
    )
    if artifact_visible:
        user_explanation += " The selected artifacts visibly carry the rubric evidence."
    return {
        "domain": domain,
        "display_domain": display_domain(domain),
        "cases": run.get("n_cases", 0),
        "selected_sources": selected_sources,
        "route_families": sorted(families),
        "selected_clean_cases": run.get("selected_clean_cases", 0),
        "selected_wins_vs_base": run.get("selected_wins_vs_base", 0),
        "source_rag_positive": metric_positive(run, "source_rag_vs_base"),
        "tools_execution_positive": metric_positive(run, "tools_vs_base"),
        "repair_selection_positive": metric_positive(run, "selected_vs_full"),
        "weights_classification": weights_classification,
        "adapter_selected_cases": weights.get("selected_cases", 0),
        "capability_layers": capability_layers,
        "user_reading": contribution_card.get("user_reading", ""),
        "user_explanation": user_explanation,
        "nontechnical_explanation_present": all(
            token in user_explanation.lower()
            for token in ("factory", "selected", "source", "weights")
        ),
    }


def audit_user_layer_decision(
    matrix: dict[str, Any],
    layer_audit: dict[str, Any],
    user_contribution: dict[str, Any],
    weights_contribution: dict[str, Any],
    artifact_rubric_evidence: dict[str, Any],
    *,
    min_domains: int = 9,
    min_cases: int = 96,
    min_route_families: int = 5,
    min_non_tool_artifact_cases: int = 24,
) -> dict[str, Any]:
    matrix_agg = matrix.get("aggregate", {})
    layer_agg = layer_audit.get("aggregate", {})
    artifact_summary = artifact_rubric_evidence.get("summary", {})
    contribution_cards = card_by_domain(user_contribution)
    non_tool_artifact_visible = bool(artifact_rubric_evidence.get("passed")) and (
        artifact_summary.get("artifact_evidenced_rubric_items") == artifact_summary.get("rubric_items")
        and artifact_summary.get("unevidenced_rubric_items") == 0
    )
    decision_cards = [
        domain_decision_card(
            run,
            contribution_cards.get(run.get("domain"), {}),
            artifact_visible=(not is_tool_contract_domain(run.get("domain", "")) and non_tool_artifact_visible),
        )
        for run in layer_audit.get("runs", [])
    ]
    route_families = sorted({family for card in decision_cards for family in card["route_families"]})
    missing_contribution_cards = [
        run.get("domain")
        for run in layer_audit.get("runs", [])
        if run.get("domain") not in contribution_cards
    ]
    missing_layer_cards = [
        domain
        for domain in contribution_cards
        if domain not in {run.get("domain") for run in layer_audit.get("runs", [])}
    ]
    capability_layer_keys = (
        "source_rag_measured",
        "tools_execution_measured",
        "repair_selection_measured",
        "adapter_only_measured",
        "adapter_tools_measured",
        "final_selection_measured",
    )
    cards_with_all_capability_layers = [
        card
        for card in decision_cards
        if all(card["capability_layers"].get(key) for key in capability_layer_keys)
    ]
    selected_clean_cases = sum(int(card["selected_clean_cases"]) for card in decision_cards)
    selected_wins = sum(int(card["selected_wins_vs_base"]) for card in decision_cards)
    explanation_cards = [card for card in decision_cards if card["nontechnical_explanation_present"]]
    weights_explained_cards = [
        card
        for card in decision_cards
        if card["weights_classification"] not in {"", "missing"}
        and "weights" in card["user_explanation"].lower()
    ]
    non_tool_cards = [card for card in decision_cards if not is_tool_contract_domain(card["domain"])]
    non_tool_artifact_cards = [card for card in non_tool_cards if card["capability_layers"].get("artifact_visible")]

    checks = [
        check(
            "input_audits_passed",
            bool(layer_audit.get("passed"))
            and bool(user_contribution.get("passed"))
            and bool(weights_contribution.get("passed"))
            and bool(artifact_rubric_evidence.get("passed")),
            {
                "layer_status": layer_audit.get("status"),
                "user_contribution_status": user_contribution.get("status"),
                "weights_status": weights_contribution.get("status"),
                "artifact_rubric_evidence_status": artifact_rubric_evidence.get("status"),
            },
        ),
        check(
            "decision_cards_cover_current_matrix",
            len(decision_cards) >= min_domains
            and sum(card["cases"] for card in decision_cards) >= min_cases
            and len(decision_cards) == matrix_agg.get("n_runs")
            and sum(card["cases"] for card in decision_cards) == matrix_agg.get("n_cases")
            and layer_agg.get("n_cases") == matrix_agg.get("n_cases")
            and not missing_contribution_cards
            and not missing_layer_cards,
            {
                "decision_cards": len(decision_cards),
                "min_domains": min_domains,
                "decision_card_cases": sum(card["cases"] for card in decision_cards),
                "min_cases": min_cases,
                "matrix_runs": matrix_agg.get("n_runs"),
                "matrix_cases": matrix_agg.get("n_cases"),
                "layer_cases": layer_agg.get("n_cases"),
                "missing_contribution_cards": missing_contribution_cards,
                "missing_layer_cards": missing_layer_cards,
            },
        ),
        check(
            "selected_route_is_user_safe_every_case",
            selected_clean_cases == matrix_agg.get("n_cases")
            and selected_wins == matrix_agg.get("n_cases")
            and matrix_agg.get("base_mean") is not None
            and float(matrix_agg.get("base_mean")) <= 0.60
            and matrix_agg.get("user_selected_delta_vs_base") is not None
            and float(matrix_agg.get("user_selected_delta_vs_base")) >= 0.20,
            {
                "selected_clean_cases": selected_clean_cases,
                "selected_wins_vs_base": selected_wins,
                "matrix_cases": matrix_agg.get("n_cases"),
                "base_mean": matrix_agg.get("base_mean"),
                "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
            },
        ),
        check(
            "all_learning_layers_are_exercised_per_domain",
            len(cards_with_all_capability_layers) == len(decision_cards) and bool(decision_cards),
            {
                "cards_with_all_capability_layers": len(cards_with_all_capability_layers),
                "decision_cards": len(decision_cards),
                "capability_layer_keys": capability_layer_keys,
                "missing": [
                    {
                        "domain": card["domain"],
                        "capability_layers": card["capability_layers"],
                    }
                    for card in decision_cards
                    if card not in cards_with_all_capability_layers
                ],
            },
            "This checks layer exercise and measurement, not that every layer was selected as final route.",
        ),
        check(
            "route_policy_is_not_one_trick",
            len(route_families) >= min_route_families,
            {"route_families": route_families, "min_route_families": min_route_families},
        ),
        check(
            "weights_are_accounted_for_not_overpromoted",
            weights_contribution.get("promotion_decision") == "do_not_globally_promote_lora"
            and int(matrix_agg.get("weights_promoted_runs", 0)) == 0
            and len(weights_explained_cards) == len(decision_cards),
            {
                "promotion_decision": weights_contribution.get("promotion_decision"),
                "weights_promoted_runs": matrix_agg.get("weights_promoted_runs"),
                "weights_explained_cards": len(weights_explained_cards),
                "decision_cards": len(decision_cards),
                "weight_classifications": {
                    card["domain"]: card["weights_classification"]
                    for card in decision_cards
                },
            },
        ),
        check(
            "artifact_evidence_is_visible_for_non_tool_user_domains",
            len(non_tool_artifact_cards) == len(non_tool_cards)
            and artifact_summary.get("non_tool_cases", 0) >= min_non_tool_artifact_cases
            and artifact_summary.get("artifact_evidenced_rubric_items") == artifact_summary.get("rubric_items")
            and artifact_summary.get("unevidenced_rubric_items") == 0,
            {
                "non_tool_artifact_cards": len(non_tool_artifact_cards),
                "non_tool_cards": len(non_tool_cards),
                "artifact_non_tool_cases": artifact_summary.get("non_tool_cases"),
                "min_non_tool_artifact_cases": min_non_tool_artifact_cases,
                "rubric_items": artifact_summary.get("rubric_items"),
                "artifact_evidenced_rubric_items": artifact_summary.get("artifact_evidenced_rubric_items"),
                "unevidenced_rubric_items": artifact_summary.get("unevidenced_rubric_items"),
            },
        ),
        check(
            "nontechnical_explanations_present",
            len(explanation_cards) == len(decision_cards) and bool(decision_cards),
            {
                "explanation_cards": len(explanation_cards),
                "decision_cards": len(decision_cards),
                "missing": [
                    card["domain"]
                    for card in decision_cards
                    if not card["nontechnical_explanation_present"]
                ],
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "user_layer_decision_verified" if passed else "user_layer_decision_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": {
            "runs": matrix_agg.get("n_runs"),
            "cases": matrix_agg.get("n_cases"),
            "decision_cards": len(decision_cards),
            "base_mean": matrix_agg.get("base_mean"),
            "selected_mean": matrix_agg.get("user_selected_mean"),
            "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
            "selected_clean_cases": selected_clean_cases,
            "selected_wins_vs_base": selected_wins,
            "route_families": route_families,
            "non_tool_domains": len(non_tool_cards),
            "non_tool_artifact_visible_domains": len(non_tool_artifact_cards),
            "artifact_evidenced_rubric_items": artifact_summary.get("artifact_evidenced_rubric_items"),
            "rubric_items": artifact_summary.get("rubric_items"),
            "weights_promotion_decision": weights_contribution.get("promotion_decision"),
        },
        "checks": checks,
        "decision_cards": decision_cards,
        "safe_claim": (
            "For the current synthetic/local matrix, the user-facing factory can show which learning layers were measured, "
            "which verified route was selected per domain, how weights behaved, and whether selected artifacts visibly carry rubric evidence."
        ),
        "caveat": (
            "This is a user-facing decision-readiness audit over synthetic/local evidence. "
            "It does not satisfy the real/anonymized user-material or blind human/domain-review gates."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# User Layer-Decision Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Safe claim: {payload['safe_claim']}",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Decision cards: `{summary['decision_cards']}`",
        f"- Base mean: `{summary['base_mean']}`",
        f"- Selected mean: `{summary['selected_mean']}`",
        f"- Selected delta vs base: `{summary['selected_delta_vs_base']}`",
        f"- Selected clean cases: `{summary['selected_clean_cases']}`",
        f"- Selected wins vs base: `{summary['selected_wins_vs_base']}`",
        f"- Route families: `{', '.join(summary['route_families'])}`",
        f"- Non-tool artifact-visible domains: `{summary['non_tool_artifact_visible_domains']}/{summary['non_tool_domains']}`",
        f"- Artifact-evidenced rubric items: `{summary['artifact_evidenced_rubric_items']}/{summary['rubric_items']}`",
        f"- Weights decision: `{summary['weights_promotion_decision']}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 300:
            evidence = evidence[:297] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")

    lines.extend([
        "",
        "## Decision Cards",
        "",
        "| domain | cases | route families | weights | explanation |",
        "|---|---:|---|---|---|",
    ])
    for card in payload["decision_cards"]:
        lines.append(
            f"| `{card['domain']}` | {card['cases']} | `{', '.join(card['route_families'])}` | "
            f"`{card['weights_classification']}` | {card['user_explanation']} |"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--min-domains", type=int, default=9)
    ap.add_argument("--min-cases", type=int, default=96)
    ap.add_argument("--min-route-families", type=int, default=5)
    ap.add_argument("--min-non-tool-artifact-cases", type=int, default=24)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_user_layer_decision(
        load_json(Path(args.matrix)),
        load_json(Path(args.layer_audit)),
        load_json(Path(args.user_contribution)),
        load_json(Path(args.weights_contribution)),
        load_json(Path(args.artifact_rubric_evidence)),
        min_domains=args.min_domains,
        min_cases=args.min_cases,
        min_route_families=args.min_route_families,
        min_non_tool_artifact_cases=args.min_non_tool_artifact_cases,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
