import json

import scripts.domain_learning_external_evidence_intake as intake_mod
from scripts.domain_learning_external_evidence_intake import run_intake


def _write(path, payload):
    path.write_text(json.dumps(payload))
    return path


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def _answer_key(path):
    payload = {
        "items": [
            {"item_id": "architect::case1", "labels": {"A": "factory", "B": "base"}},
            {"item_id": "architect::case2", "labels": {"A": "base", "B": "factory"}},
            {"item_id": "founder::case3", "labels": {"A": "factory", "B": "base"}},
            {"item_id": "founder::case4", "labels": {"A": "base", "B": "factory"}},
        ]
    }
    return _write(path, payload)


def _factory_choice(labels):
    return next(side for side, label in labels.items() if label == "factory")


def _review_results(path, answer_key, reviewer_ids=None):
    reviewer_ids = reviewer_ids or ["reviewer_1", "reviewer_2"]
    rows = []
    for reviewer_id in reviewer_ids:
        for item in answer_key["items"]:
            rows.append({
                "reviewer_id": reviewer_id,
                "item_id": item["item_id"],
                "choice": _factory_choice(item["labels"]),
                "confidence": 4,
                "notes": f"Factory response is stronger for {item['item_id']} because it meets the review rubric with clearer grounded detail.",
            })
    return _write_jsonl(path, rows)


def _reviewer_manifest(path, reviewer_ids=None):
    reviewer_ids = reviewer_ids or ["reviewer_1", "reviewer_2"]
    return _write(path, {
        "reviewers": [
            {
                "reviewer_id": reviewer_ids[0],
                "reviewer_type": "domain_expert",
                "domain_expertise": "architecture and executive writing review",
                "independent": True,
                "blind_to_answer_key": True,
                "conflict_of_interest": "none",
            },
            {
                "reviewer_id": reviewer_ids[1],
                "reviewer_type": "human",
                "domain_expertise": "professional writing review",
                "independent": True,
                "blind_to_answer_key": True,
                "conflict_of_interest": "none",
            },
        ]
    })


def _goal_status(path):
    requirements = [
        {"requirement": "deliberately_weak_base_model", "satisfied": True},
        {"requirement": "factory_materially_stronger_than_base", "satisfied": True},
        {"requirement": "real_or_anonymized_user_domain_material", "satisfied": False},
        {"requirement": "blind_human_or_expert_review", "satisfied": False},
    ]
    return _write(path, {
        "status": "system_proof_verified_external_validity_open",
        "goal_complete": False,
        "satisfied_count": 2,
        "requirement_count": len(requirements),
        "open_requirements": [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_expert_review",
        ],
        "requirements": requirements,
    })


def _default_blind(path):
    return _write(path, {
        "status": "waiting_for_reviews",
        "passed": False,
        "goal_requirement_satisfied": False,
        "reviewers": [],
        "review_rows_received": 0,
        "criteria": {"min_reviewers": 2},
    })


def _default_pack_intake(path):
    return _write(path, {
        "status": "real_user_pack_not_ready",
        "passed": False,
        "goal_requirement_satisfied": False,
        "summary": {},
    })


def _default_proof_admission(path):
    return _write(path, {
        "status": "real_user_proof_not_ready",
        "passed": False,
        "goal_requirement_satisfied": False,
        "checks": [],
    })


def _default_pipeline(path):
    return _write(path, {
        "status": "real_user_pipeline_not_ready",
        "passed": False,
        "goal_complete": False,
        "child_statuses": {},
    })


