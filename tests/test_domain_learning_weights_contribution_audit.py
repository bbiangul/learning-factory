from scripts.domain_learning_weights_contribution_audit import audit_weights_contribution


def _payloads(*, weights_promoted_runs=0, guard_delta=0.0):
    matrix = {
        "aggregate": {
            "n_runs": 2,
            "n_cases": 20,
            "weights_promoted_runs": weights_promoted_runs,
        }
    }
    layer_audit = {
        "aggregate": {
            "n_runs": 2,
            "n_cases": 20,
            "runs_with_adapter_only": 2,
            "runs_with_adapter_tools": 2,
            "selected_sources": {
                "source_tool_induced_guard": 18,
                "full_with_adapter_constrained_repaired": 2,
            },
            "layer_metrics": {
                "source_rag_vs_base": {
                    "present_cases": 20,
                    "positive_cases": 18,
                    "negative_cases": 1,
                    "zeroish_cases": 1,
                    "mean_delta": 0.4,
                },
                "tools_vs_base": {
                    "present_cases": 20,
                    "positive_cases": 19,
                    "negative_cases": 0,
                    "zeroish_cases": 1,
                    "mean_delta": 0.5,
                },
                "selected_vs_full": {
                    "present_cases": 20,
                    "positive_cases": 8,
                    "negative_cases": 0,
                    "zeroish_cases": 12,
                    "mean_delta": 0.1,
                },
                "adapter_only_vs_base": {
                    "present_cases": 20,
                    "positive_cases": 10,
                    "negative_cases": 3,
                    "zeroish_cases": 7,
                    "mean_delta": 0.11,
                },
                "adapter_tools_vs_tools": {
                    "present_cases": 20,
                    "positive_cases": 1,
                    "negative_cases": 2,
                    "zeroish_cases": 17,
                    "mean_delta": -0.01,
                },
                "adapter_selected_vs_selected": {
                    "present_cases": 20,
                    "positive_cases": 0,
                    "negative_cases": 1,
                    "zeroish_cases": 19,
                    "mean_delta": 0.0,
                },
            },
        }
    }
    tool_lora = {
        "n_runs": 3,
        "n_seed_cases": 72,
        "run_dirs": ["run_a", "run_b", "run_c"],
        "mean_scores": {
            "base_tool": 0.33,
            "source_tool": 0.79,
            "source_tool_repaired": 0.95,
            "adapter_tool": 0.49,
            "adapter_source_tool": 0.97,
            "adapter_source_tool_repaired": 0.98,
            "source_tool_induced_guard": 1.0,
            "adapter_source_tool_induced_guard": 1.0 + guard_delta,
        },
        "clean_cases": {
            "base_tool": 0,
            "source_tool": 41,
            "source_tool_repaired": 58,
            "adapter_tool": 5,
            "adapter_source_tool": 63,
            "adapter_source_tool_repaired": 63,
            "source_tool_induced_guard": 72,
            "adapter_source_tool_induced_guard": 72,
        },
    }
    return matrix, layer_audit, tool_lora


def test_weights_contribution_audit_passes_as_not_promoted():
    payload = audit_weights_contribution(*_payloads())

    assert payload["status"] == "weights_contribution_audited_not_promoted"
    assert payload["passed"] is True
    assert payload["promotion_decision"] == "do_not_globally_promote_lora"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["conditional_weights_with_sources_tools_signal_exists"]["passed"] is True
    assert checks["deterministic_guard_saturates_adapter_signal"]["passed"] is True
    assert any("globally promoted" in claim for claim in payload["forbidden_claims"])


def test_weights_contribution_audit_fails_if_weights_promoted_without_same_surface_support():
    payload = audit_weights_contribution(*_payloads(weights_promoted_runs=1))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["formal_matrix_rejects_global_weight_promotion"]["passed"] is False


def test_weights_contribution_audit_fails_if_guard_no_longer_saturates():
    payload = audit_weights_contribution(*_payloads(guard_delta=0.2))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["deterministic_guard_saturates_adapter_signal"]["passed"] is False
