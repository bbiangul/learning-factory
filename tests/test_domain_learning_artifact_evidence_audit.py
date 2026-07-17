import json

from learning_core.learning.documents import markdown_to_docx, markdown_to_xlsx
from scripts.domain_learning_artifact_evidence_audit import audit_artifact_evidence


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def _validation(check_names=None):
    check_names = check_names or ["artifact_docx"]
    return {
        "score": 1.0,
        "passed": True,
        "checks": [{"name": name, "passed": True} for name in check_names],
        "issues": [],
    }


def _lane(artifacts, check_names=None):
    return {
        "deliverable": "ready response",
        "domain_validation": _validation(check_names),
        "artifact_validation": {"requested_artifacts": sorted(artifacts), "passed": True, "issues": []},
        "artifacts": artifacts,
    }


def _write_docx(path, text):
    return markdown_to_docx(text, path)


def _write_xlsx(path, text):
    return markdown_to_xlsx(text, path)


def _open_task(task_id):
    return {
        "id": task_id,
        "title": "Open Work Sample",
        "requested_artifacts": ["docx"],
        "prompt": "Prepare a source-grounded memo.",
        "required_sections": ["Objective", "Decision"],
        "table_columns": [["Item", "Decision"]],
        "must_include": ["[Handbook]", "42"],
        "forbidden_terms": ["placeholder"],
        "rubric": [
            "Provides a DOCX artifact.",
            "Includes Objective and Decision sections plus Item and Decision columns.",
            "Uses source facts and cites Handbook.",
            "Avoids placeholders.",
        ],
    }


def _sql_task(task_id):
    task = _open_task(task_id)
    task["rubric"].append("Includes executable SQLite SQL in a fenced sql block.")
    task["sql_validation"] = {"checks": [{"expected_columns": ["item"], "required_rows": [{"item": "A"}]}]}
    return task


def _finance_task(task_id):
    task = {
        "id": task_id,
        "title": "Finance Work Sample",
        "requested_artifacts": ["docx", "xlsx"],
        "prompt": "Prepare a finance memo and workbook.",
        "required_sections": ["Objective", "Decision JSON"],
        "table_columns": [["item_id", "decision", "amount"]],
        "must_include": ["[Finance Policy]", "A-1"],
        "forbidden_terms": ["placeholder"],
        "rubric": [
            "Provides DOCX and XLSX artifacts.",
            "Includes standard finance sections.",
            "Includes a fenced JSON decision state.",
            "The XLSX workbook contains the exact required reconciliation rows.",
        ],
        "decision_validation": {
            "result_key": "rows",
            "required_fields": ["item_id", "decision", "amount"],
            "required_rows": [{"item_id": "A-1", "decision": "clear", "amount": 0}],
        },
        "spreadsheet_validation": {
            "required_columns": ["item_id", "decision", "amount"],
            "min_rows": 1,
            "required_rows": [{"item_id": "A-1", "decision": "clear", "amount": 0}],
        },
    }
    return task


def _check_names_for_task(task):
    checks = [
        "artifact_docx",
        "section_objective",
        "section_decision",
        "table_columns_item_decision",
        "include_handbook",
        "fact_answer",
        "forbid_placeholder",
    ]
    if task.get("sql_validation"):
        checks.extend(["sql_query_present", "sql_executes", "sql_required_row_item_a"])
    if task.get("decision_validation"):
        checks.extend(["decision_json_present", "decision_required_fields", "decision_required_row_item_a"])
    if task.get("spreadsheet_validation"):
        checks.extend([
            "artifact_xlsx",
            "spreadsheet_artifact_present",
            "spreadsheet_workbook_opens",
            "spreadsheet_required_columns",
            "spreadsheet_required_row_item_a",
        ])
    return checks


