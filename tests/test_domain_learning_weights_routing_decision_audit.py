import json

from scripts.domain_learning_weights_routing_decision_audit import audit_weights_routing_decision


def _lane(score, passed=True):
    return {
        "domain_validation": {"score": score, "passed": passed},
        "artifact_validation": {"passed": True},
    }


def _write_jsonl(path, rows):
    path.parent.mkdir(parents=True)
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def _run(tmp_path, domain, *, selected_sources, deltas, records):
    run_dir = tmp_path / domain
    _write_jsonl(run_dir / "records.jsonl", records)
    return {
        "run_dir": str(run_dir),
        "domain": domain,
        "n_cases": len(records),
        "selected_from_counts": selected_sources,
        "layer_deltas": deltas,
        "gate": {"weights_gate_passed": False},
    }


def _record(domain, task_id, selected_from, selected_score, counterpart, counterpart_score):
    lanes = {
        selected_from: _lane(selected_score),
        counterpart: _lane(counterpart_score),
        "production_selected": {
            "selected_from": selected_from,
            "domain_validation": {"score": selected_score, "passed": True},
            "artifact_validation": {"passed": True},
        },
    }
    return {
        "domain": domain,
        "task_id": task_id,
        "lanes": lanes,
    }


def _payloads(tmp_path, *, bad_selected=False, global_promotion=False):
    analytics_score = 0.9 if bad_selected else 1.0
    matrix = {
        "runs": [
            _run(
                tmp_path,
                "analytics_sql_v1",
                selected_sources={"full_with_adapter_sql_tool": 1, "full_sql_tool": 3},
                deltas={
                    "adapter_only_vs_base": -0.019,
                    "adapter_tools_vs_tools": -0.047,
                    "full_adapter_selected_vs_full_selected": -0.025,
                },
                records=[
                    _record("analytics_sql_v1", "a1", "full_with_adapter_sql_tool", analytics_score, "full_sql_tool", 0.963)
                ],
            ),
            _run(
                tmp_path,
                "founder_comms_v2_augmented_style",
                selected_sources={"full_with_adapter_constrained_repaired": 2, "full_constrained_repaired": 2},
                deltas={
                    "adapter_only_vs_base": 0.0,
                    "adapter_tools_vs_tools": 0.058,
                    "full_adapter_selected_vs_full_selected": -0.007,
                },
                records=[
                    _record("founder_comms_v2_augmented_style", "f1", "full_with_adapter_constrained_repaired", 1.0, "full_constrained_repaired", 0.941),
                    _record("founder_comms_v2_augmented_style", "f2", "full_with_adapter_constrained_repaired", 1.0, "full_constrained_repaired", 0.944),
                ],
            ),
            _run(
                tmp_path,
                "architect_studio_v1",
                selected_sources={"full_constrained_repaired": 4},
                deltas={
                    "adapter_only_vs_base": 0.011,
                    "adapter_tools_vs_tools": -0.064,
                    "full_adapter_selected_vs_full_selected": 0.0,
                },
                records=[],
            ),
            _run(
                tmp_path,
                "member_benefits_v4_noisy_manual",
                selected_sources={"full_extracted_decision_tool": 4},
                deltas={
                    "adapter_only_vs_base": -0.035,
                    "adapter_tools_vs_tools": 0.016,
                    "full_adapter_selected_vs_full_selected": 0.0,
                },
                records=[],
            ),
            _run(
                tmp_path,
                "field_ops_v5_adversarial_scanned_pdf_sources",
                selected_sources={"full_extracted_decision_tool": 4},
                deltas={
                    "adapter_only_vs_base": -0.013,
                    "adapter_tools_vs_tools": -0.026,
                    "full_adapter_selected_vs_full_selected": 0.0,
                },
                records=[],
            ),
            _run(
                tmp_path,
                "finance_recon_v1",
                selected_sources={"full_decision_tool": 4},
                deltas={
                    "adapter_only_vs_base": 0.006,
                    "adapter_tools_vs_tools": 0.001,
                    "full_adapter_selected_vs_full_selected": 0.0,
                },
                records=[],
            ),
        ]
    }
    for idx, delta in enumerate([0.24, 0.152, 0.062]):
        matrix["runs"].append(
            _run(
                tmp_path,
                f"tool_call_lora_probe_v2_seed{idx}",
                selected_sources={"source_tool_induced_guard": 24},
                deltas={
                    "adapter_only_vs_base": delta,
                    "adapter_tools_vs_tools": 0.0,
                    "full_adapter_selected_vs_full_selected": 0.0,
                },
                records=[],
            )
        )
    layer_audit = {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {
            "n_runs": 9,
            "runs_with_adapter_only": 9,
            "runs_with_adapter_tools": 9,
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
            "weights_global_promotion": global_promotion,
        },
    }
    weights = {
        "status": "weights_lane_exercised_conditional_not_globally_admitted",
        "passed": True,
        "weights_globally_admitted": global_promotion,
    }
    return matrix, layer_audit, gdp_style_layer_coverage, weights


def test_weights_routing_decision_audit_passes_selective_adapter_use(tmp_path):
    payload = audit_weights_routing_decision(*_payloads(tmp_path))

    assert payload["passed"] is True
    assert payload["status"] == "weights_routing_decision_verified"
    assert payload["summary"]["selected_adapter_cases_non_tool"] == 3
    assert payload["summary"]["selected_adapter_domains"] == [
        "analytics_sql_v1",
        "founder_comms_v2_augmented_style",
    ]
    assert payload["summary"]["weights_global_promotion"] is False


def test_weights_routing_decision_audit_fails_bad_adapter_selection(tmp_path):
    payload = audit_weights_routing_decision(*_payloads(tmp_path, bad_selected=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selected_adapter_cases_are_same_surface_wins"]["passed"] is False


def test_weights_routing_decision_audit_fails_global_promotion(tmp_path):
    payload = audit_weights_routing_decision(*_payloads(tmp_path, global_promotion=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["non_tool_weights_not_globally_promoted"]["passed"] is False

