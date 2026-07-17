import json

from scripts.domain_learning_open_ended_source_mutation_audit import (
    audit_open_ended_source_mutations,
    mutate_source_backed_terms,
)


def _write_pack(pack_dir, task):
    pack_dir.mkdir(parents=True)
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({
        "domain": "open_domain",
        "tasks": [task],
    }))


def _write_run(run_dir, pack_dir, task, lane):
    run_dir.mkdir(parents=True)
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({
        "pack": str(pack_dir),
        "domain": "open_domain",
    }))
    (run_dir / "records.jsonl").write_text(json.dumps({
        "task_id": task["id"],
        "lanes": {"production_selected": lane},
    }) + "\n")


def _task():
    return {
        "id": "open_holdout_001",
        "title": "Open Holdout",
        "requested_artifacts": [],
        "required_sections": ["Evidence"],
        "must_include": ["[Source Handbook]", "42%", "June 17"],
        "expected_facts": [
            {
                "name": "retention rate",
                "accepted_any": ["42%"],
                "forbidden_any": ["24%"],
            }
        ],
    }


def _clean_lane(text=None):
    return {
        "deliverable": text or "## Evidence\n[Source Handbook] says the retention rate is 42% on June 17.",
        "artifacts": {},
        "artifact_validation": None,
        "domain_validation": {"passed": True, "score": 1.0, "issues": [], "checks": []},
    }


def _write_matrix(path, run_dir):
    path.write_text(json.dumps({"runs": [{"domain": "open_domain", "run_dir": str(run_dir)}]}))


def test_mutate_source_backed_terms_swaps_citations_and_facts():
    mutated, mutations = mutate_source_backed_terms(
        _task(),
        "## Evidence\n[Source Handbook] says the retention rate is 42% on June 17.",
    )

    assert "[Source Handbook]" not in mutated
    assert "24%" in mutated or "999-source-decoy" in mutated
    assert {item["kind"] for item in mutations} >= {"source_label_swap", "expected_fact_swap"}


def test_open_ended_source_mutation_audit_passes_when_mutation_breaks_validation(tmp_path):
    task = _task()
    pack = tmp_path / "pack"
    run = tmp_path / "run"
    _write_pack(pack, task)
    _write_run(run, pack, task, _clean_lane())
    matrix = tmp_path / "matrix.json"
    _write_matrix(matrix, run)

    payload = audit_open_ended_source_mutations(matrix, min_cases=1)

    assert payload["status"] == "open_ended_source_mutation_passed"
    assert payload["summary"]["cases"] == 1
    assert payload["summary"]["mutated_passes"] == 0
    assert payload["cases"][0]["mutations_applied"] > 0


def test_open_ended_source_mutation_audit_fails_without_source_backed_terms(tmp_path):
    task = {
        "id": "open_holdout_001",
        "title": "Open Holdout",
        "requested_artifacts": [],
        "required_sections": [],
        "must_include": ["policy"],
    }
    pack = tmp_path / "pack"
    run = tmp_path / "run"
    _write_pack(pack, task)
    _write_run(run, pack, task, _clean_lane("Generic answer with policy."))
    matrix = tmp_path / "matrix.json"
    _write_matrix(matrix, run)

    payload = audit_open_ended_source_mutations(matrix, min_cases=1)

    assert payload["status"] == "open_ended_source_mutation_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_mutations_applied_every_case"]["passed"] is False
    assert checks["mutated_outputs_fail_validation"]["passed"] is False


def test_open_ended_source_mutation_audit_excludes_non_textual_lanes(tmp_path):
    task = _task()
    pack = tmp_path / "pack"
    run = tmp_path / "run"
    _write_pack(pack, task)
    _write_run(run, pack, task, _clean_lane("%PDF-1.7\nbinary-ish"))
    matrix = tmp_path / "matrix.json"
    _write_matrix(matrix, run)

    payload = audit_open_ended_source_mutations(matrix, min_cases=1)

    assert payload["status"] == "open_ended_source_mutation_failed"
    assert payload["summary"]["cases"] == 0
    assert payload["exclusions"][0]["reason"] == "no_clean_textual_lane"
