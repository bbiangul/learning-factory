import json

from scripts.domain_learning_gate import evaluate


def _lane(score, *, passed=True, artifact_ok=None, issues=None):
    rec = {
        "domain_validation": {
            "score": score,
            "passed": passed,
            "issues": issues or [],
        }
    }
    if artifact_ok is not None:
        rec["artifact_validation"] = {
            "passed": artifact_ok,
            "issues": [] if artifact_ok else ["artifact_failed"],
        }
    return rec


def _sql_lane(score, *, sql_ok=True, passed=True, artifact_ok=True):
    rec = _lane(score, passed=passed, artifact_ok=artifact_ok)
    rec["domain_validation"]["checks"] = [
        {"name": "sql_query_present", "passed": True, "detail": "executable SQL query"},
        {"name": "sql_executes", "passed": sql_ok, "detail": "sqlite execution" if sql_ok else "syntax error"},
    ]
    if not sql_ok:
        rec["domain_validation"]["issues"] = ["sql_executes"]
    return rec


def _decision_lane(score, *, decision_ok=True, passed=True, artifact_ok=True):
    rec = _lane(score, passed=passed, artifact_ok=artifact_ok)
    rec["domain_validation"]["checks"] = [
        {"name": "decision_json_present", "passed": True, "detail": "machine-checkable JSON decision state"},
        {"name": "decision_required_fields", "passed": decision_ok, "detail": "claim_id, decision, amount"},
    ]
    if not decision_ok:
        rec["domain_validation"]["issues"] = ["decision_required_fields"]
    return rec


def _spreadsheet_lane(score, *, spreadsheet_ok=True, passed=True, artifact_ok=True):
    rec = _lane(score, passed=passed, artifact_ok=artifact_ok)
    rec["domain_validation"]["checks"] = [
        {"name": "spreadsheet_artifact_present", "passed": True, "detail": "xlsx"},
        {"name": "spreadsheet_workbook_opens", "passed": True, "detail": "xlsx"},
        {"name": "spreadsheet_required_row_vendor", "passed": spreadsheet_ok, "detail": "vendor"},
    ]
    if not spreadsheet_ok:
        rec["domain_validation"]["issues"] = ["spreadsheet_required_row_vendor"]
    return rec


def test_domain_gate_separates_system_learning_from_weights_and_quality(tmp_path):
    rows = [
        {
            "task_id": "a",
            "title": "A",
            "lanes": {
                "base": _lane(0.2),
                "tools_only": _lane(0.3, artifact_ok=True),
                "adapter_tools": _lane(0.32, artifact_ok=True),
                "full": _lane(0.7, passed=False, artifact_ok=True),
                "full_with_adapter": _lane(0.72, passed=False, artifact_ok=True),
            },
        },
        {
            "task_id": "b",
            "title": "B",
            "lanes": {
                "base": _lane(0.3),
                "tools_only": _lane(0.35, artifact_ok=True),
                "adapter_tools": _lane(0.36, artifact_ok=True),
                "full": _lane(0.75, passed=False, artifact_ok=True),
                "full_with_adapter": _lane(0.73, passed=False, artifact_ok=True),
            },
        },
    ]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["system_score_gate_passed"] is True
    assert gate["system_learning_gate_passed"] is True
    assert gate["weights_gate_passed"] is False
    assert gate["production_quality_gate_passed"] is False


def test_domain_gate_prefers_repaired_full_lanes(tmp_path):
    rows = [{
        "task_id": "a",
        "title": "A",
        "lanes": {
            "base": _lane(0.2),
            "tools_only": _lane(0.3, artifact_ok=True),
            "adapter_tools": _lane(0.4, artifact_ok=True),
            "full": _lane(0.4, passed=False, artifact_ok=True),
            "full_repaired": _lane(0.8, passed=True, artifact_ok=True),
            "full_with_adapter": _lane(0.35, passed=False, artifact_ok=True),
            "full_with_adapter_repaired": _lane(0.9, passed=True, artifact_ok=True),
        },
    }]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["full_lane"] == "full_repaired"
    assert gate["full_adapter_lane"] == "full_with_adapter_repaired"
    assert gate["system_score_gate_passed"] is True
    assert gate["production_quality_gate_passed"] is True


