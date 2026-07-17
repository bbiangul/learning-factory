from copy import deepcopy

from scripts.domain_learning_verified_flywheel_asset_audit import audit_verified_flywheel_assets


DOMAINS = [
    "analytics_sql_v1",
    "architect_studio_v1",
    "field_ops_v5_adversarial_scanned_pdf_sources",
    "finance_recon_v1",
    "founder_comms_v2_augmented_style",
    "member_benefits_v4_noisy_manual",
]
CONTEXT_DOMAINS = [*DOMAINS, "computer_recommendation_learned"]


def _completion():
    return {
        "status": "core_synthetic_objective_verified_external_open",
        "passed": True,
        "goal_complete": False,
        "core_synthetic_objective_complete": True,
        "summary": {
            "core_requirements_satisfied": 32,
            "core_requirements": 32,
            "external_requirements_satisfied": 0,
            "external_requirements": 3,
            "external_open_requirements": [
                "real_or_anonymized_user_domain_material",
                "blind_human_or_domain_expert_review",
                "user_perspective_interaction_review",
            ],
        },
        "checks": [
            {"name": "contribution_budget_audited", "passed": True},
            {"name": "domain_layer_budget_audited", "passed": True},
        ],
    }


def _payloads():
    return {
        "matrix": {
            "aggregate": {
                "n_runs": 9,
                "n_cases": 96,
                "base_mean": 0.342,
                "user_selected_delta_vs_base": 0.658,
                "user_selected_wins_vs_base": 96,
                "production_clean_cases": 96,
            }
        },
        "completion": _completion(),
        "eval_surface_coverage": {
            "status": "eval_surface_coverage_verified",
            "passed": True,
            "summary": {
                "cases": 96,
                "base_substantive_failures": 96,
            },
        },
        "evaluator_calibration": {
            "status": "evaluator_calibration_passed",
            "passed": True,
            "summary": {
                "positive_control_count": 288,
                "positive_controls_passed": 288,
                "negative_control_count": 328,
                "negative_controls_rejected": 328,
                "original_selected_validation_failures": 0,
            },
        },
        "gdp_style_diversity": {
            "status": "gdp_style_diversity_verified",
            "passed": True,
            "summary": {"non_tool_cases": 24},
        },
        "gdp_style_semantic_coverage": {
            "status": "gdp_style_semantic_coverage_verified",
            "passed": True,
            "summary": {"specific_intent_count": 24},
        },
        "playbook_induction": {
            "status": "playbook_induction_verified",
            "passed": True,
            "summary": {
                "domain_count": 6,
                "domains": DOMAINS,
                "cases": 12,
                "induction_source": "training_examples_only",
                "heldout_used_for_induction": False,
                "min_induced_slots": 10,
                "min_heldout_alignment": 0.87,
                "weights_claimed": False,
            },
        },
        "playbook_activation": {
            "status": "playbook_activation_verified",
            "passed": True,
            "summary": {
                "domain_count": 6,
                "registered_playbooks": 6,
            },
        },
        "playbook_persistence": {
            "status": "playbook_persistence_verified",
            "passed": True,
            "summary": {
                "domain_count": 6,
                "loaded_after_restart": 6,
            },
        },
        "unified_learning_surface": {
            "status": "unified_learning_surface_verified",
            "passed": True,
            "summary": {
                "domain_count": 6,
                "domains": DOMAINS,
                "learn_content_route_correct": 6,
            },
        },
        "interview_context_learning": {
            "status": "interview_context_learning_verified",
            "passed": True,
            "summary": {
                "domain_count": 7,
                "domains": CONTEXT_DOMAINS,
                "context_learning_correct": 7,
                "answer_from_learned_context_correct": 7,
                "persisted_context_answer_correct_after_restart": 7,
                "generic_reask_after_context": 0,
                "computer_context_cases": 1,
                "weights_claimed": False,
            },
        },
        "user_perspective_learning_loop": {
            "status": "user_perspective_learning_loop_verified",
            "passed": True,
            "summary": {
                "domain_count": 7,
                "domains": CONTEXT_DOMAINS,
                "first_learning_plan_correct": 7,
                "first_answer_asks_before_answering": 7,
                "later_answer_from_context_correct": 7,
                "source_only_shortcut_blocked": 7,
                "tool_required_domain_count": 3,
                "tool_required_domains_correct": 3,
                "weights_not_globally_promoted": 7,
                "weights_claimed": False,
            },
        },
        "weights_selection_provenance": {
            "status": "weights_selection_provenance_verified",
            "passed": True,
            "summary": {
                "adapter_artifact_hash_count": 9,
                "artifact_issue_count": 0,
                "shadow_adapter_count": 96,
                "production_adapter_count": 3,
            },
        },
        "weights_benefit_boundary": {
            "status": "weights_benefit_boundary_verified",
            "passed": True,
            "contribution_boundary": {
                "production_adapter_cases": 3,
                "weights_global_promotion": False,
            },
        },
        "contribution_budget": {
            "status": "contribution_budget_verified",
            "passed": True,
            "budget": {"budget_type": "non_additive_layer_evidence_budget"},
        },
        "domain_layer_budget": {
            "status": "domain_layer_budget_verified",
            "passed": True,
            "summary": {
                "adapter_selected_cases": 3,
                "tool_selected_cases": 16,
            },
        },
        "external_return_false_positive": {
            "status": "external_return_false_positive_audit_passed",
            "passed": True,
            "fixture_only": True,
            "goal_complete": False,
        },
        "external_gate_readiness": {
            "status": "external_gate_closure_readiness_verified",
            "passed": True,
            "summary": {
                "kit_required_checks_passed": 8,
                "kit_required_checks": 8,
                "pipeline_required_checks_passed": 4,
                "pipeline_required_checks": 4,
                "false_positive_required_checks_passed": 10,
                "false_positive_required_checks": 10,
            },
        },
    }


