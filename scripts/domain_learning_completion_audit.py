"""Audit completion status against the learning-factory objective."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "matrix_integrity": "docs/runs/v132_proof_matrix_integrity_audit_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "weights_contribution": "docs/runs/v70_weights_contribution_audit_20260630.json",
    "weights_lane_admission": "docs/runs/v99_weights_lane_admission_audit_20260630.json",
    "weights_routing_decision": "docs/runs/v158_weights_routing_decision_audit_20260630.json",
    "weights_selection_provenance": "docs/runs/v193_weights_selection_provenance_audit_20260630.json",
    "weights_benefit_boundary": "docs/runs/v230_weights_benefit_boundary_audit_20260701.json",
    "contribution_budget": "docs/runs/v231_contribution_budget_audit_20260701.json",
    "eval_surface_coverage": "docs/runs/v69_eval_surface_coverage_audit_20260630.json",
    "evaluator_calibration": "docs/runs/v222_evaluator_calibration_audit_20260701.json",
    "gdp_style_eval_cases": "docs/runs/v78_gdp_style_eval_case_audit_20260630.json",
    "gdp_style_diversity": "docs/runs/v223_gdp_style_diversity_audit_20260701.json",
    "gdp_style_semantic_coverage": "docs/runs/v225_gdp_style_semantic_coverage_audit_20260701.json",
    "gdp_style_layer_coverage": "docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json",
    "domain_balance": "docs/runs/v226_domain_balance_audit_20260701.json",
    "domain_layer_budget": "docs/runs/v232_domain_layer_budget_audit_20260701.json",
    "verified_flywheel_assets": "docs/runs/v233_verified_flywheel_asset_audit_20260701.json",
    "active_gap_learning": "docs/runs/v153_active_gap_self_learning_audit_20260630.json",
    "playbook_induction": "docs/runs/v168_playbook_induction_audit_20260630.json",
    "playbook_activation": "docs/runs/v173_playbook_activation_audit_20260630.json",
    "playbook_persistence": "docs/runs/v178_playbook_persistence_audit_20260630.json",
    "unified_learning_surface": "docs/runs/v183_unified_learning_surface_audit_20260630.json",
    "active_gap_answer_guard": "docs/runs/v188_active_gap_answer_guard_audit_20260630.json",
    "specialist_interview": "docs/runs/v198_specialist_interview_audit_20260630.json",
    "interview_context_learning": "docs/runs/v203_interview_context_learning_audit_20260630.json",
    "user_perspective_learning_loop": "docs/runs/v209_user_perspective_learning_loop_audit_20260701.json",
    "selection_integrity": "docs/runs/v120_selection_integrity_audit_20260630.json",
    "selection_policy": "docs/runs/v163_selection_policy_audit_20260630.json",
    "layer_metric_integrity": "docs/runs/v126_layer_metric_integrity_audit_20260630.json",
    "layer_contribution_decision": "docs/runs/v143_layer_contribution_decision_audit_20260630.json",
    "artifact_rubric_evidence": "docs/runs/v89_artifact_rubric_evidence_audit_20260630.json",
    "user_layer_decision": "docs/runs/v92_user_layer_decision_audit_20260630.json",
    "evidence_ledger": "docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json",
    "external_proof_dossier": "docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.json",
    "external_evidence_kit": "docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.json",
    "external_return_false_positive_audit": "docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.json",
}


OBJECTIVE_TEXT = (
    "Prove the learning factory by showing a deliberately weak local base model "
    "becomes materially stronger after the factory across held-out GDP-style "
    "domain eval cases, while isolating source/RAG, tools, repair, selection, "
    "and LoRA/weights."
)
MIN_REPLAYABLE_ADAPTER_MODEL_BYTES = 1_000_000


CORE_REQUIREMENTS = {
    "deliberately_weak_local_base_model",
    "material_factory_lift_vs_base",
    "heldout_gdp_style_domain_eval_cases",
    "gdp_style_case_diversity_not_template_clone",
    "gdp_style_semantic_intent_coverage",
    "gdp_style_layer_coverage_separated",
    "per_domain_balance_no_aggregate_masking",
    "domain_layer_budget_audited",
    "verified_flywheel_asset_chain",
    "active_gap_self_learning_behavior",
    "domain_playbook_induction_from_material",
    "learned_playbooks_activated_in_product_path",
    "learned_playbooks_persist_across_restart",
    "active_gap_learning_available_through_unified_learn_surface",
    "active_gap_guarded_answer_path",
    "specialist_interview_loop_learned_and_reused",
    "interview_context_learned_and_reused",
    "user_perspective_learning_loop",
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
    "selected_outputs_production_clean",
    "artifact_evidence_visible",
    "evaluator_calibration_controls",
    "false_positive_and_leakage_controls",
    "user_facing_layer_decision_story",
}
EXTERNAL_REQUIREMENTS = {
    "real_or_anonymized_user_domain_material",
    "blind_human_or_domain_expert_review",
    "user_perspective_interaction_review",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "", group: str = "core") -> dict[str, Any]:
    return {
        "name": name,
        "group": group,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def metric(layer_audit: dict[str, Any], name: str) -> dict[str, Any]:
    return layer_audit.get("aggregate", {}).get("layer_metrics", {}).get(name, {})


def ledger_check(ledger: dict[str, Any], name: str) -> dict[str, Any]:
    for item in ledger.get("checks", []):
        if item.get("name") == name:
            return item
    return {}


def audit_completion(paths: dict[str, Path]) -> dict[str, Any]:
    artifacts = {
        name: {
            "path": str(path),
            "exists": path.exists(),
        }
        for name, path in paths.items()
    }
    missing = [name for name, item in artifacts.items() if not item["exists"]]
    payloads = {name: load_json(path) for name, path in paths.items() if path.exists()}

    matrix = payloads.get("matrix", {})
    matrix_integrity = payloads.get("matrix_integrity", {})
    layer = payloads.get("layer_audit", {})
    weights = payloads.get("weights_contribution", {})
    weights_admission = payloads.get("weights_lane_admission", {})
    weights_routing = payloads.get("weights_routing_decision", {})
    weights_selection_provenance = payloads.get("weights_selection_provenance", {})
    weights_benefit_boundary = payloads.get("weights_benefit_boundary", {})
    contribution_budget = payloads.get("contribution_budget", {})
    eval_surface = payloads.get("eval_surface_coverage", {})
    evaluator_calibration = payloads.get("evaluator_calibration", {})
    gdp_style = payloads.get("gdp_style_eval_cases", {})
    gdp_style_diversity = payloads.get("gdp_style_diversity", {})
    gdp_style_semantic_coverage = payloads.get("gdp_style_semantic_coverage", {})
    gdp_layer_coverage = payloads.get("gdp_style_layer_coverage", {})
    domain_balance = payloads.get("domain_balance", {})
    domain_layer_budget = payloads.get("domain_layer_budget", {})
    verified_flywheel_assets = payloads.get("verified_flywheel_assets", {})
    active_gap = payloads.get("active_gap_learning", {})
    playbook_induction = payloads.get("playbook_induction", {})
    playbook_activation = payloads.get("playbook_activation", {})
    playbook_persistence = payloads.get("playbook_persistence", {})
    unified_learning_surface = payloads.get("unified_learning_surface", {})
    active_gap_answer_guard = payloads.get("active_gap_answer_guard", {})
    specialist_interview = payloads.get("specialist_interview", {})
    interview_context_learning = payloads.get("interview_context_learning", {})
    user_perspective_learning_loop = payloads.get("user_perspective_learning_loop", {})
    selection_integrity = payloads.get("selection_integrity", {})
    selection_policy = payloads.get("selection_policy", {})
    layer_metric_integrity = payloads.get("layer_metric_integrity", {})
    layer_contribution_decision = payloads.get("layer_contribution_decision", {})
    artifact_evidence = payloads.get("artifact_rubric_evidence", {})
    user_layer = payloads.get("user_layer_decision", {})
    ledger = payloads.get("evidence_ledger", {})
    dossier = payloads.get("external_proof_dossier", {})
    kit = payloads.get("external_evidence_kit", {})
    return_false_positive = payloads.get("external_return_false_positive_audit", {})

    matrix_agg = matrix.get("aggregate", {})
    matrix_integrity_summary = matrix_integrity.get("summary", {})
    layer_agg = layer.get("aggregate", {})
    gdp_summary = gdp_style.get("summary", {})
    gdp_diversity_summary = gdp_style_diversity.get("summary", {})
    gdp_semantic_summary = gdp_style_semantic_coverage.get("summary", {})
    gdp_layer_summary = gdp_layer_coverage.get("summary", {})
    domain_balance_summary = domain_balance.get("summary", {})
    domain_layer_budget_summary = domain_layer_budget.get("summary", {})
    verified_flywheel_summary = verified_flywheel_assets.get("summary", {})
    active_gap_summary = active_gap.get("summary", {})
    playbook_induction_summary = playbook_induction.get("summary", {})
    playbook_activation_summary = playbook_activation.get("summary", {})
    playbook_persistence_summary = playbook_persistence.get("summary", {})
    unified_learning_surface_summary = unified_learning_surface.get("summary", {})
    active_gap_answer_guard_summary = active_gap_answer_guard.get("summary", {})
    specialist_interview_summary = specialist_interview.get("summary", {})
    interview_context_learning_summary = interview_context_learning.get("summary", {})
    user_perspective_summary = user_perspective_learning_loop.get("summary", {})
    selection_policy_summary = selection_policy.get("summary", {})
    weights_routing_summary = weights_routing.get("summary", {})
    weights_admission_summary = weights_admission.get("summary", {})
    weights_selection_provenance_summary = weights_selection_provenance.get("summary", {})
    weights_benefit_boundary_summary = weights_benefit_boundary.get("contribution_boundary", {})
    contribution_budget_payload = contribution_budget.get("budget", {})
    contribution_whole_matrix = contribution_budget_payload.get("whole_matrix", {})
    contribution_weights = contribution_budget_payload.get("weights", {})
    eval_surface_summary = eval_surface.get("summary", {})
    evaluator_calibration_summary = evaluator_calibration.get("summary", {})
    layer_metric_integrity_summary = layer_metric_integrity.get("summary", {})
    layer_contribution_summary = layer_contribution_decision.get("summary", {})
    artifact_summary = artifact_evidence.get("summary", {})
    user_layer_summary = user_layer.get("summary", {})
    dossier_summary = dossier.get("evidence_summary", {})
    ledger_false_positive_checks = (
        "evaluator_falsification_matches_matrix",
        "split_contamination_passed",
        "cross_domain_negative_control_passed",
        "wrong_source_dependency_passed",
        "open_ended_source_mutation_passed",
        "wrong_source_generation_expanded_passed",
    )
    return_false_positive_checks = {
        item.get("name"): item
        for item in return_false_positive.get("checks", [])
    }
    return_false_positive_required_checks = (
        "partial_returns_do_not_complete_goal",
        "standard_review_plus_real_user_still_requires_interaction_review",
        "standard_and_interaction_reviews_still_require_real_user_proof",
        "all_three_fixture_is_positive_control_only",
        "swapped_review_bundles_do_not_admit",
        "answer_key_leak_blocks_intake",
        "shared_reviewers_across_review_tracks_do_not_admit",
        "bare_review_notes_do_not_admit",
        "item_base_advantage_does_not_admit",
        "fixture_inboxes_keep_answer_keys_private",
    )
    return_false_positive_ok = (
        return_false_positive.get("status") == "external_return_false_positive_audit_passed"
        and return_false_positive.get("passed") is True
        and return_false_positive.get("goal_complete") is False
        and return_false_positive.get("fixture_only") is True
        and all(
            bool(return_false_positive_checks.get(name, {}).get("passed"))
            for name in return_false_positive_required_checks
        )
    )
    layer_metric_integrity_ok = (
        bool(layer_metric_integrity.get("passed"))
        and layer_metric_integrity_summary.get("runs") == matrix_agg.get("n_runs")
        and layer_metric_integrity_summary.get("cases") == matrix_agg.get("n_cases")
        and layer_metric_integrity_summary.get("aggregate_diff_count") == 0
        and layer_metric_integrity_summary.get("run_diff_count") == 0
        and not layer_metric_integrity_summary.get("denominator_issues")
    )
    matrix_integrity_ok = (
        bool(matrix_integrity.get("passed"))
        and matrix_integrity_summary.get("runs") == matrix_agg.get("n_runs")
        and matrix_integrity_summary.get("cases") == matrix_agg.get("n_cases")
        and matrix_integrity_summary.get("aggregate_diff_count") == 0
        and matrix_integrity_summary.get("run_diff_count") == 0
        and not matrix_integrity_summary.get("input_issues")
        and not matrix_integrity_summary.get("proof_critical_issues")
    )
    eval_surface_ok = (
        bool(eval_surface.get("passed"))
        and eval_surface.get("status") == "eval_surface_coverage_verified"
        and eval_surface_summary.get("runs") == matrix_agg.get("n_runs")
        and eval_surface_summary.get("cases") == matrix_agg.get("n_cases")
        and eval_surface_summary.get("selected_passed") == matrix_agg.get("n_cases")
        and eval_surface_summary.get("base_substantive_failures") == matrix_agg.get("n_cases")
        and eval_surface_summary.get("min_selected_checks", 0) >= 8
        and float(eval_surface_summary.get("mean_selected_checks") or 0) >= 12
    )
    evaluator_calibration_ok = (
        bool(evaluator_calibration.get("passed"))
        and evaluator_calibration.get("status") == "evaluator_calibration_passed"
        and evaluator_calibration_summary.get("runs") == matrix_agg.get("n_runs")
        and evaluator_calibration_summary.get("cases") == matrix_agg.get("n_cases")
        and evaluator_calibration_summary.get("matrix_runs") == matrix_agg.get("n_runs")
        and evaluator_calibration_summary.get("matrix_cases") == matrix_agg.get("n_cases")
        and evaluator_calibration_summary.get("positive_control_count", 0) > 0
        and evaluator_calibration_summary.get("positive_controls_passed")
        == evaluator_calibration_summary.get("positive_control_count")
        and evaluator_calibration_summary.get("negative_control_count", 0) > 0
        and evaluator_calibration_summary.get("negative_controls_rejected")
        == evaluator_calibration_summary.get("negative_control_count")
        and evaluator_calibration_summary.get("positive_control_failures") == 0
        and evaluator_calibration_summary.get("negative_control_failures") == 0
        and evaluator_calibration_summary.get("original_selected_validation_failures") == 0
    )

    source = metric(layer, "source_rag_vs_base")
    tools = metric(layer, "tools_vs_base")
    repair = metric(layer, "repair_vs_full")
    repair_selection = metric(layer, "selected_vs_full")
    adapter_only = metric(layer, "adapter_only_vs_base")
    adapter_tools = metric(layer, "adapter_tools_vs_tools")
    adapter_selected = metric(layer, "adapter_selected_vs_selected")

    checks = [
        check("all_completion_artifacts_present", not missing, {"missing": missing, "artifact_count": len(artifacts)}),
        check(
            "deliberately_weak_local_base_model",
            matrix_agg.get("base_mean") is not None
            and float(matrix_agg.get("base_mean")) <= 0.60
            and matrix_integrity_ok
            and eval_surface_ok,
            {
                "lead_model": dossier_summary.get("lead_model"),
                "base_mean": matrix_agg.get("base_mean"),
                "threshold": "<= 0.60",
                "matrix_integrity_status": matrix_integrity.get("status"),
                "matrix_integrity_summary": matrix_integrity_summary,
                "eval_surface_status": eval_surface.get("status"),
                "eval_surface_summary": eval_surface_summary,
            },
            "Weak means weak on the current held-out synthetic/local matrix with substantive per-case base failures, not universally weak.",
        ),
        check(
            "material_factory_lift_vs_base",
            matrix_agg.get("user_selected_delta_vs_base") is not None
            and float(matrix_agg.get("user_selected_delta_vs_base")) >= 0.20
            and matrix_agg.get("user_selected_wins_vs_base") == matrix_agg.get("n_cases")
            and matrix_integrity_ok
            and eval_surface_ok,
            {
                "selected_mean": matrix_agg.get("user_selected_mean"),
                "delta": matrix_agg.get("user_selected_delta_vs_base"),
                "wins": matrix_agg.get("user_selected_wins_vs_base"),
                "cases": matrix_agg.get("n_cases"),
                "matrix_integrity_status": matrix_integrity.get("status"),
                "matrix_integrity_summary": matrix_integrity_summary,
                "eval_surface_status": eval_surface.get("status"),
                "eval_surface_summary": eval_surface_summary,
            },
        ),
        check(
            "heldout_gdp_style_domain_eval_cases",
            bool(gdp_style.get("passed"))
            and gdp_summary.get("non_tool_cases", 0) >= 24
            and gdp_summary.get("gdp_style_ready_cases") == gdp_summary.get("non_tool_cases")
            and len(gdp_summary.get("families", [])) >= 6,
            {
                "status": gdp_style.get("status"),
                "non_tool_cases": gdp_summary.get("non_tool_cases"),
                "gdp_style_ready_cases": gdp_summary.get("gdp_style_ready_cases"),
                "families": gdp_summary.get("families"),
            },
            "This is GDP-style local evaluation, not official GDPval external certification.",
        ),
        check(
            "gdp_style_case_diversity_not_template_clone",
            bool(gdp_style_diversity.get("passed"))
            and gdp_style_diversity.get("status") == "gdp_style_diversity_verified"
            and gdp_diversity_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases") == 24
            and len(gdp_diversity_summary.get("families", [])) >= 6
            and all(count >= 4 for count in (gdp_diversity_summary.get("family_counts") or {}).values())
            and gdp_diversity_summary.get("duplicate_task_id_groups") == 0
            and gdp_diversity_summary.get("duplicate_title_groups") == 0
            and gdp_diversity_summary.get("duplicate_prompt_groups") == 0
            and gdp_diversity_summary.get("duplicate_rubric_groups") == 0
            and gdp_diversity_summary.get("high_similarity_pairs") == 0
            and len(gdp_diversity_summary.get("artifact_signatures", [])) >= 3,
            {
                "status": gdp_style_diversity.get("status"),
                "summary": gdp_diversity_summary,
            },
            "This checks lexical/structural diversity of local synthetic GDP-style cases; it does not prove external representativeness.",
        ),
        check(
            "gdp_style_semantic_intent_coverage",
            bool(gdp_style_semantic_coverage.get("passed"))
            and gdp_style_semantic_coverage.get("status") == "gdp_style_semantic_coverage_verified"
            and gdp_semantic_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases") == 24
            and len(gdp_semantic_summary.get("families", [])) >= 6
            and all(
                count >= 4
                for count in (gdp_semantic_summary.get("family_specific_intent_counts") or {}).values()
            )
            and gdp_semantic_summary.get("specific_intent_count", 0) >= 24
            and gdp_semantic_summary.get("workflow_intent_count", 0) >= 6
            and gdp_semantic_summary.get("reasoning_mode_count", 0) >= 8
            and gdp_semantic_summary.get("artifact_role_count", 0) >= 5
            and gdp_semantic_summary.get("unclassified_cases") == 0
            and gdp_semantic_summary.get("duplicate_semantic_signature_groups") == 0,
            {
                "status": gdp_style_semantic_coverage.get("status"),
                "summary": gdp_semantic_summary,
            },
            "This checks deterministic semantic intent/facet coverage of local synthetic GDP-style cases; it does not prove external representativeness.",
        ),
        check(
            "gdp_style_layer_coverage_separated",
            bool(gdp_layer_coverage.get("passed"))
            and gdp_layer_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases") == 24
            and gdp_layer_summary.get("tool_contract_cases") == 72
            and gdp_layer_summary.get("source_rag_non_tool_mean_delta") is not None
            and float(gdp_layer_summary.get("source_rag_non_tool_mean_delta")) >= 0.20
            and gdp_layer_summary.get("non_tool_tool_selected_cases", 0) >= 16
            and gdp_layer_summary.get("repair_non_tool_mean_delta") is not None
            and float(gdp_layer_summary.get("repair_non_tool_mean_delta")) > 0.10
            and gdp_layer_summary.get("repair_selection_non_tool_mean_delta") is not None
            and float(gdp_layer_summary.get("repair_selection_non_tool_mean_delta")) > 0.05
            and gdp_layer_summary.get("adapter_only_tool_contract_mean_delta") is not None
            and float(gdp_layer_summary.get("adapter_only_tool_contract_mean_delta")) > 0.05
            and gdp_layer_summary.get("weights_global_promotion") is False,
            {
                "status": gdp_layer_coverage.get("status"),
                "summary": gdp_layer_summary,
            },
            "This separates GDP-style non-tool layer evidence from tool-contract seed evidence; it does not make the seed cases GDP-style work samples.",
        ),
        check(
            "per_domain_balance_no_aggregate_masking",
            bool(domain_balance.get("passed"))
            and domain_balance.get("status") == "domain_balance_verified"
            and domain_balance_summary.get("matrix_cases") == matrix_agg.get("n_cases")
            and domain_balance_summary.get("matrix_runs") == matrix_agg.get("n_runs")
            and domain_balance_summary.get("non_tool_runs", 0) >= 6
            and domain_balance_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases") == 24
            and domain_balance_summary.get("tool_contract_cases") == 72
            and domain_balance_summary.get("selected_wins_vs_base_non_tool")
            == domain_balance_summary.get("non_tool_cases")
            and domain_balance_summary.get("selected_passes_non_tool")
            == domain_balance_summary.get("non_tool_cases")
            and domain_balance_summary.get("min_domain_delta_vs_base") is not None
            and float(domain_balance_summary.get("min_domain_delta_vs_base")) >= 0.20
            and domain_balance_summary.get("min_case_delta_vs_base") is not None
            and float(domain_balance_summary.get("min_case_delta_vs_base")) >= 0.20
            and domain_balance_summary.get("max_domain_base_mean") is not None
            and float(domain_balance_summary.get("max_domain_base_mean")) <= 0.60
            and domain_balance_summary.get("min_domain_selected_mean") is not None
            and float(domain_balance_summary.get("min_domain_selected_mean")) >= 0.95
            and domain_balance_summary.get("source_positive_domains") == domain_balance_summary.get("non_tool_runs")
            and domain_balance_summary.get("repair_selection_positive_domains")
            == domain_balance_summary.get("non_tool_runs")
            and domain_balance_summary.get("tool_selected_non_tool_domains", 0) >= 4
            and len(domain_balance_summary.get("non_tool_route_families", [])) >= 4
            and domain_balance_summary.get("adapter_selected_non_tool_cases", 0) <= 3
            and domain_balance_summary.get("adapter_selected_non_tool_domains", 0) <= 2
            and domain_balance_summary.get("weights_global_promotion") is False,
            {
                "status": domain_balance.get("status"),
                "summary": domain_balance_summary,
            },
            "This prevents aggregate masking by requiring broad per-domain lift across GDP-style non-tool domains while keeping tool-contract weight probes separate.",
        ),
        check(
            "domain_layer_budget_audited",
            domain_layer_budget.get("status") == "domain_layer_budget_verified"
            and domain_layer_budget.get("passed") is True
            and domain_layer_budget_summary.get("domains") == 6
            and domain_layer_budget_summary.get("cases") == gdp_summary.get("non_tool_cases") == 24
            and domain_layer_budget_summary.get("min_selected_delta_vs_base")
            == domain_balance_summary.get("min_domain_delta_vs_base")
            and domain_layer_budget_summary.get("min_source_rag_delta") is not None
            and float(domain_layer_budget_summary.get("min_source_rag_delta")) > 0
            and domain_layer_budget_summary.get("min_finishing_delta_vs_full") is not None
            and float(domain_layer_budget_summary.get("min_finishing_delta_vs_full")) > 0
            and domain_layer_budget_summary.get("tool_selected_domains", 0) >= 4
            and domain_layer_budget_summary.get("tool_selected_cases")
            == domain_balance_summary.get("tool_selected_non_tool_cases")
            and domain_layer_budget_summary.get("adapter_selected_domains")
            == domain_balance_summary.get("adapter_selected_non_tool_domains")
            and domain_layer_budget_summary.get("adapter_selected_cases")
            == domain_balance_summary.get("adapter_selected_non_tool_cases")
            and domain_layer_budget_summary.get("adapter_selected_cases", 0) <= 3,
            {
                "status": domain_layer_budget.get("status"),
                "summary": domain_layer_budget_summary,
                "domain_budgets": domain_layer_budget.get("domain_budgets", []),
                "allowed_claims": domain_layer_budget.get("allowed_claims", []),
                "forbidden_claims": domain_layer_budget.get("forbidden_claims", []),
            },
            "This checks per-domain layer budgets over the GDP-style non-tool slice; it is still non-additive measured evidence.",
        ),
        check(
            "verified_flywheel_asset_chain",
            verified_flywheel_assets.get("status") == "verified_flywheel_assets_verified"
            and verified_flywheel_assets.get("passed") is True
            and verified_flywheel_summary.get("verified_outcome_cases") == matrix_agg.get("n_cases")
            and verified_flywheel_summary.get("verified_asset_classes", 0) >= 7
            and verified_flywheel_summary.get("learning_asset_domains", 0) >= 7
            and verified_flywheel_summary.get("playbook_domains", 0) >= 6
            and verified_flywheel_summary.get("learned_context_domains", 0) >= 7
            and verified_flywheel_summary.get("user_perspective_domains", 0) >= 7
            and verified_flywheel_summary.get("adapter_artifact_hash_count", 0) >= 3
            and verified_flywheel_summary.get("production_adapter_cases") == 3
            and verified_flywheel_summary.get("weights_global_promotion") is False
            and verified_flywheel_summary.get("external_requirements_satisfied") == 0
            and verified_flywheel_summary.get("external_requirements") == 3,
            {
                "status": verified_flywheel_assets.get("status"),
                "summary": verified_flywheel_summary,
                "allowed_claims": verified_flywheel_assets.get("allowed_claims", []),
                "forbidden_claims": verified_flywheel_assets.get("forbidden_claims", []),
            },
            "This verifies that the synthetic/local proof produces reusable eval/playbook/context/product/adapter assets under gates; it still does not admit external evidence.",
        ),
        check(
            "active_gap_self_learning_behavior",
            bool(active_gap.get("passed"))
            and active_gap_summary.get("cases", 0) >= 8
            and active_gap_summary.get("underspecified_cases", 0) >= 6
            and active_gap_summary.get("sufficient_context_cases", 0) >= 2
            and len(active_gap_summary.get("domains", [])) >= 6
            and active_gap_summary.get("base_mean") is not None
            and float(active_gap_summary.get("base_mean")) <= 0.35
            and active_gap_summary.get("learned_mean") is not None
            and float(active_gap_summary.get("learned_mean")) >= 0.85
            and active_gap_summary.get("delta_vs_base") is not None
            and float(active_gap_summary.get("delta_vs_base")) >= 0.45
            and active_gap_summary.get("ask_cases_correct")
            == active_gap_summary.get("underspecified_cases")
            and active_gap_summary.get("sufficient_context_correct")
            == active_gap_summary.get("sufficient_context_cases")
            and active_gap_summary.get("weights_claimed") is False,
            {
                "status": active_gap.get("status"),
                "summary": active_gap_summary,
            },
            "This proves an auditable missing-context/question-policy layer; it does not prove weights-only internalization of specialist question asking.",
        ),
        check(
            "domain_playbook_induction_from_material",
            bool(playbook_induction.get("passed"))
            and playbook_induction.get("status") == "playbook_induction_verified"
            and playbook_induction_summary.get("domain_count", 0) >= 6
            and playbook_induction_summary.get("cases", 0) >= 12
            and playbook_induction_summary.get("min_induced_slots", 0) >= 4
            and playbook_induction_summary.get("learned_mean") is not None
            and float(playbook_induction_summary.get("learned_mean")) >= 0.85
            and playbook_induction_summary.get("delta_vs_base") is not None
            and float(playbook_induction_summary.get("delta_vs_base")) >= 0.45
            and playbook_induction_summary.get("ask_cases_correct")
            == playbook_induction_summary.get("underspecified_cases")
            and playbook_induction_summary.get("sufficient_context_correct")
            == playbook_induction_summary.get("sufficient_context_cases")
            and playbook_induction_summary.get("min_heldout_alignment") is not None
            and float(playbook_induction_summary.get("min_heldout_alignment")) >= 0.80
            and playbook_induction_summary.get("heldout_used_for_induction") is False
            and playbook_induction_summary.get("weights_claimed") is False,
            {
                "status": playbook_induction.get("status"),
                "summary": playbook_induction_summary,
            },
            "This proves training-example-induced question playbooks over synthetic packs; held-out tasks score relevance but are not used for induction.",
        ),
        check(
            "learned_playbooks_activated_in_product_path",
            bool(playbook_activation.get("passed"))
            and playbook_activation.get("status") == "playbook_activation_verified"
            and playbook_activation_summary.get("domain_count", 0) >= 6
            and playbook_activation_summary.get("registered_playbooks")
            == playbook_activation_summary.get("domain_count")
            and playbook_activation_summary.get("underspecified_correct")
            == playbook_activation_summary.get("domain_count")
            and playbook_activation_summary.get("sufficient_context_correct")
            == playbook_activation_summary.get("domain_count")
            and playbook_activation_summary.get("min_induced_slots", 0) >= 4
            and playbook_activation_summary.get("weights_claimed") is False,
            {
                "status": playbook_activation.get("status"),
                "summary": playbook_activation_summary,
            },
            "This proves induced playbooks are used through the ordinary engine/API diagnosis path; it does not prove persistence or weights internalization.",
        ),
        check(
            "learned_playbooks_persist_across_restart",
            bool(playbook_persistence.get("passed"))
            and playbook_persistence.get("status") == "playbook_persistence_verified"
            and playbook_persistence_summary.get("domain_count", 0) >= 6
            and playbook_persistence_summary.get("persisted_before_restart")
            == playbook_persistence_summary.get("domain_count")
            and playbook_persistence_summary.get("persisted_after_restart")
            == playbook_persistence_summary.get("domain_count")
            and playbook_persistence_summary.get("loaded_after_restart")
            == playbook_persistence_summary.get("domain_count")
            and playbook_persistence_summary.get("underspecified_correct_after_restart")
            == playbook_persistence_summary.get("domain_count")
            and playbook_persistence_summary.get("sufficient_context_correct_after_restart")
            == playbook_persistence_summary.get("domain_count")
            and playbook_persistence_summary.get("min_induced_slots", 0) >= 4
            and playbook_persistence_summary.get("weights_claimed") is False,
            {
                "status": playbook_persistence.get("status"),
                "summary": playbook_persistence_summary,
            },
            "This proves learned question playbooks persist and reload after an engine restart; it does not prove weights internalization.",
        ),
        check(
            "active_gap_learning_available_through_unified_learn_surface",
            bool(unified_learning_surface.get("passed"))
            and unified_learning_surface.get("status") == "unified_learning_surface_verified"
            and unified_learning_surface_summary.get("domain_count", 0) >= 6
            and unified_learning_surface_summary.get("learn_content_route_correct")
            == unified_learning_surface_summary.get("domain_count")
            and unified_learning_surface_summary.get("underspecified_correct")
            == unified_learning_surface_summary.get("domain_count")
            and unified_learning_surface_summary.get("sufficient_context_correct")
            == unified_learning_surface_summary.get("domain_count")
            and unified_learning_surface_summary.get("min_induced_slots", 0) >= 4
            and unified_learning_surface_summary.get("weights_claimed") is False,
            {
                "status": unified_learning_surface.get("status"),
                "summary": unified_learning_surface_summary,
            },
            "This proves active-gap playbook learning is reachable through the normal learn-content surface; it does not prove weights internalization.",
        ),
        check(
            "active_gap_guarded_answer_path",
            bool(active_gap_answer_guard.get("passed"))
            and active_gap_answer_guard.get("status") == "active_gap_answer_guard_verified"
            and active_gap_answer_guard_summary.get("domain_count", 0) >= 6
            and active_gap_answer_guard_summary.get("learn_content_route_correct")
            == active_gap_answer_guard_summary.get("domain_count")
            and active_gap_answer_guard_summary.get("ask_first_correct")
            == active_gap_answer_guard_summary.get("domain_count")
            and active_gap_answer_guard_summary.get("answer_after_context_correct")
            == active_gap_answer_guard_summary.get("domain_count")
            and active_gap_answer_guard_summary.get("source_grounded_correct")
            == active_gap_answer_guard_summary.get("domain_count")
            and active_gap_answer_guard_summary.get("weights_claimed") is False,
            {
                "status": active_gap_answer_guard.get("status"),
                "summary": active_gap_answer_guard_summary,
            },
            "This proves the learned active-gap layer guards the answer path and then answers through source/RAG after context is supplied; it does not prove weights internalization.",
        ),
        check(
            "specialist_interview_loop_learned_and_reused",
            bool(specialist_interview.get("passed"))
            and specialist_interview.get("status") == "specialist_interview_verified"
            and specialist_interview_summary.get("domain_count", 0) >= 7
            and specialist_interview_summary.get("learn_content_route_correct")
            == specialist_interview_summary.get("domain_count")
            and specialist_interview_summary.get("first_interview_correct")
            == specialist_interview_summary.get("domain_count")
            and specialist_interview_summary.get("generic_retrieval_baseline_rejected")
            == specialist_interview_summary.get("domain_count")
            and specialist_interview_summary.get("answer_after_context_correct")
            == specialist_interview_summary.get("domain_count")
            and specialist_interview_summary.get("reuse_interview_correct")
            == specialist_interview_summary.get("domain_count")
            and specialist_interview_summary.get("computer_recommendation_cases", 0) >= 1
            and specialist_interview_summary.get("computer_expected_term_hits", 0) >= 4
            and specialist_interview_summary.get("weights_claimed") is False,
            {
                "status": specialist_interview.get("status"),
                "summary": specialist_interview_summary,
            },
            "This proves learned specialist interview behavior through the normal learn and answer surfaces; it rejects generic list/retrieval answers but is not live web recommendation quality.",
        ),
        check(
            "interview_context_learned_and_reused",
            bool(interview_context_learning.get("passed"))
            and interview_context_learning.get("status") == "interview_context_learning_verified"
            and interview_context_learning_summary.get("domain_count", 0) >= 7
            and interview_context_learning_summary.get("learn_content_route_correct")
            == interview_context_learning_summary.get("domain_count")
            and interview_context_learning_summary.get("first_ask_correct")
            == interview_context_learning_summary.get("domain_count")
            and interview_context_learning_summary.get("context_learning_correct")
            == interview_context_learning_summary.get("domain_count")
            and interview_context_learning_summary.get("answer_from_learned_context_correct")
            == interview_context_learning_summary.get("domain_count")
            and interview_context_learning_summary.get("persisted_context_answer_correct_after_restart")
            == interview_context_learning_summary.get("domain_count")
            and interview_context_learning_summary.get("generic_reask_after_context") == 0
            and interview_context_learning_summary.get("computer_context_cases", 0) >= 1
            and interview_context_learning_summary.get("weights_claimed") is False,
            {
                "status": interview_context_learning.get("status"),
                "summary": interview_context_learning_summary,
            },
            "This proves interview answers become durable reusable context through the guarded answer path; it does not prove live web recommendation quality or weights internalization.",
        ),
        check(
            "user_perspective_learning_loop",
            bool(user_perspective_learning_loop.get("passed"))
            and user_perspective_learning_loop.get("status") == "user_perspective_learning_loop_verified"
            and user_perspective_summary.get("domain_count", 0) >= 7
            and user_perspective_summary.get("learn_content_route_correct")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("first_learning_plan_correct")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("first_answer_asks_before_answering")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("context_learning_correct")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("later_learning_plan_answerable_from_context")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("later_answer_from_context_correct")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("tool_required_domains_correct")
            == user_perspective_summary.get("tool_required_domain_count")
            and user_perspective_summary.get("source_only_shortcut_blocked")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("weights_not_globally_promoted")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("weights_claimed") is False,
            {
                "status": user_perspective_learning_loop.get("status"),
                "summary": user_perspective_summary,
            },
            "This proves the user-facing learning plan loop: ask before answering, persist user context, use source/tool/repair/selection layers, and keep weights gated.",
        ),
        check(
            "source_rag_benefit_isolated",
            source.get("present_cases") == matrix_agg.get("n_cases")
            and source.get("positive_cases", 0) > source.get("negative_cases", 0)
            and float(source.get("mean_delta", 0)) >= 0.20
            and layer_metric_integrity_ok,
            {
                "source_rag_vs_base": source,
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "layer_metric_integrity_summary": layer_metric_integrity_summary,
            },
        ),
        check(
            "tools_execution_benefit_isolated",
            tools.get("present_cases") == matrix_agg.get("n_cases")
            and tools.get("positive_cases", 0) > tools.get("negative_cases", 0)
            and float(tools.get("mean_delta", 0)) >= 0.20
            and layer_agg.get("tool_selected_cases", 0) > 0
            and layer_metric_integrity_ok,
            {
                "tools_vs_base": tools,
                "tool_selected_cases": layer_agg.get("tool_selected_cases"),
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "layer_metric_integrity_summary": layer_metric_integrity_summary,
            },
        ),
        check(
            "repair_benefit_isolated",
            repair.get("present_cases") == matrix_agg.get("n_cases")
            and repair.get("positive_cases", 0)
            >= min(40, max(1, int((matrix_agg.get("n_cases") or 0) * 0.40)))
            and repair.get("positive_cases", 0) > repair.get("negative_cases", 0)
            and repair.get("negative_cases", 0) <= max(2, int((matrix_agg.get("n_cases") or 0) * 0.03))
            and float(repair.get("mean_delta", 0)) > 0.10
            and layer_agg.get("repair_candidate_cases") == matrix_agg.get("n_cases")
            and layer_metric_integrity_ok,
            {
                "repair_vs_full": repair,
                "repair_candidate_cases": layer_agg.get("repair_candidate_cases"),
                "repair_sources": layer_agg.get("repair_sources"),
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "layer_metric_integrity_summary": layer_metric_integrity_summary,
            },
            "Repair is isolated against the unrepaired full/source-tool baseline; selection has a separate bounded-policy gate.",
        ),
        check(
            "bounded_selection_policy_not_oracle",
            bool(selection_integrity.get("passed"))
            and selection_integrity.get("status") == "selection_integrity_verified"
            and (selection_integrity.get("summary") or {}).get("records") == matrix_agg.get("n_cases")
            and not (selection_integrity.get("summary") or {}).get("issue_counts")
            and bool(selection_policy.get("passed"))
            and selection_policy.get("status") == "selection_policy_verified"
            and selection_policy_summary.get("records") == matrix_agg.get("n_cases")
            and selection_policy_summary.get("matrix_cases") == matrix_agg.get("n_cases")
            and not selection_policy_summary.get("issue_counts"),
            {
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_integrity_summary": selection_integrity.get("summary", {}),
                "status": selection_policy.get("status"),
                "summary": selection_policy_summary,
            },
            "This verifies selected outputs follow a fixed strict-pass, clean, then score policy plus fixed top-level lane order; it does not replace human quality review.",
        ),
        check(
            "lora_weights_exercised_and_gated",
            bool(weights.get("passed"))
            and bool(weights_admission.get("passed"))
            and weights.get("promotion_decision") == "do_not_globally_promote_lora"
            and weights_admission.get("admission_decision") == "admit_conditional_weights_signal_do_not_globally_promote"
            and weights_admission.get("weights_exercised_with_replayable_adapters") is True
            and weights_admission.get("conditional_weight_signal_admitted") is True
            and weights_admission.get("weights_globally_admitted") is False
            and weights_admission_summary.get("adapter_artifact_hash_count", 0) > 0
            and weights_admission_summary.get("adapter_artifact_min_model_bytes", 0)
            >= MIN_REPLAYABLE_ADAPTER_MODEL_BYTES
            and adapter_only.get("present_cases") == matrix_agg.get("n_cases")
            and adapter_tools.get("present_cases") == matrix_agg.get("n_cases")
            and adapter_selected.get("present_cases") == matrix_agg.get("n_cases")
            and matrix_agg.get("weights_promoted_runs") == 0
            and matrix_integrity_ok
            and layer_metric_integrity_ok,
            {
                "weights_status": weights.get("status"),
                "promotion_decision": weights.get("promotion_decision"),
                "weights_admission_status": weights_admission.get("status"),
                "weights_admission_decision": weights_admission.get("admission_decision"),
                "replayable_adapters": weights_admission.get("weights_exercised_with_replayable_adapters"),
                "conditional_weight_signal_admitted": weights_admission.get("conditional_weight_signal_admitted"),
                "weights_globally_admitted": weights_admission.get("weights_globally_admitted"),
                "weights_admission_summary": weights_admission_summary,
                "adapter_only_vs_base": adapter_only,
                "adapter_tools_vs_tools": adapter_tools,
                "adapter_selected_vs_selected": adapter_selected,
                "weights_promoted_runs": matrix_agg.get("weights_promoted_runs"),
                "matrix_integrity_status": matrix_integrity.get("status"),
                "matrix_integrity_summary": matrix_integrity_summary,
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "layer_metric_integrity_summary": layer_metric_integrity_summary,
            },
            "This proves weights were exercised with replayable adapters and gated; it does not prove global LoRA promotion.",
        ),
        check(
            "weights_routing_decision_audited",
            bool(weights_routing.get("passed"))
            and weights_routing_summary.get("non_tool_cases") == 24
            and weights_routing_summary.get("tool_contract_cases") == 72
            and weights_routing_summary.get("selected_adapter_cases_non_tool", 0) >= 3
            and weights_routing_summary.get("selected_adapter_positive_cases")
            == weights_routing_summary.get("selected_adapter_cases_non_tool")
            and weights_routing_summary.get("adapter_only_non_tool_mean_delta") is not None
            and float(weights_routing_summary.get("adapter_only_non_tool_mean_delta")) <= 0.05
            and weights_routing_summary.get("adapter_only_tool_contract_mean_delta") is not None
            and float(weights_routing_summary.get("adapter_only_tool_contract_mean_delta")) > 0.05
            and weights_routing_summary.get("weights_global_promotion") is False
            and weights_routing_summary.get("routing_decision")
            == "use_weights_selectively_when_same_surface_adapter_leaf_wins",
            {
                "status": weights_routing.get("status"),
                "summary": weights_routing_summary,
            },
            "This upgrades the weights claim from measured/gated to selectively routed; it still forbids global LoRA promotion.",
        ),
        check(
            "weights_selection_provenance_audited",
            bool(weights_selection_provenance.get("passed"))
            and weights_selection_provenance.get("status") == "weights_selection_provenance_verified"
            and weights_selection_provenance_summary.get("runs") == matrix_agg.get("n_runs")
            and weights_selection_provenance_summary.get("cases") == matrix_agg.get("n_cases")
            and weights_selection_provenance_summary.get("production_adapter_count")
            == weights_routing_summary.get("selected_adapter_cases_non_tool")
            and weights_selection_provenance_summary.get("shadow_adapter_count") == matrix_agg.get("n_cases")
            and weights_selection_provenance_summary.get("production_adapter_count", 0)
            < weights_selection_provenance_summary.get("shadow_adapter_count", 0)
            and weights_selection_provenance_summary.get("count_mismatch_count") == 0
            and weights_selection_provenance_summary.get("artifact_issue_count") == 0
            and weights_selection_provenance_summary.get("adapter_artifact_hash_count", 0) > 0
            and weights_selection_provenance_summary.get("adapter_artifact_min_model_bytes", 0)
            >= MIN_REPLAYABLE_ADAPTER_MODEL_BYTES
            and weights_selection_provenance_summary.get("weights_global_promotion") is False,
            {
                "status": weights_selection_provenance.get("status"),
                "summary": weights_selection_provenance_summary,
            },
            "This proves production-selected adapter use is recomputed from raw records and not conflated with the shadow adapter-selection measurement.",
        ),
        check(
            "weights_benefit_boundary_audited",
            weights_benefit_boundary.get("status") == "weights_benefit_boundary_verified"
            and weights_benefit_boundary.get("passed") is True
            and weights_benefit_boundary_summary.get("matrix_cases") == matrix_agg.get("n_cases")
            and weights_benefit_boundary_summary.get("shadow_adapter_measurement_cases") == matrix_agg.get("n_cases")
            and weights_benefit_boundary_summary.get("production_adapter_cases")
            == weights_selection_provenance_summary.get("production_adapter_count")
            == weights_routing_summary.get("selected_adapter_cases_non_tool")
            and weights_benefit_boundary_summary.get("same_surface_adapter_wins")
            == weights_selection_provenance_summary.get("same_surface_win_count")
            and weights_benefit_boundary_summary.get("adapter_only_tool_contract_mean_delta") is not None
            and float(weights_benefit_boundary_summary.get("adapter_only_tool_contract_mean_delta")) > 0.05
            and weights_benefit_boundary_summary.get("adapter_only_non_tool_mean_delta") is not None
            and float(weights_benefit_boundary_summary.get("adapter_only_non_tool_mean_delta")) <= 0.05
            and weights_benefit_boundary_summary.get("weights_global_promotion") is False,
            {
                "status": weights_benefit_boundary.get("status"),
                "contribution_boundary": weights_benefit_boundary_summary,
                "allowed_claims": weights_benefit_boundary.get("allowed_claims", []),
                "forbidden_claims": weights_benefit_boundary.get("forbidden_claims", []),
            },
            "This fixes the LoRA claim boundary: weights are a sparse conditional contributor, not the primary source of the 96-case lift.",
        ),
        check(
            "contribution_budget_audited",
            contribution_budget.get("status") == "contribution_budget_verified"
            and contribution_budget.get("passed") is True
            and contribution_budget_payload.get("budget_type") == "non_additive_layer_evidence_budget"
            and contribution_budget_payload.get("runs") == matrix_agg.get("n_runs")
            and contribution_budget_payload.get("cases") == matrix_agg.get("n_cases")
            and contribution_budget_payload.get("base_mean") == matrix_agg.get("base_mean")
            and contribution_budget_payload.get("selected_mean") == matrix_agg.get("user_selected_mean")
            and contribution_budget_payload.get("selected_delta_vs_base")
            == matrix_agg.get("user_selected_delta_vs_base")
            and contribution_whole_matrix.get("non_additive_ratio_sum") is not None
            and float(contribution_whole_matrix.get("non_additive_ratio_sum")) > 1.0
            and contribution_weights.get("production_adapter_cases")
            == weights_benefit_boundary_summary.get("production_adapter_cases")
            and contribution_weights.get("shadow_adapter_measurement_cases")
            == weights_benefit_boundary_summary.get("shadow_adapter_measurement_cases")
            and contribution_weights.get("weights_global_promotion") is False,
            {
                "status": contribution_budget.get("status"),
                "budget_type": contribution_budget_payload.get("budget_type"),
                "budget": contribution_budget_payload,
                "user_readout": contribution_budget.get("user_readout", {}),
                "allowed_claims": contribution_budget.get("allowed_claims", []),
                "forbidden_claims": contribution_budget.get("forbidden_claims", []),
            },
            "This is a non-additive evidence budget over measured layer contrasts; it forbids pie-chart attribution.",
        ),
        check(
            "layer_contribution_decision_story",
            bool(layer_contribution_decision.get("passed"))
            and layer_contribution_summary.get("cases") == matrix_agg.get("n_cases")
            and layer_contribution_summary.get("runs") == matrix_agg.get("n_runs")
            and set(layer_contribution_summary.get("admitted_layers", []))
            == {"source_rag", "tools_execution", "repair", "selection", "lora_weights"}
            and layer_contribution_summary.get("source_rag_mean_delta") is not None
            and float(layer_contribution_summary.get("source_rag_mean_delta")) >= 0.20
            and layer_contribution_summary.get("tools_mean_delta") is not None
            and float(layer_contribution_summary.get("tools_mean_delta")) >= 0.20
            and layer_contribution_summary.get("repair_mean_delta") is not None
            and float(layer_contribution_summary.get("repair_mean_delta")) > 0.10
            and layer_contribution_summary.get("repair_selection_mean_delta") is not None
            and float(layer_contribution_summary.get("repair_selection_mean_delta")) > 0.05
            and layer_contribution_summary.get("adapter_only_mean_delta") is not None
            and float(layer_contribution_summary.get("adapter_only_mean_delta")) > 0.05
            and layer_contribution_summary.get("adapter_selected_mean_delta") is not None
            and float(layer_contribution_summary.get("adapter_selected_mean_delta")) <= 0.05
            and layer_contribution_summary.get("weights_global_promotion") is False,
            {
                "status": layer_contribution_decision.get("status"),
                "summary": layer_contribution_summary,
            },
            "This is a decision audit over already measured layers; it does not prove external validity.",
        ),
        check(
            "selected_outputs_production_clean",
            matrix_agg.get("production_clean_cases") == matrix_agg.get("n_cases")
            and matrix_agg.get("production_clean_runs") == matrix_agg.get("n_runs")
            and matrix_integrity_ok,
            {
                "production_clean_cases": matrix_agg.get("production_clean_cases"),
                "cases": matrix_agg.get("n_cases"),
                "production_clean_runs": matrix_agg.get("production_clean_runs"),
                "runs": matrix_agg.get("n_runs"),
                "matrix_integrity_status": matrix_integrity.get("status"),
                "matrix_integrity_summary": matrix_integrity_summary,
            },
            "Validator-clean does not replace human usefulness review.",
        ),
        check(
            "artifact_evidence_visible",
            bool(artifact_evidence.get("passed"))
            and artifact_summary.get("artifact_evidenced_rubric_items") == artifact_summary.get("rubric_items")
            and artifact_summary.get("unevidenced_rubric_items") == 0,
            {
                "status": artifact_evidence.get("status"),
                "rubric_items": artifact_summary.get("rubric_items"),
                "artifact_evidenced_rubric_items": artifact_summary.get("artifact_evidenced_rubric_items"),
                "unevidenced_rubric_items": artifact_summary.get("unevidenced_rubric_items"),
            },
        ),
        check(
            "evaluator_calibration_controls",
            evaluator_calibration_ok,
            {
                "status": evaluator_calibration.get("status"),
                "summary": evaluator_calibration_summary,
            },
            "Positive controls check conservative false-negative tolerance; negative controls check false-positive rejection. This does not replace human/domain review.",
        ),
        check(
            "false_positive_and_leakage_controls",
            all(
                bool(ledger_check(ledger, name).get("passed"))
                for name in ledger_false_positive_checks
            )
            and return_false_positive_ok,
            {
                "ledger_controls": {
                    name: ledger_check(ledger, name).get("passed")
                    for name in ledger_false_positive_checks
                },
                "external_return_false_positive": {
                    "status": return_false_positive.get("status"),
                    "passed": return_false_positive.get("passed"),
                    "goal_complete": return_false_positive.get("goal_complete"),
                    "fixture_only": return_false_positive.get("fixture_only"),
                    "checks": {
                        name: return_false_positive_checks.get(name, {}).get("passed")
                        for name in return_false_positive_required_checks
                    },
                },
                "evaluator_calibration": {
                    "status": evaluator_calibration.get("status"),
                    "passed": evaluator_calibration.get("passed"),
                    "summary": evaluator_calibration_summary,
                },
            },
            "These controls are local/synthetic and include fixture-only return-path false-positive checks; they reduce but do not eliminate overfit risk.",
        ),
        check(
            "user_facing_layer_decision_story",
            bool(user_layer.get("passed"))
            and user_layer_summary.get("decision_cards") == matrix_agg.get("n_runs")
            and user_layer_summary.get("selected_clean_cases") == matrix_agg.get("n_cases")
            and user_layer_summary.get("selected_wins_vs_base") == matrix_agg.get("n_cases")
            and len(user_layer_summary.get("route_families", [])) >= 5,
            {
                "status": user_layer.get("status"),
                "decision_cards": user_layer_summary.get("decision_cards"),
                "route_families": user_layer_summary.get("route_families"),
                "selected_clean_cases": user_layer_summary.get("selected_clean_cases"),
                "selected_wins_vs_base": user_layer_summary.get("selected_wins_vs_base"),
            },
        ),
        check(
            "real_or_anonymized_user_domain_material",
            dossier.get("external_complete") is True
            and "real_or_anonymized_user_domain_material" not in (dossier_summary.get("external_open_requirements") or []),
            {
                "external_complete": dossier.get("external_complete"),
                "external_open_requirements": dossier_summary.get("external_open_requirements"),
                "real_user_pipeline_status": (kit.get("handoff_summary") or {}).get("pipeline_status"),
            },
            "Open until an admitted real/anonymized user pack runs through the same proof chain.",
            group="external",
        ),
        check(
            "blind_human_or_domain_expert_review",
            dossier.get("external_complete") is True
            and "blind_human_or_expert_review" not in (dossier_summary.get("external_open_requirements") or []),
            {
                "external_complete": dossier.get("external_complete"),
                "external_open_requirements": dossier_summary.get("external_open_requirements"),
            },
            "Open until completed independent blind human/domain review is admitted.",
            group="external",
        ),
        check(
            "user_perspective_interaction_review",
            dossier.get("external_complete") is True
            and "user_perspective_interaction_review" not in (dossier_summary.get("external_open_requirements") or []),
            {
                "external_complete": dossier.get("external_complete"),
                "external_open_requirements": dossier_summary.get("external_open_requirements"),
            },
            "Open until completed independent review covers the nontechnical plan/ask/learn/reuse interaction behavior.",
            group="external",
        ),
    ]
    core_checks = [item for item in checks if item["name"] in CORE_REQUIREMENTS]
    external_checks = [item for item in checks if item["name"] in EXTERNAL_REQUIREMENTS]
    core_complete = all(item["passed"] for item in core_checks)
    external_complete = all(item["passed"] for item in external_checks)
    passed = all(item["passed"] for item in checks if item["name"] == "all_completion_artifacts_present") and core_complete
    goal_complete = core_complete and external_complete
    return {
        "status": (
            "learning_factory_goal_complete"
            if goal_complete
            else "core_synthetic_objective_verified_external_open"
            if core_complete
            else "learning_factory_completion_incomplete"
        ),
        "passed": passed,
        "goal_complete": goal_complete,
        "core_synthetic_objective_complete": core_complete,
        "external_admission_complete": external_complete,
        "objective": OBJECTIVE_TEXT,
        "summary": {
            "runs": matrix_agg.get("n_runs"),
            "cases": matrix_agg.get("n_cases"),
            "base_mean": matrix_agg.get("base_mean"),
            "selected_mean": matrix_agg.get("user_selected_mean"),
            "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
            "selected_wins_vs_base": matrix_agg.get("user_selected_wins_vs_base"),
            "production_clean_cases": matrix_agg.get("production_clean_cases"),
            "core_requirements_satisfied": sum(item["passed"] for item in core_checks),
            "core_requirements": len(core_checks),
            "external_requirements_satisfied": sum(item["passed"] for item in external_checks),
            "external_requirements": len(external_checks),
            "external_open_requirements": [
                item["name"]
                for item in external_checks
                if not item["passed"]
            ],
        },
        "artifacts": artifacts,
        "checks": checks,
        "completion_decision": (
            "Do not mark the full goal complete until real/anonymized user material and blind human/domain review are admitted."
            if not goal_complete
            else "The full goal is complete."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Learning Factory Completion Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Core synthetic objective complete: `{payload['core_synthetic_objective_complete']}`",
        f"- External admission complete: `{payload['external_admission_complete']}`",
        f"- Completion decision: {payload['completion_decision']}",
        "",
        "## Objective",
        "",
        payload["objective"],
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Base mean: `{summary['base_mean']}`",
        f"- Selected mean: `{summary['selected_mean']}`",
        f"- Selected delta vs base: `{summary['selected_delta_vs_base']}`",
        f"- Selected wins vs base: `{summary['selected_wins_vs_base']}`",
        f"- Production-clean cases: `{summary['production_clean_cases']}`",
        f"- Core requirements: `{summary['core_requirements_satisfied']}/{summary['core_requirements']}`",
        f"- External requirements: `{summary['external_requirements_satisfied']}/{summary['external_requirements']}`",
        "",
        "## Checks",
        "",
        "| group | requirement | passed | evidence | caveat |",
        "|---|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 300:
            evidence = evidence[:297] + "..."
        lines.append(
            f"| `{item['group']}` | `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |"
        )
    lines.extend(["", "## External Open Requirements", ""])
    for requirement in summary["external_open_requirements"]:
        lines.append(f"- `{requirement}`")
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
    payload = audit_completion(paths)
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
        "core_synthetic_objective_complete": payload["core_synthetic_objective_complete"],
    }, indent=2))


if __name__ == "__main__":
    main()
