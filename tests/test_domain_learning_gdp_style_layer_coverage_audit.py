from scripts.domain_learning_gdp_style_layer_coverage_audit import (
    audit_gdp_style_layer_coverage,
)


def _metric(*, present=4, positive=4, negative=0, zeroish=0, mean=0.3):
    return {
        "present_cases": present,
        "positive_cases": positive,
        "negative_cases": negative,
        "zeroish_cases": zeroish,
        "mean_delta": mean,
    }


def _run(domain, selected_sources, *, n=4, source_mean=0.3, repair_mean=0.2, adapter_mean=0.0):
    return {
        "domain": domain,
        "n_cases": n,
        "selected_clean_cases": n,
        "selected_wins_vs_base": n,
        "selected_sources": selected_sources,
        "repair_sources": {"full_constrained_repaired": n},
        "repair_candidate_cases": n,
        "metrics": {
            "source_rag_vs_base": _metric(present=n, positive=n, mean=source_mean),
            "tools_vs_base": _metric(present=n, positive=max(n - 1, 0), negative=0, zeroish=1 if n else 0, mean=0.08),
            "adapter_only_vs_base": _metric(present=n, positive=1, negative=0, zeroish=max(n - 1, 0), mean=adapter_mean),
            "adapter_tools_vs_tools": _metric(present=n, positive=0, negative=0, zeroish=n, mean=0.0),
            "repair_vs_full": _metric(present=n, positive=max(n - 1, 0), negative=0, zeroish=1 if n else 0, mean=repair_mean),
            "selected_vs_base": _metric(present=n, positive=n, negative=0, zeroish=0, mean=0.65),
            "selected_vs_full": _metric(present=n, positive=n, negative=0, zeroish=0, mean=0.20),
            "adapter_selected_vs_selected": _metric(present=n, positive=0, negative=0, zeroish=n, mean=0.0),
        },
    }


def _payloads(
    *,
    source_mean=0.3,
    repair_mean=0.2,
    denominator_cases=4,
    weights_globally_admitted=False,
    selection_policy_passed=True,
):
    non_tool_runs = [
        _run("architect_studio_v1", {"full_constrained_repaired": 4}, source_mean=source_mean, repair_mean=repair_mean),
        _run("analytics_sql_v1", {"full_sql_tool": 3, "full_with_adapter_sql_tool": 1}, source_mean=source_mean, repair_mean=repair_mean),
        _run("member_benefits_v4_noisy_manual", {"full_extracted_decision_tool": 4}, source_mean=source_mean, repair_mean=repair_mean),
        _run("field_ops_v5_adversarial_scanned_pdf_sources", {"full_extracted_decision_tool": 4}, source_mean=source_mean, repair_mean=repair_mean),
        _run("founder_comms_v2_augmented_style", {"full_constrained_repaired": 2, "full_with_adapter_constrained_repaired": 2}, source_mean=source_mean, repair_mean=repair_mean),
        _run("finance_recon_v1", {"full_decision_tool": 4}, source_mean=source_mean, repair_mean=repair_mean),
    ]
    if denominator_cases != 4:
        non_tool_runs[0]["metrics"]["source_rag_vs_base"]["present_cases"] = denominator_cases
        non_tool_runs[0]["metrics"]["repair_vs_full"]["present_cases"] = denominator_cases
    tool_runs = [
        _run("tool_call_lora_probe_v2_seed2606", {"source_tool_induced_guard": 24}, n=24, source_mean=0.4, adapter_mean=0.2),
        _run("tool_call_lora_probe_v2_seed99", {"source_tool_induced_guard": 24}, n=24, source_mean=0.4, adapter_mean=0.2),
        _run("tool_call_lora_probe_v2_seed123", {"source_tool_induced_guard": 24}, n=24, source_mean=0.4, adapter_mean=0.2),
    ]
    matrix = {"aggregate": {"n_runs": 9, "n_cases": 96}}
    layer_audit = {
        "status": "layer_isolation_verified",
        "passed": True,
        "runs": non_tool_runs + tool_runs,
    }
    gdp_style = {
        "status": "gdp_style_eval_cases_verified",
        "passed": True,
        "summary": {
            "non_tool_runs": 6,
            "non_tool_cases": 24,
            "gdp_style_ready_cases": 24,
            "families": [
                "analytics_sql",
                "architecture_design",
                "benefits_policy",
                "field_ops_ocr",
                "finance_reconciliation",
                "founder_comms",
            ],
        },
    }
    layer_metric_integrity = {
        "status": "layer_metric_integrity_verified",
        "passed": True,
    }
    selection_integrity = {
        "status": "selection_integrity_verified",
        "passed": selection_policy_passed,
        "summary": {
            "records": 96,
            "issue_counts": {} if selection_policy_passed else {"dangling_selection_reference": 1},
        },
    }
    selection_policy = {
        "status": "selection_policy_verified" if selection_policy_passed else "selection_policy_failed",
        "passed": selection_policy_passed,
        "summary": {
            "records": 96,
            "issue_counts": {} if selection_policy_passed else {"selection_policy_mismatch": 1},
        },
    }
    weights = {
        "status": "weights_lane_exercised_conditional_not_globally_admitted",
        "passed": True,
        "weights_exercised_with_replayable_adapters": True,
        "weights_globally_admitted": weights_globally_admitted,
    }
    contribution = {
        "status": "layer_contribution_decision_verified",
        "passed": True,
    }
    return (
        matrix,
        layer_audit,
        gdp_style,
        layer_metric_integrity,
        selection_integrity,
        selection_policy,
        weights,
        contribution,
    )


def test_gdp_style_layer_coverage_audit_passes_split_evidence():
    payload = audit_gdp_style_layer_coverage(*_payloads())

    assert payload["passed"] is True
    assert payload["status"] == "gdp_style_layer_coverage_verified"
    assert payload["summary"]["non_tool_cases"] == 24
    assert payload["summary"]["tool_contract_cases"] == 72
    assert payload["summary"]["non_tool_adapter_selected_cases"] == 3
    assert payload["summary"]["weights_global_promotion"] is False
    assert payload["summary"]["repair_non_tool_mean_delta"] == 0.2


def test_gdp_style_layer_coverage_audit_fails_weak_source_signal():
    payload = audit_gdp_style_layer_coverage(*_payloads(source_mean=0.1))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_rag_material_on_gdp_style_cases"]["passed"] is False


def test_gdp_style_layer_coverage_audit_fails_incomplete_non_tool_denominator():
    payload = audit_gdp_style_layer_coverage(*_payloads(denominator_cases=3))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["non_tool_metrics_have_complete_denominators"]["passed"] is False


def test_gdp_style_layer_coverage_audit_fails_weak_repair_signal():
    payload = audit_gdp_style_layer_coverage(*_payloads(repair_mean=0.01))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["repair_material_on_gdp_style_cases"]["passed"] is False


def test_gdp_style_layer_coverage_audit_fails_selection_policy_gap():
    payload = audit_gdp_style_layer_coverage(*_payloads(selection_policy_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_wins_clean_on_gdp_style_cases"]["passed"] is False


def test_gdp_style_layer_coverage_audit_fails_global_weights_promotion():
    payload = audit_gdp_style_layer_coverage(*_payloads(weights_globally_admitted=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["lora_weights_measured_and_gated_on_gdp_style_cases"]["passed"] is False