def _core_dossier_artifacts(tmp_path):
    matrix = _write(tmp_path / "matrix.json", {
        "aggregate": {
            "n_runs": 1,
            "n_cases": 4,
            "base_mean": 0.3,
            "user_selected_mean": 0.9,
            "user_selected_delta_vs_base": 0.6,
            "user_selected_wins_vs_base": 4,
            "production_clean_cases": 4,
        }
    })
    matrix_integrity = _write(tmp_path / "matrix_integrity.json", {
        "status": "matrix_integrity_verified",
        "passed": True,
        "summary": {
            "runs": 1,
            "cases": 4,
            "aggregate_diff_count": 0,
            "run_diff_count": 0,
            "input_issues": [],
            "proof_critical_issues": [],
        },
    })
    layer = _write(tmp_path / "layer.json", {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {
            "n_runs": 1,
            "n_cases": 4,
            "runs_with_adapter_only": 1,
            "runs_with_adapter_tools": 1,
            "layer_metrics": {
                "source_rag_vs_base": {"positive_cases": 4},
                "tools_vs_base": {"positive_cases": 4},
                "selected_vs_full": {"positive_cases": 1},
            },
        },
    })
    weights = _write(tmp_path / "weights.json", {
        "status": "weights_contribution_audited_not_promoted",
        "passed": True,
        "promotion_decision": "do_not_globally_promote_lora",
        "matrix": {"cases": 4},
    })
    weights_lane_admission = _write(tmp_path / "weights_lane_admission.json", {
        "status": "weights_lane_exercised_conditional_not_globally_admitted",
        "passed": True,
        "admission_decision": "admit_conditional_weights_signal_do_not_globally_promote",
        "weights_exercised_with_replayable_adapters": True,
        "conditional_weight_signal_admitted": True,
        "weights_globally_admitted": False,
        "summary": {
            "formal_matrix_runs": 1,
            "formal_matrix_cases": 4,
            "tool_lora_runs": 1,
            "tool_lora_seed_cases": 2,
            "adapter_source_tool_vs_source_tool_mean_delta": 0.181,
            "adapter_source_tool_vs_source_tool_clean_delta": 1,
            "guard_saturated_mean_delta": 0.0,
        },
    })
    weights_routing = _write(tmp_path / "weights_routing.json", {
        "status": "weights_routing_decision_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "selected_adapter_cases_non_tool": 3,
            "selected_adapter_positive_cases": 3,
            "adapter_only_non_tool_mean_delta": -0.008,
            "adapter_selected_non_tool_mean_delta": -0.005,
            "adapter_only_tool_contract_mean_delta": 0.151,
            "weights_global_promotion": False,
            "routing_decision": "use_weights_selectively_when_same_surface_adapter_leaf_wins",
        },
    })
    weights_selection_provenance = _write(tmp_path / "weights_selection_provenance.json", {
        "status": "weights_selection_provenance_verified",
        "passed": True,
        "summary": {
            "runs": 1,
            "cases": 4,
            "production_adapter_count": 3,
            "shadow_adapter_count": 4,
            "same_surface_win_count": 3,
            "count_mismatch_count": 0,
            "artifact_issue_count": 0,
            "weights_global_promotion": False,
        },
    })
    weights_benefit_boundary = _write(tmp_path / "weights_benefit_boundary.json", {
        "status": "weights_benefit_boundary_verified",
        "passed": True,
        "contribution_boundary": {
            "matrix_cases": 4,
            "shadow_adapter_measurement_cases": 4,
            "production_adapter_cases": 3,
            "same_surface_adapter_wins": 3,
            "weights_global_promotion": False,
        },
    })
    contribution_budget = _write(tmp_path / "contribution_budget.json", {
        "status": "contribution_budget_verified",
        "passed": True,
        "budget": {
            "budget_type": "non_additive_layer_evidence_budget",
            "runs": 1,
            "cases": 4,
            "base_mean": 0.3,
            "selected_mean": 0.9,
            "selected_delta_vs_base": 0.6,
            "whole_matrix": {
                "source_rag_mean_delta": 0.4,
                "tools_mean_delta": 0.5,
                "repair_mean_delta_vs_unrepaired": 0.2,
                "selection_mean_delta_vs_full": 0.1,
                "non_additive_ratio_sum": 2.0,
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
    })
    user_contribution = _write(tmp_path / "user_contribution.json", {
        "status": "user_contribution_view_verified",
        "passed": True,
        "summary": {
            "cases": 4,
            "source_rag_mean_delta": 0.4,
            "tools_mean_delta": 0.5,
            "adapter_selected_mean_delta": 0.0,
        },
    })
    eval_surface = _write(tmp_path / "eval_surface.json", {
        "status": "eval_surface_coverage_verified",
        "passed": True,
        "summary": {
            "cases": 4,
            "selected_passed": 4,
            "base_substantive_failures": 4,
            "rubric_cases": 4,
            "rubric_surface_complete": 4,
            "executable_cases": 4,
        },
    })
    evaluator_calibration = _write(tmp_path / "evaluator_calibration.json", {
        "status": "evaluator_calibration_passed",
        "passed": True,
        "summary": {
            "runs": 1,
            "cases": 4,
            "matrix_runs": 1,
            "matrix_cases": 4,
            "positive_control_count": 12,
            "positive_controls_passed": 12,
            "positive_control_failures": 0,
            "negative_control_count": 16,
            "negative_controls_rejected": 16,
            "negative_control_failures": 0,
            "original_selected_validation_failures": 0,
        },
    })
    matrix_breadth = _write(tmp_path / "matrix_breadth.json", {
        "status": "matrix_breadth_verified",
        "passed": True,
        "summary": {
            "cases": 4,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "founder_comms",
                "induced_tool_contract",
            ],
            "artifact_types": ["docx", "pdf", "xlsx"],
        },
    })
    gdp_style = _write(tmp_path / "gdp_style.json", {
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
            "artifact_types": ["docx", "pdf", "xlsx"],
            "open_ended_cases": 8,
            "executable_cases": 16,
            "max_base_score": 0.56,
        },
    })
    domain_layer_budget = _write(tmp_path / "domain_layer_budget.json", {
        "status": "domain_layer_budget_verified",
        "passed": True,
        "summary": {
            "domains": 6,
            "cases": 24,
            "min_selected_delta_vs_base": 0.515,
            "min_source_rag_delta": 0.131,
            "min_finishing_delta_vs_full": 0.209,
            "tool_selected_domains": 4,
            "tool_selected_cases": 16,
            "adapter_selected_domains": 2,
            "adapter_selected_cases": 3,
        },
        "domain_budgets": [],
    })
    verified_flywheel_assets = _write(tmp_path / "verified_flywheel_assets.json", {
        "status": "verified_flywheel_assets_verified",
        "passed": True,
        "summary": {
            "verified_outcome_cases": 4,
            "verified_asset_classes": 7,
            "learning_asset_domains": 7,
            "weights_global_promotion": False,
            "external_requirements_satisfied": 0,
            "external_requirements": 3,
        },
    })
    gdp_style_diversity = _write(tmp_path / "gdp_style_diversity.json", {
        "status": "gdp_style_diversity_verified",
        "passed": True,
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
            "high_similarity_pairs": 0,
        },
    })
    gdp_style_semantic_coverage = _write(tmp_path / "gdp_style_semantic_coverage.json", {
        "status": "gdp_style_semantic_coverage_verified",
        "passed": True,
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
            "specific_intent_count": 24,
            "family_specific_intent_counts": {
                "analytics_sql": 4,
                "architecture_design": 4,
                "benefits_policy": 4,
                "field_ops_ocr": 4,
                "finance_reconciliation": 4,
                "founder_comms": 4,
            },
            "workflow_intent_count": 7,
            "reasoning_mode_count": 11,
            "artifact_role_count": 7,
            "unclassified_cases": 0,
            "duplicate_semantic_signature_groups": 0,
        },
    })
    gdp_style_layer_coverage = _write(tmp_path / "gdp_style_layer_coverage.json", {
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
    })
    domain_balance = _write(tmp_path / "domain_balance.json", {
        "status": "domain_balance_verified",
        "passed": True,
        "summary": {
            "non_tool_runs": 6,
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "selected_wins_vs_base_non_tool": 24,
            "min_domain_delta_vs_base": 0.515,
            "min_case_delta_vs_base": 0.44,
            "source_positive_domains": 6,
            "repair_selection_positive_domains": 6,
            "tool_selected_non_tool_cases": 16,
            "adapter_selected_non_tool_cases": 3,
            "weights_global_promotion": False,
        },
    })
    active_gap = _write(tmp_path / "active_gap.json", {
        "status": "active_gap_learning_verified",
        "passed": True,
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
            "learned_mean": 1.0,
            "delta_vs_base": 0.7,
            "ask_cases_correct": 6,
            "sufficient_context_correct": 2,
            "weights_claimed": False,
        },
    })
    playbook_induction = _write(tmp_path / "playbook_induction.json", {
        "status": "playbook_induction_verified",
        "passed": True,
        "summary": {
            "domain_count": 6,
            "cases": 12,
            "underspecified_cases": 6,
            "sufficient_context_cases": 6,
            "min_induced_slots": 10,
            "learned_mean": 1.0,
            "delta_vs_base": 0.633,
            "ask_cases_correct": 6,
            "sufficient_context_correct": 6,
            "min_heldout_alignment": 0.87,
            "heldout_used_for_induction": False,
            "weights_claimed": False,
        },
    })
    playbook_activation = _write(tmp_path / "playbook_activation.json", {
        "status": "playbook_activation_verified",
        "passed": True,
        "summary": {
            "domain_count": 6,
            "registered_playbooks": 6,
            "underspecified_correct": 6,
            "sufficient_context_correct": 6,
            "min_induced_slots": 10,
            "weights_claimed": False,
        },
    })
    playbook_persistence = _write(tmp_path / "playbook_persistence.json", {
        "status": "playbook_persistence_verified",
        "passed": True,
        "summary": {
            "domain_count": 6,
            "persisted_before_restart": 6,
            "persisted_after_restart": 6,
            "loaded_after_restart": 6,
            "underspecified_correct_after_restart": 6,
            "sufficient_context_correct_after_restart": 6,
            "min_induced_slots": 10,
            "weights_claimed": False,
        },
    })
    unified_learning_surface = _write(tmp_path / "unified_learning_surface.json", {
        "status": "unified_learning_surface_verified",
        "passed": True,
        "summary": {
            "domain_count": 6,
            "learn_content_route_correct": 6,
            "underspecified_correct": 6,
            "sufficient_context_correct": 6,
            "min_induced_slots": 10,
            "weights_claimed": False,
        },
    })
    active_gap_answer_guard = _write(tmp_path / "active_gap_answer_guard.json", {
        "status": "active_gap_answer_guard_verified",
        "passed": True,
        "summary": {
            "domain_count": 6,
            "learn_content_route_correct": 6,
            "ask_first_correct": 6,
            "answer_after_context_correct": 6,
            "source_grounded_correct": 6,
            "weights_claimed": False,
        },
    })
    specialist_interview = _write(tmp_path / "specialist_interview.json", {
        "status": "specialist_interview_verified",
        "passed": True,
        "summary": {
            "domain_count": 7,
            "learn_content_route_correct": 7,
            "first_interview_correct": 7,
            "generic_retrieval_baseline_rejected": 7,
            "answer_after_context_correct": 7,
            "reuse_interview_correct": 7,
            "computer_recommendation_cases": 1,
            "computer_expected_term_hits": 6,
            "weights_claimed": False,
        },
    })
    interview_context_learning = _write(tmp_path / "interview_context_learning.json", {
        "status": "interview_context_learning_verified",
        "passed": True,
        "summary": {
            "domain_count": 7,
            "learn_content_route_correct": 7,
            "first_ask_correct": 7,
            "context_learning_correct": 7,
            "answer_from_learned_context_correct": 7,
            "persisted_context_answer_correct_after_restart": 7,
            "generic_reask_after_context": 0,
            "computer_context_cases": 1,
            "weights_claimed": False,
        },
    })
    user_perspective_learning_loop = _write(tmp_path / "user_perspective_learning_loop.json", {
        "status": "user_perspective_learning_loop_verified",
        "passed": True,
        "summary": {
            "domain_count": 7,
            "learn_content_route_correct": 7,
            "first_learning_plan_correct": 7,
            "first_answer_asks_before_answering": 7,
            "context_learning_correct": 7,
            "later_learning_plan_answerable_from_context": 7,
            "later_answer_from_context_correct": 7,
            "tool_required_domains_correct": 3,
            "tool_required_domain_count": 3,
            "source_only_shortcut_blocked": 7,
            "weights_not_globally_promoted": 7,
            "weights_claimed": False,
        },
    })
    selection_integrity = _write(tmp_path / "selection_integrity.json", {
        "status": "selection_integrity_verified",
        "passed": True,
        "summary": {
            "records": 4,
            "matrix_cases": 4,
            "issue_counts": {},
        },
    })
    selection_policy = _write(tmp_path / "selection_policy.json", {
        "status": "selection_policy_verified",
        "passed": True,
        "summary": {
            "records": 4,
            "matrix_cases": 4,
            "issue_counts": {},
            "optional_missing_alias_counts": {},
        },
    })
    layer_metric_integrity = _write(tmp_path / "layer_metric_integrity.json", {
        "status": "layer_metric_integrity_verified",
        "passed": True,
        "summary": {
            "runs": 1,
            "cases": 4,
            "aggregate_diff_count": 0,
            "run_diff_count": 0,
            "denominator_issues": [],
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
    })
    layer_contribution_decision = _write(tmp_path / "layer_contribution_decision.json", {
        "status": "layer_contribution_decision_verified",
        "passed": True,
        "summary": {
            "runs": 1,
            "cases": 4,
            "admitted_layers": [
                "source_rag",
                "tools_execution",
                "repair",
                "selection",
                "lora_weights",
            ],
            "repair_mean_delta": 0.18,
            "weights_global_promotion": False,
        },
    })
    rubric_traceability = _write(tmp_path / "rubric_traceability.json", {
        "status": "rubric_traceability_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "selected_passed": 24,
            "rubric_items": 167,
            "traceable_rubric_items": 167,
            "untraced_rubric_items": 0,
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
                "source_fact": 117,
                "safety_forbidden": 5,
                "sql_execution": 4,
                "decision_execution": 26,
                "spreadsheet_execution": 4,
            },
        },
    })
    rubric_item_anchors = _write(tmp_path / "rubric_item_anchors.json", {
        "status": "rubric_item_anchors_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "selected_passed": 24,
            "rubric_items": 167,
            "anchored_rubric_items": 167,
            "unanchored_rubric_items": 0,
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
                "schema_or_check_terms": 92,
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
    })
    artifact_rubric_evidence = _write(tmp_path / "artifact_rubric_evidence.json", {
        "status": "artifact_rubric_evidence_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "selected_passed": 24,
            "rubric_items": 167,
            "artifact_evidenced_rubric_items": 167,
            "unevidenced_rubric_items": 0,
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
                "schema_or_check_terms": 92,
            },
        },
    })
    user_layer_decision = _write(tmp_path / "user_layer_decision.json", {
        "status": "user_layer_decision_verified",
        "passed": True,
        "summary": {
            "runs": 1,
            "cases": 4,
            "decision_cards": 1,
            "selected_clean_cases": 4,
            "selected_wins_vs_base": 4,
            "route_families": [
                "constrained_repair",
                "decision_tool",
                "extracted_decision_tool",
                "source_guard_tool",
                "sql_tool",
            ],
            "non_tool_domains": 1,
            "non_tool_artifact_visible_domains": 1,
            "rubric_items": 167,
            "artifact_evidenced_rubric_items": 167,
            "weights_promotion_decision": "do_not_globally_promote_lora",
        },
    })
    falsification = _write(tmp_path / "falsification.json", {
        "status": "evaluator_falsification_passed",
        "passed": True,
        "aggregate": {
            "runs": 1,
            "cases": 4,
            "mutation_count": 4,
            "caught_mutations": 4,
            "false_positive_mutations": 0,
        },
    })
    ledger = _write(tmp_path / "ledger.json", {
        "status": "evidence_ledger_verified_external_validity_open",
        "passed": True,
        "core_synthetic_proof_complete": True,
    })
    split = _write(tmp_path / "split.json", {
        "status": "split_contamination_audit_passed",
        "passed": True,
        "aggregate": {
            "runs": 1,
            "record_tasks": 4,
            "exact_leak_count": 0,
            "near_duplicate_count": 0,
            "answer_leak_count": 0,
            "input_tuple_overlap_count": 0,
        },
    })
    cross_domain = _write(tmp_path / "cross_domain.json", {
        "status": "cross_domain_negative_control_passed",
        "passed": True,
        "summary": {
            "source_cases": 20,
            "cross_domain_validations": 320,
            "wrong_domain_passes": 0,
            "max_wrong_domain_score": 0.341,
        },
    })
    wrong_source = _write(tmp_path / "wrong_source.json", {
        "status": "wrong_source_dependency_passed",
        "passed": True,
        "summary": {
            "decision_tasks": 8,
            "correct_source_passes": 8,
            "wrong_source_controls": 16,
            "wrong_source_validation_passes": 0,
        },
    })
    open_mutation = _write(tmp_path / "open_mutation.json", {
        "status": "open_ended_source_mutation_passed",
        "passed": True,
        "summary": {
            "cases": 12,
            "clean_passes": 12,
            "mutated_passes": 0,
            "source_fact_or_citation_failures": 12,
        },
    })
    wrong_generation = _write(tmp_path / "wrong_generation.json", {
        "status": "wrong_source_generation_passed",
        "passed": True,
        "summary": {
            "cases": 3,
            "strict_passes": 0,
            "artifact_passes": 3,
            "source_failure_detected": 3,
        },
    })
    wrong_generation_expanded = _write(tmp_path / "wrong_generation_expanded.json", {
        "status": "wrong_source_generation_passed",
        "passed": True,
        "summary": {
            "cases": 12,
            "strict_passes": 0,
            "artifact_passes": 12,
            "source_failure_detected": 12,
        },
    })
    dummy = _write(tmp_path / "dummy.json", {"passed": True})
    return {
        "matrix": matrix,
        "matrix_integrity": matrix_integrity,
        "layer_audit": layer,
        "goal_status": tmp_path / "goal.json",
        "blind_review_consensus": tmp_path / "blind.json",
        "real_user_pack_intake": tmp_path / "pack_intake.json",
        "external_validity_status": tmp_path / "unused_external.json",
        "real_user_proof_admission": tmp_path / "proof_admission.json",
        "real_user_pipeline": tmp_path / "pipeline.json",
        "weights_contribution": weights,
        "weights_lane_admission": weights_lane_admission,
        "weights_routing_decision": weights_routing,
        "weights_selection_provenance": weights_selection_provenance,
        "weights_benefit_boundary": weights_benefit_boundary,
        "contribution_budget": contribution_budget,
        "user_contribution": user_contribution,
        "eval_surface_coverage": eval_surface,
        "evaluator_calibration": evaluator_calibration,
        "matrix_breadth": matrix_breadth,
        "gdp_style_eval_cases": gdp_style,
        "domain_layer_budget": domain_layer_budget,
        "verified_flywheel_assets": verified_flywheel_assets,
        "gdp_style_diversity": gdp_style_diversity,
        "gdp_style_semantic_coverage": gdp_style_semantic_coverage,
        "gdp_style_layer_coverage": gdp_style_layer_coverage,
        "domain_balance": domain_balance,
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
        "evidence_ledger": ledger,
        "split_contamination": split,
        "cross_domain_negative_control": cross_domain,
        "wrong_source_dependency": wrong_source,
        "open_ended_source_mutation": open_mutation,
        "wrong_source_generation_probe": wrong_generation,
        "wrong_source_generation_expanded": wrong_generation_expanded,
        "proof_audit": dummy,
        "extraction_audit": dummy,
        "claim_audit": dummy,
    }


