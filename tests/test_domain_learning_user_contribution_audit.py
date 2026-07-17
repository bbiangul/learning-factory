from scripts.domain_learning_user_contribution_audit import audit_user_contribution


def _metric(present=10, positive=8, negative=1, zeroish=1, mean_delta=0.3):
    return {
        "present_cases": present,
        "positive_cases": positive,
        "negative_cases": negative,
        "zeroish_cases": zeroish,
        "mean_delta": mean_delta,
    }


def _payloads(*, source_delta=0.4, weights_promoted_runs=0, weights_passed=True):
    matrix = {
        "aggregate": {
            "n_runs": 2,
            "n_cases": 10,
            "base_mean": 0.34,
            "user_selected_mean": 1.0,
            "user_selected_delta_vs_base": 0.66,
            "user_selected_wins_vs_base": 10,
            "weights_promoted_runs": weights_promoted_runs,
        }
    }
    layer_metrics = {
        "source_rag_vs_base": _metric(mean_delta=source_delta),
        "tools_vs_base": _metric(positive=9, negative=0, mean_delta=0.5),
        "selected_vs_full": _metric(positive=4, negative=0, zeroish=6, mean_delta=0.1),
        "adapter_only_vs_base": _metric(positive=5, negative=2, zeroish=3, mean_delta=0.11),
        "adapter_tools_vs_tools": _metric(positive=1, negative=2, zeroish=7, mean_delta=-0.01),
        "adapter_selected_vs_selected": _metric(positive=0, negative=1, zeroish=9, mean_delta=0.0),
    }
    layer_audit = {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {
            "n_runs": 2,
            "n_cases": 10,
            "layer_metrics": layer_metrics,
        },
        "runs": [
            {
                "domain": "architect",
                "n_cases": 5,
                "metrics": layer_metrics,
                "selected_sources": {"full_constrained_repaired": 5},
            },
            {
                "domain": "tool_contract",
                "n_cases": 5,
                "metrics": layer_metrics,
                "selected_sources": {"source_tool_induced_guard": 5},
            },
        ],
    }
    weights = {
        "status": "weights_contribution_audited_not_promoted" if weights_passed else "weights_contribution_audit_failed",
        "passed": weights_passed,
        "promotion_decision": "do_not_globally_promote_lora",
    }
    return matrix, layer_audit, weights


def test_user_contribution_audit_passes_and_preserves_weights_boundary():
    payload = audit_user_contribution(*_payloads())

    assert payload["status"] == "user_contribution_view_verified"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["summary"]["adapter_selected_mean_delta"] == 0.0
    assert len(payload["domain_cards"]) == 2
    assert "not globally promoted" in payload["safe_claim"]
    assert "LoRA/weights are globally promoted." in payload["forbidden_claims"]


def test_user_contribution_audit_fails_when_source_signal_too_weak():
    payload = audit_user_contribution(*_payloads(source_delta=0.1))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_rag_materially_contributes"]["passed"] is False


def test_user_contribution_audit_fails_if_weights_promoted():
    payload = audit_user_contribution(*_payloads(weights_promoted_runs=1))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_isolated_without_global_promotion"]["passed"] is False


def test_user_contribution_audit_fails_if_child_weights_audit_failed():
    payload = audit_user_contribution(*_payloads(weights_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["input_audits_passed"]["passed"] is False
