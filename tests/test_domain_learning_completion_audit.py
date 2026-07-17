import json

from scripts.domain_learning_completion_audit import audit_completion


def _write(path, payload):
    path.write_text(json.dumps(payload))
    return path


def _metric(*, present=4, positive=4, negative=0, mean=0.3):
    return {
        "present_cases": present,
        "positive_cases": positive,
        "negative_cases": negative,
        "zeroish_cases": max(present - positive - negative, 0),
        "mean_delta": mean,
    }


def _paths(
    tmp_path,
    *,
    tools_positive=True,
    weights_passed=True,
    weights_routing_passed=True,
    weights_selection_provenance_passed=True,
    weights_benefit_boundary_passed=True,
    contribution_budget_passed=True,
    matrix_integrity_passed=True,
    selection_passed=True,
    selection_policy_passed=True,
    repair_positive=True,
    playbook_induction_passed=True,
    playbook_activation_passed=True,
    playbook_persistence_passed=True,
    unified_learning_surface_passed=True,
    active_gap_answer_guard_passed=True,
    specialist_interview_passed=True,
    interview_context_learning_passed=True,
    user_perspective_learning_loop_passed=True,
    layer_metric_integrity_passed=True,
    active_gap_passed=True,
    external_return_false_positive_passed=True,
    eval_surface_passed=True,
    evaluator_calibration_passed=True,
    gdp_style_diversity_passed=True,
    gdp_style_semantic_coverage_passed=True,
    domain_balance_passed=True,
    domain_layer_budget_passed=True,
    verified_flywheel_assets_passed=True,
    external_complete=False,
    weights_adapter_hashes_present=True,
    weights_adapter_min_model_bytes=1_500_000,
):
    matrix = {
        "aggregate": {
            "n_runs": 2,
            "n_cases": 4,
            "base_mean": 0.35,
            "user_selected_mean": 0.95,
            "user_selected_delta_vs_base": 0.60,
            "user_selected_wins_vs_base": 4,
            "production_clean_runs": 2,
            "production_clean_cases": 4,
            "weights_promoted_runs": 0,
        }
    }
    matrix_integrity = {
        "status": "matrix_integrity_verified" if matrix_integrity_passed else "matrix_integrity_failed",
        "passed": matrix_integrity_passed,
        "summary": {
            "runs": 2,
            "cases": 4,
            "aggregate_diff_count": 0 if matrix_integrity_passed else 1,
            "run_diff_count": 0,
            "input_issues": [],
            "proof_critical_issues": [] if matrix_integrity_passed else [
                {"field": "user_selected_wins_vs_base", "value": 3, "expected": 4}
            ],
        },
    }
    layer = {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {
            "n_runs": 2,
            "n_cases": 4,
            "tool_selected_cases": 2,
            "repair_candidate_cases": 4,
            "repair_or_selection_selected_cases": 4,
            "repair_sources": {"full_constrained_repaired": 4},
            "layer_metrics": {
                "source_rag_vs_base": _metric(mean=0.3),
                "tools_vs_base": _metric(positive=4 if tools_positive else 0, negative=4 if not tools_positive else 0, mean=0.4 if tools_positive else -0.2),
                "repair_vs_full": _metric(
                    positive=2 if repair_positive else 0,
                    negative=0 if repair_positive else 2,
                    mean=0.2 if repair_positive else -0.1,
                ),
                "selected_vs_full": _metric(positive=2, negative=0, mean=0.1),
                "adapter_only_vs_base": _metric(positive=2, negative=1, mean=0.1),
                "adapter_tools_vs_tools": _metric(positive=0, negative=0, mean=0.0),
                "adapter_selected_vs_selected": _metric(positive=0, negative=0, mean=0.0),
            },
        },
    }
    weights = {
        "status": "weights_contribution_audited_not_promoted" if weights_passed else "weights_contribution_audit_failed",
        "passed": weights_passed,
        "promotion_decision": "do_not_globally_promote_lora" if weights_passed else "globally_promote_lora",
    }
    weights_admission = {
        "status": (
            "weights_lane_exercised_conditional_not_globally_admitted"
            if weights_passed
            else "weights_lane_admission_failed"
        ),
        "passed": weights_passed,
        "admission_decision": (
            "admit_conditional_weights_signal_do_not_globally_promote"
            if weights_passed
            else "do_not_admit_weights_lane_until_evidence_fixed"
        ),
        "weights_exercised_with_replayable_adapters": weights_passed,
        "conditional_weight_signal_admitted": weights_passed,
        "weights_globally_admitted": False,
        "summary": {
            "adapter_artifact_hash_count": 1 if weights_adapter_hashes_present else 0,
            "adapter_artifact_identity_sha256": ["a" * 64] if weights_adapter_hashes_present else [],
            "adapter_artifact_min_model_bytes": (
                weights_adapter_min_model_bytes if weights_adapter_hashes_present else 0
            ),
            "required_min_adapter_model_bytes": 1_000_000,
        },
    }
    weights_routing = {
        "status": "weights_routing_decision_verified" if weights_routing_passed else "weights_routing_decision_failed",
        "passed": weights_routing_passed,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "selected_adapter_cases_non_tool": 3,
            "selected_adapter_positive_cases": 3 if weights_routing_passed else 2,
            "adapter_only_non_tool_mean_delta": -0.008,
            "adapter_only_tool_contract_mean_delta": 0.151,
            "weights_global_promotion": False,
            "routing_decision": "use_weights_selectively_when_same_surface_adapter_leaf_wins",
        },
    }
    weights_selection_provenance = {
        "status": (
            "weights_selection_provenance_verified"
            if weights_selection_provenance_passed
            else "weights_selection_provenance_failed"
        ),
        "passed": weights_selection_provenance_passed,
        "summary": {
            "runs": 2,
            "cases": 4,
            "production_adapter_count": 3 if weights_selection_provenance_passed else 2,
            "shadow_adapter_count": 4,
            "same_surface_win_count": 3 if weights_selection_provenance_passed else 2,
            "count_mismatch_count": 0 if weights_selection_provenance_passed else 1,
            "artifact_issue_count": 0,
            "adapter_artifact_hash_count": 1 if weights_adapter_hashes_present else 0,
            "adapter_artifact_identity_sha256": ["a" * 64] if weights_adapter_hashes_present else [],
            "adapter_artifact_min_model_bytes": (
                weights_adapter_min_model_bytes if weights_adapter_hashes_present else 0
            ),
            "required_min_adapter_model_bytes": 1_000_000,
            "weights_global_promotion": False,
        },
    }
    weights_benefit_boundary = {
        "status": (
            "weights_benefit_boundary_verified"
            if weights_benefit_boundary_passed
            else "weights_benefit_boundary_failed"
        ),
        "passed": weights_benefit_boundary_passed,
        "contribution_boundary": {
            "matrix_cases": 4,
            "shadow_adapter_measurement_cases": 4,
            "production_adapter_cases": 3 if weights_benefit_boundary_passed else 2,
            "same_surface_adapter_wins": 3 if weights_benefit_boundary_passed else 2,
            "adapter_only_tool_contract_mean_delta": 0.151,
            "adapter_only_non_tool_mean_delta": -0.008,
            "weights_global_promotion": False,
        },
        "allowed_claims": ["selective weights routing"],
        "forbidden_claims": ["LoRA/weights are globally promoted."],
    }
    contribution_budget = {
        "status": (
            "contribution_budget_verified"
            if contribution_budget_passed
            else "contribution_budget_failed"
        ),
        "passed": contribution_budget_passed,
        "budget": {
            "budget_type": "non_additive_layer_evidence_budget",
            "runs": 2,
            "cases": 4,
            "base_mean": 0.35,
            "selected_mean": 0.95,
            "selected_delta_vs_base": 0.60,
            "whole_matrix": {
                "source_rag_mean_delta": 0.3,
                "source_rag_ratio_vs_selected_delta": 0.5,
                "tools_mean_delta": 0.4,
                "tools_ratio_vs_selected_delta": 0.667,
                "repair_mean_delta_vs_unrepaired": 0.2,
                "repair_ratio_vs_selected_delta": 0.333,
                "selection_mean_delta_vs_full": 0.1,
                "selection_ratio_vs_selected_delta": 0.167,
                "non_additive_ratio_sum": 1.667 if contribution_budget_passed else 0.5,
            },
            "weights": {
                "shadow_adapter_measurement_cases": 4,
                "production_adapter_cases": 3,
                "production_case_fraction": 0.0312,
                "same_surface_adapter_wins": 3,
                "weights_global_promotion": False,
            },
        },
        "user_readout": {
            "primary_lift_story": "system_learning_not_one_magic_layer",
            "large_measured_levers": ["source_rag", "tools_execution"],
            "finishing_levers": ["repair", "selection"],
            "conditional_sparse_lever": "lora_weights",
        },
        "allowed_claims": ["The contribution budget is non-additive."],
        "forbidden_claims": ["The layer ratios add up to 100 percent."],
    }
    gdp_style = {
        "status": "gdp_style_eval_cases_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "gdp_style_ready_cases": 24,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
        },
    }
    gdp_style_diversity = {
        "status": "gdp_style_diversity_verified" if gdp_style_diversity_passed else "gdp_style_diversity_failed",
        "passed": gdp_style_diversity_passed,
        "summary": {
            "non_tool_cases": 24,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
            "family_counts": {
                "analytics_sql": 4,
                "architecture_design": 4,
                "benefits_policy": 4,
                "field_ops_ocr": 4,
                "finance_reconciliation": 4,
                "founder_comms": 4,
            },
            "artifact_signatures": ["docx", "docx+xlsx", "pdf"],
            "duplicate_task_id_groups": 0,
            "duplicate_title_groups": 0,
            "duplicate_prompt_groups": 0,
            "duplicate_rubric_groups": 0,
            "high_similarity_pairs": 0 if gdp_style_diversity_passed else 1,
        },
    }
    gdp_style_semantic_coverage = {
        "status": (
            "gdp_style_semantic_coverage_verified"
            if gdp_style_semantic_coverage_passed
            else "gdp_style_semantic_coverage_failed"
        ),
        "passed": gdp_style_semantic_coverage_passed,
        "summary": {
            "non_tool_cases": 24,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
            "specific_intent_count": 24 if gdp_style_semantic_coverage_passed else 23,
            "family_specific_intent_counts": {
                "analytics_sql": 4,
                "architecture_design": 4,
                "benefits_policy": 4,
                "field_ops_ocr": 4,
                "finance_reconciliation": 4,
                "founder_comms": 4 if gdp_style_semantic_coverage_passed else 3,
            },
            "workflow_intent_count": 7,
            "reasoning_mode_count": 11,
            "artifact_role_count": 7,
            "unclassified_cases": 0 if gdp_style_semantic_coverage_passed else 1,
            "duplicate_semantic_signature_groups": 0,
        },
    }
    eval_surface = {
        "status": "eval_surface_coverage_verified" if eval_surface_passed else "eval_surface_coverage_failed",
        "passed": eval_surface_passed,
        "summary": {
            "runs": 2,
            "cases": 4,
            "matrix_runs": 2,
            "matrix_cases": 4,
            "selected_passed": 4 if eval_surface_passed else 3,
            "min_selected_checks": 8 if eval_surface_passed else 4,
            "mean_selected_checks": 12.5 if eval_surface_passed else 6.0,
            "rubric_cases": 4,
            "rubric_surface_complete": 4 if eval_surface_passed else 3,
            "executable_cases": 4,
            "base_substantive_failures": 4 if eval_surface_passed else 3,
        },
    }
    evaluator_calibration = {
        "status": "evaluator_calibration_passed" if evaluator_calibration_passed else "evaluator_calibration_failed",
        "passed": evaluator_calibration_passed,
        "summary": {
            "runs": 2,
            "cases": 4,
            "matrix_runs": 2,
            "matrix_cases": 4,
            "positive_control_count": 12,
            "positive_controls_passed": 12 if evaluator_calibration_passed else 11,
            "positive_control_failures": 0 if evaluator_calibration_passed else 1,
            "negative_control_count": 16,
            "negative_controls_rejected": 16,
            "negative_control_failures": 0,
            "original_selected_validation_failures": 0,
        },
    }
    gdp_style_layer_coverage = {
        "status": "gdp_style_layer_coverage_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "source_rag_non_tool_mean_delta": 0.24,
            "non_tool_tool_selected_cases": 16,
            "repair_non_tool_mean_delta": 0.12,
            "repair_selection_non_tool_mean_delta": 0.29,
            "adapter_only_tool_contract_mean_delta": 0.15,
            "weights_global_promotion": False,
        },
    }
    domain_balance = {
        "status": "domain_balance_verified" if domain_balance_passed else "domain_balance_failed",
        "passed": domain_balance_passed,
        "summary": {
            "matrix_runs": 2,
            "matrix_cases": 4,
            "non_tool_runs": 6,
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "selected_wins_vs_base_non_tool": 24 if domain_balance_passed else 23,
            "selected_passes_non_tool": 24,
            "min_domain_delta_vs_base": 0.515 if domain_balance_passed else 0.1,
            "min_case_delta_vs_base": 0.44,
            "max_domain_base_mean": 0.485,
            "min_domain_selected_mean": 1.0,
            "source_positive_domains": 6,
            "repair_selection_positive_domains": 6,
            "tool_selected_non_tool_domains": 4,
            "tool_selected_non_tool_cases": 16,
            "non_tool_route_families": [
                "constrained_repair",
                "decision_tool",
                "extracted_decision_tool",
                "sql_tool",
            ],
            "adapter_selected_non_tool_domains": 2,
            "adapter_selected_non_tool_cases": 3,
            "weights_global_promotion": False,
        },
    }
    domain_layer_budget = {
        "status": "domain_layer_budget_verified" if domain_layer_budget_passed else "domain_layer_budget_failed",
        "passed": domain_layer_budget_passed,
        "summary": {
            "domains": 6,
            "cases": 24,
            "min_selected_delta_vs_base": 0.515 if domain_layer_budget_passed else 0.1,
            "min_source_rag_delta": 0.131,
            "min_finishing_delta_vs_full": 0.209,
            "tool_selected_domains": 4,
            "tool_selected_cases": 16,
            "adapter_selected_domains": 2,
            "adapter_selected_cases": 3,
        },
        "domain_budgets": [],
        "allowed_claims": ["Per-domain non-additive layer budgets are verified."],
        "forbidden_claims": ["LoRA/weights drove every GDP-style domain."],
    }
    verified_flywheel_assets = {
        "status": (
            "verified_flywheel_assets_verified"
            if verified_flywheel_assets_passed
            else "verified_flywheel_assets_failed"
        ),
        "passed": verified_flywheel_assets_passed,
        "summary": {
            "verified_outcome_cases": 4,
            "verified_asset_classes": 7 if verified_flywheel_assets_passed else 4,
            "learning_asset_domains": 7,
            "playbook_domains": 6,
            "learned_context_domains": 7,
            "user_perspective_domains": 7,
            "adapter_artifact_hash_count": 3,
            "production_adapter_cases": 3,
            "weights_global_promotion": False,
            "external_requirements_satisfied": 0,
            "external_requirements": 3,
        },
        "allowed_claims": ["Verified outcomes are transformed into reusable learning-factory assets."],
        "forbidden_claims": ["The full learning-factory goal is externally complete."],
    }
    active_gap = {
        "status": "active_gap_learning_verified" if active_gap_passed else "active_gap_learning_failed",
        "passed": active_gap_passed,
        "summary": {
            "cases": 8,
            "underspecified_cases": 6,
            "sufficient_context_cases": 2,
            "domains": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "computer_recommendation",
                "field_ops_ocr",
                "finance_reconciliation",
            ],
            "base_mean": 0.3,
            "learned_mean": 1.0 if active_gap_passed else 0.7,
            "delta_vs_base": 0.7 if active_gap_passed else 0.4,
            "ask_cases_correct": 6 if active_gap_passed else 5,
            "sufficient_context_correct": 2,
            "weights_claimed": False,
        },
    }
    playbook_induction = {
        "status": "playbook_induction_verified" if playbook_induction_passed else "playbook_induction_failed",
        "passed": playbook_induction_passed,
        "summary": {
            "domain_count": 6,
            "cases": 12,
            "underspecified_cases": 6,
            "sufficient_context_cases": 6,
            "min_induced_slots": 10 if playbook_induction_passed else 2,
            "learned_mean": 1.0 if playbook_induction_passed else 0.7,
            "delta_vs_base": 0.633 if playbook_induction_passed else 0.3,
            "ask_cases_correct": 6 if playbook_induction_passed else 4,
            "sufficient_context_correct": 6,
            "min_heldout_alignment": 0.87 if playbook_induction_passed else 0.2,
            "heldout_used_for_induction": False,
            "weights_claimed": False,
        },
    }
    playbook_activation = {
        "status": "playbook_activation_verified" if playbook_activation_passed else "playbook_activation_failed",
        "passed": playbook_activation_passed,
        "summary": {
            "domain_count": 6,
            "registered_playbooks": 6 if playbook_activation_passed else 0,
            "underspecified_correct": 6 if playbook_activation_passed else 3,
            "sufficient_context_correct": 6 if playbook_activation_passed else 4,
            "min_induced_slots": 10 if playbook_activation_passed else 2,
            "weights_claimed": False,
        },
    }
    playbook_persistence = {
        "status": (
            "playbook_persistence_verified"
            if playbook_persistence_passed
            else "playbook_persistence_failed"
        ),
        "passed": playbook_persistence_passed,
        "summary": {
            "domain_count": 6,
            "persisted_before_restart": 6 if playbook_persistence_passed else 0,
            "persisted_after_restart": 6 if playbook_persistence_passed else 0,
            "loaded_after_restart": 6 if playbook_persistence_passed else 0,
            "underspecified_correct_after_restart": 6 if playbook_persistence_passed else 3,
            "sufficient_context_correct_after_restart": 6 if playbook_persistence_passed else 4,
            "min_induced_slots": 10 if playbook_persistence_passed else 2,
            "weights_claimed": False,
        },
    }
    unified_learning_surface = {
        "status": (
            "unified_learning_surface_verified"
            if unified_learning_surface_passed
            else "unified_learning_surface_failed"
        ),
        "passed": unified_learning_surface_passed,
        "summary": {
            "domain_count": 6,
            "learn_content_route_correct": 6 if unified_learning_surface_passed else 3,
            "underspecified_correct": 6 if unified_learning_surface_passed else 3,
            "sufficient_context_correct": 6 if unified_learning_surface_passed else 4,
            "min_induced_slots": 10 if unified_learning_surface_passed else 2,
            "weights_claimed": False,
        },
    }
    active_gap_answer_guard = {
        "status": (
            "active_gap_answer_guard_verified"
            if active_gap_answer_guard_passed
            else "active_gap_answer_guard_failed"
        ),
        "passed": active_gap_answer_guard_passed,
        "summary": {
            "domain_count": 6,
            "learn_content_route_correct": 6 if active_gap_answer_guard_passed else 3,
            "ask_first_correct": 6 if active_gap_answer_guard_passed else 3,
            "answer_after_context_correct": 6 if active_gap_answer_guard_passed else 4,
            "source_grounded_correct": 6 if active_gap_answer_guard_passed else 4,
            "weights_claimed": False,
        },
    }
    specialist_interview = {
        "status": (
            "specialist_interview_verified"
            if specialist_interview_passed
            else "specialist_interview_failed"
        ),
        "passed": specialist_interview_passed,
        "summary": {
            "domain_count": 7,
            "learn_content_route_correct": 7 if specialist_interview_passed else 4,
            "first_interview_correct": 7 if specialist_interview_passed else 4,
            "generic_retrieval_baseline_rejected": 7 if specialist_interview_passed else 3,
            "answer_after_context_correct": 7 if specialist_interview_passed else 5,
            "reuse_interview_correct": 7 if specialist_interview_passed else 3,
            "computer_recommendation_cases": 1,
            "computer_expected_term_hits": 6 if specialist_interview_passed else 2,
            "weights_claimed": False,
        },
    }
    interview_context_learning = {
        "status": (
            "interview_context_learning_verified"
            if interview_context_learning_passed
            else "interview_context_learning_failed"
        ),
        "passed": interview_context_learning_passed,
        "summary": {
            "domain_count": 7,
            "learn_content_route_correct": 7 if interview_context_learning_passed else 4,
            "first_ask_correct": 7 if interview_context_learning_passed else 4,
            "context_learning_correct": 7 if interview_context_learning_passed else 3,
            "answer_from_learned_context_correct": 7 if interview_context_learning_passed else 3,
            "persisted_context_answer_correct_after_restart": 7 if interview_context_learning_passed else 2,
            "generic_reask_after_context": 0 if interview_context_learning_passed else 3,
            "computer_context_cases": 1,
            "weights_claimed": False,
        },
    }
    user_perspective_learning_loop = {
        "status": (
            "user_perspective_learning_loop_verified"
            if user_perspective_learning_loop_passed
            else "user_perspective_learning_loop_failed"
        ),
        "passed": user_perspective_learning_loop_passed,
        "summary": {
            "domain_count": 7,
            "learn_content_route_correct": 7 if user_perspective_learning_loop_passed else 5,
            "first_learning_plan_correct": 7 if user_perspective_learning_loop_passed else 4,
            "first_answer_asks_before_answering": 7 if user_perspective_learning_loop_passed else 5,
            "context_learning_correct": 7 if user_perspective_learning_loop_passed else 5,
            "later_learning_plan_answerable_from_context": 7 if user_perspective_learning_loop_passed else 3,
            "later_answer_from_context_correct": 7 if user_perspective_learning_loop_passed else 3,
            "tool_required_domains_correct": 3 if user_perspective_learning_loop_passed else 2,
            "tool_required_domain_count": 3,
            "source_only_shortcut_blocked": 7 if user_perspective_learning_loop_passed else 3,
            "weights_not_globally_promoted": 7,
            "weights_claimed": False,
        },
    }
    selection_integrity = {
        "status": "selection_integrity_verified" if selection_passed else "selection_integrity_failed",
        "passed": selection_passed,
        "summary": {
            "records": 4,
            "matrix_cases": 4,
            "issue_counts": {} if selection_passed else {"dangling_selection_reference": 1},
        },
    }
    selection_policy = {
        "status": "selection_policy_verified" if selection_policy_passed else "selection_policy_failed",
        "passed": selection_policy_passed,
        "summary": {
            "records": 4,
            "matrix_cases": 4,
            "issue_counts": {} if selection_policy_passed else {"selection_policy_mismatch": 1},
            "optional_missing_alias_counts": {"production_selected": 1},
        },
    }
    layer_metric_integrity = {
        "status": (
            "layer_metric_integrity_verified"
            if layer_metric_integrity_passed
            else "layer_metric_integrity_failed"
        ),
        "passed": layer_metric_integrity_passed,
        "summary": {
            "runs": 2,
            "cases": 4,
            "aggregate_diff_count": 0 if layer_metric_integrity_passed else 1,
            "run_diff_count": 0,
            "denominator_issues": [] if layer_metric_integrity_passed else [
                {"metric": "tools_vs_base", "present_cases": 3, "expected_cases": 4}
            ],
            "proof_critical_metrics": {
                name: {"present_cases": 4}
                for name in [
                    "source_rag_vs_base",
                    "tools_vs_base",
                    "adapter_only_vs_base",
                    "adapter_tools_vs_tools",
                    "repair_vs_full",
                    "selected_vs_base",
                    "selected_vs_full",
                    "adapter_selected_vs_selected",
                ]
            },
        },
    }
    layer_contribution_decision = {
        "status": "layer_contribution_decision_verified",
        "passed": True,
        "summary": {
            "runs": 2,
            "cases": 4,
            "admitted_layers": [
                "source_rag",
                "tools_execution",
                "repair",
                "selection",
                "lora_weights",
            ],
            "source_rag_mean_delta": 0.3,
            "tools_mean_delta": 0.4,
            "repair_mean_delta": 0.2,
            "repair_selection_mean_delta": 0.1,
            "adapter_only_mean_delta": 0.1,
            "adapter_selected_mean_delta": 0.0,
            "weights_global_promotion": False,
        },
    }
    artifact = {
        "status": "artifact_rubric_evidence_verified",
        "passed": True,
        "summary": {
            "rubric_items": 167,
            "artifact_evidenced_rubric_items": 167,
            "unevidenced_rubric_items": 0,
        },
    }
    user_layer = {
        "status": "user_layer_decision_verified",
        "passed": True,
        "summary": {
            "decision_cards": 2,
            "selected_clean_cases": 4,
            "selected_wins_vs_base": 4,
            "route_families": [
                "constrained_repair",
                "decision_tool",
                "extracted_decision_tool",
                "source_guard_tool",
                "sql_tool",
            ],
        },
    }
    ledger_checks = [
        "evaluator_falsification_matches_matrix",
        "split_contamination_passed",
        "cross_domain_negative_control_passed",
        "wrong_source_dependency_passed",
        "open_ended_source_mutation_passed",
        "wrong_source_generation_expanded_passed",
    ]
    ledger = {
        "status": "evidence_ledger_verified_external_validity_open",
        "passed": True,
        "checks": [{"name": name, "passed": True} for name in ledger_checks],
    }
    return_false_positive_check_names = [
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
    ]
    return_false_positive = {
        "status": (
            "external_return_false_positive_audit_passed"
            if external_return_false_positive_passed
            else "external_return_false_positive_audit_failed"
        ),
        "passed": external_return_false_positive_passed,
        "goal_complete": False,
        "fixture_only": True,
        "checks": [
            {
                "name": name,
                "passed": external_return_false_positive_passed
                or name != "bare_review_notes_do_not_admit",
            }
            for name in return_false_positive_check_names
        ],
    }
    open_requirements = [] if external_complete else [
        "blind_human_or_expert_review",
        "real_or_anonymized_user_domain_material",
    ]
    dossier = {
        "status": "external_proof_admitted" if external_complete else "core_proof_ready_external_admission_open",
        "passed": True,
        "external_complete": external_complete,
        "evidence_summary": {
            "lead_model": "google/gemma-4-E4B-it",
            "external_open_requirements": open_requirements,
        },
    }
    kit = {
        "status": "external_evidence_collection_ready",
        "passed": True,
        "handoff_summary": {"pipeline_status": "real_user_pipeline_not_ready"},
    }
    payloads = {
        "matrix": matrix,
        "matrix_integrity": matrix_integrity,
        "layer_audit": layer,
        "weights_contribution": weights,
        "weights_lane_admission": weights_admission,
        "weights_routing_decision": weights_routing,
        "weights_selection_provenance": weights_selection_provenance,
        "weights_benefit_boundary": weights_benefit_boundary,
        "contribution_budget": contribution_budget,
        "eval_surface_coverage": eval_surface,
        "evaluator_calibration": evaluator_calibration,
        "gdp_style_eval_cases": gdp_style,
        "gdp_style_diversity": gdp_style_diversity,
        "gdp_style_semantic_coverage": gdp_style_semantic_coverage,
        "gdp_style_layer_coverage": gdp_style_layer_coverage,
        "domain_balance": domain_balance,
        "domain_layer_budget": domain_layer_budget,
        "verified_flywheel_assets": verified_flywheel_assets,
        "active_gap_learning": active_gap,
        "playbook_induction": playbook_induction,
        "playbook_activation": playbook_activation,
        "playbook_persistence": playbook_persistence,
        "unified_learning_surface": unified_learning_surface,
        "active_gap_answer_guard": active_gap_answer_guard,
        "specialist_interview": specialist_interview,
        "interview_context_learning": interview_context_learning,
        "user_perspective_learning_loop": user_perspective_learning_loop,
        "selection_integrity": selection_integrity,
        "selection_policy": selection_policy,
        "layer_metric_integrity": layer_metric_integrity,
        "layer_contribution_decision": layer_contribution_decision,
        "artifact_rubric_evidence": artifact,
        "user_layer_decision": user_layer,
        "evidence_ledger": ledger,
        "external_proof_dossier": dossier,
        "external_evidence_kit": kit,
        "external_return_false_positive_audit": return_false_positive,
    }
    return {
        name: _write(tmp_path / f"{name}.json", payload)
        for name, payload in payloads.items()
    }