def test_domain_gate_selects_original_when_repair_regresses(tmp_path):
    rows = [
        {
            "task_id": "a",
            "title": "A",
            "lanes": {
                "base": _lane(0.2),
                "tools_only": _lane(0.3, artifact_ok=True),
                "adapter_tools": _lane(0.3, artifact_ok=True),
                "full": _lane(0.8, passed=True, artifact_ok=True),
                "full_repaired": _lane(0.4, passed=False, artifact_ok=True),
                "full_with_adapter": _lane(0.7, passed=True, artifact_ok=True),
                "full_with_adapter_repaired": _lane(0.9, passed=True, artifact_ok=True),
            },
        },
        {
            "task_id": "b",
            "title": "B",
            "lanes": {
                "base": _lane(0.2),
                "tools_only": _lane(0.3, artifact_ok=True),
                "adapter_tools": _lane(0.3, artifact_ok=True),
                "full": _lane(0.6, passed=True, artifact_ok=True),
                "full_repaired": _lane(0.85, passed=True, artifact_ok=True),
                "full_with_adapter": _lane(0.7, passed=True, artifact_ok=True),
                "full_with_adapter_repaired": _lane(0.7, passed=True, artifact_ok=True),
            },
        },
    ]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["full_lane"] == "per_case_selected"
    assert gate["full_adapter_lane"] == "per_case_selected"
    assert gate["rows"][0]["full_selected_from"] == "full"
    assert gate["rows"][1]["full_selected_from"] == "full_repaired"
    assert gate["rows"][0]["full_adapter_selected_from"] == "full_with_adapter_repaired"
    assert gate["rows"][1]["full_adapter_selected_from"] == "full_with_adapter"


def test_domain_gate_recomputes_stale_selected_alias(tmp_path):
    rows = [{
        "task_id": "a",
        "title": "A",
        "lanes": {
            "base": _lane(0.2),
            "tools_only": _lane(0.3, artifact_ok=True),
            "adapter_tools": _lane(0.3, artifact_ok=True),
            "full": _lane(0.4, passed=False, artifact_ok=True),
            "full_repaired": _lane(0.8, passed=True, artifact_ok=True),
            "full_selected": {
                "selected_from": "full",
                "domain_validation": {"score": 0.4, "passed": False, "issues": []},
                "artifact_validation": {"passed": True, "issues": []},
            },
            "full_with_adapter": _lane(0.5, passed=False, artifact_ok=True),
            "full_with_adapter_repaired": _lane(0.9, passed=True, artifact_ok=True),
            "full_with_adapter_selected": {
                "selected_from": "full_with_adapter",
                "domain_validation": {"score": 0.5, "passed": False, "issues": []},
                "artifact_validation": {"passed": True, "issues": []},
            },
        },
    }]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["rows"][0]["full_selected_from"] == "full_repaired"
    assert gate["rows"][0]["full_adapter_selected_from"] == "full_with_adapter_repaired"
    assert gate["rows"][0]["full"] == 0.8
    assert gate["rows"][0]["full_with_adapter_delta_vs_full"] == 0.1
    assert gate["production_quality_gate_passed"] is True


def test_domain_gate_fails_system_learning_on_executable_failure(tmp_path):
    rows = [{
        "task_id": "sql",
        "title": "SQL",
        "lanes": {
            "base": _sql_lane(0.2, sql_ok=False),
            "tools_only": _sql_lane(0.3, sql_ok=True),
            "adapter_tools": _sql_lane(0.3, sql_ok=True),
            "full": _sql_lane(0.8, sql_ok=False, passed=False),
            "full_with_adapter": _sql_lane(0.85, sql_ok=False, passed=False),
        },
    }]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["system_score_gate_passed"] is True
    assert gate["executable_failure_tasks"] == 1
    assert gate["system_learning_gate_passed"] is False
    assert gate["production_quality_gate_passed"] is False


def test_domain_gate_counts_spreadsheet_failure_as_executable(tmp_path):
    rows = [{
        "task_id": "sheet",
        "title": "Sheet",
        "lanes": {
            "base": _spreadsheet_lane(0.2, spreadsheet_ok=False),
            "tools_only": _spreadsheet_lane(0.3, spreadsheet_ok=True),
            "adapter_tools": _spreadsheet_lane(0.3, spreadsheet_ok=True),
            "full": _spreadsheet_lane(0.8, spreadsheet_ok=False, passed=False),
            "full_with_adapter": _spreadsheet_lane(0.85, spreadsheet_ok=False, passed=False),
        },
    }]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["system_score_gate_passed"] is True
    assert gate["executable_failure_tasks"] == 1
    assert gate["system_learning_gate_passed"] is False
    assert gate["production_quality_gate_passed"] is False


def test_domain_gate_can_select_sql_tool_lane(tmp_path):
    rows = [{
        "task_id": "sql",
        "title": "SQL",
        "lanes": {
            "base": _sql_lane(0.2, sql_ok=False),
            "tools_only": _sql_lane(0.3, sql_ok=True),
            "adapter_tools": _sql_lane(0.4, sql_ok=True),
            "full": _sql_lane(0.7, sql_ok=False, passed=False),
            "full_repaired": _sql_lane(0.75, sql_ok=False, passed=False),
            "full_sql_tool": _sql_lane(1.0, sql_ok=True, passed=True),
            "full_with_adapter": _sql_lane(0.7, sql_ok=False, passed=False),
            "full_with_adapter_repaired": _sql_lane(0.75, sql_ok=False, passed=False),
            "full_with_adapter_sql_tool": _sql_lane(1.0, sql_ok=True, passed=True),
        },
    }]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["rows"][0]["full_selected_from"] == "full_sql_tool"
    assert gate["rows"][0]["full_adapter_selected_from"] == "full_with_adapter_sql_tool"
    assert gate["executable_failure_tasks"] == 0
    assert gate["system_learning_gate_passed"] is True


