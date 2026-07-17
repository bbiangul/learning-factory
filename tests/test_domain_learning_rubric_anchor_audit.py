import json

from scripts.domain_learning_rubric_anchor_audit import audit_rubric_anchors


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def _validation(checks, *, passed=True):
    return {
        "score": 1.0 if passed else 0.2,
        "passed": passed,
        "checks": [{"name": name, "passed": passed, "detail": name} for name in checks],
        "issues": [] if passed else checks,
    }


def _lane(checks, *, artifacts, passed=True):
    return {
        "deliverable": "ready response",
        "domain_validation": _validation(checks, passed=passed),
        "artifact_validation": {"requested_artifacts": artifacts, "passed": True, "issues": []},
        "artifacts": {kind: f"out.{kind}" for kind in artifacts},
    }


def _task(task_id, *, mode):
    artifacts = ["docx", "xlsx"] if mode == "finance" else ["docx"]
    task = {
        "id": task_id,
        "title": f"Task {task_id}",
        "requested_artifacts": artifacts,
        "prompt": "Prepare a source-grounded work sample.",
        "required_sections": ["Objective", "Decision"],
        "table_columns": [["Item", "Decision"]],
        "must_include": ["[Handbook]", "42"],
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


def _checks(*, mode, no_artifact=False, no_source=False, no_executable=False):
    checks = [
        "artifact_docx",
        "section_objective",
        "section_decision",
        "table_columns_item_decision",
        "include_handbook",
        "fact_answer",
        "forbid_placeholder",
    ]
    if no_artifact:
        checks = [name for name in checks if not name.startswith("artifact_")]
    if no_source:
        checks = [name for name in checks if not name.startswith(("include_", "fact_", "include_any_"))]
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


def _write_run(
    tmp_path,
    domain,
    *,
    mode,
    no_artifact=False,
    no_source=False,
    no_executable=False,
):
    run_dir = tmp_path / f"run_{domain}"
    pack_dir = tmp_path / f"pack_{domain}"
    run_dir.mkdir()
    pack_dir.mkdir()
    tasks = [_task(f"{domain}_case_{idx}", mode=mode) for idx in range(2)]
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({"tasks": tasks}))
    _write_jsonl(pack_dir / "training_examples.jsonl", [{"id": "train", "input": "different", "ideal_output": "ok"}])
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({
        "domain": domain,
        "pack": str(pack_dir),
        "source_hashes": {"source.md": "hash"},
    }))
    rows = []
    checks = _checks(mode=mode, no_artifact=no_artifact, no_source=no_source, no_executable=no_executable)
    for task in tasks:
        rows.append({
            "domain": domain,
            "task_id": task["id"],
            "title": task["title"],
            "rubric": task["rubric"],
            "lanes": {
                "base": _lane(checks, artifacts=task["requested_artifacts"], passed=False),
                "production_selected": {
                    **_lane(checks, artifacts=task["requested_artifacts"]),
                    "selected_from": "full",
                },
            },
        })
    _write_jsonl(run_dir / "records.jsonl", rows)
    return {"domain": domain, "run_dir": str(run_dir), "n_cases": len(rows)}


def _matrix(tmp_path, **kwargs):
    runs = [
        _write_run(tmp_path, "architect_studio_v1", mode="open", **kwargs),
        _write_run(tmp_path, "analytics_sql_v1", mode="sql", **kwargs),
        _write_run(tmp_path, "finance_recon_v1", mode="finance", **kwargs),
    ]
    return {
        "aggregate": {"n_runs": len(runs), "n_cases": sum(run["n_cases"] for run in runs)},
        "runs": runs,
    }


def _audit(matrix):
    return audit_rubric_anchors(
        matrix,
        min_non_tool_cases=6,
        min_non_tool_families=3,
        min_rubric_items=28,
    )


def test_rubric_anchor_audit_passes_fixture(tmp_path):
    payload = _audit(_matrix(tmp_path))

    assert payload["passed"] is True
    assert payload["status"] == "rubric_item_anchors_verified"
    assert payload["summary"]["unanchored_rubric_items"] == 0
    assert payload["summary"]["required_anchor_counts"]["source_label"] == 6


def test_rubric_anchor_audit_fails_missing_artifact_anchor(tmp_path):
    payload = _audit(_matrix(tmp_path, no_artifact=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["all_rubric_items_have_item_specific_anchor"]["passed"] is False
    gap = checks["all_rubric_items_have_item_specific_anchor"]["evidence"]["unanchored_cases"][0]
    assert "artifact_type" in gap["unanchored_items"][0]["missing_anchor_kinds"]


def test_rubric_anchor_audit_fails_missing_source_label_anchor(tmp_path):
    payload = _audit(_matrix(tmp_path, no_source=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["all_rubric_items_have_item_specific_anchor"]["passed"] is False
    source_gaps = [
        item
        for case in checks["all_rubric_items_have_item_specific_anchor"]["evidence"]["unanchored_cases"]
        for item in case["unanchored_items"]
        if "source_label" in item["missing_anchor_kinds"]
    ]
    assert source_gaps


def test_rubric_anchor_audit_fails_missing_executable_anchor(tmp_path):
    payload = _audit(_matrix(tmp_path, no_executable=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["all_rubric_items_have_item_specific_anchor"]["passed"] is False
    gaps = [
        missing
        for case in checks["all_rubric_items_have_item_specific_anchor"]["evidence"]["unanchored_cases"]
        for item in case["unanchored_items"]
        for missing in item["missing_anchor_kinds"]
    ]
    assert "sql_execution" in gaps
    assert "decision_execution" in gaps
    assert "spreadsheet_execution" in gaps