def _patch_dossier_defaults(monkeypatch, artifacts):
    import scripts.domain_learning_external_evidence_intake as intake_mod

    monkeypatch.setattr(intake_mod, "DOSSIER_DEFAULTS", {
        "matrix": str(artifacts["matrix"]),
        "matrix_integrity": str(artifacts["matrix_integrity"]),
        "layer_audit": str(artifacts["layer_audit"]),
        "goal_status": str(artifacts["goal_status"]),
        "blind_review_consensus": str(artifacts["blind_review_consensus"]),
        "real_user_pack_intake": str(artifacts["real_user_pack_intake"]),
        "external_validity_status": str(artifacts["external_validity_status"]),
        "real_user_proof_admission": str(artifacts["real_user_proof_admission"]),
        "real_user_pipeline": str(artifacts["real_user_pipeline"]),
        "weights_contribution": str(artifacts["weights_contribution"]),
        "weights_lane_admission": str(artifacts["weights_lane_admission"]),
        "weights_routing_decision": str(artifacts["weights_routing_decision"]),
        "weights_selection_provenance": str(artifacts["weights_selection_provenance"]),
        "weights_benefit_boundary": str(artifacts["weights_benefit_boundary"]),
        "contribution_budget": str(artifacts["contribution_budget"]),
        "user_contribution": str(artifacts["user_contribution"]),
        "eval_surface_coverage": str(artifacts["eval_surface_coverage"]),
        "evaluator_calibration": str(artifacts["evaluator_calibration"]),
        "matrix_breadth": str(artifacts["matrix_breadth"]),
        "gdp_style_eval_cases": str(artifacts["gdp_style_eval_cases"]),
        "domain_layer_budget": str(artifacts["domain_layer_budget"]),
        "verified_flywheel_assets": str(artifacts["verified_flywheel_assets"]),
        "gdp_style_diversity": str(artifacts["gdp_style_diversity"]),
        "gdp_style_semantic_coverage": str(artifacts["gdp_style_semantic_coverage"]),
        "gdp_style_layer_coverage": str(artifacts["gdp_style_layer_coverage"]),
        "domain_balance": str(artifacts["domain_balance"]),
        "active_gap_learning": str(artifacts["active_gap_learning"]),
        "playbook_induction": str(artifacts["playbook_induction"]),
        "playbook_activation": str(artifacts["playbook_activation"]),
        "playbook_persistence": str(artifacts["playbook_persistence"]),
        "unified_learning_surface": str(artifacts["unified_learning_surface"]),
        "active_gap_answer_guard": str(artifacts["active_gap_answer_guard"]),
        "specialist_interview": str(artifacts["specialist_interview"]),
        "interview_context_learning": str(artifacts["interview_context_learning"]),
        "user_perspective_learning_loop": str(artifacts["user_perspective_learning_loop"]),
        "selection_integrity": str(artifacts["selection_integrity"]),
        "selection_policy": str(artifacts["selection_policy"]),
        "layer_metric_integrity": str(artifacts["layer_metric_integrity"]),
        "layer_contribution_decision": str(artifacts["layer_contribution_decision"]),
        "rubric_traceability": str(artifacts["rubric_traceability"]),
        "rubric_item_anchors": str(artifacts["rubric_item_anchors"]),
        "artifact_rubric_evidence": str(artifacts["artifact_rubric_evidence"]),
        "user_layer_decision": str(artifacts["user_layer_decision"]),
        "evaluator_falsification": str(artifacts["evaluator_falsification"]),
        "evidence_ledger": str(artifacts["evidence_ledger"]),
        "split_contamination": str(artifacts["split_contamination"]),
        "cross_domain_negative_control": str(artifacts["cross_domain_negative_control"]),
        "wrong_source_dependency": str(artifacts["wrong_source_dependency"]),
        "open_ended_source_mutation": str(artifacts["open_ended_source_mutation"]),
        "wrong_source_generation_probe": str(artifacts["wrong_source_generation_probe"]),
        "wrong_source_generation_expanded": str(artifacts["wrong_source_generation_expanded"]),
    })


