from scripts.domain_learning_layer_contribution_decision_audit import (
    audit_layer_contribution_decision,
)


def _metric(*, present=96, positive=80, negative=2, zeroish=14, mean=0.3):
    return {
        "present_cases": present,
        "positive_cases": positive,
        "negative_cases": negative,
        "zeroish_cases": zeroish,
        "mean_delta": mean,
    }


def _payloads(
    *,
    source_mean=0.4,
    denominator_cases=96,
    weights_globally_admitted=False,
    routing_selected_adapter_cases=3,
    production_adapter_count=3,
    shadow_adapter_count=96,
    same_surface_win_count=3,
    repair_mean=0.184,
    selection_policy_passed=True,
):
    matrix = {
        "aggregate": {
            "n_runs": 9,
            "n_cases": 96,
            "base_mean": 0.342,
            "user_selected_mean": 1.0,
            "user_selected_delta_vs_base": 0.658,
            "user_selected_wins_vs_base": 96,
            "production_clean_cases": 96,
        }
    }
    layer_audit = {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {
            "n_runs": 9,
            "n_cases": 96,
            "tool_selected_cases": 88,
            "repair_candidate_cases": 96,
            "repair_sources": {
                "full_constrained_repaired": 16,
                "full_repaired": 8,
                "source_tool_induced_guard": 14,
                "source_tool_repaired": 58,
            },
            "repair_or_selection_selected_cases": 96,
            "selected_sources": {
                "full_constrained_repaired": 6,
                "full_with_adapter_sql_tool": 1,
                "full_with_adapter_constrained_repaired": 2,
                "source_tool_induced_guard": 72,
            },
        },
    }
    metrics = {
        "source_rag_vs_base": _metric(present=denominator_cases, positive=88, negative=4, zeroish=4, mean=source_mean),
        "tools_vs_base": _metric(present=denominator_cases, positive=84, negative=2, zeroish=10, mean=0.51),
        "adapter_only_vs_base": _metric(present=denominator_cases, positive=45, negative=13, zeroish=38, mean=0.111),
        "adapter_tools_vs_tools": _metric(present=denominator_cases, positive=3, negative=4, zeroish=89, mean=-0.003),
        "repair_vs_full": _metric(present=denominator_cases, positive=45, negative=1, zeroish=50, mean=repair_mean),
        "selected_vs_base": _metric(present=denominator_cases, positive=96, negative=0, zeroish=0, mean=0.658),
        "selected_vs_full": _metric(present=denominator_cases, positive=38, negative=0, zeroish=58, mean=0.106),
        "adapter_selected_vs_selected": _metric(present=denominator_cases, positive=0, negative=1, zeroish=95, mean=-0.001),
    }
    layer_metric_integrity = {
        "status": "layer_metric_integrity_verified",
        "passed": True,
        "summary": {
            "runs": 9,
            "cases": 96,
            "aggregate_diff_count": 0,
            "run_diff_count": 0,
            "denominator_issues": [] if denominator_cases == 96 else [
                {"metric": "source_rag_vs_base", "present_cases": denominator_cases, "expected": 96}
            ],
            "proof_critical_metrics": metrics,
        },
    }
    weights_lane_admission = {
        "status": "weights_lane_exercised_conditional_not_globally_admitted",
        "passed": True,
        "admission_decision": "admit_conditional_weights_signal_do_not_globally_promote",
        "weights_exercised_with_replayable_adapters": True,
        "conditional_weight_signal_admitted": True,
        "weights_globally_admitted": weights_globally_admitted,
    }
    selection_integrity = {
        "status": "selection_integrity_verified",
        "passed": selection_policy_passed,
        "summary": {
            "records": 96,
            "matrix_cases": 96,
            "issue_counts": {} if selection_policy_passed else {"selection_wrapper_field_mismatch": 1},
        },
    }
    selection_policy = {
        "status": "selection_policy_verified" if selection_policy_passed else "selection_policy_failed",
        "passed": selection_policy_passed,
        "summary": {
            "records": 96,
            "matrix_cases": 96,
            "issue_counts": {} if selection_policy_passed else {"selection_policy_mismatch": 1},
        },
    }
    weights_routing_decision = {
        "status": "weights_routing_decision_verified",
        "passed": True,
        "summary": {
            "routing_decision": "use_weights_selectively_when_same_surface_adapter_leaf_wins",
            "selected_adapter_cases_non_tool": routing_selected_adapter_cases,
            "selected_adapter_positive_cases": routing_selected_adapter_cases,
            "selected_adapter_domains": ["analytics_sql_v1", "founder_comms_v2_augmented_style"],
            "weights_global_promotion": False,
        },
    }
    weights_selection_provenance = {
        "status": "weights_selection_provenance_verified",
        "passed": True,
        "summary": {
            "production_adapter_count": production_adapter_count,
            "shadow_adapter_count": shadow_adapter_count,
            "same_surface_win_count": same_surface_win_count,
            "adapter_artifact_hash_count": 9,
            "adapter_artifact_min_model_bytes": 9_115_400,
            "weights_global_promotion": False,
        },
    }
    decision_cards = [
        {
            "domain": f"domain_{idx}",
            "cases": 4,
            "route_families": ["constrained_repair"] if idx % 2 else ["source_guard_tool"],
            "selected_sources": {"source_tool_induced_guard": 4},
            "weights_classification": "neutral_or_mixed",
            "adapter_selected_cases": 0,
            "user_explanation": "The factory selected sources/tools, and weights were measured.",
        }
        for idx in range(9)
    ]
    user_layer_decision = {
        "status": "user_layer_decision_verified",
        "passed": True,
        "summary": {
            "runs": 9,
            "cases": 96,
            "decision_cards": 9,
            "route_families": [
                "constrained_repair",
                "decision_tool",
                "extracted_decision_tool",
                "source_guard_tool",
                "sql_tool",
            ],
        },
        "decision_cards": decision_cards,
    }
    return (
        matrix,
        layer_audit,
        layer_metric_integrity,
        selection_integrity,
        selection_policy,
        weights_lane_admission,
        weights_routing_decision,
        weights_selection_provenance,
        user_layer_decision,
    )