def _write_run(tmp_path, domain, tasks, artifact_texts):
    run_dir = tmp_path / f"run_{domain}"
    pack_dir = tmp_path / f"pack_{domain}"
    artifact_dir = run_dir / "artifacts"
    run_dir.mkdir()
    pack_dir.mkdir()
    artifact_dir.mkdir()
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({"tasks": tasks}))
    _write_jsonl(pack_dir / "training_examples.jsonl", [{"id": "train", "input": "different", "ideal_output": "ok"}])
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({
        "domain": domain,
        "pack": str(pack_dir),
        "source_hashes": {"source.md": "hash"},
    }))
    records = []
    for task in tasks:
        artifacts = {}
        texts = artifact_texts[task["id"]]
        if "docx" in task["requested_artifacts"]:
            artifacts["docx"] = _write_docx(artifact_dir / f"{task['id']}.docx", texts["docx"])
        if "xlsx" in task["requested_artifacts"]:
            artifacts["xlsx"] = _write_xlsx(artifact_dir / f"{task['id']}.xlsx", texts["xlsx"])
        records.append({
            "domain": domain,
            "task_id": task["id"],
            "title": task["title"],
            "rubric": task["rubric"],
            "lanes": {
                "base": _lane(artifacts, _check_names_for_task(task)),
                "production_selected": {**_lane(artifacts, _check_names_for_task(task)), "selected_from": "full"},
            },
        })
    _write_jsonl(run_dir / "records.jsonl", records)
    return {"domain": domain, "run_dir": str(run_dir), "n_cases": len(records)}


def _matrix(tmp_path, *, hidden_correct_xlsx=False):
    open_task = _open_task("open_case")
    sql_task = _sql_task("sql_case")
    finance_task = _finance_task("finance_case")
    finance_xlsx = """
| item_id | decision | amount |
|---|---|---:|
| A-1 | clear | 0 |
"""
    if hidden_correct_xlsx:
        finance_xlsx = """
| item_id | decision | amount |
|---|---|---:|
| A-1 | wrong | 99 |

## Verified Decision Table

| item_id | decision | amount |
|---|---|---:|
| A-1 | clear | 0 |
"""
    runs = [
        _write_run(tmp_path, "architect_studio_v1", [open_task], {
            "open_case": {
                "docx": """
## Objective
Use 42 from [Handbook].

## Decision
| Item | Decision |
|---|---|
| 42 | approve |
""",
            },
        }),
        _write_run(tmp_path, "analytics_sql_v1", [sql_task], {
            "sql_case": {
                "docx": """
## Objective
Use 42 from [Handbook].

## Decision
| Item | Decision |
|---|---|
| 42 | approve |

## SQL
```sql
select 'A' as item;
```
""",
            },
        }),
        _write_run(tmp_path, "finance_recon_v1", [finance_task], {
            "finance_case": {
                "docx": """
## Objective
Use A-1 from [Finance Policy].

## Decision JSON
```json
{"rows": [{"item_id": "A-1", "decision": "clear", "amount": 0}]}
```
""",
                "xlsx": finance_xlsx,
            },
        }),
    ]
    return {
        "aggregate": {"n_runs": len(runs), "n_cases": sum(run["n_cases"] for run in runs)},
        "runs": runs,
    }


def _audit(matrix):
    return audit_artifact_evidence(
        matrix,
        min_non_tool_cases=3,
        min_non_tool_families=3,
        min_rubric_items=13,
    )


def test_artifact_evidence_audit_passes_visible_artifacts(tmp_path):
    payload = _audit(_matrix(tmp_path))

    assert payload["passed"] is True
    assert payload["status"] == "artifact_rubric_evidence_verified"
    assert payload["summary"]["unevidenced_rubric_items"] == 0


def test_artifact_evidence_audit_fails_when_correct_xlsx_rows_are_hidden(tmp_path):
    payload = _audit(_matrix(tmp_path, hidden_correct_xlsx=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["all_rubric_items_have_visible_artifact_evidence"]["passed"] is False
    gaps = [
        missing
        for case in checks["all_rubric_items_have_visible_artifact_evidence"]["evidence"]["unevidenced_cases"]
        for item in case["unevidenced_items"]
        for missing in item["missing_evidence"]
    ]
    assert "spreadsheet_execution" in gaps