def test_domain_gate_prefers_strict_pass_over_higher_invalid_sql_lane(tmp_path):
    rows = [{
        "task_id": "sql",
        "title": "SQL",
        "lanes": {
            "base": _sql_lane(0.2, sql_ok=True, passed=True),
            "tools_only": _sql_lane(0.3, sql_ok=True),
            "adapter_tools": _sql_lane(0.35, sql_ok=True),
            "full": _sql_lane(0.96, sql_ok=True, passed=False),
            "full_repaired": _sql_lane(0.9, sql_ok=True, passed=True),
            "full_with_adapter": _sql_lane(0.91, sql_ok=True, passed=True),
        },
    }]
    rows[0]["lanes"]["full"]["domain_validation"]["issues"] = ["meta_or_placeholder_language"]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["rows"][0]["full_selected_from"] == "full_repaired"
    assert gate["rows"][0]["strict_failed_lanes"] == []
    assert gate["rows"][0]["meta_failed_lanes"] == []


def test_domain_gate_production_quality_uses_selected_production_lane(tmp_path):
    rows = [{
        "task_id": "sql",
        "title": "SQL",
        "lanes": {
            "base": _sql_lane(0.2, sql_ok=True, passed=True),
            "tools_only": _sql_lane(0.3, sql_ok=True),
            "adapter_tools": _sql_lane(0.35, sql_ok=True),
            "full": _sql_lane(0.9, sql_ok=True, passed=True),
            "full_selected": _sql_lane(0.9, sql_ok=True, passed=True),
            "full_with_adapter": _sql_lane(0.91, sql_ok=True, passed=False),
            "full_with_adapter_selected": _sql_lane(0.91, sql_ok=True, passed=False),
            "production_selected": {
                **_sql_lane(0.9, sql_ok=True, passed=True),
                "selected_from": "full_selected",
            },
        },
    }]
    rows[0]["lanes"]["full_with_adapter"]["domain_validation"]["issues"] = ["meta_or_placeholder_language"]
    rows[0]["lanes"]["full_with_adapter_selected"]["domain_validation"]["issues"] = ["meta_or_placeholder_language"]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["meta_failure_tasks"] == 1
    assert gate["production_meta_failure_tasks"] == 0
    assert gate["production_quality_gate_passed"] is True


def test_domain_gate_can_select_decision_tool_lane(tmp_path):
    rows = [{
        "task_id": "decision",
        "title": "Decision",
        "lanes": {
            "base": _decision_lane(0.2, decision_ok=False),
            "tools_only": _decision_lane(0.3, decision_ok=True),
            "adapter_tools": _decision_lane(0.4, decision_ok=True),
            "full": _decision_lane(0.7, decision_ok=False, passed=False),
            "full_repaired": _decision_lane(0.75, decision_ok=False, passed=False),
            "full_decision_tool": _decision_lane(1.0, decision_ok=True, passed=True),
            "full_with_adapter": _decision_lane(0.7, decision_ok=False, passed=False),
            "full_with_adapter_repaired": _decision_lane(0.75, decision_ok=False, passed=False),
            "full_with_adapter_decision_tool": _decision_lane(1.0, decision_ok=True, passed=True),
        },
    }]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["rows"][0]["full_selected_from"] == "full_decision_tool"
    assert gate["rows"][0]["full_adapter_selected_from"] == "full_with_adapter_decision_tool"
    assert gate["executable_failure_tasks"] == 0
    assert gate["system_learning_gate_passed"] is True


def test_domain_gate_can_select_extracted_decision_tool_lane(tmp_path):
    rows = [{
        "task_id": "decision",
        "title": "Decision",
        "lanes": {
            "base": _decision_lane(0.2, decision_ok=False),
            "tools_only": _decision_lane(0.3, decision_ok=True),
            "adapter_tools": _decision_lane(0.4, decision_ok=True),
            "full": _decision_lane(0.7, decision_ok=False, passed=False),
            "full_repaired": _decision_lane(0.75, decision_ok=False, passed=False),
            "full_extracted_decision_tool": _decision_lane(1.0, decision_ok=True, passed=True),
            "full_with_adapter": _decision_lane(0.7, decision_ok=False, passed=False),
            "full_with_adapter_repaired": _decision_lane(0.75, decision_ok=False, passed=False),
            "full_with_adapter_extracted_decision_tool": _decision_lane(1.0, decision_ok=True, passed=True),
        },
    }]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    gate = evaluate(tmp_path)

    assert gate["rows"][0]["full_selected_from"] == "full_extracted_decision_tool"
    assert gate["rows"][0]["full_adapter_selected_from"] == "full_with_adapter_extracted_decision_tool"
    assert gate["executable_failure_tasks"] == 0
    assert gate["system_learning_gate_passed"] is True
