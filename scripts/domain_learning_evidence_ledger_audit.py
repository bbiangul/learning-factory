"""Verify the current learning-factory proof chain as an evidence ledger."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "matrix_integrity": "docs/runs/v132_proof_matrix_integrity_audit_20260630.json",
    "proof_audit": "docs/runs/v69_learning_factory_goal_proof_audit_20260630.json",
    "extraction_audit": "docs/runs/v33_extraction_provenance_audit_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "claim_audit": "docs/runs/v70_claim_boundary_audit_20260630.json",
    "current_claim_boundary": "docs/runs/v228_current_claim_boundary_audit_20260701.json",
    "goal_status": "docs/runs/v70_goal_status_audit_20260630.json",
    "blind_review_consensus": "docs/runs/v114_blind_review_consensus_hardened_20260630.json",
    "real_user_pipeline": "docs/runs/v73_real_user_external_pipeline_20260630/real_user_external_pipeline.json",
    "weights_contribution": "docs/runs/v70_weights_contribution_audit_20260630.json",
    "weights_benefit_boundary": "docs/runs/v230_weights_benefit_boundary_audit_20260701.json",
    "contribution_budget": "docs/runs/v231_contribution_budget_audit_20260701.json",
    "user_contribution": "docs/runs/v70_user_contribution_audit_20260630.json",
    "eval_surface_coverage": "docs/runs/v69_eval_surface_coverage_audit_20260630.json",
    "matrix_breadth": "docs/runs/v69_matrix_breadth_audit_20260630.json",
    "gdp_style_eval_cases": "docs/runs/v78_gdp_style_eval_case_audit_20260630.json",
    "domain_layer_budget": "docs/runs/v232_domain_layer_budget_audit_20260701.json",
    "verified_flywheel_assets": "docs/runs/v233_verified_flywheel_asset_audit_20260701.json",
    "external_admission_contract": "docs/runs/v234_external_admission_contract_audit_20260701.json",
    "selection_integrity": "docs/runs/v120_selection_integrity_audit_20260630.json",
    "layer_metric_integrity": "docs/runs/v126_layer_metric_integrity_audit_20260630.json",
    "rubric_traceability": "docs/runs/v83_rubric_traceability_audit_20260630.json",
    "rubric_item_anchors": "docs/runs/v86_rubric_item_anchor_audit_20260630.json",
    "artifact_rubric_evidence": "docs/runs/v89_artifact_rubric_evidence_audit_20260630.json",
    "user_layer_decision": "docs/runs/v92_user_layer_decision_audit_20260630.json",
    "evaluator_falsification": "docs/runs/v70_evaluator_falsification_audit_20260630.json",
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


def audit_evidence_ledger(paths: dict[str, Path]) -> dict[str, Any]:
    artifacts = _artifact_manifest(paths)
    missing = [name for name, item in artifacts.items() if not item["exists"]]
    payloads = {name: load_json(path) for name, path in paths.items() if path.exists()}

    matrix = payloads.get("matrix", {})
    matrix_integrity = payloads.get("matrix_integrity", {})
    proof_audit = payloads.get("proof_audit", {})
    extraction = payloads.get("extraction_audit", {})
    layer = payloads.get("layer_audit", {})
    claim = payloads.get("claim_audit", {})
    current_claim = payloads.get("current_claim_boundary", {})
    goal = payloads.get("goal_status", {})
    blind = payloads.get("blind_review_consensus", {})
    real_user = payloads.get("real_user_pipeline", {})
    weights = payloads.get("weights_contribution", {})
    weights_benefit_boundary = payloads.get("weights_benefit_boundary", {})
    contribution_budget = payloads.get("contribution_budget", {})
    user_contribution = payloads.get("user_contribution", {})
    eval_surface = payloads.get("eval_surface_coverage", {})
    matrix_breadth = payloads.get("matrix_breadth", {})
    gdp_style = payloads.get("gdp_style_eval_cases", {})
    domain_layer_budget = payloads.get("domain_layer_budget", {})
    verified_flywheel_assets = payloads.get("verified_flywheel_assets", {})
    external_admission_contract = payloads.get("external_admission_contract", {})
    selection_integrity = payloads.get("selection_integrity", {})
    layer_metric_integrity = payloads.get("layer_metric_integrity", {})
    rubric_traceability = payloads.get("rubric_traceability", {})
    rubric_item_anchors = payloads.get("rubric_item_anchors", {})
    artifact_rubric_evidence = payloads.get("artifact_rubric_evidence", {})
    user_layer_decision = payloads.get("user_layer_decision", {})
    falsification = payloads.get("evaluator_falsification", {})
    split = payloads.get("split_contamination", {})
    cross_domain = payloads.get("cross_domain_negative_control", {})
    wrong_source = payloads.get("wrong_source_dependency", {})
    open_mutation = payloads.get("open_ended_source_mutation", {})
    wrong_generation = payloads.get("wrong_source_generation_probe", {})
    wrong_generation_expanded = payloads.get("wrong_source_generation_expanded", {})

    matrix_agg = matrix.get("aggregate", {})
    matrix_integrity_summary = matrix_integrity.get("summary", {})
    layer_agg = layer.get("aggregate", {})
    falsification_agg = falsification.get("aggregate", {})
    weights_matrix = weights.get("matrix", {})
    weights_benefit_boundary_summary = weights_benefit_boundary.get("contribution_boundary", {})
    contribution_budget_payload = contribution_budget.get("budget", {})
    contribution_whole_matrix = contribution_budget_payload.get("whole_matrix", {})
    contribution_weights = contribution_budget_payload.get("weights", {})
    user_summary = user_contribution.get("summary", {})
    eval_summary = eval_surface.get("summary", {})
    breadth_summary = matrix_breadth.get("summary", {})
    gdp_summary = gdp_style.get("summary", {})
    domain_layer_budget_summary = domain_layer_budget.get("summary", {})
    verified_flywheel_summary = verified_flywheel_assets.get("summary", {})
    external_admission_summary = external_admission_contract.get("summary", {})
    selection_summary = selection_integrity.get("summary", {})
    layer_metric_summary = layer_metric_integrity.get("summary", {})
    rubric_summary = rubric_traceability.get("summary", {})
    rubric_anchor_summary = rubric_item_anchors.get("summary", {})
    artifact_evidence_summary = artifact_rubric_evidence.get("summary", {})
    user_layer_summary = user_layer_decision.get("summary", {})
    split_agg = split.get("aggregate", {})
    cross_summary = cross_domain.get("summary", {})
    wrong_summary = wrong_source.get("summary", {})
    open_summary = open_mutation.get("summary", {})
    wrong_generation_summary = wrong_generation.get("summary", {})
    wrong_generation_expanded_summary = wrong_generation_expanded.get("summary", {})

    checks = [
        check(
            "all_artifacts_present",
            not missing,
            {"missing": missing, "artifact_count": len(artifacts)},
        ),
        check(
            "weak_base_and_material_lift",
            matrix_agg.get("base_mean") is not None
            and float(matrix_agg.get("base_mean")) <= 0.60
            and matrix_agg.get("user_selected_delta_vs_base") is not None
            and float(matrix_agg.get("user_selected_delta_vs_base")) >= 0.20
            and matrix_agg.get("user_selected_wins_vs_base") == matrix_agg.get("n_cases"),
            {
                "base_mean": matrix_agg.get("base_mean"),
                "delta": matrix_agg.get("user_selected_delta_vs_base"),
                "wins": matrix_agg.get("user_selected_wins_vs_base"),
                "cases": matrix_agg.get("n_cases"),
            },
        ),
        check(
            "production_clean_matrix",
            matrix_agg.get("production_clean_runs") == matrix_agg.get("n_runs")
            and matrix_agg.get("production_clean_cases") == matrix_agg.get("n_cases"),
            {
                "production_clean_runs": matrix_agg.get("production_clean_runs"),
                "runs": matrix_agg.get("n_runs"),
                "production_clean_cases": matrix_agg.get("production_clean_cases"),
                "cases": matrix_agg.get("n_cases"),
            },
        ),
        check(
            "matrix_integrity_passed",
            bool(matrix_integrity.get("passed"))
            and matrix_integrity_summary.get("runs") == matrix_agg.get("n_runs")
            and matrix_integrity_summary.get("cases") == matrix_agg.get("n_cases")
            and matrix_integrity_summary.get("aggregate_diff_count") == 0
            and matrix_integrity_summary.get("run_diff_count") == 0
            and not matrix_integrity_summary.get("input_issues")
            and not matrix_integrity_summary.get("proof_critical_issues"),
            {
                "matrix_integrity_status": matrix_integrity.get("status"),
                "matrix_integrity_summary": matrix_integrity_summary,
                "matrix_runs": matrix_agg.get("n_runs"),
                "matrix_cases": matrix_agg.get("n_cases"),
            },
            "The formal matrix must regenerate from raw records before its weak-base/material-lift claims can support the proof.",
        ),
        check(
            "core_proof_audit_passed",
            bool(proof_audit.get("passed")),
            {"status": proof_audit.get("status"), "passed": proof_audit.get("passed")},
        ),
        check(
            "layer_audit_matches_matrix",
            bool(layer.get("passed"))
            and layer_agg.get("n_runs") == matrix_agg.get("n_runs")
            and layer_agg.get("n_cases") == matrix_agg.get("n_cases")
            and layer_agg.get("selected_wins_vs_base") == matrix_agg.get("user_selected_wins_vs_base")
            and layer_agg.get("selected_clean_cases") == matrix_agg.get("production_clean_cases"),
            {
                "layer_status": layer.get("status"),
                "layer_runs": layer_agg.get("n_runs"),
                "matrix_runs": matrix_agg.get("n_runs"),
                "layer_cases": layer_agg.get("n_cases"),
                "matrix_cases": matrix_agg.get("n_cases"),
                "layer_selected_wins": layer_agg.get("selected_wins_vs_base"),
                "matrix_selected_wins": matrix_agg.get("user_selected_wins_vs_base"),
            },
        ),
        check(
            "selection_integrity_passed",
            bool(selection_integrity.get("passed"))
            and selection_summary.get("records") == matrix_agg.get("n_cases")
            and selection_summary.get("matrix_cases") == matrix_agg.get("n_cases")
            and not selection_summary.get("issue_counts"),
            {
                "selection_integrity_status": selection_integrity.get("status"),
                "selection_integrity_summary": selection_summary,
                "matrix_cases": matrix_agg.get("n_cases"),
            },
            "Selected lanes must resolve to generated candidate leaves; this prevents dangling, cyclic, or unapproved selection wrappers from satisfying the proof.",
        ),
        check(
            "layer_metric_integrity_passed",
            bool(layer_metric_integrity.get("passed"))
            and layer_metric_summary.get("runs") == matrix_agg.get("n_runs")
            and layer_metric_summary.get("cases") == matrix_agg.get("n_cases")
            and layer_metric_summary.get("aggregate_diff_count") == 0
            and layer_metric_summary.get("run_diff_count") == 0
            and not layer_metric_summary.get("denominator_issues")
            and all(
                (metric or {}).get("present_cases") == matrix_agg.get("n_cases")
                for metric in (layer_metric_summary.get("proof_critical_metrics") or {}).values()
            ),
            {
                "layer_metric_integrity_status": layer_metric_integrity.get("status"),
                "layer_metric_integrity_summary": layer_metric_summary,
                "matrix_runs": matrix_agg.get("n_runs"),
                "matrix_cases": matrix_agg.get("n_cases"),
            },
            "Layer-attribution metrics must be reproducible from raw records and use complete paired denominators.",
        ),
        check(
            "layer_attribution_present",
            layer_agg.get("layer_metrics", {}).get("source_rag_vs_base", {}).get("positive_cases", 0) >= 20
            and layer_agg.get("layer_metrics", {}).get("tools_vs_base", {}).get("positive_cases", 0) >= 20
            and layer_agg.get("layer_metrics", {}).get("selected_vs_full", {}).get("positive_cases", 0) > 0
            and layer_agg.get("runs_with_adapter_only") == layer_agg.get("n_runs")
            and layer_agg.get("runs_with_adapter_tools") == layer_agg.get("n_runs"),
            {
                "source_rag": layer_agg.get("layer_metrics", {}).get("source_rag_vs_base"),
                "tools": layer_agg.get("layer_metrics", {}).get("tools_vs_base"),
                "repair_selection": layer_agg.get("layer_metrics", {}).get("selected_vs_full"),
                "runs_with_adapter_only": layer_agg.get("runs_with_adapter_only"),
                "runs_with_adapter_tools": layer_agg.get("runs_with_adapter_tools"),
            },
        ),
        check(
            "weights_accounting_consistent",
            bool(weights.get("passed"))
            and weights.get("promotion_decision") == "do_not_globally_promote_lora"
            and weights_matrix.get("runs") == matrix_agg.get("n_runs")
            and weights_matrix.get("cases") == matrix_agg.get("n_cases")
            and weights_matrix.get("weights_promoted_runs") == matrix_agg.get("weights_promoted_runs"),
            {
                "weights_status": weights.get("status"),
                "promotion_decision": weights.get("promotion_decision"),
                "weights_matrix": weights_matrix,
                "matrix_weights_promoted_runs": matrix_agg.get("weights_promoted_runs"),
            },
        ),
        check(
            "weights_benefit_boundary_passed",
            weights_benefit_boundary.get("status") == "weights_benefit_boundary_verified"
            and weights_benefit_boundary.get("passed") is True
            and weights_benefit_boundary_summary.get("matrix_cases") == matrix_agg.get("n_cases")
            and weights_benefit_boundary_summary.get("shadow_adapter_measurement_cases") == matrix_agg.get("n_cases")
            and weights_benefit_boundary_summary.get("production_adapter_cases", 0) > 0
            and weights_benefit_boundary_summary.get("production_adapter_cases", 0)
            < weights_benefit_boundary_summary.get("shadow_adapter_measurement_cases", 0)
            and weights_benefit_boundary_summary.get("same_surface_adapter_wins")
            == weights_benefit_boundary_summary.get("production_adapter_cases")
            and weights_benefit_boundary_summary.get("weights_global_promotion") is False,
            {
                "status": weights_benefit_boundary.get("status"),
                "contribution_boundary": weights_benefit_boundary_summary,
                "forbidden_claims": weights_benefit_boundary.get("forbidden_claims", []),
            },
            "This records the current LoRA/weights benefit boundary: sparse same-surface production wins, broad shadow measurement, no global promotion.",
        ),
        check(
            "contribution_budget_passed",
            contribution_budget.get("status") == "contribution_budget_verified"
            and contribution_budget.get("passed") is True
            and contribution_budget_payload.get("budget_type") == "non_additive_layer_evidence_budget"
            and contribution_budget_payload.get("runs") == matrix_agg.get("n_runs")
            and contribution_budget_payload.get("cases") == matrix_agg.get("n_cases")
            and contribution_budget_payload.get("selected_delta_vs_base")
            == matrix_agg.get("user_selected_delta_vs_base")
            and contribution_whole_matrix.get("non_additive_ratio_sum") is not None
            and float(contribution_whole_matrix.get("non_additive_ratio_sum")) > 1.0
            and contribution_weights.get("production_adapter_cases")
            == weights_benefit_boundary_summary.get("production_adapter_cases")
            and contribution_weights.get("weights_global_promotion") is False,
            {
                "status": contribution_budget.get("status"),
                "budget": contribution_budget_payload,
                "user_readout": contribution_budget.get("user_readout", {}),
                "forbidden_claims": contribution_budget.get("forbidden_claims", []),
            },
            "This records the layer contribution budget as non-additive evidence, not a causal percentage split.",
        ),
        check(
            "user_contribution_view_passed",
            bool(user_contribution.get("passed"))
            and user_summary.get("cases") == matrix_agg.get("n_cases")
            and user_summary.get("runs") == matrix_agg.get("n_runs")
            and user_summary.get("source_rag_mean_delta") is not None
            and float(user_summary.get("source_rag_mean_delta")) >= 0.20
            and user_summary.get("tools_mean_delta") is not None
            and float(user_summary.get("tools_mean_delta")) >= 0.20
            and user_summary.get("repair_selection_mean_delta") is not None
            and float(user_summary.get("repair_selection_mean_delta")) > 0.05
            and user_summary.get("adapter_selected_mean_delta") is not None
            and float(user_summary.get("adapter_selected_mean_delta")) <= 0.05,
            {
                "status": user_contribution.get("status"),
                "summary": user_summary,
            },
            "This is a user-facing attribution readout over existing matrix/layer evidence, not a new model run.",
        ),
        check(
            "eval_surface_coverage_passed",
            bool(eval_surface.get("passed"))
            and eval_summary.get("runs") == matrix_agg.get("n_runs")
            and eval_summary.get("cases") == matrix_agg.get("n_cases")
            and eval_summary.get("selected_passed") == matrix_agg.get("n_cases")
            and eval_summary.get("min_selected_checks", 0) >= 8
            and eval_summary.get("rubric_surface_complete") == eval_summary.get("rubric_cases")
            and eval_summary.get("executable_cases", 0) >= 80
            and eval_summary.get("base_substantive_failures") == matrix_agg.get("n_cases"),
            {
                "status": eval_surface.get("status"),
                "summary": eval_summary,
            },
            "This verifies machine-validator surface coverage; it does not replace external human/domain review.",
        ),
        check(
            "matrix_breadth_passed",
            bool(matrix_breadth.get("passed"))
            and breadth_summary.get("runs") == matrix_agg.get("n_runs")
            and breadth_summary.get("cases") == matrix_agg.get("n_cases")
            and len(breadth_summary.get("families", [])) >= 6
            and len(breadth_summary.get("non_tool_families", [])) >= 5
            and {"docx", "pdf", "xlsx"}.issubset(set(breadth_summary.get("artifact_types", [])))
            and breadth_summary.get("executable_cases", 0) >= 80
            and breadth_summary.get("selected_passed") == matrix_agg.get("n_cases")
            and all(
                count == matrix_agg.get("n_runs")
                for count in breadth_summary.get("layer_counts", {}).values()
            ),
            {
                "status": matrix_breadth.get("status"),
                "summary": breadth_summary,
            },
            "This verifies local/synthetic matrix breadth; it does not replace external real-user domain breadth.",
        ),
        check(
            "gdp_style_eval_cases_passed",
            bool(gdp_style.get("passed"))
            and gdp_summary.get("non_tool_cases", 0) >= 24
            and gdp_summary.get("gdp_style_ready_cases") == gdp_summary.get("non_tool_cases")
            and len(gdp_summary.get("families", [])) >= 6
            and {"docx", "pdf", "xlsx"}.issubset(set(gdp_summary.get("artifact_types", [])))
            and gdp_summary.get("open_ended_cases", 0) >= 8
            and gdp_summary.get("executable_cases", 0) >= 16
            and float(gdp_summary.get("max_base_score", 1.0)) <= 0.60,
            {
                "status": gdp_style.get("status"),
                "summary": gdp_summary,
            },
            "This checks GDP-style structure of synthetic/local work samples; it does not replace external GDPval or real-user review.",
        ),
        check(
            "domain_layer_budget_passed",
            domain_layer_budget.get("status") == "domain_layer_budget_verified"
            and domain_layer_budget.get("passed") is True
            and domain_layer_budget_summary.get("domains") == len(gdp_summary.get("families", []))
            and domain_layer_budget_summary.get("cases") == gdp_summary.get("non_tool_cases")
            and domain_layer_budget_summary.get("min_selected_delta_vs_base") is not None
            and float(domain_layer_budget_summary.get("min_selected_delta_vs_base")) >= 0.20
            and domain_layer_budget_summary.get("min_source_rag_delta") is not None
            and float(domain_layer_budget_summary.get("min_source_rag_delta")) > 0
            and domain_layer_budget_summary.get("min_finishing_delta_vs_full") is not None
            and float(domain_layer_budget_summary.get("min_finishing_delta_vs_full")) > 0
            and domain_layer_budget_summary.get("tool_selected_domains", 0) >= 4
            and domain_layer_budget_summary.get("adapter_selected_cases", 0) <= 3,
            {
                "status": domain_layer_budget.get("status"),
                "summary": domain_layer_budget_summary,
                "domain_budgets": domain_layer_budget.get("domain_budgets", []),
                "forbidden_claims": domain_layer_budget.get("forbidden_claims", []),
            },
            "This records per-domain non-additive layer budgets for the GDP-style non-tool slice.",
        ),
        check(
            "verified_flywheel_assets_passed",
            verified_flywheel_assets.get("status") == "verified_flywheel_assets_verified"
            and verified_flywheel_assets.get("passed") is True
            and verified_flywheel_summary.get("verified_outcome_cases") == matrix_agg.get("n_cases")
            and verified_flywheel_summary.get("verified_asset_classes", 0) >= 7
            and verified_flywheel_summary.get("learning_asset_domains", 0) >= 7
            and verified_flywheel_summary.get("adapter_artifact_hash_count", 0) >= 3
            and verified_flywheel_summary.get("production_adapter_cases") == 3
            and verified_flywheel_summary.get("weights_global_promotion") is False
            and verified_flywheel_summary.get("external_requirements_satisfied") == 0
            and verified_flywheel_summary.get("external_requirements") == 3,
            {
                "status": verified_flywheel_assets.get("status"),
                "summary": verified_flywheel_summary,
                "forbidden_claims": verified_flywheel_assets.get("forbidden_claims", []),
            },
            "This records that verified experience is converted into reusable synthetic/local assets under gates; it is not external evidence.",
        ),
        check(
            "external_admission_contract_passed",
            external_admission_contract.get("status") == "external_admission_contract_verified"
            and external_admission_contract.get("passed") is True
            and external_admission_contract.get("goal_complete") is False
            and external_admission_summary.get("open_external_gates") == 3
            and set(external_admission_summary.get("required_return_groups") or [])
            == {
                "standard_blind_review",
                "user_loop_interaction_review",
                "real_user_same_pack_proof",
            }
            and external_admission_summary.get("receipt_missing_count") == 3
            and external_admission_summary.get("blocking_issue_count") == 0
            and external_admission_summary.get("goal_evidence_complete_candidate") is False
            and external_admission_summary.get("false_positive_required_checks_passed")
            == external_admission_summary.get("false_positive_required_checks"),
            {
                "status": external_admission_contract.get("status"),
                "summary": external_admission_summary,
                "allowed_claims": external_admission_contract.get("allowed_claims", []),
                "forbidden_claims": external_admission_contract.get("forbidden_claims", []),
            },
            "This records the returned-evidence acceptance contract; it is not returned external evidence.",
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
            "evaluator_falsification_matches_matrix",
            bool(falsification.get("passed"))
            and falsification_agg.get("runs") == matrix_agg.get("n_runs")
            and falsification_agg.get("cases") == matrix_agg.get("n_cases")
            and falsification_agg.get("caught_mutations") == falsification_agg.get("mutation_count")
            and falsification_agg.get("false_positive_mutations") == 0,
            {
                "falsification_status": falsification.get("status"),
                "falsification_aggregate": falsification_agg,
                "matrix_runs": matrix_agg.get("n_runs"),
                "matrix_cases": matrix_agg.get("n_cases"),
            },
        ),
        check(
            "extraction_provenance_passed",
            bool(extraction.get("passed")),
            {"status": extraction.get("status"), "summary": extraction.get("summary")},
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
            "cross_domain_negative_control_passed",
            bool(cross_domain.get("passed"))
            and cross_summary.get("source_cases", 0) >= 20
            and cross_summary.get("cross_domain_validations", 0) >= 300
            and cross_summary.get("wrong_domain_passes") == 0
            and float(cross_summary.get("max_wrong_domain_score", 1.0)) < 0.85,
            {
                "status": cross_domain.get("status"),
                "summary": cross_summary,
            },
            "This checks validator specificity over existing selected outputs; it is not a full wrong-source generation run.",
        ),
        check(
            "wrong_source_dependency_passed",
            bool(wrong_source.get("passed"))
            and wrong_summary.get("decision_tasks", 0) >= 8
            and wrong_summary.get("correct_source_passes") == wrong_summary.get("decision_tasks")
            and wrong_summary.get("wrong_source_controls", 0) >= 16
            and wrong_summary.get("wrong_source_validation_passes") == 0,
            {
                "status": wrong_source.get("status"),
                "summary": wrong_summary,
            },
            "This covers current machine-checkable extracted-decision domains, not every open-ended artifact domain.",
        ),
        check(
            "open_ended_source_mutation_passed",
            bool(open_mutation.get("passed"))
            and open_summary.get("cases", 0) >= 10
            and open_summary.get("clean_passes") == open_summary.get("cases")
            and open_summary.get("mutated_passes") == 0
            and open_summary.get("source_fact_or_citation_failures") == open_summary.get("cases"),
            {
                "status": open_mutation.get("status"),
                "summary": open_summary,
            },
            "This is a mutation-based wrong-source/fact/citation control, not a fresh wrong-source generation run.",
        ),
        check(
            "wrong_source_generation_probe_passed",
            bool(wrong_generation.get("passed"))
            and wrong_generation_summary.get("cases", 0) >= 3
            and wrong_generation_summary.get("strict_passes") == 0
            and wrong_generation_summary.get("artifact_passes") == wrong_generation_summary.get("cases")
            and wrong_generation_summary.get("source_failure_detected") == wrong_generation_summary.get("cases"),
            {
                "status": wrong_generation.get("status"),
                "summary": wrong_generation_summary,
            },
            "This is a small actual-generation wrong-source probe, not a full-domain wrong-source generation proof.",
        ),
        check(
            "wrong_source_generation_expanded_passed",
            bool(wrong_generation_expanded.get("passed"))
            and wrong_generation_expanded_summary.get("cases", 0) >= 12
            and wrong_generation_expanded_summary.get("strict_passes") == 0
            and wrong_generation_expanded_summary.get("artifact_passes")
            == wrong_generation_expanded_summary.get("cases")
            and wrong_generation_expanded_summary.get("source_failure_detected")
            == wrong_generation_expanded_summary.get("cases"),
            {
                "status": wrong_generation_expanded.get("status"),
                "summary": wrong_generation_expanded_summary,
            },
            "This is an expanded local wrong-source generation control, not real-user evidence or human review.",
        ),
        check(
            "claim_boundary_and_goal_status_agree",
            bool(claim.get("passed"))
            and goal.get("goal_complete") is False
            and sorted(goal.get("open_requirements", []))
            == ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"],
            {
                "claim_status": claim.get("status"),
                "goal_status": goal.get("status"),
                "goal_complete": goal.get("goal_complete"),
                "open_requirements": goal.get("open_requirements", []),
                "forbidden_claims": claim.get("forbidden_claims", []),
            },
        ),
        check(
            "current_claim_boundary_and_docs_safe",
            current_claim.get("status") == "current_claim_boundary_verified"
            and current_claim.get("passed") is True
            and current_claim.get("goal_complete") is False
            and current_claim.get("core_synthetic_objective_complete") is True
            and current_claim.get("external_admission_complete") is False
            and sorted(current_claim.get("remaining_open_requirements", []))
            == [
                "blind_human_or_domain_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
            {
                "status": current_claim.get("status"),
                "passed": current_claim.get("passed"),
                "goal_complete": current_claim.get("goal_complete"),
                "core_synthetic_objective_complete": current_claim.get("core_synthetic_objective_complete"),
                "external_admission_complete": current_claim.get("external_admission_complete"),
                "remaining_open_requirements": current_claim.get("remaining_open_requirements", []),
                "forbidden_claims": current_claim.get("forbidden_claims", []),
            },
            "This guards the current paper/top-level docs; it does not add external evidence.",
        ),
        check(
            "external_validity_gates_still_open",
            blind.get("goal_requirement_satisfied") is False
            and real_user.get("goal_complete") is False
            and real_user.get("status") != "real_user_external_validity_complete",
            {
                "blind_review_status": blind.get("status"),
                "blind_goal_requirement_satisfied": blind.get("goal_requirement_satisfied"),
                "real_user_pipeline_status": real_user.get("status"),
                "real_user_goal_complete": real_user.get("goal_complete"),
                "real_user_child_statuses": real_user.get("child_statuses", {}),
            },
            "The ledger intentionally keeps the full goal open until real/anonymized material and blind human/expert review pass.",
        ),
    ]

    ledger_passed = all(item["passed"] for item in checks)
    core_complete = all(
        item["passed"]
        for item in checks
        if item["name"] not in {"external_validity_gates_still_open"}
    )
    goal_complete = False
    return {
        "status": "evidence_ledger_verified_external_validity_open" if ledger_passed else "evidence_ledger_failed",
        "passed": ledger_passed,
        "goal_complete": goal_complete,
        "core_synthetic_proof_complete": core_complete,
        "artifacts": artifacts,
        "checks": checks,
        "open_requirements": [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_expert_review",
        ],
        "current_safe_claim": (
            "The synthetic/local proof chain is internally consistent: weak base, material factory lift, "
            "matrix integrity, layer attribution, layer metric integrity, selection integrity, weights accounting, weights benefit boundary, evaluator falsification, split screening, "
            "cross-domain negative controls, wrong-source dependency controls, open-ended source mutations, "
            "actual wrong-source generation probes, user-facing contribution accounting, per-domain layer budgets, "
            "verified flywheel assets, external admission-contract discipline, eval-surface coverage, rubric traceability, rubric item anchors, matrix breadth, and GDP-style eval-case structure are verified. "
            "The current paper and top-level docs are claim-boundary checked against V211/V226/V227/V230/V231/V232/V233/V234. "
            "Selected artifact files visibly carry rubric evidence, and the user-facing layer-decision story is verified. "
            "External validity remains open."
        ),
        "current_forbidden_claims": [
            "The current proof is an official GDPval leaderboard result.",
            "The full learning-factory goal is complete.",
            "External proof/admission is complete.",
            "The proof uses real/anonymized user material.",
            "The proof has completed blind human/domain-expert review.",
            "The user-loop interaction review has been completed and admitted.",
            "LoRA/weights are globally promoted.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Learning Factory Evidence Ledger Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Core synthetic proof complete: `{payload['core_synthetic_proof_complete']}`",
        f"- Current safe claim: {payload['current_safe_claim']}",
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

    lines.extend(["", "## Open Requirements", ""])
    for requirement in payload["open_requirements"]:
        lines.append(f"- `{requirement}`")

    lines.extend(["", "## Artifact Manifest", ""])
    for name, item in payload["artifacts"].items():
        lines.append(f"- `{name}`: `{item['path']}` sha256 `{item['sha256']}`")

    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["current_forbidden_claims"]:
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
    paths = {
        name: Path(getattr(args, name))
        for name in DEFAULTS
    }
    payload = audit_evidence_ledger(paths)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