def _checks(payload):
    return {item["name"]: item for item in payload["checks"]}


def test_verified_flywheel_assets_pass():
    payload = audit_verified_flywheel_assets(_payloads())

    assert payload["status"] == "verified_flywheel_assets_verified"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["summary"]["verified_asset_classes"] == 7
    assert payload["summary"]["learning_asset_domains"] == 7


def test_verified_flywheel_assets_fail_if_playbook_uses_heldout():
    payloads = _payloads()
    payloads["playbook_induction"] = deepcopy(payloads["playbook_induction"])
    payloads["playbook_induction"]["summary"]["heldout_used_for_induction"] = True

    payload = audit_verified_flywheel_assets(payloads)

    assert payload["passed"] is False
    assert _checks(payload)["playbooks_are_induced_from_training_and_heldout_guarded"]["passed"] is False


def test_verified_flywheel_assets_fail_if_context_not_persistent():
    payloads = _payloads()
    payloads["interview_context_learning"] = deepcopy(payloads["interview_context_learning"])
    payloads["interview_context_learning"]["summary"]["persisted_context_answer_correct_after_restart"] = 6

    payload = audit_verified_flywheel_assets(payloads)

    assert payload["passed"] is False
    assert _checks(payload)["learned_context_is_reused_and_persistent"]["passed"] is False


def test_verified_flywheel_assets_fail_if_weights_globally_promoted():
    payloads = _payloads()
    payloads["weights_benefit_boundary"] = deepcopy(payloads["weights_benefit_boundary"])
    payloads["weights_benefit_boundary"]["contribution_boundary"]["weights_global_promotion"] = True

    payload = audit_verified_flywheel_assets(payloads)

    assert payload["passed"] is False
    assert _checks(payload)["adapters_are_replayable_gated_and_not_the_main_driver"]["passed"] is False


def test_verified_flywheel_assets_fail_if_external_claim_closes():
    payloads = _payloads()
    payloads["completion"] = _completion()
    payloads["completion"]["goal_complete"] = True

    payload = audit_verified_flywheel_assets(payloads)

    assert payload["passed"] is False
    assert _checks(payload)["external_contract_blocks_false_completion"]["passed"] is False


def test_verified_flywheel_assets_fail_if_verifier_self_reward_risk():
    payloads = _payloads()
    payloads["evaluator_calibration"] = deepcopy(payloads["evaluator_calibration"])
    payloads["evaluator_calibration"]["summary"]["negative_controls_rejected"] = 327

    payload = audit_verified_flywheel_assets(payloads)

    assert payload["passed"] is False
    assert _checks(payload)["eval_assets_are_reusable_and_calibrated"]["passed"] is False
