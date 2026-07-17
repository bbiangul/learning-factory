from scripts.domain_learning_goal_status_audit import audit_goal_status


def _payloads(open_requirements=None):
    open_requirements = open_requirements if open_requirements is not None else [
        "real_or_anonymized_user_domain_material",
        "blind_human_or_expert_review_for_open_ended_quality",
    ]
    matrix = {
        "aggregate": {
            "n_runs": 8,
            "n_cases": 92,
            "base_mean": 0.344,
            "user_selected_mean": 1.0,
            "user_selected_delta_vs_base": 0.656,
            "user_selected_wins_vs_base": 92,
            "production_clean_runs": 8,
            "production_clean_cases": 92,
        }
    }
    proof_audit = {"passed": True, "status": "synthetic_system_proof_verified"}
    extraction_audit = {"passed": True, "summary": {"tasks": 8, "passed_tasks": 8}}
    layer_audit = {
        "aggregate": {
            "tool_selected_cases": 84,
            "repair_or_selection_selected_cases": 92,
            "weights_promoted_runs": 0,
            "layer_metrics": {
                "source_rag_vs_base": {"positive_cases": 84, "mean_delta": 0.415},
                "tools_vs_base": {"positive_cases": 80, "mean_delta": 0.526},
                "selected_vs_full": {"positive_cases": 34, "mean_delta": 0.094},
                "adapter_only_vs_base": {"positive_cases": 45, "negative_cases": 13},
                "adapter_tools_vs_tools": {"mean_delta": -0.003},
            },
        }
    }
    claim_audit = {
        "passed": True,
        "product_position": "system_learning_with_weights_optional_experimental",
        "closed_requirement": "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required",
        "remaining_open_requirements": open_requirements,
        "allowed_claims": ["system proof"],
        "forbidden_claims": ["real user", "human review", "weights promoted"],
    }
    return matrix, proof_audit, extraction_audit, layer_audit, claim_audit


def test_goal_status_keeps_external_validity_open():
    payload = audit_goal_status(*_payloads())

    assert payload["goal_complete"] is False
    assert payload["status"] == "system_proof_verified_external_validity_open"
    assert payload["open_requirements"] == [
        "real_or_anonymized_user_domain_material",
        "blind_human_or_expert_review",
    ]
    assert payload["satisfied_count"] == payload["requirement_count"] - 2


def test_goal_status_can_complete_when_external_items_are_satisfied():
    payload = audit_goal_status(*_payloads(open_requirements=[]))

    assert payload["goal_complete"] is True
    assert payload["status"] == "goal_complete"
    assert payload["open_requirements"] == []