def _defaults(tmp_path, monkeypatch):
    answer_key = _answer_key(tmp_path / "answer_key.json")
    interaction_answer_key = _answer_key(tmp_path / "interaction_answer_key.json")
    goal = _goal_status(tmp_path / "goal.json")
    blind = _default_blind(tmp_path / "blind.json")
    pack = _default_pack_intake(tmp_path / "pack_intake.json")
    admission = _default_proof_admission(tmp_path / "proof_admission.json")
    pipeline = _default_pipeline(tmp_path / "pipeline.json")
    artifacts = _core_dossier_artifacts(tmp_path)
    _patch_dossier_defaults(monkeypatch, artifacts)
    return {
        "answer_key_path": answer_key,
        "interaction_answer_key_path": interaction_answer_key,
        "goal_status_path": goal,
        "default_blind_consensus_path": blind,
        "default_pack_intake_path": pack,
        "default_proof_admission_path": admission,
        "default_real_user_pipeline_path": pipeline,
    }


def _write_real_pack(pack_dir, *, n=2):
    pack_dir.mkdir()
    (pack_dir / "source").mkdir()
    (pack_dir / "user_domain_manifest.json").write_text(json.dumps({
        "domain_id": "client_architecture_studio_2026q3",
        "material_status": "real_anonymized",
        "user_role": "licensed_architect",
        "anonymization": {"attestation": True, "method": "Redacted identifiers."},
        "consent": {"permission_to_use_for_eval": True},
        "split_policy": "Heldout tasks are frozen and excluded from training examples.",
        "source_origin": "user_supplied",
    }))
    (pack_dir / "source" / "a.md").write_text(
        "Anonymized studio guideline A requires source citations, risk notes, "
        "material constraints, a final unresolved-decision list, explicit separation "
        "of known site facts from design assumptions, accessibility implications, "
        "schedule sensitivity, and owner confirmation items before permit review. "
        "It also records budget sensitivity, phasing assumptions, occupancy constraints, "
        "fallback recommendation paths, evidence gaps, unresolved review questions, and "
        "handoff notes for the next stakeholder meeting."
    )
    (pack_dir / "source" / "b.md").write_text(
        "Anonymized studio guideline B requires site assumptions, tradeoff "
        "rationale, accessibility notes, artifact-specific deliverables, coordination "
        "dependencies for structural and mechanical review, code-risk caveats, and "
        "a cited recommendation path for each work sample. It should identify alternate "
        "material paths, reviewer assumptions, and owner decisions that could change "
        "the recommendation, plus risks that require follow-up before final delivery."
    )
    _write_jsonl(pack_dir / "training_examples.jsonl", [
        {"id": f"train_{idx}", "input": f"Input {idx}", "ideal_output": f"Output {idx}"}
        for idx in range(n)
    ])
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({
        "tasks": [
            {
                "id": f"holdout_{idx}",
                "title": f"Holdout {idx}",
                "prompt": f"Prepare a source-cited PDF work sample for anonymized heldout case {idx}.",
                "rubric": ["Cites provided sources.", "Produces the requested artifact."],
                "requested_artifacts": ["pdf"],
            }
            for idx in range(n)
        ]
    }))


