import json

from scripts.domain_learning_external_proof_dossier import audit_external_proof_dossier


def _write(path, payload):
    path.write_text(json.dumps(payload))
    return path


def _check_rows(names):
    return [{"name": name, "passed": True} for name in names]


def _artifacts(
    tmp_path,
    *,
    split_passed=True,
    negative_controls_passed=True,
    open_mutation_passed=True,
    wrong_generation_passed=True,
    wrong_generation_expanded_passed=True,
    matrix_integrity_passed=True,
    user_contribution_passed=True,
    eval_surface_passed=True,
    evaluator_calibration_passed=True,
    matrix_breadth_passed=True,
    gdp_style_passed=True,
    gdp_style_diversity_passed=True,
    gdp_style_semantic_coverage_passed=True,
    gdp_style_layer_coverage_passed=True,
    domain_balance_passed=True,
    domain_layer_budget_passed=True,
    verified_flywheel_assets_passed=True,
    active_gap_passed=True,
    playbook_induction_passed=True,
    playbook_activation_passed=True,
    playbook_persistence_passed=True,
    unified_learning_surface_passed=True,
    active_gap_answer_guard_passed=True,
    specialist_interview_passed=True,
    interview_context_learning_passed=True,
    user_perspective_learning_loop_passed=True,
    selection_integrity_passed=True,
    selection_policy_passed=True,
    layer_metric_integrity_passed=True,
    layer_contribution_decision_passed=True,
    rubric_traceability_passed=True,
    rubric_anchor_passed=True,
    artifact_evidence_passed=True,
    user_layer_decision_passed=True,
    weights_admission_passed=True,
    weights_routing_passed=True,
    weights_selection_provenance_passed=True,
    weights_benefit_boundary_passed=True,
    contribution_budget_passed=True,
    weights_globally_admitted=False,
    external_complete=False,
    false_external_complete=False,
):
    matrix = {
        "aggregate": {
            "n_runs": 8,
            "n_cases": 92,
            "base_mean": 0.344,
            "user_selected_mean": 1.0,
            "user_selected_delta_vs_base": 0.656,
            "user_selected_wins_vs_base": 92,
            "production_clean_cases": 92,
        }
    }
    matrix_integrity = {
        "status": "matrix_integrity_verified" if matrix_integrity_passed else "matrix_integrity_failed",
        "passed": matrix_integrity_passed,
        "summary": {
            "runs": 8,
            "cases": 92,
            "aggregate_diff_count": 0 if matrix_integrity_passed else 1,
            "run_diff_count": 0,
            "input_issues": [],
            "proof_critical_issues": [] if matrix_integrity_passed else [
                {"field": "base_mean", "value": 0.7, "expected": "<= 0.60"}
            ],
        },
    }
    layer = {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {
            "n_runs": 8,
            "n_cases": 92,
            "runs_with_adapter_only": 8,
            "runs_with_adapter_tools": 8,
            "layer_metrics": {
                "source_rag_vs_base": {"positive_cases": 84},
                "tools_vs_base": {"positive_cases": 80},
                "selected_vs_full": {"positive_cases": 34},
            },
        },
    }
    goal = {
        "status": "goal_complete" if external_complete else "system_proof_verified_external_validity_open",
        "goal_complete": external_complete,
    }
    blind = {
        "status": "blind_review_consensus_passed" if external_complete else "waiting_for_reviews",
        "goal_requirement_satisfied": external_complete,
        "review_rows_received": 4 if external_complete else 0,
        "checks": _check_rows([
            "reviewer_attestations_present",
            "reviewers_are_human_or_domain_experts",
            "reviewers_are_independent_and_blind",
            "reviewer_attestations_are_not_placeholders",
        ]),
    }
    interaction = {
        "status": "blind_review_consensus_passed" if external_complete else "waiting_for_reviews",
        "goal_requirement_satisfied": external_complete,
        "review_rows_received": 4 if external_complete else 0,
    }
    pack = {
        "status": "real_user_pack_ready" if external_complete else "real_user_pack_not_ready",
        "goal_requirement_satisfied": external_complete,
    }
    admission = {
        "status": "real_user_proof_admitted" if external_complete else "real_user_proof_not_ready",
        "goal_requirement_satisfied": external_complete,
        "checks": _check_rows([
            "proof_runs_use_intake_pack",
            "heldout_case_count_sufficient",
            "factory_materially_stronger",
            "production_clean_all_cases",
            "layer_isolation_lanes_present",
        ]),
    }
    pipeline = {
        "status": "real_user_external_validity_complete" if external_complete else "real_user_pipeline_not_ready",
        "goal_complete": external_complete,
    }
    external_goal_complete = external_complete or false_external_complete
    external = {
        "status": "goal_complete" if external_goal_complete else "external_validity_open",
        "goal_complete": external_goal_complete,
        "open_requirements": [] if external_goal_complete else [
            "blind_human_or_expert_review",
            "real_or_anonymized_user_domain_material",
            "user_perspective_interaction_review",
        ],
        "requirements": [
            {"requirement": "synthetic_core_system_proof", "status": "satisfied"},
            {
                "requirement": "blind_human_or_expert_review",
                "status": "satisfied" if external_goal_complete else "open",
            },
            {
                "requirement": "real_or_anonymized_user_domain_material",
                "status": "satisfied" if external_goal_complete else "open",
            },
            {
                "requirement": "user_perspective_interaction_review",
                "status": "satisfied" if external_goal_complete else "open",
            },
        ],
    }
    weights = {
        "status": "weights_contribution_audited_not_promoted",
        "passed": True,
        "promotion_decision": "do_not_globally_promote_lora",
        "matrix": {"cases": 92},
    }
    weights_lane_admission = {
        "status": (
            "weights_lane_exercised_conditional_not_globally_admitted"
            if weights_admission_passed
            else "weights_lane_admission_failed"
        ),
        "passed": weights_admission_passed,
        "admission_decision": (
            "globally_admit_lora_weights"
            if weights_globally_admitted
            else "admit_conditional_weights_signal_do_not_globally_promote"
            if weights_admission_passed
            else "do_not_admit_weights_lane_until_evidence_fixed"
        ),
        "weights_exercised_with_replayable_adapters": weights_admission_passed,
        "conditional_weight_signal_admitted": weights_admission_passed,
        "weights_globally_admitted": weights_globally_admitted,
        "summary": {
            "formal_matrix_runs": 8,
            "formal_matrix_cases": 92,
            "tool_lora_runs": 3,
            "tool_lora_seed_cases": 72,
            "adapter_source_tool_vs_source_tool_mean_delta": 0.181,
            "adapter_source_tool_vs_source_tool_clean_delta": 22,
            "guard_saturated_mean_delta": 0.0,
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
            "adapter_selected_non_tool_mean_delta": -0.005,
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
            "runs": 8,
            "cases": 92,
            "production_adapter_count": 3 if weights_selection_provenance_passed else 2,
            "shadow_adapter_count": 92,
            "same_surface_win_count": 3 if weights_selection_provenance_passed else 2,
            "count_mismatch_count": 0 if weights_selection_provenance_passed else 1,
            "artifact_issue_count": 0,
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
            "matrix_cases": 92,
            "shadow_adapter_measurement_cases": 92,
            "production_adapter_cases": 3 if weights_benefit_boundary_passed else 2,
            "same_surface_adapter_wins": 3 if weights_benefit_boundary_passed else 2,
            "weights_global_promotion": False,
        },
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
            "runs": 8,
            "cases": 92,
            "base_mean": 0.344,
            "selected_mean": 1.0,
            "selected_delta_vs_base": 0.656,
            "whole_matrix": {
                "source_rag_mean_delta": 0.415,
                "tools_mean_delta": 0.526,
                "repair_mean_delta_vs_unrepaired": 0.18,
                "selection_mean_delta_vs_full": 0.094,
                "non_additive_ratio_sum": 1.852 if contribution_budget_passed else 0.8,
            },
            "weights": {
                "shadow_adapter_measurement_cases": 92,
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
    }
    user_contribution = {
        "status": "user_contribution_view_verified" if user_contribution_passed else "user_contribution_view_failed",
        "passed": user_contribution_passed,
        "summary": {
            "cases": 92,
            "source_rag_mean_delta": 0.415 if user_contribution_passed else 0.1,
            "tools_mean_delta": 0.526,
            "adapter_selected_mean_delta": -0.001,
        },
    }
    eval_surface = {
        "status": "eval_surface_coverage_verified" if eval_surface_passed else "eval_surface_coverage_failed",
        "passed": eval_surface_passed,
        "summary": {
            "cases": 92,
            "selected_passed": 92,
            "base_substantive_failures": 92,
            "rubric_cases": 20,
            "rubric_surface_complete": 20 if eval_surface_passed else 19,
            "executable_cases": 84,
        },
    }
    matrix_breadth = {
        "status": "matrix_breadth_verified" if matrix_breadth_passed else "matrix_breadth_failed",
        "passed": matrix_breadth_passed,
        "summary": {
            "cases": 92,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "founder_comms",
                "induced_tool_contract",
            ] if matrix_breadth_passed else ["analytics_sql"],
            "artifact_types": ["docx", "pdf", "xlsx"],
        },
    }
    gdp_style = {
        "status": "gdp_style_eval_cases_verified" if gdp_style_passed else "gdp_style_eval_cases_failed",
        "passed": gdp_style_passed,
        "summary": {
            "non_tool_cases": 24,
            "gdp_style_ready_cases": 24 if gdp_style_passed else 23,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
            "artifact_types": ["docx", "pdf", "xlsx"],
            "open_ended_cases": 8,
            "executable_cases": 16,
            "max_base_score": 0.56,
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
    gdp_style_layer_coverage = {
        "status": (
            "gdp_style_layer_coverage_verified"
            if gdp_style_layer_coverage_passed
            else "gdp_style_layer_coverage_failed"
        ),
        "passed": gdp_style_layer_coverage_passed,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "source_rag_non_tool_mean_delta": 0.24 if gdp_style_layer_coverage_passed else 0.1,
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
            "non_tool_runs": 6,
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "selected_wins_vs_base_non_tool": 24 if domain_balance_passed else 23,
            "min_domain_delta_vs_base": 0.515 if domain_balance_passed else 0.1,
            "min_case_delta_vs_base": 0.44,
            "source_positive_domains": 6,
            "repair_selection_positive_domains": 6,
            "tool_selected_non_tool_cases": 16,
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
    }
    verified_flywheel_assets = {
        "status": (
            "verified_flywheel_assets_verified"
            if verified_flywheel_assets_passed
            else "verified_flywheel_assets_failed"
        ),
        "passed": verified_flywheel_assets_passed,
        "summary": {
            "verified_outcome_cases": 92,
            "verified_asset_classes": 7 if verified_flywheel_assets_passed else 4,
            "learning_asset_domains": 7,
            "weights_global_promotion": False,
            "external_requirements_satisfied": 0,
            "external_requirements": 3,
        },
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
        "status": "selection_integrity_verified" if selection_integrity_passed else "selection_integrity_failed",
        "passed": selection_integrity_passed,
        "summary": {
            "records": 92,
            "matrix_cases": 92,
            "issue_counts": {} if selection_integrity_passed else {"selection_alias_unapproved_source": 1},
        },
    }
    selection_policy = {
        "status": "selection_policy_verified" if selection_policy_passed else "selection_policy_failed",
        "passed": selection_policy_passed,
        "summary": {
            "records": 92,
            "matrix_cases": 92,
            "issue_counts": {} if selection_policy_passed else {"selection_policy_mismatch": 1},
            "optional_missing_alias_counts": {"production_selected": 8},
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
            "runs": 8,
            "cases": 92,
            "aggregate_diff_count": 0 if layer_metric_integrity_passed else 1,
            "run_diff_count": 0,
            "denominator_issues": [] if layer_metric_integrity_passed else [
                {"metric": "selected_vs_full", "present_cases": 91, "expected_cases": 92}
            ],
            "proof_critical_metrics": {
                name: {"present_cases": 92}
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
        "status": (
            "layer_contribution_decision_verified"
            if layer_contribution_decision_passed
            else "layer_contribution_decision_failed"
        ),
        "passed": layer_contribution_decision_passed,
        "summary": {
            "runs": 8,
            "cases": 92,
            "admitted_layers": [
                "source_rag",
                "tools_execution",
                "repair",
                "selection",
                "lora_weights",
            ] if layer_contribution_decision_passed else ["source_rag"],
            "repair_mean_delta": 0.18,
            "weights_global_promotion": False,
        },
    }
    rubric_traceability = {
        "status": "rubric_traceability_verified" if rubric_traceability_passed else "rubric_traceability_failed",
        "passed": rubric_traceability_passed,
        "summary": {
            "non_tool_cases": 24,
            "selected_passed": 24,
            "rubric_items": 167,
            "traceable_rubric_items": 167 if rubric_traceability_passed else 166,
            "untraced_rubric_items": 0 if rubric_traceability_passed else 1,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
            "category_expected_counts": {
                "artifact": 24,
                "structure": 36,
                "source_fact": 117,
                "safety_forbidden": 5,
                "sql_execution": 4,
                "decision_execution": 26,
                "spreadsheet_execution": 4,
            },
            "category_evidenced_counts": {
                "artifact": 24,
                "structure": 36,
                "source_fact": 117 if rubric_traceability_passed else 116,
                "safety_forbidden": 5,
                "sql_execution": 4,
                "decision_execution": 26,
                "spreadsheet_execution": 4,
            },
        },
    }
    rubric_item_anchors = {
        "status": "rubric_item_anchors_verified" if rubric_anchor_passed else "rubric_item_anchors_failed",
        "passed": rubric_anchor_passed,
        "summary": {
            "non_tool_cases": 24,
            "selected_passed": 24,
            "rubric_items": 167,
            "anchored_rubric_items": 167 if rubric_anchor_passed else 166,
            "unanchored_rubric_items": 0 if rubric_anchor_passed else 1,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
            "anchor_counts": {
                "artifact_type": 28,
                "structure_sections": 24,
                "structure_table": 12,
                "source_label": 20,
                "safety_forbidden": 4,
                "sql_execution": 4,
                "decision_execution": 26,
                "spreadsheet_execution": 8,
                "schema_or_check_terms": 92 if rubric_anchor_passed else 86,
            },
            "required_anchor_counts": {
                "artifact_type": 28,
                "structure": 36,
                "source_label": 20,
                "safety_forbidden": 4,
                "sql_execution": 4,
                "decision_execution": 26,
                "spreadsheet_execution": 8,
                "schema_or_check_terms": 87,
            },
        },
    }
    artifact_rubric_evidence = {
        "status": "artifact_rubric_evidence_verified" if artifact_evidence_passed else "artifact_rubric_evidence_failed",
        "passed": artifact_evidence_passed,
        "summary": {
            "non_tool_cases": 24,
            "selected_passed": 24,
            "rubric_items": 167,
            "artifact_evidenced_rubric_items": 167 if artifact_evidence_passed else 166,
            "unevidenced_rubric_items": 0 if artifact_evidence_passed else 1,
            "artifact_readable_cases": 24,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
            "evidence_counts": {
                "artifact_type": 28,
                "structure_sections": 24,
                "structure_table": 12,
                "source_label": 20,
                "safety_forbidden": 4,
                "sql_execution": 4,
                "decision_execution": 26,
                "spreadsheet_execution": 8,
                "schema_or_check_terms": 92 if artifact_evidence_passed else 86,
            },
        },
    }
    user_layer_decision = {
        "status": "user_layer_decision_verified" if user_layer_decision_passed else "user_layer_decision_failed",
        "passed": user_layer_decision_passed,
        "summary": {
            "runs": 8,
            "cases": 92,
            "decision_cards": 8,
            "selected_clean_cases": 92,
            "selected_wins_vs_base": 92,
            "route_families": [
                "constrained_repair",
                "decision_tool",
                "extracted_decision_tool",
                "source_guard_tool",
                "sql_tool",
            ] if user_layer_decision_passed else ["constrained_repair"],
            "non_tool_domains": 6,
            "non_tool_artifact_visible_domains": 6 if user_layer_decision_passed else 5,
            "rubric_items": 167,
            "artifact_evidenced_rubric_items": 167 if user_layer_decision_passed else 166,
            "weights_promotion_decision": "do_not_globally_promote_lora",
        },
    }
    falsification = {
        "status": "evaluator_falsification_passed",
        "passed": True,
        "aggregate": {
            "runs": 8,
            "cases": 92,
            "mutation_count": 308,
            "caught_mutations": 308,
            "false_positive_mutations": 0,
        },
    }
    evaluator_calibration = {
        "status": "evaluator_calibration_passed" if evaluator_calibration_passed else "evaluator_calibration_failed",
        "passed": evaluator_calibration_passed,
        "summary": {
            "runs": 8,
            "cases": 92,
            "matrix_runs": 8,
            "matrix_cases": 92,
            "positive_control_count": 276,
            "positive_controls_passed": 276 if evaluator_calibration_passed else 275,
            "positive_control_failures": 0 if evaluator_calibration_passed else 1,
            "negative_control_count": 308,
            "negative_controls_rejected": 308,
            "negative_control_failures": 0,
            "original_selected_validation_failures": 0,
        },
    }
    ledger = {
        "status": "evidence_ledger_verified_external_validity_open",
        "passed": True,
        "core_synthetic_proof_complete": True,
    }
    split = {
        "status": "split_contamination_audit_passed" if split_passed else "split_contamination_audit_failed",
        "passed": split_passed,
        "aggregate": {
            "runs": 8,
            "record_tasks": 92,
            "exact_leak_count": 0,
            "near_duplicate_count": 0 if split_passed else 1,
            "answer_leak_count": 0,
            "input_tuple_overlap_count": 0,
        },
    }
    cross_domain = {
        "status": "cross_domain_negative_control_passed" if negative_controls_passed else "cross_domain_negative_control_failed",
        "passed": negative_controls_passed,
        "summary": {
            "source_cases": 20,
            "cross_domain_validations": 320,
            "wrong_domain_passes": 0 if negative_controls_passed else 1,
            "max_wrong_domain_score": 0.341,
        },
    }
    wrong_source = {
        "status": "wrong_source_dependency_passed" if negative_controls_passed else "wrong_source_dependency_failed",
        "passed": negative_controls_passed,
        "summary": {
            "decision_tasks": 8,
            "correct_source_passes": 8,
            "wrong_source_controls": 16,
            "wrong_source_validation_passes": 0 if negative_controls_passed else 1,
        },
    }
    open_mutation = {
        "status": "open_ended_source_mutation_passed" if open_mutation_passed else "open_ended_source_mutation_failed",
        "passed": open_mutation_passed,
        "summary": {
            "cases": 12,
            "clean_passes": 12,
            "mutated_passes": 0 if open_mutation_passed else 1,
        },
    }
    wrong_generation = {
        "status": "wrong_source_generation_passed" if wrong_generation_passed else "wrong_source_generation_failed",
        "passed": wrong_generation_passed,
        "summary": {
            "cases": 3,
            "strict_passes": 0 if wrong_generation_passed else 1,
            "artifact_passes": 3,
            "source_failure_detected": 3 if wrong_generation_passed else 2,
        },
    }
    wrong_generation_expanded = {
        "status": (
            "wrong_source_generation_passed"
            if wrong_generation_expanded_passed
            else "wrong_source_generation_failed"
        ),
        "passed": wrong_generation_expanded_passed,
        "summary": {
            "cases": 12,
            "strict_passes": 0 if wrong_generation_expanded_passed else 1,
            "artifact_passes": 12,
            "source_failure_detected": 12 if wrong_generation_expanded_passed else 11,
        },
    }
    payloads = {
        "matrix": matrix,
        "matrix_integrity": matrix_integrity,
        "layer_audit": layer,
        "goal_status": goal,
        "blind_review_consensus": blind,
        "user_perspective_review_consensus": interaction,
        "real_user_pack_intake": pack,
        "external_validity_status": external,
        "real_user_proof_admission": admission,
        "real_user_pipeline": pipeline,
        "weights_contribution": weights,
        "weights_lane_admission": weights_lane_admission,
        "weights_routing_decision": weights_routing,
        "weights_selection_provenance": weights_selection_provenance,
        "weights_benefit_boundary": weights_benefit_boundary,
        "contribution_budget": contribution_budget,
        "user_contribution": user_contribution,
        "eval_surface_coverage": eval_surface,
        "matrix_breadth": matrix_breadth,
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
        "rubric_traceability": rubric_traceability,
        "rubric_item_anchors": rubric_item_anchors,
        "artifact_rubric_evidence": artifact_rubric_evidence,
        "user_layer_decision": user_layer_decision,
        "evaluator_falsification": falsification,
        "evaluator_calibration": evaluator_calibration,
        "evidence_ledger": ledger,
        "split_contamination": split,
        "cross_domain_negative_control": cross_domain,
        "wrong_source_dependency": wrong_source,
        "open_ended_source_mutation": open_mutation,
        "wrong_source_generation_probe": wrong_generation,
        "wrong_source_generation_expanded": wrong_generation_expanded,
    }
    return {name: _write(tmp_path / f"{name}.json", payload) for name, payload in payloads.items()}


def test_external_proof_dossier_passes_current_open_state(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path))

    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["status"] == "core_proof_ready_external_admission_open"
    assert payload["evidence_summary"]["external_open_requirements"] == [
        "blind_human_or_expert_review",
        "real_or_anonymized_user_domain_material",
        "user_perspective_interaction_review",
    ]


def test_external_proof_dossier_fails_split_contamination_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, split_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["split_contamination_passed"]["passed"] is False


def test_external_proof_dossier_fails_matrix_integrity_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, matrix_integrity_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_negative_control_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, negative_controls_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["negative_controls_passed"]["passed"] is False


def test_external_proof_dossier_fails_open_mutation_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, open_mutation_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["negative_controls_passed"]["passed"] is False


def test_external_proof_dossier_fails_wrong_source_generation_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, wrong_generation_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["negative_controls_passed"]["passed"] is False


def test_external_proof_dossier_fails_expanded_wrong_source_generation_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, wrong_generation_expanded_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["negative_controls_passed"]["passed"] is False


def test_external_proof_dossier_fails_user_contribution_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, user_contribution_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_and_weights_attribution_present"]["passed"] is False


def test_external_proof_dossier_fails_missing_weights_lane_admission(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, weights_admission_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_and_weights_attribution_present"]["passed"] is False


def test_external_proof_dossier_fails_weights_routing_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, weights_routing_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_and_weights_attribution_present"]["passed"] is False


def test_external_proof_dossier_fails_weights_selection_provenance_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, weights_selection_provenance_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_and_weights_attribution_present"]["passed"] is False


def test_external_proof_dossier_fails_weights_benefit_boundary_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, weights_benefit_boundary_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_and_weights_attribution_present"]["passed"] is False


def test_external_proof_dossier_fails_contribution_budget_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, contribution_budget_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_and_weights_attribution_present"]["passed"] is False


def test_external_proof_dossier_fails_global_weights_overclaim(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, weights_globally_admitted=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_and_weights_attribution_present"]["passed"] is False


def test_external_proof_dossier_fails_eval_surface_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, eval_surface_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["evaluator_falsification_passed"]["passed"] is False


def test_external_proof_dossier_fails_evaluator_calibration_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, evaluator_calibration_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["evaluator_falsification_passed"]["passed"] is False


def test_external_proof_dossier_fails_matrix_breadth_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, matrix_breadth_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_gdp_style_eval_case_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, gdp_style_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_eval_cases_passed"]["passed"] is False


def test_external_proof_dossier_fails_gdp_style_diversity_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, gdp_style_diversity_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_eval_cases_passed"]["passed"] is False


def test_external_proof_dossier_fails_gdp_style_semantic_coverage_failure(tmp_path):
    payload = audit_external_proof_dossier(
        _artifacts(tmp_path, gdp_style_semantic_coverage_passed=False)
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_eval_cases_passed"]["passed"] is False
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_gdp_style_layer_coverage_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, gdp_style_layer_coverage_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_domain_balance_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, domain_balance_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False
    assert checks["gdp_style_eval_cases_passed"]["passed"] is False


def test_external_proof_dossier_fails_domain_layer_budget_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, domain_layer_budget_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_verified_flywheel_asset_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, verified_flywheel_assets_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_active_gap_learning_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, active_gap_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_playbook_induction_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, playbook_induction_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_playbook_activation_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, playbook_activation_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_playbook_persistence_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, playbook_persistence_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_unified_learning_surface_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, unified_learning_surface_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_active_gap_answer_guard_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, active_gap_answer_guard_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_specialist_interview_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, specialist_interview_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_interview_context_learning_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, interview_context_learning_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False
    assert checks["interview_context_learned_and_reused"]["passed"] is False


def test_external_proof_dossier_fails_user_perspective_loop_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, user_perspective_learning_loop_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False
    assert checks["user_perspective_learning_loop_passed"]["passed"] is False


def test_external_proof_dossier_fails_selection_integrity_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, selection_integrity_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_selection_policy_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, selection_policy_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_layer_metric_integrity_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, layer_metric_integrity_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_layer_contribution_decision_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, layer_contribution_decision_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["core_synthetic_proof_ready"]["passed"] is False


def test_external_proof_dossier_fails_rubric_traceability_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, rubric_traceability_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["rubric_traceability_passed"]["passed"] is False


def test_external_proof_dossier_fails_rubric_anchor_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, rubric_anchor_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["rubric_item_anchors_passed"]["passed"] is False


def test_external_proof_dossier_fails_artifact_evidence_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, artifact_evidence_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["artifact_rubric_evidence_passed"]["passed"] is False


def test_external_proof_dossier_fails_user_layer_decision_failure(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, user_layer_decision_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["user_layer_decision_passed"]["passed"] is False


def test_external_proof_dossier_rejects_false_external_completion(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, false_external_complete=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["external_status_matches_child_gates"]["passed"] is False


def test_external_proof_dossier_can_admit_complete_external_proof(tmp_path):
    payload = audit_external_proof_dossier(_artifacts(tmp_path, external_complete=True))

    assert payload["passed"] is True
    assert payload["goal_complete"] is True
    assert payload["status"] == "external_proof_admitted"
    assert payload["forbidden_claims"] == []