def test_completion_audit_verifies_core_but_keeps_external_open(tmp_path):
    payload = audit_completion(_paths(tmp_path))

    assert payload["passed"] is True
    assert payload["core_synthetic_objective_complete"] is True
    assert payload["external_admission_complete"] is False
    assert payload["goal_complete"] is False
    assert payload["status"] == "core_synthetic_objective_verified_external_open"
    assert payload["summary"]["core_requirements_satisfied"] == payload["summary"]["core_requirements"]


def test_completion_audit_can_mark_goal_complete_when_external_admitted(tmp_path):
    payload = audit_completion(_paths(tmp_path, external_complete=True))

    assert payload["passed"] is True
    assert payload["core_synthetic_objective_complete"] is True
    assert payload["external_admission_complete"] is True
    assert payload["goal_complete"] is True
    assert payload["status"] == "learning_factory_goal_complete"


def test_completion_audit_fails_core_when_tools_not_isolated(tmp_path):
    payload = audit_completion(_paths(tmp_path, tools_positive=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["tools_execution_benefit_isolated"]["passed"] is False


def test_completion_audit_fails_core_when_weights_overpromoted(tmp_path):
    payload = audit_completion(_paths(tmp_path, weights_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["lora_weights_exercised_and_gated"]["passed"] is False


def test_completion_audit_fails_core_when_weights_routing_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, weights_routing_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_routing_decision_audited"]["passed"] is False


def test_completion_audit_fails_core_when_weights_selection_provenance_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, weights_selection_provenance_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_selection_provenance_audited"]["passed"] is False


def test_completion_audit_fails_core_when_weights_benefit_boundary_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, weights_benefit_boundary_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_benefit_boundary_audited"]["passed"] is False


def test_completion_audit_fails_core_when_contribution_budget_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, contribution_budget_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["contribution_budget_audited"]["passed"] is False


def test_completion_audit_fails_core_when_selection_integrity_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, selection_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["bounded_selection_policy_not_oracle"]["passed"] is False


def test_completion_audit_fails_core_when_repair_signal_regresses(tmp_path):
    payload = audit_completion(_paths(tmp_path, repair_positive=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["repair_benefit_isolated"]["passed"] is False


def test_completion_audit_fails_core_when_selection_policy_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, selection_policy_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["bounded_selection_policy_not_oracle"]["passed"] is False


def test_completion_audit_fails_core_when_layer_metric_integrity_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, layer_metric_integrity_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_rag_benefit_isolated"]["passed"] is False
    assert checks["tools_execution_benefit_isolated"]["passed"] is False


def test_completion_audit_fails_core_when_matrix_integrity_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, matrix_integrity_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["material_factory_lift_vs_base"]["passed"] is False
    assert checks["selected_outputs_production_clean"]["passed"] is False


def test_completion_audit_fails_core_when_eval_surface_regresses(tmp_path):
    payload = audit_completion(_paths(tmp_path, eval_surface_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["deliberately_weak_local_base_model"]["passed"] is False
    assert checks["material_factory_lift_vs_base"]["passed"] is False


def test_completion_audit_fails_core_when_evaluator_calibration_regresses(tmp_path):
    payload = audit_completion(_paths(tmp_path, evaluator_calibration_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["evaluator_calibration_controls"]["passed"] is False


def test_completion_audit_fails_core_when_gdp_style_diversity_regresses(tmp_path):
    payload = audit_completion(_paths(tmp_path, gdp_style_diversity_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_case_diversity_not_template_clone"]["passed"] is False


def test_completion_audit_fails_core_when_gdp_style_semantic_coverage_regresses(tmp_path):
    payload = audit_completion(_paths(tmp_path, gdp_style_semantic_coverage_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_semantic_intent_coverage"]["passed"] is False


def test_completion_audit_fails_core_when_domain_balance_regresses(tmp_path):
    payload = audit_completion(_paths(tmp_path, domain_balance_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["per_domain_balance_no_aggregate_masking"]["passed"] is False


def test_completion_audit_fails_core_when_domain_layer_budget_regresses(tmp_path):
    payload = audit_completion(_paths(tmp_path, domain_layer_budget_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["domain_layer_budget_audited"]["passed"] is False


def test_completion_audit_fails_core_when_verified_flywheel_assets_regress(tmp_path):
    payload = audit_completion(_paths(tmp_path, verified_flywheel_assets_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["verified_flywheel_asset_chain"]["passed"] is False


def test_completion_audit_fails_core_when_return_false_positive_audit_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, external_return_false_positive_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["false_positive_and_leakage_controls"]["passed"] is False
    assert (
        checks["false_positive_and_leakage_controls"]["evidence"]
        ["external_return_false_positive"]["checks"]
        ["bare_review_notes_do_not_admit"]
        is False
    )


def test_completion_audit_fails_core_when_weights_adapter_hashes_missing(tmp_path):
    payload = audit_completion(_paths(tmp_path, weights_adapter_hashes_present=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["lora_weights_exercised_and_gated"]["passed"] is False
    assert checks["weights_selection_provenance_audited"]["passed"] is False


def test_completion_audit_fails_core_when_weights_adapter_artifacts_are_tiny(tmp_path):
    payload = audit_completion(_paths(tmp_path, weights_adapter_min_model_bytes=7))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["lora_weights_exercised_and_gated"]["passed"] is False
    assert checks["weights_selection_provenance_audited"]["passed"] is False


def test_completion_audit_fails_core_when_active_gap_learning_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, active_gap_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["active_gap_self_learning_behavior"]["passed"] is False


def test_completion_audit_fails_core_when_playbook_induction_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, playbook_induction_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["domain_playbook_induction_from_material"]["passed"] is False


def test_completion_audit_fails_core_when_playbook_activation_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, playbook_activation_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["learned_playbooks_activated_in_product_path"]["passed"] is False


def test_completion_audit_fails_core_when_playbook_persistence_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, playbook_persistence_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["learned_playbooks_persist_across_restart"]["passed"] is False


def test_completion_audit_fails_core_when_unified_learning_surface_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, unified_learning_surface_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["active_gap_learning_available_through_unified_learn_surface"]["passed"] is False


def test_completion_audit_fails_core_when_active_gap_answer_guard_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, active_gap_answer_guard_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["active_gap_guarded_answer_path"]["passed"] is False


def test_completion_audit_fails_core_when_specialist_interview_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, specialist_interview_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["specialist_interview_loop_learned_and_reused"]["passed"] is False


def test_completion_audit_fails_core_when_interview_context_learning_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, interview_context_learning_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["interview_context_learned_and_reused"]["passed"] is False


def test_completion_audit_fails_core_when_user_perspective_loop_fails(tmp_path):
    payload = audit_completion(_paths(tmp_path, user_perspective_learning_loop_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_objective_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["user_perspective_learning_loop"]["passed"] is False
