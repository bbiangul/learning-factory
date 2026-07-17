"""Map likely learning-factory critiques to evidence or explicit open gates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "completion_audit": "docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json",
    "external_proof_dossier": "docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.json",
    "external_evidence_kit": "docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.json",
    "external_return_false_positive_audit": "docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.json",
    "eval_surface_coverage": "docs/runs/v69_eval_surface_coverage_audit_20260630.json",
    "evaluator_calibration": "docs/runs/v222_evaluator_calibration_audit_20260701.json",
    "gdp_style_diversity": "docs/runs/v223_gdp_style_diversity_audit_20260701.json",
    "gdp_style_semantic_coverage": "docs/runs/v225_gdp_style_semantic_coverage_audit_20260701.json",
    "domain_balance": "docs/runs/v226_domain_balance_audit_20260701.json",
    "weights_routing_decision": "docs/runs/v158_weights_routing_decision_audit_20260630.json",
    "weights_selection_provenance": "docs/runs/v193_weights_selection_provenance_audit_20260630.json",
}

EXTERNAL_GATE_ALIASES = {
    "blind_human_or_expert_review": "blind_human_or_domain_expert_review",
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


def _completion_check(completion: dict[str, Any], name: str) -> dict[str, Any]:
    for item in completion.get("checks", []):
        if item.get("name") == name:
            return item
    return {}


def _completion_check_passed(completion: dict[str, Any], name: str) -> bool:
    return bool(_completion_check(completion, name).get("passed"))


def _summary(completion: dict[str, Any]) -> dict[str, Any]:
    return completion.get("summary") or {}


def _open_requirements(completion: dict[str, Any], dossier: dict[str, Any]) -> set[str]:
    completion_open = set(_summary(completion).get("external_open_requirements") or [])
    dossier_open = set((dossier.get("evidence_summary") or {}).get("external_open_requirements") or [])
    return {
        EXTERNAL_GATE_ALIASES.get(name, name)
        for name in completion_open | dossier_open
    }


def _critique(
    critique_id: str,
    question: str,
    status: str,
    evidence: Any,
    *,
    caveat: str = "",
    severity: str = "high",
) -> dict[str, Any]:
    return {
        "id": critique_id,
        "question": question,
        "severity": severity,
        "status": status,
        "passed": status in {"answered_by_evidence", "bounded_not_claimed", "open_external_gate"},
        "evidence": evidence,
        "caveat": caveat,
    }


def _answered_or_unanswered(condition: bool) -> str:
    return "answered_by_evidence" if condition else "unanswered"


def _external_status(
    *,
    gate_names: set[str],
    open_requirements: set[str],
    external_complete: bool,
) -> str:
    if external_complete and not (gate_names & open_requirements):
        return "answered_by_evidence"
    if gate_names & open_requirements:
        return "open_external_gate"
    return "unanswered"


def audit_adversarial_critiques(paths: dict[str, Path]) -> dict[str, Any]:
    artifacts = {
        name: {
            "path": str(path),
            "exists": path.exists(),
        }
        for name, path in paths.items()
    }
    missing = [name for name, item in artifacts.items() if not item["exists"]]
    payloads = {name: load_json(path) for name, path in paths.items() if path.exists()}

    completion = payloads.get("completion_audit", {})
    dossier = payloads.get("external_proof_dossier", {})
    kit = payloads.get("external_evidence_kit", {})
    return_fp = payloads.get("external_return_false_positive_audit", {})
    eval_surface = payloads.get("eval_surface_coverage", {})
    evaluator_calibration = payloads.get("evaluator_calibration", {})
    gdp_diversity = payloads.get("gdp_style_diversity", {})
    gdp_semantic = payloads.get("gdp_style_semantic_coverage", {})
    domain_balance = payloads.get("domain_balance", {})
    weights_routing = payloads.get("weights_routing_decision", {})
    weights_provenance = payloads.get("weights_selection_provenance", {})

    completion_summary = _summary(completion)
    open_requirements = _open_requirements(completion, dossier)
    external_complete = bool(
        completion.get("external_admission_complete")
        and completion.get("goal_complete")
        and dossier.get("external_complete")
    )

    weak_base_lift_ok = (
        bool(completion.get("passed"))
        and bool(completion.get("core_synthetic_objective_complete"))
        and completion_summary.get("base_mean") is not None
        and float(completion_summary.get("base_mean")) <= 0.60
        and completion_summary.get("selected_delta_vs_base") is not None
        and float(completion_summary.get("selected_delta_vs_base")) >= 0.20
        and completion_summary.get("selected_wins_vs_base") == completion_summary.get("cases")
        and _completion_check_passed(completion, "deliberately_weak_local_base_model")
        and _completion_check_passed(completion, "material_factory_lift_vs_base")
    )
    layer_attribution_ok = all(
        _completion_check_passed(completion, name)
        for name in (
            "source_rag_benefit_isolated",
            "tools_execution_benefit_isolated",
            "repair_benefit_isolated",
            "bounded_selection_policy_not_oracle",
            "lora_weights_exercised_and_gated",
            "weights_routing_decision_audited",
            "weights_selection_provenance_audited",
            "weights_benefit_boundary_audited",
            "contribution_budget_audited",
            "layer_contribution_decision_story",
        )
    )
    self_learning_ok = all(
        _completion_check_passed(completion, name)
        for name in (
            "active_gap_self_learning_behavior",
            "domain_playbook_induction_from_material",
            "learned_playbooks_activated_in_product_path",
            "learned_playbooks_persist_across_restart",
            "active_gap_learning_available_through_unified_learn_surface",
            "active_gap_guarded_answer_path",
            "specialist_interview_loop_learned_and_reused",
            "interview_context_learned_and_reused",
            "user_perspective_learning_loop",
        )
    )
    flywheel_assets_ok = _completion_check_passed(completion, "verified_flywheel_asset_chain")
    weights_routing_summary = weights_routing.get("summary") or {}
    weights_provenance_summary = weights_provenance.get("summary") or {}
    weights_bounded_ok = (
        _completion_check_passed(completion, "lora_weights_exercised_and_gated")
        and _completion_check_passed(completion, "weights_routing_decision_audited")
        and _completion_check_passed(completion, "weights_selection_provenance_audited")
        and weights_routing_summary.get("weights_global_promotion") is False
        and weights_provenance_summary.get("weights_global_promotion") is False
        and weights_provenance_summary.get("adapter_artifact_hash_count", 0) > 0
        and weights_provenance_summary.get("adapter_artifact_min_model_bytes", 0) >= 1_000_000
    )
    evaluator_ok = (
        _completion_check_passed(completion, "evaluator_calibration_controls")
        and _completion_check_passed(completion, "false_positive_and_leakage_controls")
        and bool(eval_surface.get("passed"))
        and bool(evaluator_calibration.get("passed"))
        and bool(return_fp.get("passed"))
        and return_fp.get("fixture_only") is True
    )
    gdp_diversity_ok = (
        _completion_check_passed(completion, "gdp_style_case_diversity_not_template_clone")
        and _completion_check_passed(completion, "gdp_style_semantic_intent_coverage")
        and bool(gdp_diversity.get("passed"))
        and (gdp_diversity.get("summary") or {}).get("high_similarity_pairs") == 0
        and (gdp_diversity.get("summary") or {}).get("duplicate_prompt_groups") == 0
        and (gdp_diversity.get("summary") or {}).get("duplicate_rubric_groups") == 0
        and bool(gdp_semantic.get("passed"))
        and (gdp_semantic.get("summary") or {}).get("specific_intent_count", 0) >= 24
        and (gdp_semantic.get("summary") or {}).get("unclassified_cases") == 0
        and (gdp_semantic.get("summary") or {}).get("duplicate_semantic_signature_groups") == 0
    )
    domain_balance_summary = domain_balance.get("summary") or {}
    domain_balance_ok = (
        _completion_check_passed(completion, "per_domain_balance_no_aggregate_masking")
        and _completion_check_passed(completion, "domain_layer_budget_audited")
        and bool(domain_balance.get("passed"))
        and domain_balance.get("status") == "domain_balance_verified"
        and domain_balance_summary.get("non_tool_runs", 0) >= 6
        and domain_balance_summary.get("non_tool_cases") == 24
        and domain_balance_summary.get("tool_contract_cases") == 72
        and domain_balance_summary.get("selected_wins_vs_base_non_tool")
        == domain_balance_summary.get("non_tool_cases")
        and domain_balance_summary.get("min_domain_delta_vs_base") is not None
        and float(domain_balance_summary.get("min_domain_delta_vs_base")) >= 0.20
        and domain_balance_summary.get("min_case_delta_vs_base") is not None
        and float(domain_balance_summary.get("min_case_delta_vs_base")) >= 0.20
        and domain_balance_summary.get("source_positive_domains") == domain_balance_summary.get("non_tool_runs")
        and domain_balance_summary.get("repair_selection_positive_domains") == domain_balance_summary.get("non_tool_runs")
        and domain_balance_summary.get("weights_global_promotion") is False
    )
    artifact_ok = (
        _completion_check_passed(completion, "artifact_evidence_visible")
        and _completion_check_passed(completion, "selected_outputs_production_clean")
        and bool(eval_surface.get("passed"))
    )
    external_return_ok = (
        bool(kit.get("passed"))
        and bool(return_fp.get("passed"))
        and return_fp.get("goal_complete") is False
        and return_fp.get("fixture_only") is True
    )

    critiques = [
        _critique(
            "weak_base_or_cherry_picked_lift",
            "Is the base actually weak, and is the reported lift material across all held-out cases?",
            _answered_or_unanswered(weak_base_lift_ok),
            {
                "base_mean": completion_summary.get("base_mean"),
                "selected_mean": completion_summary.get("selected_mean"),
                "selected_delta_vs_base": completion_summary.get("selected_delta_vs_base"),
                "selected_wins_vs_base": completion_summary.get("selected_wins_vs_base"),
                "cases": completion_summary.get("cases"),
                "weak_base_check": _completion_check(completion, "deliberately_weak_local_base_model").get("passed"),
                "lift_check": _completion_check(completion, "material_factory_lift_vs_base").get("passed"),
            },
            caveat="This answers the local/synthetic matrix claim, not external professional acceptance.",
        ),
        _critique(
            "gdp_style_cases_are_templates",
            "Are the GDP-style cases just template clones or near-duplicate prompts/rubrics?",
            _answered_or_unanswered(gdp_diversity_ok),
            {
                "completion_check": _completion_check(completion, "gdp_style_case_diversity_not_template_clone").get("passed"),
                "semantic_completion_check": _completion_check(completion, "gdp_style_semantic_intent_coverage").get("passed"),
                "diversity_status": gdp_diversity.get("status"),
                "diversity_summary": gdp_diversity.get("summary"),
                "semantic_coverage_status": gdp_semantic.get("status"),
                "semantic_coverage_summary": gdp_semantic.get("summary"),
            },
            caveat="Lexical/structural and deterministic semantic-facet diversity are not the same as external representativeness.",
        ),
        _critique(
            "aggregate_masking_by_easy_or_tool_contract_slice",
            "Could aggregate scores be hiding weak domains or tool-contract seed cases carrying the result?",
            _answered_or_unanswered(domain_balance_ok),
            {
                "completion_check": _completion_check(completion, "per_domain_balance_no_aggregate_masking").get("passed"),
                "domain_balance_status": domain_balance.get("status"),
                "domain_balance_summary": domain_balance_summary,
            },
            caveat="This answers per-domain masking inside the local/synthetic matrix; external representativeness is still gated separately.",
        ),
        _critique(
            "evaluator_false_positive_or_false_negative",
            "Could validators be too forgiving, too brittle, or leaking the answer?",
            _answered_or_unanswered(evaluator_ok),
            {
                "eval_surface_status": eval_surface.get("status"),
                "eval_surface_summary": eval_surface.get("summary"),
                "evaluator_calibration_status": evaluator_calibration.get("status"),
                "evaluator_calibration_summary": evaluator_calibration.get("summary"),
                "external_return_false_positive_status": return_fp.get("status"),
                "external_return_false_positive_fixture_only": return_fp.get("fixture_only"),
            },
            caveat="Evaluator controls reduce local false positives/negatives; blind human/domain review remains separate.",
        ),
        _critique(
            "layer_attribution_is_conflated",
            "Is the gain wrongly attributed to one layer instead of isolating source/RAG, tools, repair, selection, and weights?",
            _answered_or_unanswered(layer_attribution_ok),
            {
                name: _completion_check(completion, name).get("passed")
                for name in (
                    "source_rag_benefit_isolated",
                    "tools_execution_benefit_isolated",
                    "repair_benefit_isolated",
                    "bounded_selection_policy_not_oracle",
                    "lora_weights_exercised_and_gated",
                    "weights_routing_decision_audited",
                    "weights_selection_provenance_audited",
                    "layer_contribution_decision_story",
                )
            },
        ),
        _critique(
            "weights_lora_overclaimed",
            "Are LoRA/weights being overclaimed as the source of the whole improvement?",
            "bounded_not_claimed" if weights_bounded_ok else "unanswered",
            {
                "weights_routing_status": weights_routing.get("status"),
                "weights_routing_summary": weights_routing_summary,
                "weights_selection_provenance_status": weights_provenance.get("status"),
                "weights_selection_provenance_summary": weights_provenance_summary,
            },
            caveat="The current proof says weights are exercised, hash-backed, and selectively routed; it does not claim global weights promotion.",
        ),
        _critique(
            "rag_is_not_self_learning",
            "Does the system know when it does not know, ask for specialist context, learn it, and reuse it?",
            _answered_or_unanswered(self_learning_ok),
            {
                name: _completion_check(completion, name).get("passed")
                for name in (
                    "active_gap_self_learning_behavior",
                    "domain_playbook_induction_from_material",
                    "learned_playbooks_activated_in_product_path",
                    "learned_playbooks_persist_across_restart",
                    "active_gap_learning_available_through_unified_learn_surface",
                    "active_gap_guarded_answer_path",
                    "specialist_interview_loop_learned_and_reused",
                    "interview_context_learned_and_reused",
                    "user_perspective_learning_loop",
                )
            },
            caveat="This is product-path self-learning via playbooks/context/memory, not weights-only internalization.",
        ),
        _critique(
            "one_time_demo_not_learning_factory",
            "Does the proof show a reusable learning flywheel rather than one static demo result?",
            _answered_or_unanswered(flywheel_assets_ok),
            {
                "verified_flywheel_asset_chain": _completion_check(completion, "verified_flywheel_asset_chain").get("passed"),
            },
            caveat="This answers reusable synthetic/local asset production; external deployment feedback is still gated separately.",
        ),
        _critique(
            "artifact_outputs_are_hidden_or_stale",
            "Could selected artifacts pass while the user-opened files are missing, hidden, stale, or unevidenced?",
            _answered_or_unanswered(artifact_ok),
            {
                "artifact_evidence_visible": _completion_check(completion, "artifact_evidence_visible").get("passed"),
                "selected_outputs_production_clean": _completion_check(completion, "selected_outputs_production_clean").get("passed"),
                "eval_surface_status": eval_surface.get("status"),
            },
            caveat="Machine-visible artifact evidence does not replace qualitative human review.",
        ),
        _critique(
            "external_return_path_can_false_positive",
            "Could partial, swapped, leaked, non-independent, or low-rationale external returns falsely close the goal?",
            _answered_or_unanswered(external_return_ok),
            {
                "external_evidence_kit_status": kit.get("status"),
                "external_evidence_kit_passed": kit.get("passed"),
                "external_return_false_positive_status": return_fp.get("status"),
                "external_return_false_positive_passed": return_fp.get("passed"),
                "external_return_false_positive_goal_complete": return_fp.get("goal_complete"),
                "external_return_false_positive_fixture_only": return_fp.get("fixture_only"),
            },
            caveat="This proves return-path mechanics reject bad returns; it is not real external evidence.",
        ),
        _critique(
            "real_user_representativeness_missing",
            "Has the system been proven on real or anonymized user domain material?",
            _external_status(
                gate_names={"real_or_anonymized_user_domain_material"},
                open_requirements=open_requirements,
                external_complete=external_complete,
            ),
            {
                "external_complete": external_complete,
                "open_requirements": sorted(open_requirements),
            },
            caveat="This must remain open until an authorized real/anonymized pack is admitted.",
        ),
        _critique(
            "blind_human_domain_review_missing",
            "Have independent humans or domain experts judged the outputs without the answer key?",
            _external_status(
                gate_names={"blind_human_or_domain_expert_review", "blind_human_or_expert_review"},
                open_requirements=open_requirements,
                external_complete=external_complete,
            ),
            {
                "external_complete": external_complete,
                "open_requirements": sorted(open_requirements),
            },
            caveat="This must remain open until completed independent blind review rows are admitted.",
        ),
        _critique(
            "user_perspective_interaction_review_missing",
            "Has the nontechnical plan/ask/learn/reuse interaction itself been independently reviewed?",
            _external_status(
                gate_names={"user_perspective_interaction_review"},
                open_requirements=open_requirements,
                external_complete=external_complete,
            ),
            {
                "external_complete": external_complete,
                "open_requirements": sorted(open_requirements),
            },
            caveat="This must remain open until a separate reviewer track covers the user-facing learning behavior.",
        ),
    ]

    unanswered = [item for item in critiques if item["status"] == "unanswered"]
    open_external = [item for item in critiques if item["status"] == "open_external_gate"]
    answered = [item for item in critiques if item["status"] == "answered_by_evidence"]
    bounded = [item for item in critiques if item["status"] == "bounded_not_claimed"]
    external_truthful = (
        external_complete
        or {item["id"] for item in open_external}
        == {
            "real_user_representativeness_missing",
            "blind_human_domain_review_missing",
            "user_perspective_interaction_review_missing",
        }
    )

    checks = [
        check("all_critique_artifacts_present", not missing, {"missing": missing, "artifact_count": len(artifacts)}),
        check(
            "no_unanswered_high_severity_critiques",
            not unanswered,
            {"unanswered": [item["id"] for item in unanswered]},
        ),
        check(
            "external_limitations_truthfully_open_or_admitted",
            external_truthful,
            {
                "external_complete": external_complete,
                "open_external_critiques": [item["id"] for item in open_external],
                "open_requirements": sorted(open_requirements),
            },
        ),
        check(
            "no_forbidden_completion_claim",
            (not completion.get("goal_complete")) or external_complete,
            {
                "completion_goal_complete": completion.get("goal_complete"),
                "external_complete": external_complete,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks) and all(item["passed"] for item in critiques)
    return {
        "status": "adversarial_critique_readiness_verified" if passed else "adversarial_critique_readiness_failed",
        "passed": passed,
        "goal_complete": False,
        "checks": checks,
        "critiques": critiques,
        "summary": {
            "critiques": len(critiques),
            "answered_by_evidence": len(answered),
            "bounded_not_claimed": len(bounded),
            "open_external_gates": len(open_external),
            "unanswered": len(unanswered),
            "external_complete": external_complete,
            "external_open_requirements": sorted(open_requirements),
            "core_synthetic_objective_complete": completion.get("core_synthetic_objective_complete"),
            "completion_goal_complete": completion.get("goal_complete"),
        },
        "artifacts": artifacts,
        "next_action": (
            "Collect the external gates; the critique ledger is ready to tell reviewers exactly which objections remain open."
            if passed and open_external
            else "Fix unanswered critiques before using the proof externally."
        ),
        "forbidden_claims": [
            "A critique marked open_external_gate is already solved.",
            "Bounded LoRA evidence is a global weights-promotion proof.",
            "Synthetic/local evaluator calibration replaces blind human/domain review.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Adversarial Critique Readiness Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Critiques: `{summary['critiques']}`",
        f"- Answered by evidence: `{summary['answered_by_evidence']}`",
        f"- Bounded/not claimed: `{summary['bounded_not_claimed']}`",
        f"- Open external gates: `{summary['open_external_gates']}`",
        f"- Unanswered: `{summary['unanswered']}`",
        f"- Next action: {payload['next_action']}",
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

    lines.extend(["", "## Critiques", "", "| id | status | question | caveat |", "|---|---|---|---|"])
    for item in payload["critiques"]:
        lines.append(
            f"| `{item['id']}` | `{item['status']}` | {item['question']} | {item.get('caveat') or ''} |"
        )

    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["forbidden_claims"]:
        lines.append(f"- {claim}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    paths = {name: Path(getattr(args, name)) for name in DEFAULTS}
    payload = audit_adversarial_critiques(paths)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
