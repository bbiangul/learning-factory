import json

from scripts.domain_learning_evidence_ledger_audit import audit_evidence_ledger


def _write(path, payload):
    path.write_text(json.dumps(payload))
    return path


def _artifacts(
    tmp_path,
    *,
    layer_cases=92,
    falsification_passed=True,
    wrong_source_passed=True,
    open_mutation_passed=True,
    wrong_generation_passed=True,
    wrong_generation_expanded_passed=True,
    matrix_integrity_passed=True,
    user_contribution_passed=True,
    eval_surface_passed=True,
    matrix_breadth_passed=True,
    gdp_style_passed=True,
    domain_layer_budget_passed=True,
    verified_flywheel_assets_passed=True,
    external_admission_contract_passed=True,
    selection_integrity_passed=True,
    layer_metric_integrity_passed=True,
    rubric_traceability_passed=True,
    rubric_anchor_passed=True,
    artifact_evidence_passed=True,
    user_layer_decision_passed=True,
    current_claim_boundary_passed=True,
    weights_benefit_boundary_passed=True,
    contribution_budget_passed=True,
):
    matrix = {
        "aggregate": {
            "n_runs": 8,
            "n_cases": 92,
            "base_mean": 0.344,
            "user_selected_delta_vs_base": 0.656,
            "user_selected_wins_vs_base": 92,
            "production_clean_runs": 8,
            "production_clean_cases": 92,
            "weights_promoted_runs": 0,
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
                {"field": "production_clean_cases", "value": 91, "expected": 92}
            ],
        },
    }
    proof = {"status": "synthetic_system_proof_verified", "passed": True}
    extraction = {"status": "extraction_provenance_verified", "passed": True, "summary": {"tasks": 8}}
    layer = {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {
            "n_runs": 8,
            "n_cases": layer_cases,
            "selected_wins_vs_base": 92,
            "selected_clean_cases": 92,
            "runs_with_adapter_only": 8,
            "runs_with_adapter_tools": 8,
            "layer_metrics": {
                "source_rag_vs_base": {"positive_cases": 84, "mean_delta": 0.415},
                "tools_vs_base": {"positive_cases": 80, "mean_delta": 0.526},
                "selected_vs_full": {"positive_cases": 34, "mean_delta": 0.094},
            },
        },
    }
    claim = {
        "status": "claim_boundary_verified",
        "passed": True,
        "forbidden_claims": ["LoRA/weights are globally promoted."],
    }
    current_claim_boundary = {
        "status": (
            "current_claim_boundary_verified"
            if current_claim_boundary_passed
            else "current_claim_boundary_failed"
        ),
        "passed": current_claim_boundary_passed,
        "goal_complete": False,
        "core_synthetic_objective_complete": current_claim_boundary_passed,
        "external_admission_complete": False,
        "remaining_open_requirements": [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_domain_expert_review",
            "user_perspective_interaction_review",
        ],
        "forbidden_claims": [
            "The current proof is an official GDPval leaderboard result.",
            "The full learning-factory goal is complete.",
            "External proof/admission is complete.",
            "LoRA/weights are globally promoted.",
        ],
    }
    goal = {
        "status": "system_proof_verified_external_validity_open",
        "goal_complete": False,
        "open_requirements": [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_expert_review",
        ],
    }
    blind = {
        "status": "waiting_for_reviews",
        "goal_requirement_satisfied": False,
    }
    real_user = {
        "status": "real_user_pipeline_not_ready",
        "goal_complete": False,
        "child_statuses": {},
    }
    weights = {
        "status": "weights_contribution_audited_not_promoted",
        "passed": True,
        "promotion_decision": "do_not_globally_promote_lora",
        "matrix": {"runs": 8, "cases": 92, "weights_promoted_runs": 0},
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
            "production_adapter_cases": 3 if weights_benefit_boundary_passed else 0,
            "same_surface_adapter_wins": 3 if weights_benefit_boundary_passed else 0,
            "weights_global_promotion": False,
        },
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
                "production_adapter_cases": 3 if contribution_budget_passed else 0,
                "production_case_fraction": 0.0312,
                "same_surface_adapter_wins": 3 if contribution_budget_passed else 0,
                "weights_global_promotion": False,
            },
        },
        "user_readout": {
            "primary_lift_story": "system_learning_not_one_magic_layer",
            "large_measured_levers": ["source_rag", "tools_execution"],
            "finishing_levers": ["repair", "selection"],
            "conditional_sparse_lever": "lora_weights",
        },
        "forbidden_claims": ["The layer ratios add up to 100 percent."],
    }
    user_contribution = {
        "status": "user_contribution_view_verified" if user_contribution_passed else "user_contribution_view_failed",
        "passed": user_contribution_passed,
        "summary": {
            "runs": 8,
            "cases": 92,
            "source_rag_mean_delta": 0.415 if user_contribution_passed else 0.1,
            "tools_mean_delta": 0.526,
            "repair_selection_mean_delta": 0.094,
            "adapter_selected_mean_delta": -0.001,
        },
    }
    eval_surface = {
        "status": "eval_surface_coverage_verified" if eval_surface_passed else "eval_surface_coverage_failed",
        "passed": eval_surface_passed,
        "summary": {
            "runs": 8,
            "cases": 92,
            "selected_passed": 92,
            "min_selected_checks": 11,
            "rubric_cases": 20,
            "rubric_surface_complete": 20 if eval_surface_passed else 19,
            "executable_cases": 84,
            "base_substantive_failures": 92,
        },
    }
    matrix_breadth = {
        "status": "matrix_breadth_verified" if matrix_breadth_passed else "matrix_breadth_failed",
        "passed": matrix_breadth_passed,
        "summary": {
            "runs": 8,
            "cases": 92,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "founder_comms",
                "induced_tool_contract",
            ] if matrix_breadth_passed else ["analytics_sql"],
            "non_tool_families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "founder_comms",
            ] if matrix_breadth_passed else ["analytics_sql"],
            "artifact_types": ["docx", "pdf", "xlsx"],
            "executable_cases": 84,
            "selected_passed": 92,
            "layer_counts": {
                "base": 8,
                "source_rag": 8,
                "tools_execution": 8,
                "adapter_only": 8,
                "adapter_tools": 8,
                "selection": 8,
            },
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
            "adapter_selected_cases": 3,
        },
        "domain_budgets": [],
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
            "verified_outcome_cases": 92,
            "verified_asset_classes": 7 if verified_flywheel_assets_passed else 4,
            "learning_asset_domains": 7,
            "adapter_artifact_hash_count": 3,
            "production_adapter_cases": 3,
            "weights_global_promotion": False,
            "external_requirements_satisfied": 0,
            "external_requirements": 3,
        },
        "forbidden_claims": ["The full learning-factory goal is externally complete."],
    }
    external_admission_contract = {
        "status": (
            "external_admission_contract_verified"
            if external_admission_contract_passed
            else "external_admission_contract_failed"
        ),
        "passed": external_admission_contract_passed,
        "goal_complete": False,
        "summary": {
            "open_external_gates": 3,
            "required_return_groups": [
                "standard_blind_review",
                "user_loop_interaction_review",
                "real_user_same_pack_proof",
            ],
            "receipt_missing_count": 3,
            "blocking_issue_count": 0,
            "goal_evidence_complete_candidate": False,
            "false_positive_required_checks": 9,
            "false_positive_required_checks_passed": 9 if external_admission_contract_passed else 8,
        },
        "allowed_claims": ["The external admission contract is explicit."],
        "forbidden_claims": ["V234 is returned external evidence."],
    }
    selection_integrity = {
        "status": "selection_integrity_verified" if selection_integrity_passed else "selection_integrity_failed",
        "passed": selection_integrity_passed,
        "summary": {
            "records": 92,
            "matrix_cases": 92,
            "issue_counts": {} if selection_integrity_passed else {"selection_wrapper_field_mismatch": 1},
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
                {"metric": "tools_vs_base", "present_cases": 91, "expected_cases": 92}
            ],
            "proof_critical_metrics": {
                name: {"present_cases": 92}
                for name in [
                    "source_rag_vs_base",
                    "tools_vs_base",
                    "adapter_only_vs_base",
                    "adapter_tools_vs_tools",
                    "selected_vs_base",
                    "selected_vs_full",
                    "adapter_selected_vs_selected",
                ]
            },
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
        "status": "evaluator_falsification_passed" if falsification_passed else "evaluator_falsification_failed",
        "passed": falsification_passed,
        "aggregate": {
            "runs": 8,
            "cases": 92,
            "mutation_count": 308,
            "caught_mutations": 308 if falsification_passed else 307,
            "false_positive_mutations": 0 if falsification_passed else 1,
        },
    }
    split = {
        "status": "split_contamination_audit_passed",
        "passed": True,
        "aggregate": {
            "runs": 8,
            "record_tasks": 92,
            "exact_leak_count": 0,
            "near_duplicate_count": 0,
            "answer_leak_count": 0,
            "input_tuple_overlap_count": 0,
        },
    }
    cross_domain = {
        "status": "cross_domain_negative_control_passed",
        "passed": True,
        "summary": {
            "source_cases": 20,
            "cross_domain_validations": 320,
            "wrong_domain_passes": 0,
            "max_wrong_domain_score": 0.341,
        },
    }
    wrong_source = {
        "status": "wrong_source_dependency_passed" if wrong_source_passed else "wrong_source_dependency_failed",
        "passed": wrong_source_passed,
        "summary": {
            "decision_tasks": 8,
            "correct_source_passes": 8,
            "wrong_source_controls": 16,
            "wrong_source_validation_passes": 0 if wrong_source_passed else 1,
        },
    }
    open_mutation = {
        "status": "open_ended_source_mutation_passed" if open_mutation_passed else "open_ended_source_mutation_failed",
        "passed": open_mutation_passed,
        "summary": {
            "cases": 12,
            "clean_passes": 12,
            "mutated_passes": 0 if open_mutation_passed else 1,
            "source_fact_or_citation_failures": 12 if open_mutation_passed else 11,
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
        "proof_audit": proof,
        "extraction_audit": extraction,
        "layer_audit": layer,
        "claim_audit": claim,
        "current_claim_boundary": current_claim_boundary,
        "goal_status": goal,
        "blind_review_consensus": blind,
        "real_user_pipeline": real_user,
        "weights_contribution": weights,
        "weights_benefit_boundary": weights_benefit_boundary,
        "contribution_budget": contribution_budget,
        "user_contribution": user_contribution,
        "eval_surface_coverage": eval_surface,
        "matrix_breadth": matrix_breadth,
        "gdp_style_eval_cases": gdp_style,
        "domain_layer_budget": domain_layer_budget,
        "verified_flywheel_assets": verified_flywheel_assets,
        "external_admission_contract": external_admission_contract,
        "selection_integrity": selection_integrity,
        "layer_metric_integrity": layer_metric_integrity,
        "rubric_traceability": rubric_traceability,
        "rubric_item_anchors": rubric_item_anchors,
        "artifact_rubric_evidence": artifact_rubric_evidence,
        "user_layer_decision": user_layer_decision,
        "evaluator_falsification": falsification,
        "split_contamination": split,
        "cross_domain_negative_control": cross_domain,
        "wrong_source_dependency": wrong_source,
        "open_ended_source_mutation": open_mutation,
        "wrong_source_generation_probe": wrong_generation,
        "wrong_source_generation_expanded": wrong_generation_expanded,
    }
    return {
        name: _write(tmp_path / f"{name}.json", payload)
        for name, payload in payloads.items()
    }


def test_evidence_ledger_passes_consistent_open_external_proof(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path))

    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["core_synthetic_proof_complete"] is True
    assert payload["status"] == "evidence_ledger_verified_external_validity_open"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["external_validity_gates_still_open"]["passed"] is True
    assert checks["current_claim_boundary_and_docs_safe"]["passed"] is True


