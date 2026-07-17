import json

from scripts.domain_learning_gdp_style_diversity_audit import audit_gdp_style_diversity


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def _run(tmp_path, domain, tasks):
    pack = tmp_path / f"{domain}_pack"
    run = tmp_path / f"{domain}_run"
    pack.mkdir()
    run.mkdir()
    (pack / "heldout_tasks.json").write_text(json.dumps({"domain": domain, "tasks": tasks}))
    (pack / "training_examples.jsonl").write_text("")
    (run / "manifest_snapshot.json").write_text(json.dumps({
        "pack": str(pack),
        "source_hashes": {"source.md": "abc"},
    }))
    _write_jsonl(run / "records.jsonl", [
        {
            "task_id": task["id"],
            "title": task["title"],
            "lanes": {"full_selected": {"domain_validation": {"passed": True, "score": 1.0, "checks": []}}},
        }
        for task in tasks
    ])
    return {"domain": domain, "run_dir": str(run)}


def _task(task_id, title, prompt, artifact, rubric_suffix, rubric=None):
    if rubric is not None:
        return {
            "id": task_id,
            "title": title,
            "prompt": prompt,
            "requested_artifacts": artifact,
            "rubric": rubric,
        }
    return {
        "id": task_id,
        "title": title,
        "prompt": prompt,
        "requested_artifacts": artifact,
        "rubric": [
            f"Artifact package: {' and '.join(artifact)}.",
            f"Evidence target: {rubric_suffix} source numbers.",
            f"Workflow shape: {rubric_suffix} decision table.",
            f"Risk lens: {rubric_suffix} operational constraint.",
            f"Trace marker: {rubric_suffix} source citation.",
        ],
    }


def _matrix(tmp_path, *, duplicate_prompt=False, duplicate_rubric=False):
    prompt_a = "Prepare a client-ready operating memo for cafe launch staffing with source-backed counts, risk notes, and next decisions."
    prompt_b = "Create a queue recovery PDF for returns backlog triage using lane volumes, escalation limits, and manager decisions."
    prompt_c = "Draft a finance reconciliation workbook for accrual cutoff exceptions with vendor evidence and owner follow-up dates."
    prompt_d = "Write a board-ready customer update about mobile reliability using incident numbers, repair commitments, and next asks."
    ops_1_rubric = _task("ops_1", "Cafe Launch", prompt_a, ["docx", "xlsx"], "cafe launch")["rubric"]
    ops_2_rubric = [
        "Queue artifact: PDF recovery packet.",
        "Backlog measure: returns lane aging buckets.",
        "Escalation rule: supervisor threshold and cutoff.",
        "Customer impact: refund delay and recontact risk.",
        "Decision ask: approve recovery staffing.",
    ]
    fin_1_rubric = [
        "Workbook artifact: accrual cutoff exception sheet.",
        "Accounting evidence: invoice date and service period.",
        "Control owner: finance lead and review date.",
        "Journal action: accrue, defer, or investigate.",
        "Audit trail: vendor support citation.",
    ]
    fin_2_rubric = [
        "Memo artifact: reliability customer update.",
        "Incident metric: failed sync count and recovery time.",
        "Commitment language: repair window and owner.",
        "Tone rule: direct, measurable, and calm.",
        "Next ask: approve customer communication.",
    ]
    if duplicate_prompt:
        prompt_b = prompt_a
    if duplicate_rubric:
        ops_2_rubric = list(ops_1_rubric)
    runs = [
        _run(tmp_path, "field_ops_v1", [
            _task("ops_1", "Cafe Launch", prompt_a, ["docx", "xlsx"], "cafe launch", rubric=ops_1_rubric),
            _task("ops_2", "Returns Recovery", prompt_b, ["pdf"], "returns recovery", rubric=ops_2_rubric),
        ]),
        _run(tmp_path, "finance_recon_v1", [
            _task("fin_1", "Accrual Cutoff", prompt_c, ["docx", "xlsx"], "accrual cutoff", rubric=fin_1_rubric),
            _task("fin_2", "Reliability Update", prompt_d, ["docx"], "mobile reliability", rubric=fin_2_rubric),
        ]),
    ]
    return {"aggregate": {"n_runs": 2, "n_cases": 4}, "runs": runs}


def test_gdp_style_diversity_audit_passes_varied_cases(tmp_path):
    payload = audit_gdp_style_diversity(
        _matrix(tmp_path),
        min_non_tool_cases=4,
        min_families=2,
        min_cases_per_family=2,
        min_artifact_signatures=3,
    )

    assert payload["status"] == "gdp_style_diversity_verified"
    assert payload["passed"] is True
    assert payload["summary"]["non_tool_cases"] == 4
    assert payload["summary"]["duplicate_prompt_groups"] == 0
    assert payload["summary"]["high_similarity_pairs"] == 0


def test_gdp_style_diversity_audit_fails_duplicate_prompts(tmp_path):
    payload = audit_gdp_style_diversity(
        _matrix(tmp_path, duplicate_prompt=True),
        min_non_tool_cases=4,
        min_families=2,
        min_cases_per_family=2,
        min_artifact_signatures=3,
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["case_identifiers_prompts_and_rubrics_are_unique"]["passed"] is False


def test_gdp_style_diversity_audit_fails_duplicate_rubrics(tmp_path):
    payload = audit_gdp_style_diversity(
        _matrix(tmp_path, duplicate_rubric=True),
        min_non_tool_cases=4,
        min_families=2,
        min_cases_per_family=2,
        min_artifact_signatures=3,
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["case_identifiers_prompts_and_rubrics_are_unique"]["passed"] is False


def test_gdp_style_diversity_audit_fails_family_spread(tmp_path):
    payload = audit_gdp_style_diversity(
        _matrix(tmp_path),
        min_non_tool_cases=4,
        min_families=3,
        min_cases_per_family=2,
        min_artifact_signatures=3,
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_family_spread"]["passed"] is False