def _real_matrix(path, run_dir, pack_dir, *, n=2):
    run_dir.mkdir()
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({"pack": str(pack_dir)}))
    return _write(path, {
        "aggregate": {
            "n_runs": 1,
            "n_cases": n,
            "base_mean": 0.3,
            "user_selected_mean": 0.9,
            "user_selected_delta_vs_base": 0.6,
            "user_selected_wins_vs_base": n,
            "production_clean_runs": 1,
            "production_clean_cases": n,
        },
        "runs": [{
            "run_dir": str(run_dir),
            "domain": "real_architect_sample",
            "lane_means": {
                "base": 0.3,
                "source_grounded": 0.6,
                "tools_only": 0.7,
                "adapter_only": 0.4,
                "adapter_tools": 0.75,
                "full": 0.9,
            },
        }],
    })


def test_external_evidence_intake_waits_without_supplied_evidence(tmp_path, monkeypatch):
    payload = run_intake(out_dir=tmp_path / "out", **_defaults(tmp_path, monkeypatch))

    assert payload["status"] == "waiting_for_external_evidence"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["external_evidence_supplied"] is False


def test_external_evidence_intake_defaults_point_to_current_packet():
    assert "v81_blind_review_packet_six_domains_previewed" in intake_mod.DEFAULT_ANSWER_KEY
    assert "v214_user_perspective_review_packet" in intake_mod.DEFAULT_INTERACTION_ANSWER_KEY
    assert "v70_goal_status_audit" in intake_mod.DEFAULT_GOAL_STATUS
    assert "v138_real_user_external_pipeline_gdp_style_intake" in intake_mod.DEFAULT_PACK_INTAKE
    assert "v138_real_user_external_pipeline_gdp_style_intake" in intake_mod.DEFAULT_PROOF_ADMISSION
    assert "v138_real_user_external_pipeline_gdp_style_intake" in intake_mod.DEFAULT_REAL_USER_PIPELINE


