import json

from scripts.domain_learning_rubric_traceability_audit import audit_rubric_traceability


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def _validation(checks, *, passed=True):
    return {
        "score": 1.0 if passed else 0.3,
        "passed": passed,
        "checks": [{"name": name, "passed": passed, "detail": name} for name in checks],
        "issues": [] if passed else checks,
    }


def _lane(checks, *, artifacts=None, passed=True):
    artifacts = artifacts or ["docx"]
    return {
        "deliverable": "ready response",
        "domain_validation": _validation(checks, passed=passed),
        "artifact_validation": {"requested_artifacts": artifacts, "issues": [], "passed": True},
        "artifacts": {kind: f"out.{kind}" for kind in artifacts},
    }


def _task(task_id, *, mode):
    task = {
        "id": task_id,
        "title": f"Task {task_id}",
        "requested_artifacts": ["docx", "xlsx"] if mode == "finance" else ["docx"],
        "prompt": "Prepare a client-ready work sample using the source handbook and required facts.",
        "required_sections": ["Objective", "Decision"],
        "table_columns": [["Item", "Decision"]],
        "must_include": ["[Handbook]", "42"],
        "must_include_any": [["red", "yellow"]],
        "expected_facts": [{"name": "answer", "accepted_any": ["42"], "forbidden_any": ["17"]}],
        "forbidden_terms": ["placeholder"],
        "rubric": [
            "Provides a DOCX artifact.",
            "Includes standard memo sections and required columns.",
            "Uses source facts and cites Handbook.",
            "Avoids placeholders.",
        ],
    }
    if mode == "sql":
        task["rubric"].append("Includes executable SQLite SQL in a fenced sql block.")
        task["sql_validation"] = {"checks": [{"expected_columns": ["item"], "required_rows": [{"item": "A"}]}]}
    if mode == "finance":
        task["rubric"].extend([
            "Includes a fenced JSON decision state.",
            "The XLSX workbook contains the exact required reconciliation rows.",
        ])
        task["decision_validation"] = {"required_fields": ["item", "decision"], "required_rows": [{"item": "A"}]}
        task["spreadsheet_validation"] = {"required_columns": ["item", "decision"], "required_rows": [{"item": "A"}]}
    return task


def _checks(*, mode, no_source=False, no_executable=False):
    checks = [
        "artifact_docx",
        "section_objective",
        "section_decision",
        "table_columns_item_decision",
        "include_handbook",
        "fact_answer",
        "include_any_red_yellow",
        "forbid_placeholder",
    ]
    if no_source:
        checks = [
            name
            for name in checks
            if not name.startswith(("include_", "include_any_", "fact_", "no_conflict_"))
        ]
    if not no_executable and mode == "sql":
        checks.extend(["sql_query_present", "sql_executes", "sql_required_row_item_a"])
    if not no_executable and mode == "finance":
        checks.extend([
            "artifact_xlsx",
            "decision_json_present",
            "decision_required_fields",
            "decision_required_row_item_a",
            "spreadsheet_artifact_present",
            "spreadsheet_workbook_opens",
            "spreadsheet_required_columns",
            "spreadsheet_required_row_item_a",
        ])
    return checks


def _write_run(tmp_path, domain, *, mode, no_source=False, no_executable=False):
    run_dir = tmp_path / f"run_{domain}"
    pack_dir = tmp_path / f"pack_{domain}"
    run_dir.mkdir()
    pack_dir.mkdir()
    tasks = [_task(f"{domain}_case_{idx}", mode=mode) for idx in range(2)]
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({
        "domain": domain,
        "selection_policy": "Frozen held-out tasks.",
        "tasks": tasks,
    }))
    _write_jsonl(pack_dir / "training_examples.jsonl", [{"id": "train", "input": "different", "ideal_output": "ok"}])
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({
        "domain": domain,
        "pack": str(pack_dir),
        "source_hashes": {"source.md": "hash"},
    }))
    rows = []
    selected_checks = _checks(mode=mode, no_source=no_source, no_executable=no_executable)
    for task in tasks:
        rows.append({
            "domain": domain,
            "task_id": task["id"],
            "title": task["title"],
            "rubric": task["rubric"],
            "lanes": {
                "base": _lane(selected_checks, passed=False, artifacts=task["requested_artifacts"]),
                "production_selected": {
                    **_lane(selected_checks, artifacts=task["requested_artifacts"]),
                    "selected_from": "full",
                },
            },
        })
    _write_jsonl(run_dir / "records.jsonl", rows)
    return {"domain": domain, "run_dir": str(run_dir), "n_cases": len(rows)}


def _matrix(tmp_path, *, no_source=False, no_executable=False):
    runs = [
        _write_run(tmp_path, "architect_studio_v1", mode="open", no_source=no_source),
        _write_run(tmp_path, "analytics_sql_v1", mode="sql", no_source=no_source, no_executable=no_executable),
        _write_run(tmp_path, "finance_recon_v1", mode="finance", no_source=no_source, no_executable=no_executable),
    ]
    return {
        "aggregate": {"n_runs": len(runs), "n_cases": sum(run["n_cases"] for run in runs)},
        "runs": runs,
    }


def _audit(matrix):
    return audit_rubric_traceability(
        matrix,
        min_non_tool_cases=6,
        min_non_tool_families=3,
        min_rubric_items=28,
    )


def test_rubric_traceability_passes_fixture(tmp_path):
    payload = _audit(_matrix(tmp_path))

    assert payload["passed"] is True
    assert payload["status"] == "rubric_traceability_verified"
    assert payload["summary"]["untraced_rubric_items"] == 0
    assert payload["summary"]["category_expected_counts"]["sql_execution"] == 2
    assert payload["summary"]["category_expected_counts"]["spreadsheet_execution"] == 2


def test_rubric_traceability_fails_missing_source_hooks(tmp_path):
    payload = _audit(_matrix(tmp_path, no_source=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["all_rubric_items_have_validator_or_schema_trace"]["passed"] is False
    first_gap = checks["all_rubric_items_have_validator_or_schema_trace"]["evidence"]["untraced_cases"][0]
    assert first_gap["untraced_items"][0]["missing_categories"] == ["source_fact"]


def test_rubric_traceability_fails_missing_executable_hooks(tmp_path):
    payload = _audit(_matrix(tmp_path, no_executable=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["required_trace_categories_fully_evidenced"]["passed"] is False
    assert "sql_execution" in checks["required_trace_categories_fully_evidenced"]["evidence"]["category_gaps"]
