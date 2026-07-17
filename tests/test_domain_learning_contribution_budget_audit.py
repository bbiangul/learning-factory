from copy import deepcopy

from scripts.domain_learning_contribution_budget_audit import audit_contribution_budget


def _payloads():
    user_contribution = {
        "status": "user_contribution_view_verified",
        "passed": True,
        "summary": {
            "runs": 9,
            "cases": 96,
            "base_mean": 0.342,
            "selected_mean": 1.0,
            "selected_delta_vs_base": 0.658,
            "source_rag_mean_delta": 0.403,
            "tools_mean_delta": 0.51,
            "repair_selection_mean_delta": 0.106,
            "adapter_only_mean_delta": 0.111,
            "adapter_tools_mean_delta": -0.003,
            "adapter_selected_mean_delta": -0.001,
            "tool_selected_cases": 88,
            "repair_or_selection_selected_cases": 96,
            "adapter_selected_cases": 3,
        },
    }
    layer_contribution = {
        "status": "layer_contribution_decision_verified",
        "passed": True,
        "summary": {
            "runs": 9,
            "cases": 96,
            "base_mean": 0.342,
            "selected_mean": 1.0,
            "selected_delta_vs_base": 0.658,
            "repair_mean_delta": 0.184,
        },
    }
    gdp_style_layer_coverage = {
        "status": "gdp_style_layer_coverage_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "source_rag_non_tool_mean_delta": 0.241,
            "tools_non_tool_mean_delta": 0.056,
            "repair_non_tool_mean_delta": 0.123,
            "repair_selection_non_tool_mean_delta": 0.291,
            "selection_non_tool_mean_delta": 0.645,
            "adapter_only_non_tool_mean_delta": -0.008,
            "adapter_selected_non_tool_mean_delta": -0.005,
            "non_tool_tool_selected_cases": 16,
            "non_tool_adapter_selected_cases": 3,
        },
    }
    weights_benefit_boundary = {
        "status": "weights_benefit_boundary_verified",
        "passed": True,
        "contribution_boundary": {
            "matrix_cases": 96,
            "shadow_adapter_measurement_cases": 96,
            "production_adapter_cases": 3,
            "production_case_fraction": 0.0312,
            "same_surface_adapter_wins": 3,
            "adapter_only_non_tool_mean_delta": -0.008,
            "adapter_only_tool_contract_mean_delta": 0.151,
            "weights_global_promotion": False,
        },
    }
    completion = {
        "status": "core_synthetic_objective_verified_external_open",
        "passed": True,
        "summary": {
            "runs": 9,
            "cases": 96,
            "base_mean": 0.342,
            "selected_mean": 1.0,
            "selected_delta_vs_base": 0.658,
        },
    }
    return (
        user_contribution,
        layer_contribution,
        gdp_style_layer_coverage,
        weights_benefit_boundary,
        completion,
    )


def test_contribution_budget_passes_non_additive_budget():
    payload = audit_contribution_budget(*_payloads())

    assert payload["passed"] is True
    assert payload["status"] == "contribution_budget_verified"
    assert payload["budget"]["budget_type"] == "non_additive_layer_evidence_budget"
    assert payload["budget"]["whole_matrix"]["non_additive_ratio_sum"] > 1.0
    assert payload["budget"]["weights"]["production_adapter_cases"] == 3
    assert "not a pie chart" in payload["allowed_claims"][0]


def test_contribution_budget_fails_if_completion_totals_drift():
    payloads = list(_payloads())
    completion = deepcopy(payloads[4])
    completion["summary"]["cases"] = 95
    payloads[4] = completion

    payload = audit_contribution_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["matrix_totals_align"]["passed"] is False


def test_contribution_budget_fails_if_additive_budget_is_implied():
    payloads = list(_payloads())
    user = deepcopy(payloads[0])
    user["summary"]["source_rag_mean_delta"] = 0.1
    user["summary"]["tools_mean_delta"] = 0.1
    user["summary"]["repair_selection_mean_delta"] = 0.05
    layer = deepcopy(payloads[1])
    layer["summary"]["repair_mean_delta"] = 0.05
    payloads[0] = user
    payloads[1] = layer

    payload = audit_contribution_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["budget_is_explicitly_non_additive"]["passed"] is False


def test_contribution_budget_fails_if_weights_are_not_sparse():
    payloads = list(_payloads())
    weights = deepcopy(payloads[3])
    weights["contribution_boundary"]["production_adapter_cases"] = 80
    weights["contribution_boundary"]["production_case_fraction"] = 0.8333
    payloads[3] = weights

    payload = audit_contribution_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_reported_as_sparse_conditional_not_primary"]["passed"] is False


def test_contribution_budget_fails_if_gdp_style_slice_missing():
    payloads = list(_payloads())
    gdp = deepcopy(payloads[2])
    gdp["summary"]["non_tool_cases"] = 12
    payloads[2] = gdp

    payload = audit_contribution_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_slice_has_layer_specific_budget"]["passed"] is False
