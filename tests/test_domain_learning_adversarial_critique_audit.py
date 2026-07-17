import json

from scripts.domain_learning_adversarial_critique_audit import audit_adversarial_critiques


def _write(path, payload):
    path.write_text(json.dumps(payload))
    return path


def _completion(*, external_complete=False, evaluator_ok=True, external_open=True):
    core_check_names = [
        "deliberately_weak_local_base_model",
        "material_factory_lift_vs_base",
        "gdp_style_case_diversity_not_template_clone",
        "gdp_style_semantic_intent_coverage",
        "per_domain_balance_no_aggregate_masking",
        "domain_layer_budget_audited",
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
        "active_gap_self_learning_behavior",
        "domain_playbook_induction_from_material",
        "learned_playbooks_activated_in_product_path",
        "learned_playbooks_persist_across_restart",
        "active_gap_learning_available_through_unified_learn_surface",
        "active_gap_guarded_answer_path",
        "specialist_interview_loop_learned_and_reused",
        "interview_context_learned_and_reused",
        "user_perspective_learning_loop",
        "verified_flywheel_asset_chain",
        "artifact_evidence_visible",
        "selected_outputs_production_clean",
        "evaluator_calibration_controls",
        "false_positive_and_leakage_controls",
    ]
    checks = [{"name": name, "passed": True} for name in core_check_names]
    if not evaluator_ok:
        for item in checks:
            if item["name"] in {"evaluator_calibration_controls", "false_positive_and_leakage_controls"}:
                item["passed"] = False
    open_requirements = []
    if external_open:
        open_requirements = [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_domain_expert_review",
            "user_perspective_interaction_review",
        ]
    return {
        "status": (
            "learning_factory_goal_complete"
            if external_complete
            else "core_synthetic_objective_verified_external_open"
        ),
        "passed": evaluator_ok,
        "goal_complete": external_complete,
        "core_synthetic_objective_complete": evaluator_ok,
        "external_admission_complete": external_complete,
        "summary": {
            "runs": 9,
            "cases": 96,
            "base_mean": 0.342,
            "selected_mean": 1.0,
            "selected_delta_vs_base": 0.658,
            "selected_wins_vs_base": 96,
            "external_open_requirements": open_requirements,
        },
        "checks": checks,
    }


def _paths(tmp_path, *, evaluator_ok=True, external_complete=False, external_open=True):
    open_requirements = []
    if external_open:
        open_requirements = [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_expert_review",
            "user_perspective_interaction_review",
        ]
    payloads = {
        "completion_audit": _completion(
            evaluator_ok=evaluator_ok,
            external_complete=external_complete,
            external_open=external_open,
        ),
        "external_proof_dossier": {
            "passed": True,
            "goal_complete": external_complete,
            "external_complete": external_complete,
            "evidence_summary": {"external_open_requirements": open_requirements},
        },
        "external_evidence_kit": {
            "status": "external_evidence_collection_ready",
            "passed": True,
            "goal_complete": False,
        },
        "external_return_false_positive_audit": {
            "status": (
                "external_return_false_positive_audit_passed"
                if evaluator_ok
                else "external_return_false_positive_audit_failed"
            ),
            "passed": evaluator_ok,
            "goal_complete": False,
            "fixture_only": True,
        },
        "eval_surface_coverage": {
            "status": "eval_surface_coverage_verified",
            "passed": evaluator_ok,
            "summary": {
                "selected_passed": 96 if evaluator_ok else 95,
                "base_substantive_failures": 96,
            },
        },
        "evaluator_calibration": {
            "status": "evaluator_calibration_passed" if evaluator_ok else "evaluator_calibration_failed",
            "passed": evaluator_ok,
            "summary": {
                "positive_control_count": 288,
                "positive_controls_passed": 288 if evaluator_ok else 287,
                "negative_control_count": 328,
                "negative_controls_rejected": 328,
                "original_selected_validation_failures": 0,
            },
        },
        "gdp_style_diversity": {
            "status": "gdp_style_diversity_verified",
            "passed": True,
            "summary": {
                "high_similarity_pairs": 0,
                "duplicate_prompt_groups": 0,
                "duplicate_rubric_groups": 0,
            },
        },
        "gdp_style_semantic_coverage": {
            "status": "gdp_style_semantic_coverage_verified",
            "passed": True,
            "summary": {
                "specific_intent_count": 24,
                "unclassified_cases": 0,
                "duplicate_semantic_signature_groups": 0,
            },
        },
        "domain_balance": {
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
                "weights_global_promotion": False,
            },
        },
        "weights_routing_decision": {
            "status": "weights_routing_decision_verified",
            "passed": True,
            "summary": {"weights_global_promotion": False},
        },
        "weights_selection_provenance": {
            "status": "weights_selection_provenance_verified",
            "passed": True,
            "summary": {
                "weights_global_promotion": False,
                "adapter_artifact_hash_count": 9,
                "adapter_artifact_min_model_bytes": 9_115_400,
            },
        },
    }
    return {
        name: _write(tmp_path / f"{name}.json", payload)
        for name, payload in payloads.items()
    }


def test_adversarial_critique_audit_maps_current_open_gates(tmp_path):
    payload = audit_adversarial_critiques(_paths(tmp_path))

    assert payload["status"] == "adversarial_critique_readiness_verified"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["summary"]["unanswered"] == 0
    assert payload["summary"]["open_external_gates"] == 3

    critiques = {item["id"]: item for item in payload["critiques"]}
    assert critiques["weights_lora_overclaimed"]["status"] == "bounded_not_claimed"
    assert critiques["one_time_demo_not_learning_factory"]["status"] == "answered_by_evidence"
    assert critiques["real_user_representativeness_missing"]["status"] == "open_external_gate"
    assert critiques["blind_human_domain_review_missing"]["status"] == "open_external_gate"
    assert critiques["user_perspective_interaction_review_missing"]["status"] == "open_external_gate"


def test_adversarial_critique_audit_fails_when_evaluator_controls_regress(tmp_path):
    payload = audit_adversarial_critiques(_paths(tmp_path, evaluator_ok=False))

    assert payload["status"] == "adversarial_critique_readiness_failed"
    assert payload["passed"] is False
    critiques = {item["id"]: item for item in payload["critiques"]}
    assert critiques["evaluator_false_positive_or_false_negative"]["status"] == "unanswered"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_unanswered_high_severity_critiques"]["passed"] is False


def test_adversarial_critique_audit_rejects_hidden_external_overclaim(tmp_path):
    payload = audit_adversarial_critiques(
        _paths(tmp_path, external_complete=False, external_open=False)
    )

    assert payload["status"] == "adversarial_critique_readiness_failed"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["external_limitations_truthfully_open_or_admitted"]["passed"] is False
    critiques = {item["id"]: item for item in payload["critiques"]}
    assert critiques["real_user_representativeness_missing"]["status"] == "unanswered"
