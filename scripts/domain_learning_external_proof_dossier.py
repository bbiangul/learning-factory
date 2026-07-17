"""Build a user-facing external proof dossier from the current proof chain."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "matrix_integrity": "docs/runs/v132_proof_matrix_integrity_audit_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "goal_status": "docs/runs/v70_goal_status_audit_20260630.json",
    "blind_review_consensus": "docs/runs/v114_blind_review_consensus_hardened_20260630.json",
    "real_user_pack_intake": "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_pack_intake_audit.json",
    "external_validity_status": "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/external_validity_status_audit.json",
    "real_user_proof_admission": "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_proof_admission_audit.json",
    "real_user_pipeline": "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json",
    "weights_contribution": "docs/runs/v70_weights_contribution_audit_20260630.json",
    "weights_lane_admission": "docs/runs/v99_weights_lane_admission_audit_20260630.json",
    "weights_routing_decision": "docs/runs/v158_weights_routing_decision_audit_20260630.json",
    "weights_selection_provenance": "docs/runs/v193_weights_selection_provenance_audit_20260630.json",
    "weights_benefit_boundary": "docs/runs/v230_weights_benefit_boundary_audit_20260701.json",
    "contribution_budget": "docs/runs/v231_contribution_budget_audit_20260701.json",
    "user_contribution": "docs/runs/v70_user_contribution_audit_20260630.json",
    "eval_surface_coverage": "docs/runs/v69_eval_surface_coverage_audit_20260630.json",
    "evaluator_calibration": "docs/runs/v222_evaluator_calibration_audit_20260701.json",
    "matrix_breadth": "docs/runs/v69_matrix_breadth_audit_20260630.json",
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
    "rubric_traceability": "docs/runs/v83_rubric_traceability_audit_20260630.json",
    "rubric_item_anchors": "docs/runs/v86_rubric_item_anchor_audit_20260630.json",
    "artifact_rubric_evidence": "docs/runs/v89_artifact_rubric_evidence_audit_20260630.json",
    "user_layer_decision": "docs/runs/v92_user_layer_decision_audit_20260630.json",
    "evaluator_falsification": "docs/runs/v70_evaluator_falsification_audit_20260630.json",
    "evidence_ledger": "docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json",
    "split_contamination": "docs/runs/v70_split_contamination_audit_20260630.json",
    "cross_domain_negative_control": "docs/runs/v70_cross_domain_negative_control_audit_20260630.json",
    "wrong_source_dependency": "docs/runs/v55_wrong_source_dependency_audit_20260630.json",
    "open_ended_source_mutation": "docs/runs/v57_open_ended_source_mutation_audit_20260630.json",
    "wrong_source_generation_probe": "docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.json",
    "wrong_source_generation_expanded": "docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _artifact_manifest(paths: dict[str, Path]) -> dict[str, Any]:
    return {
        name: {
            "path": str(path),
            "exists": path.exists(),
            "sha256": sha256(path) if path.exists() else None,
        }
        for name, path in paths.items()
    }


def _requirement_status(external_status: dict[str, Any], requirement: str) -> str | None:
    for item in external_status.get("requirements", []):
        if item.get("requirement") == requirement:
            return item.get("status")
    return None


def _external_gate_state(payloads: dict[str, dict[str, Any]]) -> dict[str, Any]:
    blind = payloads.get("blind_review_consensus", {})
    interaction = payloads.get("user_perspective_review_consensus", {})
    user_loop = payloads.get("user_perspective_learning_loop", {})
    pack = payloads.get("real_user_pack_intake", {})
    admission = payloads.get("real_user_proof_admission", {})
    pipeline = payloads.get("real_user_pipeline", {})
    external = payloads.get("external_validity_status", {})

    blind_satisfied = bool(blind.get("goal_requirement_satisfied"))
    pack_satisfied = bool(pack.get("goal_requirement_satisfied"))
    proof_satisfied = bool(admission.get("goal_requirement_satisfied"))
    pipeline_complete = bool(pipeline.get("goal_complete"))
    real_user_satisfied = pack_satisfied and (proof_satisfied or pipeline_complete)
    external_requirements = {
        item.get("requirement")
        for item in external.get("requirements", [])
    }
    interaction_required = (
        "user_perspective_interaction_review" in external_requirements
        or bool(interaction)
        or bool(user_loop.get("passed"))
    )
    interaction_satisfied = (not interaction_required) or bool(interaction.get("goal_requirement_satisfied"))
    expected_open = []
    if not blind_satisfied:
        expected_open.append("blind_human_or_expert_review")
    if not real_user_satisfied:
        expected_open.append("real_or_anonymized_user_domain_material")
    if not interaction_satisfied:
        expected_open.append("user_perspective_interaction_review")

    observed_open = sorted(set(external.get("open_requirements", [])) | set(expected_open))

    return {
        "blind_satisfied": blind_satisfied,
        "interaction_review_required": interaction_required,
        "interaction_review_satisfied": interaction_satisfied,
        "interaction_review_status": interaction.get("status"),
        "pack_satisfied": pack_satisfied,
        "proof_admission_satisfied": proof_satisfied,
        "pipeline_complete": pipeline_complete,
        "real_user_satisfied": real_user_satisfied,
        "external_goal_complete": bool(external.get("goal_complete")),
        "external_open_requirements": observed_open,
        "expected_open_requirements": sorted(expected_open),
        "external_blind_status": _requirement_status(external, "blind_human_or_expert_review"),
        "external_real_user_status": _requirement_status(external, "real_or_anonymized_user_domain_material"),
    }


def audit_external_proof_dossier(paths: dict[str, Path]) -> dict[str, Any]:
    artifacts = _artifact_manifest(paths)
    missing = [name for name, item in artifacts.items() if not item["exists"]]
    payloads = {name: load_json(path) for name, path in paths.items() if path.exists()}

    matrix = payloads.get("matrix", {})
    matrix_integrity = payloads.get("matrix_integrity", {})
    layer = payloads.get("layer_audit", {})
    goal = payloads.get("goal_status", {})
    weights = payloads.get("weights_contribution", {})
    weights_admission = payloads.get("weights_lane_admission", {})
    weights_routing = payloads.get("weights_routing_decision", {})
    weights_selection_provenance = payloads.get("weights_selection_provenance", {})
    weights_benefit_boundary = payloads.get("weights_benefit_boundary", {})
    contribution_budget = payloads.get("contribution_budget", {})
    user_contribution = payloads.get("user_contribution", {})
    eval_surface = payloads.get("eval_surface_coverage", {})
    evaluator_calibration = payloads.get("evaluator_calibration", {})
    matrix_breadth = payloads.get("matrix_breadth", {})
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
    rubric_traceability = payloads.get("rubric_traceability", {})
    rubric_item_anchors = payloads.get("rubric_item_anchors", {})
    artifact_rubric_evidence = payloads.get("artifact_rubric_evidence", {})
    user_layer_decision = payloads.get("user_layer_decision", {})
    falsification = payloads.get("evaluator_falsification", {})
    ledger = payloads.get("evidence_ledger", {})
    split = payloads.get("split_contamination", {})
    cross_domain = payloads.get("cross_domain_negative_control", {})
    wrong_source = payloads.get("wrong_source_dependency", {})
    open_mutation = payloads.get("open_ended_source_mutation", {})
    wrong_generation = payloads.get("wrong_source_generation_probe", {})
    wrong_generation_expanded = payloads.get("wrong_source_generation_expanded", {})
    blind = payloads.get("blind_review_consensus", {})
    admission = payloads.get("real_user_proof_admission", {})
    external = payloads.get("external_validity_status", {})

    matrix_agg = matrix.get("aggregate", {})
    matrix_integrity_summary = matrix_integrity.get("summary", {})
    layer_agg = layer.get("aggregate", {})
    weights_matrix = weights.get("matrix", {})
    weights_routing_summary = weights_routing.get("summary", {})
    weights_selection_provenance_summary = weights_selection_provenance.get("summary", {})
    weights_benefit_boundary_summary = weights_benefit_boundary.get("contribution_boundary", {})
    contribution_budget_payload = contribution_budget.get("budget", {})
    contribution_whole_matrix = contribution_budget_payload.get("whole_matrix", {})
    contribution_weights = contribution_budget_payload.get("weights", {})
    user_summary = user_contribution.get("summary", {})
    eval_summary = eval_surface.get("summary", {})
    evaluator_calibration_summary = evaluator_calibration.get("summary", {})
    breadth_summary = matrix_breadth.get("summary", {})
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
    selection_summary = selection_integrity.get("summary", {})
    selection_policy_summary = selection_policy.get("summary", {})
    layer_metric_summary = layer_metric_integrity.get("summary", {})
    layer_contribution_summary = layer_contribution_decision.get("summary", {})
    rubric_summary = rubric_traceability.get("summary", {})
    rubric_anchor_summary = rubric_item_anchors.get("summary", {})
    artifact_evidence_summary = artifact_rubric_evidence.get("summary", {})
    user_layer_summary = user_layer_decision.get("summary", {})
    falsification_agg = falsification.get("aggregate", {})
    split_agg = split.get("aggregate", {})
    cross_summary = cross_domain.get("summary", {})
    wrong_summary = wrong_source.get("summary", {})
    open_summary = open_mutation.get("summary", {})
    wrong_generation_summary = wrong_generation.get("summary", {})
    wrong_generation_expanded_summary = wrong_generation_expanded.get("summary", {})
    gate_state = _external_gate_state(payloads)
    external_complete = (
        gate_state["blind_satisfied"]
        and gate_state["real_user_satisfied"]
        and gate_state["interaction_review_satisfied"]
        and gate_state["external_goal_complete"]
    )

    checks = [
        check(
            "all_dossier_artifacts_present",
            not missing,
            {"missing": missing, "artifact_count": len(artifacts)},
        ),
        check(
            "core_synthetic_proof_ready",
            bool(ledger.get("passed"))
            and bool(ledger.get("core_synthetic_proof_complete"))
            and bool(matrix_integrity.get("passed"))
            and bool(matrix_breadth.get("passed"))
            and bool(gdp_style.get("passed"))
            and bool(gdp_style_diversity.get("passed"))
            and bool(gdp_style_semantic_coverage.get("passed"))
            and bool(gdp_layer_coverage.get("passed"))
            and bool(domain_balance.get("passed"))
            and bool(domain_layer_budget.get("passed"))
            and bool(verified_flywheel_assets.get("passed"))
            and bool(active_gap.get("passed"))
            and bool(playbook_induction.get("passed"))
            and bool(playbook_activation.get("passed"))
            and bool(playbook_persistence.get("passed"))
            and bool(unified_learning_surface.get("passed"))
            and bool(active_gap_answer_guard.get("passed"))
            and bool(specialist_interview.get("passed"))
            and bool(interview_context_learning.get("passed"))
            and bool(user_perspective_learning_loop.get("passed"))
            and bool(selection_integrity.get("passed"))
            and bool(selection_policy.get("passed"))
            and bool(layer_metric_integrity.get("passed"))
            and bool(layer_contribution_decision.get("passed"))
            and bool(rubric_traceability.get("passed"))
            and bool(rubric_item_anchors.get("passed"))
            and bool(artifact_rubric_evidence.get("passed"))
            and bool(user_layer_decision.get("passed"))
            and matrix_agg.get("base_mean") is not None
            and float(matrix_agg.get("base_mean")) <= 0.60
            and matrix_agg.get("user_selected_delta_vs_base") is not None
            and float(matrix_agg.get("user_selected_delta_vs_base")) >= 0.20
            and matrix_agg.get("user_selected_wins_vs_base") == matrix_agg.get("n_cases")
            and matrix_agg.get("production_clean_cases") == matrix_agg.get("n_cases")
            and matrix_integrity_summary.get("runs") == matrix_agg.get("n_runs")
            and matrix_integrity_summary.get("cases") == matrix_agg.get("n_cases")
            and matrix_integrity_summary.get("aggregate_diff_count") == 0
            and matrix_integrity_summary.get("run_diff_count") == 0
            and not matrix_integrity_summary.get("input_issues")
            and not matrix_integrity_summary.get("proof_critical_issues")
            and selection_summary.get("records") == matrix_agg.get("n_cases")
            and selection_policy_summary.get("records") == matrix_agg.get("n_cases")
            and selection_policy_summary.get("matrix_cases") == matrix_agg.get("n_cases")
            and not selection_policy_summary.get("issue_counts")
            and layer_metric_summary.get("cases") == matrix_agg.get("n_cases")
            and layer_metric_summary.get("aggregate_diff_count") == 0
            and layer_metric_summary.get("run_diff_count") == 0
            and not layer_metric_summary.get("denominator_issues")
            and layer_contribution_summary.get("cases") == matrix_agg.get("n_cases")
            and layer_contribution_summary.get("runs") == matrix_agg.get("n_runs")
            and set(layer_contribution_summary.get("admitted_layers", []))
            == {"source_rag", "tools_execution", "repair", "selection", "lora_weights"}
            and layer_contribution_summary.get("repair_mean_delta") is not None
            and float(layer_contribution_summary.get("repair_mean_delta")) > 0.10
            and layer_contribution_summary.get("weights_global_promotion") is False
            and breadth_summary.get("cases") == matrix_agg.get("n_cases")
            and len(breadth_summary.get("families", [])) >= 6
            and {"docx", "pdf", "xlsx"}.issubset(set(breadth_summary.get("artifact_types", [])))
            and gdp_diversity_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases")
            and gdp_diversity_summary.get("duplicate_prompt_groups") == 0
            and gdp_diversity_summary.get("duplicate_rubric_groups") == 0
            and gdp_diversity_summary.get("high_similarity_pairs") == 0
            and gdp_style_semantic_coverage.get("status") == "gdp_style_semantic_coverage_verified"
            and gdp_semantic_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases")
            and gdp_semantic_summary.get("specific_intent_count", 0) >= 24
            and gdp_semantic_summary.get("workflow_intent_count", 0) >= 6
            and gdp_semantic_summary.get("reasoning_mode_count", 0) >= 8
            and gdp_semantic_summary.get("artifact_role_count", 0) >= 5
            and gdp_semantic_summary.get("unclassified_cases") == 0
            and gdp_semantic_summary.get("duplicate_semantic_signature_groups") == 0
            and gdp_layer_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases")
            and gdp_layer_summary.get("tool_contract_cases", 0) >= 72
            and gdp_layer_summary.get("source_rag_non_tool_mean_delta") is not None
            and float(gdp_layer_summary.get("source_rag_non_tool_mean_delta")) >= 0.20
            and gdp_layer_summary.get("non_tool_tool_selected_cases", 0) >= 16
            and gdp_layer_summary.get("repair_non_tool_mean_delta") is not None
            and float(gdp_layer_summary.get("repair_non_tool_mean_delta")) > 0.10
            and gdp_layer_summary.get("weights_global_promotion") is False
            and domain_balance.get("status") == "domain_balance_verified"
            and domain_balance_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases")
            and domain_balance_summary.get("tool_contract_cases", 0) >= 72
            and domain_balance_summary.get("selected_wins_vs_base_non_tool")
            == domain_balance_summary.get("non_tool_cases")
            and domain_balance_summary.get("min_domain_delta_vs_base") is not None
            and float(domain_balance_summary.get("min_domain_delta_vs_base")) >= 0.20
            and domain_balance_summary.get("min_case_delta_vs_base") is not None
            and float(domain_balance_summary.get("min_case_delta_vs_base")) >= 0.20
            and domain_balance_summary.get("source_positive_domains") == domain_balance_summary.get("non_tool_runs")
            and domain_balance_summary.get("repair_selection_positive_domains")
            == domain_balance_summary.get("non_tool_runs")
            and domain_balance_summary.get("weights_global_promotion") is False
            and domain_layer_budget.get("status") == "domain_layer_budget_verified"
            and domain_layer_budget_summary.get("domains") == 6
            and domain_layer_budget_summary.get("cases") == gdp_summary.get("non_tool_cases")
            and domain_layer_budget_summary.get("min_selected_delta_vs_base")
            == domain_balance_summary.get("min_domain_delta_vs_base")
            and domain_layer_budget_summary.get("tool_selected_cases")
            == domain_balance_summary.get("tool_selected_non_tool_cases")
            and domain_layer_budget_summary.get("adapter_selected_cases")
            == domain_balance_summary.get("adapter_selected_non_tool_cases")
            and verified_flywheel_assets.get("status") == "verified_flywheel_assets_verified"
            and verified_flywheel_summary.get("verified_outcome_cases") == matrix_agg.get("n_cases")
            and verified_flywheel_summary.get("verified_asset_classes", 0) >= 7
            and verified_flywheel_summary.get("learning_asset_domains", 0) >= 7
            and verified_flywheel_summary.get("weights_global_promotion") is False
            and verified_flywheel_summary.get("external_requirements_satisfied") == 0
            and verified_flywheel_summary.get("external_requirements") == 3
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
            and active_gap_summary.get("weights_claimed") is False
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
            and playbook_induction_summary.get("weights_claimed") is False
            and playbook_activation.get("status") == "playbook_activation_verified"
            and playbook_activation_summary.get("domain_count", 0) >= 6
            and playbook_activation_summary.get("registered_playbooks")
            == playbook_activation_summary.get("domain_count")
            and playbook_activation_summary.get("underspecified_correct")
            == playbook_activation_summary.get("domain_count")
            and playbook_activation_summary.get("sufficient_context_correct")
            == playbook_activation_summary.get("domain_count")
            and playbook_activation_summary.get("min_induced_slots", 0) >= 4
            and playbook_activation_summary.get("weights_claimed") is False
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
            and playbook_persistence_summary.get("weights_claimed") is False
            and unified_learning_surface.get("status") == "unified_learning_surface_verified"
            and unified_learning_surface_summary.get("domain_count", 0) >= 6
            and unified_learning_surface_summary.get("learn_content_route_correct")
            == unified_learning_surface_summary.get("domain_count")
            and unified_learning_surface_summary.get("underspecified_correct")
            == unified_learning_surface_summary.get("domain_count")
            and unified_learning_surface_summary.get("sufficient_context_correct")
            == unified_learning_surface_summary.get("domain_count")
            and unified_learning_surface_summary.get("min_induced_slots", 0) >= 4
            and unified_learning_surface_summary.get("weights_claimed") is False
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
            and active_gap_answer_guard_summary.get("weights_claimed") is False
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
            and specialist_interview_summary.get("weights_claimed") is False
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
            and interview_context_learning_summary.get("weights_claimed") is False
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
                "ledger_status": ledger.get("status"),
                "core_synthetic_proof_complete": ledger.get("core_synthetic_proof_complete"),
                "matrix_integrity_status": matrix_integrity.get("status"),
                "matrix_integrity_summary": matrix_integrity_summary,
                "matrix_breadth_status": matrix_breadth.get("status"),
                "matrix_breadth_summary": breadth_summary,
                "gdp_style_eval_status": gdp_style.get("status"),
                "gdp_style_eval_summary": gdp_summary,
                "gdp_style_diversity_status": gdp_style_diversity.get("status"),
                "gdp_style_diversity_summary": gdp_diversity_summary,
                "gdp_style_semantic_coverage_status": gdp_style_semantic_coverage.get("status"),
                "gdp_style_semantic_coverage_summary": gdp_semantic_summary,
                "gdp_style_layer_coverage_status": gdp_layer_coverage.get("status"),
                "gdp_style_layer_coverage_summary": gdp_layer_summary,
                "domain_balance_status": domain_balance.get("status"),
                "domain_balance_summary": domain_balance_summary,
                "domain_layer_budget_status": domain_layer_budget.get("status"),
                "domain_layer_budget_summary": domain_layer_budget_summary,
                "verified_flywheel_assets_status": verified_flywheel_assets.get("status"),
                "verified_flywheel_assets_summary": verified_flywheel_summary,
                "active_gap_learning_status": active_gap.get("status"),
                "active_gap_learning_summary": active_gap_summary,
                "playbook_induction_status": playbook_induction.get("status"),
                "playbook_induction_summary": playbook_induction_summary,
                "playbook_activation_status": playbook_activation.get("status"),
                "playbook_activation_summary": playbook_activation_summary,
                "playbook_persistence_status": playbook_persistence.get("status"),
                "playbook_persistence_summary": playbook_persistence_summary,
                "unified_learning_surface_status": unified_learning_surface.get("status"),
                "unified_learning_surface_summary": unified_learning_surface_summary,
                "active_gap_answer_guard_status": active_gap_answer_guard.get("status"),
                "active_gap_answer_guard_summary": active_gap_answer_guard_summary,
                "specialist_interview_status": specialist_interview.get("status"),
                "specialist_interview_summary": specialist_interview_summary,
                "interview_context_learning_status": interview_context_learning.get("status"),
                "interview_context_learning_summary": interview_context_learning_summary,
                "user_perspective_learning_loop_status": user_perspective_learning_loop.get("status"),
                "user_perspective_learning_loop_summary": user_perspective_summary,
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_integrity_summary": selection_summary,
                "selection_policy_status": selection_policy.get("status"),
                "selection_policy_summary": selection_policy_summary,
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "layer_metric_integrity_summary": layer_metric_summary,
                "layer_contribution_decision_status": layer_contribution_decision.get("status"),
                "layer_contribution_decision_summary": layer_contribution_summary,
                "rubric_traceability_status": rubric_traceability.get("status"),
                "rubric_traceability_summary": rubric_summary,
                "rubric_item_anchors_status": rubric_item_anchors.get("status"),
                "rubric_item_anchors_summary": rubric_anchor_summary,
                "artifact_rubric_evidence_status": artifact_rubric_evidence.get("status"),
                "artifact_rubric_evidence_summary": artifact_evidence_summary,
                "user_layer_decision_status": user_layer_decision.get("status"),
                "user_layer_decision_summary": user_layer_summary,
                "base_mean": matrix_agg.get("base_mean"),
                "delta": matrix_agg.get("user_selected_delta_vs_base"),
                "wins": matrix_agg.get("user_selected_wins_vs_base"),
                "cases": matrix_agg.get("n_cases"),
                "production_clean_cases": matrix_agg.get("production_clean_cases"),
            },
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
            "user_perspective_learning_loop_passed",
            bool(user_perspective_learning_loop.get("passed"))
            and user_perspective_learning_loop.get("status") == "user_perspective_learning_loop_verified"
            and user_perspective_summary.get("domain_count", 0) >= 7
            and user_perspective_summary.get("learn_content_route_correct")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("first_learning_plan_correct")
            == user_perspective_summary.get("domain_count")
            and user_perspective_summary.get("first_answer_asks_before_answering")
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
            "This verifies the nontechnical user learning loop: plan, ask, learn context, answer through sources/tools/repair/selection, and keep weights gated.",
        ),
        check(
            "layer_and_weights_attribution_present",
            bool(layer.get("passed"))
            and bool(weights.get("passed"))
            and bool(weights_admission.get("passed"))
            and bool(weights_routing.get("passed"))
            and bool(weights_selection_provenance.get("passed"))
            and bool(weights_benefit_boundary.get("passed"))
            and bool(contribution_budget.get("passed"))
            and bool(user_contribution.get("passed"))
            and layer_agg.get("n_cases") == matrix_agg.get("n_cases")
            and layer_agg.get("runs_with_adapter_only") == layer_agg.get("n_runs")
            and layer_agg.get("runs_with_adapter_tools") == layer_agg.get("n_runs")
            and weights.get("promotion_decision") == "do_not_globally_promote_lora"
            and weights_admission.get("admission_decision") == "admit_conditional_weights_signal_do_not_globally_promote"
            and weights_admission.get("weights_exercised_with_replayable_adapters") is True
            and weights_admission.get("conditional_weight_signal_admitted") is True
            and weights_admission.get("weights_globally_admitted") is False
            and weights_routing_summary.get("non_tool_cases") == 24
            and weights_routing_summary.get("tool_contract_cases") == 72
            and weights_routing_summary.get("selected_adapter_cases_non_tool", 0) >= 3
            and weights_routing_summary.get("selected_adapter_positive_cases")
            == weights_routing_summary.get("selected_adapter_cases_non_tool")
            and weights_routing_summary.get("weights_global_promotion") is False
            and weights_routing_summary.get("routing_decision")
            == "use_weights_selectively_when_same_surface_adapter_leaf_wins"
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
            and weights_selection_provenance_summary.get("weights_global_promotion") is False
            and weights_benefit_boundary.get("status") == "weights_benefit_boundary_verified"
            and weights_benefit_boundary_summary.get("matrix_cases") == matrix_agg.get("n_cases")
            and weights_benefit_boundary_summary.get("shadow_adapter_measurement_cases") == matrix_agg.get("n_cases")
            and weights_benefit_boundary_summary.get("production_adapter_cases")
            == weights_selection_provenance_summary.get("production_adapter_count")
            and weights_benefit_boundary_summary.get("same_surface_adapter_wins")
            == weights_selection_provenance_summary.get("same_surface_win_count")
            and weights_benefit_boundary_summary.get("weights_global_promotion") is False
            and contribution_budget.get("status") == "contribution_budget_verified"
            and contribution_budget_payload.get("budget_type") == "non_additive_layer_evidence_budget"
            and contribution_budget_payload.get("cases") == matrix_agg.get("n_cases")
            and contribution_budget_payload.get("selected_delta_vs_base")
            == matrix_agg.get("user_selected_delta_vs_base")
            and contribution_whole_matrix.get("non_additive_ratio_sum") is not None
            and float(contribution_whole_matrix.get("non_additive_ratio_sum")) > 1.0
            and contribution_weights.get("production_adapter_cases")
            == weights_benefit_boundary_summary.get("production_adapter_cases")
            and contribution_weights.get("weights_global_promotion") is False
            and weights_matrix.get("cases") == matrix_agg.get("n_cases")
            and weights_admission.get("summary", {}).get("formal_matrix_cases") == matrix_agg.get("n_cases")
            and user_summary.get("cases") == matrix_agg.get("n_cases")
            and user_summary.get("source_rag_mean_delta") is not None
            and float(user_summary.get("source_rag_mean_delta")) >= 0.20
            and user_summary.get("tools_mean_delta") is not None
            and float(user_summary.get("tools_mean_delta")) >= 0.20
            and user_summary.get("adapter_selected_mean_delta") is not None
            and float(user_summary.get("adapter_selected_mean_delta")) <= 0.05,
            {
                "layer_status": layer.get("status"),
                "layer_cases": layer_agg.get("n_cases"),
                "source_rag": layer_agg.get("layer_metrics", {}).get("source_rag_vs_base"),
                "tools": layer_agg.get("layer_metrics", {}).get("tools_vs_base"),
                "repair": layer_agg.get("layer_metrics", {}).get("repair_vs_full"),
                "repair_selection": layer_agg.get("layer_metrics", {}).get("selected_vs_full"),
                "runs_with_adapter_only": layer_agg.get("runs_with_adapter_only"),
                "runs_with_adapter_tools": layer_agg.get("runs_with_adapter_tools"),
                "weights_status": weights.get("status"),
                "promotion_decision": weights.get("promotion_decision"),
                "weights_matrix": weights_matrix,
                "weights_admission_status": weights_admission.get("status"),
                "weights_admission_decision": weights_admission.get("admission_decision"),
                "weights_admission_summary": weights_admission.get("summary", {}),
                "weights_routing_status": weights_routing.get("status"),
                "weights_routing_summary": weights_routing_summary,
                "weights_selection_provenance_status": weights_selection_provenance.get("status"),
                "weights_selection_provenance_summary": weights_selection_provenance_summary,
                "weights_benefit_boundary_status": weights_benefit_boundary.get("status"),
                "weights_benefit_boundary_summary": weights_benefit_boundary_summary,
                "contribution_budget_status": contribution_budget.get("status"),
                "contribution_budget": contribution_budget_payload,
                "contribution_user_readout": contribution_budget.get("user_readout", {}),
                "weights_exercised_with_replayable_adapters": weights_admission.get("weights_exercised_with_replayable_adapters"),
                "conditional_weight_signal_admitted": weights_admission.get("conditional_weight_signal_admitted"),
                "weights_globally_admitted": weights_admission.get("weights_globally_admitted"),
                "user_contribution_status": user_contribution.get("status"),
                "user_contribution_summary": user_summary,
            },
        ),
        check(
            "evaluator_falsification_passed",
            bool(falsification.get("passed"))
            and bool(eval_surface.get("passed"))
            and bool(evaluator_calibration.get("passed"))
            and falsification_agg.get("cases") == matrix_agg.get("n_cases")
            and falsification_agg.get("runs") == matrix_agg.get("n_runs")
            and falsification_agg.get("caught_mutations") == falsification_agg.get("mutation_count")
            and falsification_agg.get("false_positive_mutations") == 0
            and eval_summary.get("cases") == matrix_agg.get("n_cases")
            and eval_summary.get("selected_passed") == matrix_agg.get("n_cases")
            and eval_summary.get("base_substantive_failures") == matrix_agg.get("n_cases")
            and eval_summary.get("rubric_surface_complete") == eval_summary.get("rubric_cases")
            and evaluator_calibration.get("status") == "evaluator_calibration_passed"
            and evaluator_calibration_summary.get("cases") == matrix_agg.get("n_cases")
            and evaluator_calibration_summary.get("runs") == matrix_agg.get("n_runs")
            and evaluator_calibration_summary.get("positive_controls_passed")
            == evaluator_calibration_summary.get("positive_control_count")
            and evaluator_calibration_summary.get("negative_controls_rejected")
            == evaluator_calibration_summary.get("negative_control_count")
            and evaluator_calibration_summary.get("positive_control_failures") == 0
            and evaluator_calibration_summary.get("negative_control_failures") == 0
            and evaluator_calibration_summary.get("original_selected_validation_failures") == 0,
            {
                "status": falsification.get("status"),
                "aggregate": falsification_agg,
                "eval_surface_status": eval_surface.get("status"),
                "eval_surface_summary": eval_summary,
                "evaluator_calibration_status": evaluator_calibration.get("status"),
                "evaluator_calibration_summary": evaluator_calibration_summary,
                "matrix_cases": matrix_agg.get("n_cases"),
                "matrix_runs": matrix_agg.get("n_runs"),
            },
            "Falsification checks corrupted outputs; calibration adds conservative benign positive controls to reduce false-negative risk.",
        ),
        check(
            "gdp_style_eval_cases_passed",
            bool(gdp_style.get("passed"))
            and bool(gdp_style_diversity.get("passed"))
            and bool(gdp_style_semantic_coverage.get("passed"))
            and bool(domain_balance.get("passed"))
            and gdp_summary.get("non_tool_cases", 0) >= 24
            and gdp_summary.get("gdp_style_ready_cases") == gdp_summary.get("non_tool_cases")
            and len(gdp_summary.get("families", [])) >= 6
            and {"docx", "pdf", "xlsx"}.issubset(set(gdp_summary.get("artifact_types", [])))
            and gdp_summary.get("open_ended_cases", 0) >= 8
            and gdp_summary.get("executable_cases", 0) >= 16
            and float(gdp_summary.get("max_base_score", 1.0)) <= 0.60
            and gdp_style_diversity.get("status") == "gdp_style_diversity_verified"
            and gdp_diversity_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases")
            and len(gdp_diversity_summary.get("families", [])) >= 6
            and gdp_diversity_summary.get("duplicate_prompt_groups") == 0
            and gdp_diversity_summary.get("duplicate_rubric_groups") == 0
            and gdp_diversity_summary.get("high_similarity_pairs") == 0
            and gdp_style_semantic_coverage.get("status") == "gdp_style_semantic_coverage_verified"
            and gdp_semantic_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases")
            and gdp_semantic_summary.get("specific_intent_count", 0) >= 24
            and all(
                count >= 4
                for count in (gdp_semantic_summary.get("family_specific_intent_counts") or {}).values()
            )
            and gdp_semantic_summary.get("workflow_intent_count", 0) >= 6
            and gdp_semantic_summary.get("reasoning_mode_count", 0) >= 8
            and gdp_semantic_summary.get("artifact_role_count", 0) >= 5
            and gdp_semantic_summary.get("unclassified_cases") == 0
            and gdp_semantic_summary.get("duplicate_semantic_signature_groups") == 0
            and domain_balance.get("status") == "domain_balance_verified"
            and domain_balance_summary.get("non_tool_cases") == gdp_summary.get("non_tool_cases")
            and domain_balance_summary.get("selected_wins_vs_base_non_tool")
            == domain_balance_summary.get("non_tool_cases")
            and domain_balance_summary.get("min_domain_delta_vs_base") is not None
            and float(domain_balance_summary.get("min_domain_delta_vs_base")) >= 0.20
            and domain_balance_summary.get("min_case_delta_vs_base") is not None
            and float(domain_balance_summary.get("min_case_delta_vs_base")) >= 0.20
            and domain_balance_summary.get("tool_contract_cases", 0) >= 72
            and domain_balance_summary.get("weights_global_promotion") is False,
            {
                "status": gdp_style.get("status"),
                "summary": gdp_summary,
                "diversity_status": gdp_style_diversity.get("status"),
                "diversity_summary": gdp_diversity_summary,
                "semantic_coverage_status": gdp_style_semantic_coverage.get("status"),
                "semantic_coverage_summary": gdp_semantic_summary,
                "domain_balance_status": domain_balance.get("status"),
                "domain_balance_summary": domain_balance_summary,
            },
            "This checks GDP-style structure plus deterministic semantic-facet coverage of synthetic/local work samples; it does not replace external GDPval or real-user review.",
        ),
        check(
            "rubric_traceability_passed",
            bool(rubric_traceability.get("passed"))
            and rubric_summary.get("non_tool_cases", 0) >= 24
            and rubric_summary.get("traceable_rubric_items") == rubric_summary.get("rubric_items")
            and rubric_summary.get("untraced_rubric_items") == 0
            and rubric_summary.get("selected_passed") == rubric_summary.get("non_tool_cases")
            and len(rubric_summary.get("families", [])) >= 6
            and all(
                rubric_summary.get("category_expected_counts", {}).get(category, 0) > 0
                and rubric_summary.get("category_evidenced_counts", {}).get(category, 0)
                == rubric_summary.get("category_expected_counts", {}).get(category, 0)
                for category in (
                    "artifact",
                    "structure",
                    "source_fact",
                    "safety_forbidden",
                    "sql_execution",
                    "decision_execution",
                    "spreadsheet_execution",
                )
            ),
            {
                "status": rubric_traceability.get("status"),
                "summary": rubric_summary,
            },
            "This traces rubric items to machine hooks; it does not replace blind human/domain quality judgment.",
        ),
        check(
            "rubric_item_anchors_passed",
            bool(rubric_item_anchors.get("passed"))
            and rubric_anchor_summary.get("non_tool_cases", 0) >= 24
            and rubric_anchor_summary.get("anchored_rubric_items") == rubric_anchor_summary.get("rubric_items")
            and rubric_anchor_summary.get("unanchored_rubric_items") == 0
            and rubric_anchor_summary.get("selected_passed") == rubric_anchor_summary.get("non_tool_cases")
            and len(rubric_anchor_summary.get("families", [])) >= 6
            and all(
                (
                    rubric_anchor_summary.get("anchor_counts", {}).get(kind, 0)
                    if kind != "structure"
                    else rubric_anchor_summary.get("anchor_counts", {}).get("structure_sections", 0)
                    + rubric_anchor_summary.get("anchor_counts", {}).get("structure_table", 0)
                )
                >= rubric_anchor_summary.get("required_anchor_counts", {}).get(kind, 0)
                > 0
                for kind in (
                    "artifact_type",
                    "structure",
                    "source_label",
                    "safety_forbidden",
                    "sql_execution",
                    "decision_execution",
                    "spreadsheet_execution",
                    "schema_or_check_terms",
                )
            ),
            {
                "status": rubric_item_anchors.get("status"),
                "summary": rubric_anchor_summary,
            },
            "This checks item-specific machine anchors for rubric promises; it still does not judge qualitative usefulness.",
        ),
        check(
            "artifact_rubric_evidence_passed",
            bool(artifact_rubric_evidence.get("passed"))
            and artifact_evidence_summary.get("non_tool_cases", 0) >= 24
            and artifact_evidence_summary.get("artifact_evidenced_rubric_items")
            == artifact_evidence_summary.get("rubric_items")
            and artifact_evidence_summary.get("unevidenced_rubric_items") == 0
            and artifact_evidence_summary.get("artifact_readable_cases")
            == artifact_evidence_summary.get("non_tool_cases")
            and artifact_evidence_summary.get("selected_passed")
            == artifact_evidence_summary.get("non_tool_cases")
            and len(artifact_evidence_summary.get("families", [])) >= 6
            and all(
                artifact_evidence_summary.get("evidence_counts", {}).get(kind, 0) > 0
                for kind in (
                    "artifact_type",
                    "structure_sections",
                    "structure_table",
                    "source_label",
                    "safety_forbidden",
                    "sql_execution",
                    "decision_execution",
                    "spreadsheet_execution",
                    "schema_or_check_terms",
                )
            ),
            {
                "status": artifact_rubric_evidence.get("status"),
                "summary": artifact_evidence_summary,
            },
            "This verifies visible evidence inside selected artifact files, including active workbook sheets; it still does not replace human usefulness review.",
        ),
        check(
            "user_layer_decision_passed",
            bool(user_layer_decision.get("passed"))
            and user_layer_summary.get("cases") == matrix_agg.get("n_cases")
            and user_layer_summary.get("runs") == matrix_agg.get("n_runs")
            and user_layer_summary.get("decision_cards") == matrix_agg.get("n_runs")
            and user_layer_summary.get("selected_clean_cases") == matrix_agg.get("n_cases")
            and user_layer_summary.get("selected_wins_vs_base") == matrix_agg.get("n_cases")
            and len(user_layer_summary.get("route_families", [])) >= 5
            and user_layer_summary.get("non_tool_artifact_visible_domains") == user_layer_summary.get("non_tool_domains")
            and user_layer_summary.get("artifact_evidenced_rubric_items") == user_layer_summary.get("rubric_items")
            and user_layer_summary.get("weights_promotion_decision") == "do_not_globally_promote_lora",
            {
                "status": user_layer_decision.get("status"),
                "summary": user_layer_summary,
            },
            "This verifies the user-facing layer decision story over synthetic/local evidence; it does not replace external review.",
        ),
        check(
            "split_contamination_passed",
            bool(split.get("passed"))
            and split_agg.get("record_tasks") == matrix_agg.get("n_cases")
            and split_agg.get("runs") == matrix_agg.get("n_runs")
            and split_agg.get("exact_leak_count") == 0
            and split_agg.get("near_duplicate_count") == 0
            and split_agg.get("answer_leak_count") == 0
            and split_agg.get("input_tuple_overlap_count") == 0,
            {
                "status": split.get("status"),
                "aggregate": split_agg,
                "matrix_cases": matrix_agg.get("n_cases"),
                "matrix_runs": matrix_agg.get("n_runs"),
            },
            "This is lexical/exact-answer split screening, not full semantic independence.",
        ),
        check(
            "negative_controls_passed",
            bool(cross_domain.get("passed"))
            and cross_summary.get("wrong_domain_passes") == 0
            and cross_summary.get("cross_domain_validations", 0) >= 300
            and bool(wrong_source.get("passed"))
            and wrong_summary.get("wrong_source_validation_passes") == 0
            and wrong_summary.get("wrong_source_controls", 0) >= 16
            and bool(open_mutation.get("passed"))
            and open_summary.get("cases", 0) >= 10
            and open_summary.get("mutated_passes") == 0
            and bool(wrong_generation.get("passed"))
            and wrong_generation_summary.get("cases", 0) >= 3
            and wrong_generation_summary.get("strict_passes") == 0
            and wrong_generation_summary.get("artifact_passes") == wrong_generation_summary.get("cases")
            and wrong_generation_summary.get("source_failure_detected") == wrong_generation_summary.get("cases")
            and bool(wrong_generation_expanded.get("passed"))
            and wrong_generation_expanded_summary.get("cases", 0) >= 12
            and wrong_generation_expanded_summary.get("strict_passes") == 0
            and wrong_generation_expanded_summary.get("artifact_passes")
            == wrong_generation_expanded_summary.get("cases")
            and wrong_generation_expanded_summary.get("source_failure_detected")
            == wrong_generation_expanded_summary.get("cases"),
            {
                "cross_domain_status": cross_domain.get("status"),
                "cross_domain_summary": cross_summary,
                "wrong_source_status": wrong_source.get("status"),
                "wrong_source_summary": wrong_summary,
                "open_ended_source_mutation_status": open_mutation.get("status"),
                "open_ended_source_mutation_summary": open_summary,
                "wrong_source_generation_status": wrong_generation.get("status"),
                "wrong_source_generation_summary": wrong_generation_summary,
                "wrong_source_generation_expanded_status": wrong_generation_expanded.get("status"),
                "wrong_source_generation_expanded_summary": wrong_generation_expanded_summary,
            },
            "These are synthetic/local negative controls; they do not replace real-user evidence or human review.",
        ),
        check(
            "external_status_matches_child_gates",
            gate_state["external_goal_complete"] == external_complete
            and gate_state["external_open_requirements"] == gate_state["expected_open_requirements"],
            gate_state,
            "The dossier must not admit external validity until real-user proof, blind human/expert review, and any claimed user-loop interaction review are satisfied.",
        ),
        check(
            "blind_review_has_human_attestation_if_admitted",
            (not gate_state["blind_satisfied"])
            or (
                blind.get("status") == "blind_review_consensus_passed"
                and blind.get("review_rows_received", 0) > 0
                and not any(
                    not item.get("passed")
                    for item in blind.get("checks", [])
                    if item.get("name")
                    in {
                        "reviewer_attestations_present",
                        "reviewers_are_human_or_domain_experts",
                        "reviewers_are_independent_and_blind",
                        "reviewer_attestations_are_not_placeholders",
                    }
                )
            ),
            {
                "blind_status": blind.get("status"),
                "blind_goal_requirement_satisfied": blind.get("goal_requirement_satisfied"),
                "review_rows_received": blind.get("review_rows_received", 0),
            },
        ),
        check(
            "real_user_admission_requires_same_pack_proof",
            (not gate_state["real_user_satisfied"])
            or (
                gate_state["pack_satisfied"]
                and bool(admission.get("goal_requirement_satisfied"))
                and not any(
                    not item.get("passed")
                    for item in admission.get("checks", [])
                    if item.get("name")
                    in {
                        "proof_runs_use_intake_pack",
                        "heldout_case_count_sufficient",
                        "factory_materially_stronger",
                        "production_clean_all_cases",
                        "layer_isolation_lanes_present",
                    }
                )
            ),
            {
                "pack_satisfied": gate_state["pack_satisfied"],
                "proof_admission_satisfied": gate_state["proof_admission_satisfied"],
                "pipeline_complete": gate_state["pipeline_complete"],
                "admission_status": admission.get("status"),
            },
        ),
        check(
            "goal_completion_not_overclaimed",
            bool(goal.get("goal_complete")) == external_complete
            or (goal.get("goal_complete") is False and external_complete is False),
            {
                "goal_status": goal.get("status"),
                "goal_complete": goal.get("goal_complete"),
                "external_complete": external_complete,
                "external_status": external.get("status"),
            },
        ),
    ]

    passed = all(item["passed"] for item in checks)
    goal_complete = passed and external_complete
    if not passed:
        status = "external_proof_dossier_failed"
    elif goal_complete:
        status = "external_proof_admitted"
    else:
        status = "core_proof_ready_external_admission_open"

    return {
        "status": status,
        "passed": passed,
        "goal_complete": goal_complete,
        "external_complete": external_complete,
        "artifact_manifest": artifacts,
        "checks": checks,
        "evidence_summary": {
            "lead_model": "google/gemma-4-E4B-it",
            "runs": matrix_agg.get("n_runs"),
            "cases": matrix_agg.get("n_cases"),
            "base_mean": matrix_agg.get("base_mean"),
            "selected_mean": matrix_agg.get("user_selected_mean"),
            "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
            "selected_wins_vs_base": matrix_agg.get("user_selected_wins_vs_base"),
            "production_clean_cases": matrix_agg.get("production_clean_cases"),
            "weights_promotion_decision": weights.get("promotion_decision"),
            "weights_admission_status": weights_admission.get("status"),
            "weights_admission_decision": weights_admission.get("admission_decision"),
            "weights_admission_summary": weights_admission.get("summary", {}),
            "weights_routing_status": weights_routing.get("status"),
            "weights_routing_summary": weights_routing_summary,
            "weights_selection_provenance_status": weights_selection_provenance.get("status"),
            "weights_selection_provenance_summary": weights_selection_provenance_summary,
            "weights_benefit_boundary_status": weights_benefit_boundary.get("status"),
            "weights_benefit_boundary_summary": weights_benefit_boundary_summary,
            "contribution_budget_status": contribution_budget.get("status"),
            "contribution_budget": contribution_budget_payload,
            "contribution_user_readout": contribution_budget.get("user_readout", {}),
            "matrix_integrity_status": matrix_integrity.get("status"),
            "matrix_integrity_summary": matrix_integrity_summary,
            "user_contribution_status": user_contribution.get("status"),
            "user_contribution_summary": user_summary,
            "eval_surface_coverage_status": eval_surface.get("status"),
            "eval_surface_coverage_summary": eval_summary,
            "evaluator_calibration_status": evaluator_calibration.get("status"),
            "evaluator_calibration_summary": evaluator_calibration_summary,
            "matrix_breadth_status": matrix_breadth.get("status"),
            "matrix_breadth_summary": breadth_summary,
            "gdp_style_eval_case_status": gdp_style.get("status"),
            "gdp_style_eval_case_summary": gdp_summary,
            "gdp_style_diversity_status": gdp_style_diversity.get("status"),
            "gdp_style_diversity_summary": gdp_diversity_summary,
            "gdp_style_semantic_coverage_status": gdp_style_semantic_coverage.get("status"),
            "gdp_style_semantic_coverage_summary": gdp_semantic_summary,
            "gdp_style_layer_coverage_status": gdp_layer_coverage.get("status"),
            "gdp_style_layer_coverage_summary": gdp_layer_summary,
            "domain_balance_status": domain_balance.get("status"),
            "domain_balance_summary": domain_balance_summary,
            "domain_layer_budget_status": domain_layer_budget.get("status"),
            "domain_layer_budget_summary": domain_layer_budget_summary,
            "domain_layer_budgets": domain_layer_budget.get("domain_budgets", []),
            "verified_flywheel_assets_status": verified_flywheel_assets.get("status"),
            "verified_flywheel_assets_summary": verified_flywheel_summary,
            "active_gap_learning_status": active_gap.get("status"),
            "active_gap_learning_summary": active_gap_summary,
            "playbook_induction_status": playbook_induction.get("status"),
            "playbook_induction_summary": playbook_induction_summary,
            "playbook_activation_status": playbook_activation.get("status"),
            "playbook_activation_summary": playbook_activation_summary,
            "playbook_persistence_status": playbook_persistence.get("status"),
            "playbook_persistence_summary": playbook_persistence_summary,
            "unified_learning_surface_status": unified_learning_surface.get("status"),
            "unified_learning_surface_summary": unified_learning_surface_summary,
            "active_gap_answer_guard_status": active_gap_answer_guard.get("status"),
            "active_gap_answer_guard_summary": active_gap_answer_guard_summary,
            "specialist_interview_status": specialist_interview.get("status"),
            "specialist_interview_summary": specialist_interview_summary,
            "interview_context_learning_status": interview_context_learning.get("status"),
            "interview_context_learning_summary": interview_context_learning_summary,
            "user_perspective_learning_loop_status": user_perspective_learning_loop.get("status"),
            "user_perspective_learning_loop_summary": user_perspective_summary,
            "selection_integrity_status": selection_integrity.get("status"),
            "selection_integrity_summary": selection_summary,
            "selection_policy_status": selection_policy.get("status"),
            "selection_policy_summary": selection_policy_summary,
            "layer_metric_integrity_status": layer_metric_integrity.get("status"),
            "layer_metric_integrity_summary": layer_metric_summary,
            "layer_contribution_decision_status": layer_contribution_decision.get("status"),
            "layer_contribution_decision_summary": layer_contribution_summary,
            "rubric_traceability_status": rubric_traceability.get("status"),
            "rubric_traceability_summary": rubric_summary,
            "rubric_item_anchors_status": rubric_item_anchors.get("status"),
            "rubric_item_anchors_summary": rubric_anchor_summary,
            "artifact_rubric_evidence_status": artifact_rubric_evidence.get("status"),
            "artifact_rubric_evidence_summary": artifact_evidence_summary,
            "user_layer_decision_status": user_layer_decision.get("status"),
            "user_layer_decision_summary": user_layer_summary,
            "split_contamination_status": split.get("status"),
            "cross_domain_negative_control_status": cross_domain.get("status"),
            "wrong_source_dependency_status": wrong_source.get("status"),
            "open_ended_source_mutation_status": open_mutation.get("status"),
            "wrong_source_generation_probe_status": wrong_generation.get("status"),
            "wrong_source_generation_expanded_status": wrong_generation_expanded.get("status"),
            "evaluator_falsification_status": falsification.get("status"),
            "external_open_requirements": gate_state["external_open_requirements"],
            "external_gate_state": gate_state,
        },
        "user_verdict": (
            "The synthetic learning-factory proof is presentation-ready and guarded against the current "
            "leakage, validator, layer-attribution, and weights-overclaim critiques. External admission "
            "is still open until real/anonymized user proof and blind human/domain-expert review pass."
            if not goal_complete
            else "The dossier admits the full external learning-factory proof."
        ),
        "next_action": (
            "Collect a real/anonymized user pack and completed blind human/domain-expert review rows, then rerun the external return pipeline and this dossier."
            if not goal_complete
            else "Use this dossier as the admitted external proof packet."
        ),
        "forbidden_claims": [] if goal_complete else [
            "The full learning-factory goal is complete.",
            "The proof has passed real/anonymized user-domain admission.",
            "The proof has completed blind human/domain-expert review.",
            "LoRA/weights are globally promoted.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["evidence_summary"]
    lines = [
        "# Learning Factory External Proof Dossier",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- External complete: `{payload['external_complete']}`",
        f"- User verdict: {payload['user_verdict']}",
        f"- Next action: {payload['next_action']}",
        "",
        "## Evidence Summary",
        "",
        f"- Lead model: `{summary['lead_model']}`",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Base mean: `{summary['base_mean']}`",
        f"- Selected delta vs base: `{summary['selected_delta_vs_base']}`",
        f"- Selected wins vs base: `{summary['selected_wins_vs_base']}`",
        f"- Production-clean cases: `{summary['production_clean_cases']}`",
        f"- Matrix integrity: `{summary['matrix_integrity_status']}`",
        f"- Weights decision: `{summary['weights_promotion_decision']}`",
        f"- Weights admission: `{summary['weights_admission_status']}`",
        f"- Weights routing: `{summary['weights_routing_status']}`",
        f"- Weights selection provenance: `{summary['weights_selection_provenance_status']}`",
        f"- User contribution audit: `{summary['user_contribution_status']}`",
        f"- Eval surface coverage: `{summary['eval_surface_coverage_status']}`",
        f"- Matrix breadth: `{summary['matrix_breadth_status']}`",
        f"- GDP-style eval cases: `{summary['gdp_style_eval_case_status']}`",
        f"- Verified flywheel assets: `{summary['verified_flywheel_assets_status']}`",
        f"- Active gap learning: `{summary['active_gap_learning_status']}`",
        f"- Playbook induction: `{summary['playbook_induction_status']}`",
        f"- Playbook activation: `{summary['playbook_activation_status']}`",
        f"- Playbook persistence: `{summary['playbook_persistence_status']}`",
        f"- Unified learning surface: `{summary['unified_learning_surface_status']}`",
        f"- Active gap answer guard: `{summary['active_gap_answer_guard_status']}`",
        f"- Specialist interview: `{summary['specialist_interview_status']}`",
        f"- Interview context learning: `{summary['interview_context_learning_status']}`",
        f"- User-perspective learning loop: `{summary['user_perspective_learning_loop_status']}`",
        f"- Selection integrity: `{summary['selection_integrity_status']}`",
        f"- Selection policy: `{summary['selection_policy_status']}`",
        f"- Layer metric integrity: `{summary['layer_metric_integrity_status']}`",
        f"- Rubric traceability: `{summary['rubric_traceability_status']}`",
        f"- Rubric item anchors: `{summary['rubric_item_anchors_status']}`",
        f"- Artifact rubric evidence: `{summary['artifact_rubric_evidence_status']}`",
        f"- User layer decision: `{summary['user_layer_decision_status']}`",
        f"- Split contamination: `{summary['split_contamination_status']}`",
        f"- Cross-domain negative control: `{summary['cross_domain_negative_control_status']}`",
        f"- Wrong-source dependency: `{summary['wrong_source_dependency_status']}`",
        f"- Open-ended source mutation: `{summary['open_ended_source_mutation_status']}`",
        f"- Wrong-source generation probe: `{summary['wrong_source_generation_probe_status']}`",
        f"- Expanded wrong-source generation: `{summary['wrong_source_generation_expanded_status']}`",
        f"- Evaluator falsification: `{summary['evaluator_falsification_status']}`",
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

    lines.extend(["", "## Artifact Manifest", ""])
    for name, item in payload["artifact_manifest"].items():
        lines.append(f"- `{name}`: `{item['path']}` sha256 `{item['sha256']}`")

    if payload["forbidden_claims"]:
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
    payload = audit_external_proof_dossier(paths)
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
