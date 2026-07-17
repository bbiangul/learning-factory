import json

from scripts.domain_learning_domain_balance_audit import audit_domain_balance


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def _lane(score, *, passed=True, selected_from=None):
    lane = {
        "domain_validation": {
            "score": score,
            "passed": passed,
            "issues": [],
            "checks": [],
        }
    }
    if selected_from:
        lane["selected_from"] = selected_from
    return lane


def _non_tool_record(task_id, *, base=0.3, source=0.55, full=0.6, selected=1.0, selected_from="full_sql_tool"):
    lanes = {
        "base": _lane(base),
        "source_grounded": _lane(source),
        "full": _lane(full),
        selected_from: _lane(selected),
        "production_selected": _lane(selected, selected_from=selected_from),
    }
    return {"task_id": task_id, "title": task_id, "domain": "fixture", "lanes": lanes}


def _tool_contract_record(task_id):
    return {
        "task_id": task_id,
        "title": task_id,
        "domain": "tool_call_lora_probe_v2",
        "lanes": {
            "base_tool": _lane(0.3),
            "source_tool": _lane(0.5),
            "source_tool_induced_guard": _lane(1.0),
            "adapter_tool": _lane(0.45),
            "adapter_source_tool_induced_guard": _lane(1.0),
        },
    }


def _matrix(tmp_path, *, weak_domain=False):
    run_a = tmp_path / "analytics_run"
    run_b = tmp_path / "architect_run"
    run_tool = tmp_path / "tool_call_lora_probe_v2_seed1"
    run_a.mkdir()
    run_b.mkdir()
    run_tool.mkdir()
    _write_jsonl(
        run_a / "records.jsonl",
        [
            _non_tool_record("a1", selected_from="full_sql_tool"),
            _non_tool_record("a2", selected=0.42 if weak_domain else 1.0, selected_from="full_with_adapter_sql_tool"),
        ],
    )
    _write_jsonl(
        run_b / "records.jsonl",
        [
            _non_tool_record("b1", selected_from="full_constrained_repaired"),
            _non_tool_record("b2", selected_from="full_constrained_repaired"),
        ],
    )
    _write_jsonl(
        run_tool / "records.jsonl",
        [_tool_contract_record("t1"), _tool_contract_record("t2")],
    )
    return {
        "aggregate": {"n_runs": 3, "n_cases": 6},
        "runs": [
            {"domain": "analytics_sql_v1", "run_dir": str(run_a)},
            {"domain": "architect_studio_v1", "run_dir": str(run_b)},
            {"domain": "tool_call_lora_probe_v2_seed1", "run_dir": str(run_tool)},
        ],
    }


def _layer():
    return {
        "status": "gdp_style_layer_coverage_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 4,
            "tool_contract_cases": 2,
            "non_tool_tool_selected_cases": 2,
            "non_tool_adapter_selected_cases": 1,
            "adapter_only_non_tool_mean_delta": -0.01,
            "adapter_only_tool_contract_mean_delta": 0.15,
            "weights_global_promotion": False,
        },
    }


def _routing():
    return {
        "status": "weights_routing_decision_verified",
        "passed": True,
        "summary": {
            "selected_adapter_cases_non_tool": 1,
            "selected_adapter_positive_cases": 1,
            "weights_global_promotion": False,
        },
    }


def _provenance():
    return {
        "status": "weights_selection_provenance_verified",
        "passed": True,
        "summary": {
            "production_adapter_count": 1,
            "weights_global_promotion": False,
        },
    }


def _audit(matrix):
    return audit_domain_balance(
        matrix,
        _layer(),
        _routing(),
        _provenance(),
        min_non_tool_domains=2,
        min_cases_per_non_tool_domain=2,
        min_tool_selected_non_tool_domains=1,
        min_route_families=2,
        min_tool_contract_runs=1,
        min_tool_contract_cases=2,
    )


def test_domain_balance_audit_passes_balanced_fixture(tmp_path):
    payload = _audit(_matrix(tmp_path))

    assert payload["status"] == "domain_balance_verified"
    assert payload["passed"] is True
    assert payload["summary"]["non_tool_cases"] == 4
    assert payload["summary"]["tool_contract_cases"] == 2
    assert payload["summary"]["adapter_selected_non_tool_cases"] == 1


def test_domain_balance_audit_fails_when_one_domain_masks_regression(tmp_path):
    payload = _audit(_matrix(tmp_path, weak_domain=True))

    assert payload["status"] == "domain_balance_failed"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["non_tool_domain_lift_is_broad"]["passed"] is False