def test_evidence_ledger_fails_if_current_claim_boundary_fails(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, current_claim_boundary_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_proof_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["current_claim_boundary_and_docs_safe"]["passed"] is False


def test_evidence_ledger_fails_if_weights_benefit_boundary_fails(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, weights_benefit_boundary_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_proof_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_benefit_boundary_passed"]["passed"] is False


def test_evidence_ledger_fails_if_contribution_budget_fails(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, contribution_budget_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_proof_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["contribution_budget_passed"]["passed"] is False


def test_evidence_ledger_fails_layer_count_mismatch(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, layer_cases=91))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_audit_matches_matrix"]["passed"] is False


def test_evidence_ledger_fails_matrix_integrity_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, matrix_integrity_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_proof_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["matrix_integrity_passed"]["passed"] is False


def test_evidence_ledger_fails_failed_falsification(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, falsification_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["evaluator_falsification_matches_matrix"]["passed"] is False


def test_evidence_ledger_fails_wrong_source_dependency_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, wrong_source_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["wrong_source_dependency_passed"]["passed"] is False


def test_evidence_ledger_fails_open_ended_source_mutation_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, open_mutation_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["open_ended_source_mutation_passed"]["passed"] is False


def test_evidence_ledger_fails_wrong_source_generation_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, wrong_generation_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["wrong_source_generation_probe_passed"]["passed"] is False


def test_evidence_ledger_fails_expanded_wrong_source_generation_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, wrong_generation_expanded_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["wrong_source_generation_expanded_passed"]["passed"] is False


def test_evidence_ledger_fails_user_contribution_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, user_contribution_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["user_contribution_view_passed"]["passed"] is False


def test_evidence_ledger_fails_eval_surface_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, eval_surface_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["eval_surface_coverage_passed"]["passed"] is False


def test_evidence_ledger_fails_matrix_breadth_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, matrix_breadth_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["matrix_breadth_passed"]["passed"] is False


def test_evidence_ledger_fails_gdp_style_eval_case_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, gdp_style_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_eval_cases_passed"]["passed"] is False


def test_evidence_ledger_fails_domain_layer_budget_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, domain_layer_budget_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["domain_layer_budget_passed"]["passed"] is False


def test_evidence_ledger_fails_verified_flywheel_asset_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, verified_flywheel_assets_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["verified_flywheel_assets_passed"]["passed"] is False


def test_evidence_ledger_fails_external_admission_contract_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, external_admission_contract_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["external_admission_contract_passed"]["passed"] is False


def test_evidence_ledger_fails_selection_integrity_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, selection_integrity_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_proof_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_integrity_passed"]["passed"] is False


def test_evidence_ledger_fails_layer_metric_integrity_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, layer_metric_integrity_passed=False))

    assert payload["passed"] is False
    assert payload["core_synthetic_proof_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_metric_integrity_passed"]["passed"] is False


def test_evidence_ledger_fails_rubric_traceability_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, rubric_traceability_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["rubric_traceability_passed"]["passed"] is False


def test_evidence_ledger_fails_rubric_anchor_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, rubric_anchor_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["rubric_item_anchors_passed"]["passed"] is False


def test_evidence_ledger_fails_artifact_evidence_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, artifact_evidence_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["artifact_rubric_evidence_passed"]["passed"] is False


def test_evidence_ledger_fails_user_layer_decision_failure(tmp_path):
    payload = audit_evidence_ledger(_artifacts(tmp_path, user_layer_decision_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["user_layer_decision_passed"]["passed"] is False
