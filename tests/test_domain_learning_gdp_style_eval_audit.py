import json

from scripts.domain_learning_gdp_style_eval_audit import audit_gdp_style_eval_cases


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def _validation(checks, *, score=1.0, passed=True):
    return {
        "score": score,
        "passed": passed,
        "checks": [{"name": name, "passed": passed, "detail": name} for name in checks],
        "issues": [] if passed else checks,
    }


def _lane(checks, *, score=1.0, passed=True, artifacts=None):
    return {
        "deliverable": "ready response",
        "domain_validation": _validation(checks, score=score, passed=passed),
        "artifact_validation": {"requested_artifacts": artifacts or ["docx"], "issues": [], "passed": True},
        "artifacts": {kind: f"out.{kind}" for kind in artifacts or ["docx"]},
    }


def _task(task_id, *, prompt=None, artifacts=None, executable=False):
    prompt = prompt or (
        "Prepare a client-ready work sample with numeric facts 42 and 17, "
        "use the source handbook, cite [Source], include a table, and return decisions."
    )
    task = {
        "id": task_id,
        "title": f"Task {task_id}",
        "requested_artifacts": artifacts or ["docx"],
        "prompt": prompt,
        "required_sections": ["Objective", "Decision"],
        "table_columns": [["Item", "Decision"]],
        "must_include": ["[Source]", "42"],
        "forbidden_terms": ["placeholder"],
        "rubric": ["artifact", "structure", "source"],
    }
    if executable:
        task["sql_validation"] = {"expected_columns": ["item"], "expected_rows": [{"item": "A"}]}
    return task


def _write_run(tmp_path, domain, *, executable=False, training_overlap=False, strong_base=False, artifacts=None):
    run_dir = tmp_path / f"run_{domain}"
    pack_dir = tmp_path / f"pack_{domain}"
    run_dir.mkdir()
    pack_dir.mkdir()
    tasks = [_task(f"{domain}_case_{idx}", executable=executable, artifacts=artifacts) for idx in range(2)]
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({
        "domain": domain,
        "selection_policy": "Frozen hand-authored held-out tasks.",
        "tasks": tasks,
    }))
    train_rows = [{"id": "train_1", "input": "different training prompt", "ideal_output": "different"}]
    if training_overlap:
        train_rows.append({"id": "leak", "input": tasks[0]["prompt"], "ideal_output": "bad leak"})
    _write_jsonl(pack_dir / "training_examples.jsonl", train_rows)
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({
        "pack": str(pack_dir),
        "domain": domain,
        "selection_policy": "Frozen hand-authored held-out tasks.",
        "source_hashes": {"source.md": "hash"},
        "leakage_policy": {
            "train_on_heldout_prompts": False,
            "train_on_heldout_rubrics": False,
        },
    }))
    selected_checks = ["artifact_docx", "section_objective", "include_source", "forbid_bad"]
    if executable:
        selected_checks.append("sql_executes")
    rows = []
    for task in tasks:
        base_score = 0.9 if strong_base else 0.2
        rows.append({
            "domain": domain,
            "task_id": task["id"],
            "title": task["title"],
            "prompt": task["prompt"],
            "rubric": task["rubric"],
            "lanes": {
                "base": _lane(
                    selected_checks,
                    score=base_score,
                    passed=strong_base,
                    artifacts=artifacts,
                ),
                "production_selected": {
                    **_lane(selected_checks, artifacts=artifacts),
                    "selected_from": "full",
                },
            },
        })
    _write_jsonl(run_dir / "records.jsonl", rows)
    return {"domain": domain, "run_dir": str(run_dir), "n_cases": len(rows), "lane_means": {"base": 0.2, "production_selected": 1.0}}


def _matrix(tmp_path, **kwargs):
    runs = [
        _write_run(tmp_path, "architect_studio_v1", artifacts=["docx"], **kwargs),
        _write_run(tmp_path, "analytics_sql_v1", executable=True, artifacts=["pdf"], **kwargs),
    ]
    return {"aggregate": {"n_runs": len(runs), "n_cases": sum(run["n_cases"] for run in runs)}, "runs": runs}


def _audit(matrix):
    return audit_gdp_style_eval_cases(
        matrix,
        min_non_tool_cases=4,
        min_non_tool_families=2,
        min_open_ended_cases=2,
        min_executable_cases=2,
        min_artifact_types=2,
        min_prompt_words=10,
        min_rubric_items=3,
        min_selected_check_count=4,
        max_base_score=0.6,
    )


def test_gdp_style_eval_audit_passes_work_sample_fixture(tmp_path):
    payload = _audit(_matrix(tmp_path))

    assert payload["passed"] is True
    assert payload["status"] == "gdp_style_eval_cases_verified"
    assert payload["summary"]["non_tool_cases"] == 4
    assert payload["summary"]["open_ended_cases"] == 2
    assert payload["summary"]["executable_cases"] == 2


def test_gdp_style_eval_audit_fails_training_overlap(tmp_path):
    payload = _audit(_matrix(tmp_path, training_overlap=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["case_level_gdp_style_criteria_pass"]["passed"] is False
    failures = checks["case_level_gdp_style_criteria_pass"]["evidence"]["failures"]
    assert "no_exact_training_overlap" in failures[0]["failed_criteria"]


def test_gdp_style_eval_audit_fails_when_base_is_not_weak(tmp_path):
    payload = _audit(_matrix(tmp_path, strong_base=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weak_base_and_clean_selected_are_visible_per_case"]["passed"] is False