def test_layer_contribution_decision_audit_passes_current_shape():
    payload = audit_layer_contribution_decision(*_payloads())

    assert payload["passed"] is True
    assert payload["status"] == "layer_contribution_decision_verified"
    assert payload["summary"]["admitted_layers"] == [
        "source_rag",
        "tools_execution",
        "repair",
        "selection",
        "lora_weights",
    ]
    assert payload["summary"]["weights_global_promotion"] is False
    assert payload["summary"]["repair_mean_delta"] == 0.184


def test_layer_contribution_decision_audit_fails_weak_source_signal():
    payload = audit_layer_contribution_decision(*_payloads(source_mean=0.1))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_rag_admitted"]["passed"] is False


def test_layer_contribution_decision_audit_fails_incomplete_denominator():
    payload = audit_layer_contribution_decision(*_payloads(denominator_cases=95))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["paired_denominators_complete"]["passed"] is False


def test_layer_contribution_decision_audit_fails_global_weight_promotion():
    payload = audit_layer_contribution_decision(*_payloads(weights_globally_admitted=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_admitted_conditionally_not_globally"]["passed"] is False


def test_layer_contribution_decision_audit_fails_weak_repair_signal():
    payload = audit_layer_contribution_decision(*_payloads(repair_mean=0.01))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["repair_admitted"]["passed"] is False


def test_layer_contribution_decision_audit_fails_selection_policy_gap():
    payload = audit_layer_contribution_decision(*_payloads(selection_policy_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_admitted"]["passed"] is False


def test_layer_contribution_decision_audit_fails_conflated_weight_counts():
    payload = audit_layer_contribution_decision(*_payloads(production_adapter_count=96))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_routing_and_provenance_not_conflated"]["passed"] is False


def test_layer_contribution_decision_audit_fails_stale_routing_count():
    payload = audit_layer_contribution_decision(*_payloads(routing_selected_adapter_cases=2))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_admitted_conditionally_not_globally"]["passed"] is False
