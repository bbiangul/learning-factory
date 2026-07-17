from copy import deepcopy

from scripts.domain_learning_domain_layer_budget_audit import audit_domain_layer_budget


def _run(
    domain,
    *,
    source=0.24,
    tools=0.05,
    selected_delta=0.59,
    finishing=0.25,
    adapter_selected=0,
    route="full_constrained_repaired",
):
    selected_from_counts = {route: 4}
    if adapter_selected:
        adapter_route = route.replace("full_", "full_with_adapter_", 1)
        selected_from_counts = {
            adapter_route: adapter_selected,
            route: 4 - adapter_selected,
        }
    return {
        "domain": domain,
        "n_cases": 4,
        "lane_means": {
            "base": round(1.0 - selected_delta, 3),
            "source_grounded": round(1.0 - selected_delta + source, 3),
            "tools_only": round(1.0 - selected_delta + tools, 3),
            "adapter_only": round(1.0 - selected_delta, 3),
            "adapter_tools": round(1.0 - selected_delta + tools, 3),
            "full": round(1.0 - finishing, 3),
            "full_selected": 1.0,
            "full_with_adapter_selected": 1.0 + (0.01 if adapter_selected else 0.0),
            "production_selected": 1.0,
        },
        "user_selected_mean": 1.0,
        "user_selected_delta_vs_base": selected_delta,
        "selected_from_counts": selected_from_counts,
        "layer_deltas": {
            "source_vs_base": source,
            "tools_vs_base": tools,
            "full_vs_base": 0.30,
            "user_selected_vs_full": finishing,
            "adapter_only_vs_base": 0.0,
            "adapter_tools_vs_tools": 0.0,
            "full_adapter_selected_vs_full_selected": 0.01 if adapter_selected else 0.0,
        },
    }


def _payloads():
    domains = [
        _run("architect_studio_v1", source=0.24, tools=0.021, selected_delta=0.59, finishing=0.289),
        _run("analytics_sql_v1", source=0.296, tools=0.091, selected_delta=0.649, finishing=0.233, adapter_selected=1, route="full_sql_tool"),
        _run("member_benefits_v4_noisy_manual", source=0.297, tools=0.035, selected_delta=0.682, finishing=0.24, route="full_extracted_decision_tool"),
        _run("field_ops_v5_adversarial_scanned_pdf_sources", source=0.259, tools=0.024, selected_delta=0.729, finishing=0.409, route="full_extracted_decision_tool"),
        _run("founder_comms_v2_augmented_style", source=0.22, tools=0.006, selected_delta=0.515, finishing=0.209, adapter_selected=2),
        _run("finance_recon_v1", source=0.131, tools=0.159, selected_delta=0.707, finishing=0.368, route="full_decision_tool"),
    ]
    tool_contract = [
        {
            "domain": f"tool_call_lora_probe_v2_seed{seed}",
            "n_cases": 24,
            "lane_means": {"base": 0.3, "production_selected": 1.0},
            "user_selected_mean": 1.0,
            "user_selected_delta_vs_base": 0.7,
            "selected_from_counts": {"source_tool_induced_guard": 24},
            "layer_deltas": {
                "source_vs_base": 0.4,
                "tools_vs_base": 0.6,
                "full_vs_base": 0.6,
                "user_selected_vs_full": 0.05,
                "adapter_only_vs_base": 0.15,
                "adapter_tools_vs_tools": 0.0,
                "full_adapter_selected_vs_full_selected": 0.0,
            },
        }
        for seed in (2606, 99, 123)
    ]
    matrix = {
        "aggregate": {
            "n_runs": 9,
            "n_cases": 96,
            "user_selected_delta_vs_base": 0.658,
        },
        "runs": domains + tool_contract,
    }
    domain_balance = {
        "status": "domain_balance_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "selected_wins_vs_base_non_tool": 24,
            "min_domain_delta_vs_base": 0.515,
            "source_positive_domains": 6,
            "repair_selection_positive_domains": 6,
            "tool_selected_non_tool_cases": 16,
            "adapter_selected_non_tool_domains": 2,
            "adapter_selected_non_tool_cases": 3,
            "weights_global_promotion": False,
        },
    }
    gdp_style_layer_coverage = {
        "status": "gdp_style_layer_coverage_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "tool_contract_cases": 72,
            "non_tool_tool_selected_cases": 16,
        },
    }
    contribution_budget = {
        "status": "contribution_budget_verified",
        "passed": True,
        "budget": {
            "budget_type": "non_additive_layer_evidence_budget",
            "cases": 96,
            "selected_delta_vs_base": 0.658,
            "whole_matrix": {"non_additive_ratio_sum": 1.828},
            "weights": {
                "production_adapter_cases": 3,
                "shadow_adapter_measurement_cases": 96,
                "weights_global_promotion": False,
            },
        },
    }
    return matrix, domain_balance, gdp_style_layer_coverage, contribution_budget


def test_domain_layer_budget_passes_per_domain_budget():
    payload = audit_domain_layer_budget(*_payloads())

    assert payload["passed"] is True
    assert payload["status"] == "domain_layer_budget_verified"
    assert payload["summary"]["domains"] == 6
    assert payload["summary"]["cases"] == 24
    assert payload["summary"]["adapter_selected_cases"] == 3
    assert payload["summary"]["tool_selected_cases"] == 16


def test_domain_layer_budget_fails_if_domain_lift_is_masked():
    payloads = list(_payloads())
    matrix = deepcopy(payloads[0])
    matrix["runs"][0]["user_selected_delta_vs_base"] = 0.05
    payloads[0] = matrix

    payload = audit_domain_layer_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["per_domain_lift_not_aggregate_masked"]["passed"] is False


def test_domain_layer_budget_fails_if_source_not_positive_in_every_domain():
    payloads = list(_payloads())
    matrix = deepcopy(payloads[0])
    matrix["runs"][2]["layer_deltas"]["source_vs_base"] = 0.0
    payloads[0] = matrix

    payload = audit_domain_layer_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_and_finishing_positive_in_every_domain"]["passed"] is False


def test_domain_layer_budget_fails_if_weights_become_domain_driver():
    payloads = list(_payloads())
    matrix = deepcopy(payloads[0])
    matrix["runs"][1]["selected_from_counts"] = {"full_with_adapter_sql_tool": 4}
    matrix["runs"][2]["selected_from_counts"] = {"full_with_adapter_extracted_decision_tool": 4}
    payloads[0] = matrix

    payload = audit_domain_layer_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_are_sparse_not_domain_driver"]["passed"] is False


def test_domain_layer_budget_fails_if_budget_is_additive_or_stale():
    payloads = list(_payloads())
    contribution = deepcopy(payloads[3])
    contribution["budget"]["whole_matrix"]["non_additive_ratio_sum"] = 0.9
    payloads[3] = contribution

    payload = audit_domain_layer_budget(*payloads)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["non_additive_budget_consistent"]["passed"] is False