def test_external_evidence_intake_accepts_blind_reviews_but_waits_for_real_user(tmp_path, monkeypatch):
    defaults = _defaults(tmp_path, monkeypatch)
    answer_key = json.loads(defaults["answer_key_path"].read_text())
    reviews = _review_results(tmp_path / "reviews.jsonl", answer_key)
    manifest = _reviewer_manifest(tmp_path / "reviewers.json")

    payload = run_intake(
        out_dir=tmp_path / "out",
        review_result_paths=[reviews],
        reviewer_manifest_path=manifest,
        **defaults,
    )

    assert payload["status"] == "external_evidence_received_not_admitted"
    assert payload["goal_complete"] is False
    assert payload["child_statuses"]["blind_review_consensus"]["goal_requirement_satisfied"] is True
    assert payload["child_statuses"]["user_perspective_interaction_review"]["goal_requirement_satisfied"] is False
    assert "real_or_anonymized_user_domain_material" in payload["child_statuses"]["external_validity"]["open_requirements"]
    assert "user_perspective_interaction_review" in payload["child_statuses"]["external_validity"]["open_requirements"]


def test_external_evidence_intake_requires_user_loop_review_for_completion(tmp_path, monkeypatch):
    defaults = _defaults(tmp_path, monkeypatch)
    answer_key = json.loads(defaults["answer_key_path"].read_text())
    reviews = _review_results(tmp_path / "reviews.jsonl", answer_key)
    manifest = _reviewer_manifest(tmp_path / "reviewers.json")
    pack = tmp_path / "real_pack"
    _write_real_pack(pack, n=2)
    matrix = _real_matrix(tmp_path / "real_matrix.json", tmp_path / "real_run", pack, n=2)
    proof_audit = _write(tmp_path / "real_proof_audit.json", {"status": "real_user_system_proof_verified", "passed": True})

    payload = run_intake(
        out_dir=tmp_path / "out",
        review_result_paths=[reviews],
        reviewer_manifest_path=manifest,
        real_user_pack_dir=pack,
        real_user_matrix_path=matrix,
        real_user_proof_audit_path=proof_audit,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
        min_heldout_cases=2,
        **defaults,
    )

    assert payload["status"] == "external_evidence_received_not_admitted"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["child_statuses"]["user_perspective_interaction_review"]["goal_requirement_satisfied"] is False
    assert "user_perspective_interaction_review" in payload["child_statuses"]["external_validity"]["open_requirements"]


