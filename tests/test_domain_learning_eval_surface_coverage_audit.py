import json

from scripts.domain_learning_eval_surface_coverage_audit import audit_eval_surface


def _lane(score, passed, checks):
    issues = [check["name"] for check in checks if not check["passed"]]
    return {
        "domain_validation": {
            "score": score,
            "passed": passed,
            "earned": len(checks) - len(issues),
            "total": len(checks),
            "issues": issues,
            "checks": checks,
        },
        "artifact_validation": {"passed": True, "issues": []},
    }


def _checks(*, selected=True, shallow=False, no_source=False, executable="decision"):
    names = [
        "artifact_docx",
        "section_objective",
        "section_policy_read",
        "table_columns_claim_id_decision",
        "include_policy_card",
        "fact_policy_limit",
        "include_any_receipt_present_receipt",
        "forbid_unlimited_reimbursement",
    ]
    if executable == "sql":
        names.extend([
            "sql_query_present",
            "sql_executes",
            "sql_columns_activation_by_channel",
            "sql_required_row_activation_by_channel",
        ])
    elif executable == "spreadsheet":
        names.extend([
            "spreadsheet_artifact_present",
            "spreadsheet_workbook_opens",
            "spreadsheet_required_columns",
            "spreadsheet_required_row_vendor",
        ])
    else:
        names.extend([
            "decision_json_present",
            "decision_required_fields",
            "decision_required_row_claim_a",
            "decision_required_row_claim_b",
        ])
    if no_source:
        names = [name for name in names if not name.startswith(("include_", "include_any_", "fact_", "no_conflict_"))]
    if shallow:
        names = names[:6]
    return [{"name": name, "passed": selected, "detail": name} for name in names]


def _tool_checks(selected=True):
    names = [
        "json_plan_present",
        "tool_name",
        "input_a",
        "input_b",
        "input_c",
        "input_d",
        "input_e",
        "tool_executed",
        "result_x",
        "result_y",
        "result_z",
        "result_ok",
    ]
    return [{"name": name, "passed": selected, "detail": name} for name in names]


def _matrix(tmp_path, *, selected_passed=True, shallow=False, no_source=False):
    domain_dir = tmp_path / "domain"
    domain_dir.mkdir()
    records = []
    for idx in range(20):
        executable = "sql" if idx < 4 else ("spreadsheet" if idx < 8 else "decision")
        selected_checks = _checks(
            selected=selected_passed,
            shallow=shallow,
            no_source=no_source,
            executable=executable,
        )
        records.append({
            "task_id": f"case_{idx}",
            "rubric": ["artifact", "sections", "sources"],
            "lanes": {
                "base": _lane(0.2, False, _checks(selected=False, executable=executable)),
                "full_selected": _lane(1.0 if selected_passed else 0.7, selected_passed, selected_checks),
            },
        })
    (domain_dir / "records.jsonl").write_text("\n".join(json.dumps(row) for row in records) + "\n")

    tool_dir = tmp_path / "tool"
    tool_dir.mkdir()
    tool_records = []
    for idx in range(80):
        tool_records.append({
            "task_id": f"tool_{idx}",
            "lanes": {
                "base_tool": _lane(0.2, False, _tool_checks(selected=False)),
                "source_tool_induced_guard": _lane(1.0, True, _tool_checks(selected=True)),
            },
        })
    (tool_dir / "records.jsonl").write_text("\n".join(json.dumps(row) for row in tool_records) + "\n")

    return {
        "aggregate": {"n_runs": 2, "n_cases": 100},
        "runs": [
            {"domain": "domain", "run_dir": str(domain_dir)},
            {"domain": "tool", "run_dir": str(tool_dir)},
        ],
    }


def test_eval_surface_coverage_audit_passes(tmp_path):
    payload = audit_eval_surface(_matrix(tmp_path))

    assert payload["status"] == "eval_surface_coverage_verified"
    assert payload["passed"] is True
    assert payload["summary"]["rubric_cases"] == 20
    assert payload["summary"]["executable_cases"] == 100
    assert payload["summary"]["category_counts"]["spreadsheet_execution"] == 4


def test_eval_surface_coverage_fails_selected_failure(tmp_path):
    payload = audit_eval_surface(_matrix(tmp_path, selected_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selected_outputs_pass_full_validator_surface"]["passed"] is False


def test_eval_surface_coverage_fails_shallow_validator(tmp_path):
    payload = audit_eval_surface(_matrix(tmp_path, shallow=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["validator_depth_is_not_shallow"]["passed"] is False


def test_eval_surface_coverage_fails_missing_source_surface(tmp_path):
    payload = audit_eval_surface(_matrix(tmp_path, no_source=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["rubric_tasks_cover_artifact_structure_source_and_safety"]["passed"] is False
