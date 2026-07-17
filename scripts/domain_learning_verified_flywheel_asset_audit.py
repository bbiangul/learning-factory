"""Audit that verified experience becomes reusable learning-factory assets."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "completion": "docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json",
    "eval_surface_coverage": "docs/runs/v69_eval_surface_coverage_audit_20260630.json",
    "evaluator_calibration": "docs/runs/v222_evaluator_calibration_audit_20260701.json",
    "gdp_style_diversity": "docs/runs/v223_gdp_style_diversity_audit_20260701.json",
    "gdp_style_semantic_coverage": "docs/runs/v225_gdp_style_semantic_coverage_audit_20260701.json",
    "playbook_induction": "docs/runs/v168_playbook_induction_audit_20260630.json",
    "playbook_activation": "docs/runs/v173_playbook_activation_audit_20260630.json",
    "playbook_persistence": "docs/runs/v178_playbook_persistence_audit_20260630.json",
    "unified_learning_surface": "docs/runs/v183_unified_learning_surface_audit_20260630.json",
    "interview_context_learning": "docs/runs/v203_interview_context_learning_audit_20260630.json",
    "user_perspective_learning_loop": "docs/runs/v209_user_perspective_learning_loop_audit_20260701.json",
    "weights_selection_provenance": "docs/runs/v193_weights_selection_provenance_audit_20260630.json",
    "weights_benefit_boundary": "docs/runs/v230_weights_benefit_boundary_audit_20260701.json",
    "contribution_budget": "docs/runs/v231_contribution_budget_audit_20260701.json",
    "domain_layer_budget": "docs/runs/v232_domain_layer_budget_audit_20260701.json",
    "external_return_false_positive": "docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.json",
    "external_gate_readiness": "docs/runs/v227_external_gate_closure_readiness_audit_20260701.json",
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
    return payload.get("summary", {})


def _domains(*payloads: dict[str, Any]) -> list[str]:
    result: set[str] = set()
    for payload in payloads:
        result.update(str(item) for item in _summary(payload).get("domains", []))
    return sorted(result)


def _completion_check(completion: dict[str, Any], name: str) -> bool:
    return any(
        item.get("name") == name and item.get("passed") is True
        for item in completion.get("checks", [])
    )


def audit_verified_flywheel_assets(payloads: dict[str, dict[str, Any]]) -> dict[str, Any]:
    matrix = payloads.get("matrix", {})
    completion = payloads.get("completion", {})
    eval_surface = payloads.get("eval_surface_coverage", {})
    evaluator_calibration = payloads.get("evaluator_calibration", {})
    gdp_diversity = payloads.get("gdp_style_diversity", {})
    gdp_semantic = payloads.get("gdp_style_semantic_coverage", {})
    playbook_induction = payloads.get("playbook_induction", {})
    playbook_activation = payloads.get("playbook_activation", {})
    playbook_persistence = payloads.get("playbook_persistence", {})
    unified_learning_surface = payloads.get("unified_learning_surface", {})
    interview_context = payloads.get("interview_context_learning", {})
    user_perspective = payloads.get("user_perspective_learning_loop", {})
    weights_provenance = payloads.get("weights_selection_provenance", {})
    weights_boundary = payloads.get("weights_benefit_boundary", {})
    contribution_budget = payloads.get("contribution_budget", {})
    domain_layer_budget = payloads.get("domain_layer_budget", {})
    external_false_positive = payloads.get("external_return_false_positive", {})
    external_gate_readiness = payloads.get("external_gate_readiness", {})

    matrix_agg = matrix.get("aggregate", {})
    completion_summary = _summary(completion)
    eval_summary = _summary(eval_surface)
    calibration_summary = _summary(evaluator_calibration)
    diversity_summary = _summary(gdp_diversity)
    semantic_summary = _summary(gdp_semantic)
    playbook_summary = _summary(playbook_induction)
    activation_summary = _summary(playbook_activation)
    persistence_summary = _summary(playbook_persistence)
    unified_summary = _summary(unified_learning_surface)
    interview_summary = _summary(interview_context)
    user_summary = _summary(user_perspective)
    provenance_summary = _summary(weights_provenance)
    weights_summary = weights_boundary.get("contribution_boundary", {})
    contribution_summary = contribution_budget.get("budget", {})
    domain_budget_summary = _summary(domain_layer_budget)
    readiness_summary = _summary(external_gate_readiness)

    asset_domains = _domains(playbook_induction, interview_context, user_perspective)
    core_complete = completion.get("core_synthetic_objective_complete") is True
    external_open = (
        completion.get("goal_complete") is False
        and completion_summary.get("external_requirements_satisfied") == 0
        and completion_summary.get("external_requirements") == 3
    )
    verified_outcome_cases = int(matrix_agg.get("n_cases") or 0)
    verified_asset_classes = [
        "eval_cases",
        "verifier_controls",
        "playbooks",
        "learned_context",
        "product_learning_plan",
        "gated_adapters",
        "external_return_contract",
    ]

    checks = [
        check(
            "input_audits_passed",
            all(
                bool(payloads.get(name, {}).get("passed"))
                for name in DEFAULTS
                if name not in {"matrix"}
            )
            and bool(matrix_agg),
            {
                name: payloads.get(name, {}).get("status")
                for name in DEFAULTS
                if name != "matrix"
            },
        ),
        check(
            "verified_outcomes_have_strong_factory_signal",
            verified_outcome_cases == 96
            and matrix_agg.get("n_runs") == 9
            and matrix_agg.get("user_selected_wins_vs_base") == verified_outcome_cases
            and matrix_agg.get("production_clean_cases") == verified_outcome_cases
            and float(matrix_agg.get("base_mean", 1.0)) <= 0.60
            and float(matrix_agg.get("user_selected_delta_vs_base", 0.0)) >= 0.20
            and core_complete
            and _completion_check(completion, "contribution_budget_audited")
            and _completion_check(completion, "domain_layer_budget_audited"),
            {
                "matrix_aggregate": matrix_agg,
                "completion_status": completion.get("status"),
                "core_synthetic_objective_complete": core_complete,
                "core_requirements": f"{completion_summary.get('core_requirements_satisfied')}/{completion_summary.get('core_requirements')}",
            },
            "This is synthetic/local outcome evidence, not external admission.",
        ),
        check(
            "eval_assets_are_reusable_and_calibrated",
            bool(eval_surface.get("passed"))
            and bool(gdp_diversity.get("passed"))
            and bool(gdp_semantic.get("passed"))
            and eval_summary.get("cases") == verified_outcome_cases
            and eval_summary.get("base_substantive_failures") == verified_outcome_cases
            and calibration_summary.get("positive_controls_passed")
            == calibration_summary.get("positive_control_count")
            and calibration_summary.get("negative_controls_rejected")
            == calibration_summary.get("negative_control_count")
            and calibration_summary.get("original_selected_validation_failures") == 0
            and diversity_summary.get("non_tool_cases") == 24
            and semantic_summary.get("specific_intent_count", 0) >= 24,
            {
                "eval_surface_summary": eval_summary,
                "calibration_summary": calibration_summary,
                "diversity_summary": diversity_summary,
                "semantic_summary": semantic_summary,
            },
            "Verifier controls reduce self-reward risk but do not replace independent human/domain review.",
        ),
        check(
            "playbooks_are_induced_from_training_and_heldout_guarded",
            bool(playbook_induction.get("passed"))
            and playbook_summary.get("domain_count", 0) >= 6
            and playbook_summary.get("cases", 0) >= 12
            and playbook_summary.get("induction_source") == "training_examples_only"
            and playbook_summary.get("heldout_used_for_induction") is False
            and playbook_summary.get("min_induced_slots", 0) >= 4
            and float(playbook_summary.get("min_heldout_alignment", 0.0)) >= 0.80
            and playbook_summary.get("weights_claimed") is False
            and bool(playbook_activation.get("passed"))
            and activation_summary.get("registered_playbooks") == activation_summary.get("domain_count")
            and bool(playbook_persistence.get("passed"))
            and persistence_summary.get("loaded_after_restart") == persistence_summary.get("domain_count"),
            {
                "induction_summary": playbook_summary,
                "activation_summary": activation_summary,
                "persistence_summary": persistence_summary,
            },
        ),
        check(
            "learned_context_is_reused_and_persistent",
            bool(interview_context.get("passed"))
            and interview_summary.get("domain_count", 0) >= 7
            and interview_summary.get("context_learning_correct")
            == interview_summary.get("domain_count")
            and interview_summary.get("answer_from_learned_context_correct")
            == interview_summary.get("domain_count")
            and interview_summary.get("persisted_context_answer_correct_after_restart")
            == interview_summary.get("domain_count")
            and interview_summary.get("generic_reask_after_context") == 0
            and interview_summary.get("computer_context_cases", 0) >= 1
            and interview_summary.get("weights_claimed") is False,
            {
                "interview_context_summary": interview_summary,
            },
        ),
        check(
            "nontechnical_product_path_exposes_learning_plan_and_blocks_shortcuts",
            bool(unified_learning_surface.get("passed"))
            and unified_summary.get("learn_content_route_correct")
            == unified_summary.get("domain_count")
            and bool(user_perspective.get("passed"))
            and user_summary.get("domain_count", 0) >= 7
            and user_summary.get("first_learning_plan_correct") == user_summary.get("domain_count")
            and user_summary.get("first_answer_asks_before_answering") == user_summary.get("domain_count")
            and user_summary.get("later_answer_from_context_correct") == user_summary.get("domain_count")
            and user_summary.get("source_only_shortcut_blocked") == user_summary.get("domain_count")
            and user_summary.get("tool_required_domains_correct")
            == user_summary.get("tool_required_domain_count")
            and user_summary.get("weights_not_globally_promoted") == user_summary.get("domain_count")
            and user_summary.get("weights_claimed") is False,
            {
                "unified_learning_surface_summary": unified_summary,
                "user_perspective_summary": user_summary,
            },
        ),
        check(
            "adapters_are_replayable_gated_and_not_the_main_driver",
            bool(weights_provenance.get("passed"))
            and bool(weights_boundary.get("passed"))
            and bool(domain_layer_budget.get("passed"))
            and provenance_summary.get("adapter_artifact_hash_count", 0) >= 3
            and provenance_summary.get("artifact_issue_count") == 0
            and provenance_summary.get("shadow_adapter_count") == verified_outcome_cases
            and provenance_summary.get("production_adapter_count") == 3
            and weights_summary.get("production_adapter_cases") == 3
            and weights_summary.get("weights_global_promotion") is False
            and domain_budget_summary.get("adapter_selected_cases", 0) <= 3
            and domain_budget_summary.get("tool_selected_cases", 0) >= 16
            and contribution_summary.get("budget_type") == "non_additive_layer_evidence_budget",
            {
                "weights_provenance_summary": provenance_summary,
                "weights_boundary": weights_summary,
                "domain_layer_budget_summary": domain_budget_summary,
                "contribution_budget": contribution_summary,
            },
            "Adapters are replayable and measured, but current evidence admits sparse conditional routing only.",
        ),
        check(
            "external_contract_blocks_false_completion",
            external_open
            and bool(external_false_positive.get("passed"))
            and external_false_positive.get("fixture_only") is True
            and external_false_positive.get("goal_complete") is False
            and bool(external_gate_readiness.get("passed"))
            and readiness_summary.get("kit_required_checks_passed")
            == readiness_summary.get("kit_required_checks")
            and readiness_summary.get("pipeline_required_checks_passed")
            == readiness_summary.get("pipeline_required_checks")
            and readiness_summary.get("false_positive_required_checks_passed")
            == readiness_summary.get("false_positive_required_checks"),
            {
                "completion_external_open": completion_summary.get("external_open_requirements"),
                "false_positive_status": external_false_positive.get("status"),
                "fixture_only": external_false_positive.get("fixture_only"),
                "readiness_summary": readiness_summary,
            },
            "The current chain is ready to receive external evidence but has not received it.",
        ),
    ]

    passed = all(item["passed"] for item in checks)
    return {
        "status": "verified_flywheel_assets_verified" if passed else "verified_flywheel_assets_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": {
            "verified_outcome_cases": verified_outcome_cases,
            "verified_asset_classes": len(verified_asset_classes),
            "asset_classes": verified_asset_classes,
            "learning_asset_domains": len(asset_domains),
            "asset_domains": asset_domains,
            "playbook_domains": playbook_summary.get("domain_count"),
            "learned_context_domains": interview_summary.get("domain_count"),
            "user_perspective_domains": user_summary.get("domain_count"),
            "adapter_artifact_hash_count": provenance_summary.get("adapter_artifact_hash_count"),
            "production_adapter_cases": weights_summary.get("production_adapter_cases"),
            "weights_global_promotion": weights_summary.get("weights_global_promotion"),
            "external_requirements_satisfied": completion_summary.get("external_requirements_satisfied"),
            "external_requirements": completion_summary.get("external_requirements"),
        },
        "checks": checks,
        "allowed_claims": [
            "The current synthetic/local proof includes a verified flywheel asset chain from outcomes to reusable evals, playbooks, learned context, product routing, and gated adapter artifacts.",
            "Inference-time experience is only counted as learning-factory evidence when connected to verifier, split, persistence, and promotion/rollback gates.",
        ],
        "forbidden_claims": [
            "The full learning-factory goal is externally complete.",
            "The system can safely self-reward without verifiers or human/domain review.",
            "LoRA/weights are globally promoted.",
            "The current proof uses admitted real/anonymized user material.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Verified Flywheel Asset Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        "- Caveat: This audits reusable synthetic/local learning assets; external evidence is still required.",
        "",
        "## Summary",
        "",
        f"- Verified outcome cases: `{summary.get('verified_outcome_cases')}`",
        f"- Verified asset classes: `{summary.get('verified_asset_classes')}`",
        f"- Learning asset domains: `{summary.get('learning_asset_domains')}`",
        f"- Adapter artifact hashes: `{summary.get('adapter_artifact_hash_count')}`",
        f"- Production adapter cases: `{summary.get('production_adapter_cases')}`",
        f"- Weights global promotion: `{summary.get('weights_global_promotion')}`",
        f"- External requirements: `{summary.get('external_requirements_satisfied')}/{summary.get('external_requirements')}`",
        "",
        "## Asset Classes",
        "",
    ]
    lines.extend(f"- `{item}`" for item in summary.get("asset_classes", []))
    lines.extend(["", "## Checks", "", "| check | passed | evidence | caveat |", "|---|---|---|---|"])
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 320:
            evidence = evidence[:317] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Allowed Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["allowed_claims"])
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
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
    payload = audit_verified_flywheel_assets({
        name: load_json(path)
        for name, path in paths.items()
    })
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({
        "passed": payload["passed"],
        "status": payload["status"],
        "goal_complete": payload["goal_complete"],
    }, indent=2))


if __name__ == "__main__":
    main()