def test_external_evidence_intake_can_complete_with_reviews_user_loop_and_same_pack_proof(tmp_path, monkeypatch):
    defaults = _defaults(tmp_path, monkeypatch)
    answer_key = json.loads(defaults["answer_key_path"].read_text())
    interaction_key = json.loads(defaults["interaction_answer_key_path"].read_text())
    standard_reviewers = ["standard_reviewer_1", "standard_reviewer_2"]
    interaction_reviewers = ["interaction_reviewer_1", "interaction_reviewer_2"]
    reviews = _review_results(tmp_path / "reviews.jsonl", answer_key, standard_reviewers)
    interaction_reviews = _review_results(
        tmp_path / "interaction_reviews.jsonl",
        interaction_key,
        interaction_reviewers,
    )
    manifest = _reviewer_manifest(tmp_path / "reviewers.json", standard_reviewers)
    interaction_manifest = _reviewer_manifest(
        tmp_path / "interaction_reviewers.json",
        interaction_reviewers,
    )
    pack = tmp_path / "real_pack"
    _write_real_pack(pack, n=2)
    matrix = _real_matrix(tmp_path / "real_matrix.json", tmp_path / "real_run", pack, n=2)
    proof_audit = _write(tmp_path / "real_proof_audit.json", {"status": "real_user_system_proof_verified", "passed": True})

    payload = run_intake(
        out_dir=tmp_path / "out",
        review_result_paths=[reviews],
        reviewer_manifest_path=manifest,
        interaction_review_result_paths=[interaction_reviews],
        interaction_reviewer_manifest_path=interaction_manifest,
        real_user_pack_dir=pack,
        real_user_matrix_path=matrix,
        real_user_proof_audit_path=proof_audit,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
        min_heldout_cases=2,
        **defaults,
    )

    assert payload["status"] == "external_evidence_admitted_goal_complete"
    assert payload["passed"] is True
    assert payload["goal_complete"] is True
    assert payload["child_statuses"]["user_perspective_interaction_review"]["goal_requirement_satisfied"] is True
    assert payload["forbidden_claims"] == []


