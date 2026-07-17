import json

from scripts.domain_learning_gdp_style_semantic_coverage_audit import (
    audit_gdp_style_semantic_coverage,
)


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
    _write_jsonl(run / "records.jsonl", [{"task_id": task["id"]} for task in tasks])
    return {"domain": domain, "run_dir": str(run)}


def _task(task_id, title, prompt, artifacts, rubric):
    return {
        "id": task_id,
        "title": title,
        "prompt": prompt,
        "requested_artifacts": artifacts,
        "rubric": rubric,
    }


def _matrix(tmp_path, *, duplicate_intent=False, unclassified=False):
    cafe_prompt = (
        "Prepare a Word memo plus xlsx staffing table for a cafe service-window "
        "plan with allergy escalation, bottleneck trigger, risk mitigation, and cited handbook sources."
    )
    returns_prompt = (
        "Create a PDF queue recovery plan for the returns desk with queue triage, "
        "supervisor trigger, risk mitigation, and cited handbook sources."
    )
    returns_title = "Returns Recovery"
    returns_artifacts = ["pdf"]
    returns_rubric = [
        "Uses queue recovery triage categories.",
        "Names supervisor trigger.",
        "Includes risks, mitigations, and decisions needed.",
        "Cites source handbook.",
        "Includes a fenced JSON ops_state block.",
    ]
    if duplicate_intent:
        returns_title = "Cafe Launch Duplicate"
        returns_prompt = cafe_prompt
        returns_artifacts = ["docx", "xlsx"]
        returns_rubric = [
            "Uses a staffing table with service-window trigger.",
            "Names allergy escalation owner.",
            "Includes bottleneck risk and decisions needed.",
            "Cites source handbook.",
            "Includes a fenced JSON ops_state block.",
        ]
    if unclassified:
        returns_title = "General Situation"
        returns_prompt = "Write something useful about the situation."
        returns_artifacts = ["pdf"]
        returns_rubric = [
            "Provides the requested file.",
            "Uses clear language.",
            "Includes a short summary.",
            "Avoids placeholders.",
            "Mentions next steps.",
        ]
    runs = [
        _run(tmp_path, "field_ops_v1", [
            _task(
                "ops_1",
                "Cafe Launch",
                cafe_prompt,
                ["docx", "xlsx"],
                [
                    "Uses a staffing table with service-window trigger.",
                    "Names allergy escalation owner.",
                    "Includes bottleneck risk and decisions needed.",
                    "Cites source handbook.",
                    "Includes a fenced JSON ops_state block.",
                ],
            ),
            _task(
                "ops_2",
                returns_title,
                returns_prompt,
                returns_artifacts,
                returns_rubric,
            ),
        ]),
        _run(tmp_path, "finance_recon_v1", [
            _task(
                "fin_1",
                "Accrual Cutoff",
                "Prepare a Word memo and Excel workbook for June accrual cutoff with uninvoiced June service, variance checks, and cited close policy.",
                ["docx", "xlsx"],
                [
                    "Accrues June uninvoiced work only.",
                    "Calculates variance and includes exact required accrual rows.",
                    "Includes a fenced JSON decision state.",
                    "Cites close policy.",
                    "Uses workbook rows.",
                ],
            ),
            _task(
                "fin_2",
                "Cash Application",
                "Prepare a Word memo and Excel workbook for cash application with remittance matching, variance handling, suspense routing, and cited cash application rules.",
                ["docx", "xlsx"],
                [
                    "Clears exact remittance.",
                    "Partial-applies short payments.",
                    "Sends missing remittance to suspense.",
                    "Includes a fenced JSON decision state.",
                    "The workbook contains exact required cash application rows.",
                ],
            ),
        ]),
    ]
    return {"aggregate": {"n_runs": 2, "n_cases": 4}, "runs": runs}


def test_gdp_style_semantic_coverage_passes_varied_fixture(tmp_path):
    payload = audit_gdp_style_semantic_coverage(
        _matrix(tmp_path),
        min_non_tool_cases=4,
        min_families=2,
        min_case_intents=4,
        min_case_intents_per_family=2,
        min_workflow_intents=2,
        min_reasoning_modes=5,
        min_artifact_roles=4,
    )

    assert payload["status"] == "gdp_style_semantic_coverage_verified"
    assert payload["passed"] is True
    assert payload["summary"]["specific_intent_count"] == 4
    assert payload["summary"]["duplicate_semantic_signature_groups"] == 0
    assert payload["summary"]["unclassified_cases"] == 0


def test_gdp_style_semantic_coverage_fails_duplicate_semantic_signature(tmp_path):
    payload = audit_gdp_style_semantic_coverage(
        _matrix(tmp_path, duplicate_intent=True),
        min_non_tool_cases=4,
        min_families=2,
        min_case_intents=4,
        min_case_intents_per_family=2,
        min_workflow_intents=2,
        min_reasoning_modes=5,
        min_artifact_roles=4,
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["semantic_signatures_are_not_reused"]["passed"] is False


def test_gdp_style_semantic_coverage_fails_unclassified_case(tmp_path):
    payload = audit_gdp_style_semantic_coverage(
        _matrix(tmp_path, unclassified=True),
        min_non_tool_cases=4,
        min_families=2,
        min_case_intents=4,
        min_case_intents_per_family=2,
        min_workflow_intents=2,
        min_reasoning_modes=5,
        min_artifact_roles=4,
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["specific_case_intents_cover_each_gdp_style_case"]["passed"] is False
