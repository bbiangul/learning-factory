from copy import deepcopy

from scripts.domain_learning_weights_benefit_boundary_audit import audit_weights_benefit_boundary


def _payloads():
    layer_contribution = {
        "status": "layer_contribution_decision_verified",
        "passed": True,
        "summary": {
            "cases": 96,
            "admitted_layers": ["source_rag", "tools_execution", "repair", "selection", "lora_weights"],
            "adapter_only_mean_delta": 0.111,
            "adapter_tools_mean_delta": -0.003,
            "adapter_selected_mean_delta": -0.001,
            "adapter_selected_cases": 3,
            "production_adapter_count": 3,
            "shadow_adapter_count": 96,
            "weights_global_promotion": False,
        },
    }
    gdp_style_layer_coverage = {
        "status": "gdp_style_layer_coverage_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "adapter_only_non_tool_mean_delta": -0.008,
            "adapter_selected_non_tool_mean_delta": -0.005,
            "adapter_only_tool_contract_mean_delta": 0.151,
            "weights_global_promotion": False,
        },
    }
    weights_routing = {
        "status": "weights_routing_decision_verified",
        "passed": True,
        "summary": {
            "selected_adapter_cases_non_tool": 3,
            "selected_adapter_positive_cases": 3,
            "tool_contract_cases": 72,
            "adapter_only_tool_contract_mean_delta": 0.151,
            "weights_global_promotion": False,
        },
    }
    weights_provenance = {
        "status": "weights_selection_provenance_verified",
        "passed": True,
        "summary": {
            "adapter_artifact_hash_count": 9,
            "adapter_artifact_min_model_bytes": 9_115_400,
            "required_min_adapter_model_bytes": 1_000_000,
            "artifact_issue_count": 0,
            "production_adapter_count": 3,
            "shadow_adapter_count": 96,
            "same_surface_win_count": 3,
            "weights_global_promotion": False,
        },
    }
    domain_balance = {
        "status": "domain_balance_verified",
        "passed": True,
        "summary": {
            "cases": 96,
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "adapter_selected_non_tool_cases": 3,
            "weights_global_promotion": False,
        },
    }
    return (
        layer_contribution,
        gdp_style_layer_coverage,
        weights_routing,
        weights_provenance,
        domain_balance,
    )


def test_weights_benefit_boundary_passes_selective_weight_story():
    payload = audit_weights_benefit_boundary(*_payloads())

    assert payload["passed"] is True
    assert payload["status"] == "weights_benefit_boundary_verified"
    assert payload["contribution_boundary"]["production_adapter_cases"] == 3
    assert payload["contribution_boundary"]["shadow_adapter_measurement_cases"] == 96
    assert payload["contribution_boundary"]["production_case_fraction"] == 0.0312
    assert any("selective weights routing" in claim for claim in payload["allowed_claims"])


def test_weights_benefit_boundary_fails_if_shadow_counts_as_production():
    payloads = list(_payloads())
    provenance = deepcopy(payloads[3])
    provenance["summary"]["production_adapter_count"] = 96
    payloads[3] = provenance

    payload = audit_weights_benefit_boundary(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["production_adapter_use_is_sparse_and_same_surface_positive"]["passed"] is False


def test_weights_benefit_boundary_fails_global_promotion():
    payloads = list(_payloads())
    gdp = deepcopy(payloads[1])
    gdp["summary"]["weights_global_promotion"] = True
    payloads[1] = gdp

    payload = audit_weights_benefit_boundary(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_non_tool_slice_rejects_global_weight_promotion"]["passed"] is False


def test_weights_benefit_boundary_fails_without_tool_contract_quarantine():
    payloads = list(_payloads())
    gdp = deepcopy(payloads[1])
    gdp["summary"]["tool_contract_cases"] = 0
    payloads[1] = gdp

    payload = audit_weights_benefit_boundary(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["tool_contract_weight_signal_is_positive_but_quarantined"]["passed"] is False


def test_weights_benefit_boundary_fails_tiny_adapter_artifacts():
    payloads = list(_payloads())
    provenance = deepcopy(payloads[3])
    provenance["summary"]["adapter_artifact_min_model_bytes"] = 100
    payloads[3] = provenance

    payload = audit_weights_benefit_boundary(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["adapters_are_real_replayable_and_broadly_measured"]["passed"] is False