def test_external_evidence_intake_rejects_shared_reviewers_across_review_tracks(tmp_path, monkeypatch):
    defaults = _defaults(tmp_path, monkeypatch)
    answer_key = json.loads(defaults["answer_key_path"].read_text())
    interaction_key = json.loads(defaults["interaction_answer_key_path"].read_text())
    shared_reviewers = ["reviewer_1", "reviewer_2"]
    reviews = _review_results(tmp_path / "reviews.jsonl", answer_key, shared_reviewers)
    interaction_reviews = _review_results(
        tmp_path / "interaction_reviews.jsonl",
        interaction_key,
        shared_reviewers,
    )
    manifest = _reviewer_manifest(tmp_path / "reviewers.json", shared_reviewers)
    interaction_manifest = _reviewer_manifest(
        tmp_path / "interaction_reviewers.json",
        shared_reviewers,
    )
    pack = tmp_path / "real_pack"
    _write_real_pack(pack, n=2)
    matrix = _real_matrix(tmp_path / "real_matrix.json", tmp_path / "real_run", pack, n=2)
    proof_audit = _write(tmp_path / "real_proof_audit.json", {"status": "real_user_system_proof_verified", "passed": True})

    payload = run_intake(
        out_dir=tmp_path / "out",
        review_result_paths=[reviews],
        reviewer_manifest_path=manifest,
        interaction_review_result_paths=[interaction_reviews],
        interaction_reviewer_manifest_path=interaction_manifest,
        real_user_pack_dir=pack,
        real_user_matrix_path=matrix,
        real_user_proof_audit_path=proof_audit,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
        min_heldout_cases=2,
        **defaults,
    )

    assert payload["status"] == "external_evidence_intake_failed"
    assert payload["passed"] is False
    assert payload["goal_complete"] is False
    assert payload["child_statuses"]["user_perspective_interaction_review"]["goal_requirement_satisfied"] is False
    independence = payload["child_statuses"]["review_track_independence"]
    assert independence["passed"] is False
    assert independence["overlap_reviewer_ids"] == shared_reviewers
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["external_review_tracks_use_distinct_reviewers"]["passed"] is False
