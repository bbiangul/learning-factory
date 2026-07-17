from scripts.domain_learning_claim_boundary_audit import audit_claims


def _payloads(*, weights_promoted_runs=0):
    matrix = {
        "aggregate": {
            "n_cases": 20,
            "user_selected_wins_vs_base": 20,
            "production_clean_cases": 20,
            "weights_promoted_runs": weights_promoted_runs,
        }
    }
    proof_audit = {
        "status": "synthetic_system_proof_verified",
        "checks": [{"passed": True}],
        "open_requirements": [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_expert_review_for_open_ended_quality",
            "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required",
        ],
    }
    layer_audit = {
        "status": "layer_isolation_verified",
        "aggregate": {
            "layer_metrics": {
                "source_rag_vs_base": {"positive_cases": 20, "mean_delta": 0.4},
                "tools_vs_base": {"positive_cases": 20, "mean_delta": 0.5},
                "selected_vs_full": {"positive_cases": 1, "mean_delta": 0.1},
                "adapter_tools_vs_tools": {"mean_delta": -0.01},
                "adapter_selected_vs_selected": {"mean_delta": 0.0},
                "selected_vs_base": {"positive_cases": 20, "mean_delta": 0.6},
            }
        },
    }
    return matrix, proof_audit, layer_audit


def test_claim_boundary_closes_weights_optional_requirement():
    payload = audit_claims(*_payloads())

    assert payload["passed"] is True
    assert payload["product_position"] == "system_learning_with_weights_optional_experimental"
    assert payload["closed_requirement"] == "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required"
    assert payload["remaining_open_requirements"] == [
        "real_or_anonymized_user_domain_material",
        "blind_human_or_expert_review_for_open_ended_quality",
    ]
    assert any("Weights are optional" in claim for claim in payload["allowed_claims"])
    assert any("LoRA/weights are globally promoted" in claim for claim in payload["forbidden_claims"])


def test_claim_boundary_fails_if_weights_are_marked_promoted():
    payload = audit_claims(*_payloads(weights_promoted_runs=1))

    assert payload["passed"] is False
    checks = {check["name"]: check for check in payload["checks"]}
    assert checks["weights_optional_product_claim_supported"]["passed"] is False
    assert checks["weights_positive_claim_forbidden"]["passed"] is False
