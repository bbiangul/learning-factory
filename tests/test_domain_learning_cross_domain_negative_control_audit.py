import json

from scripts.domain_learning_cross_domain_negative_control_audit import (
    audit_cross_domain_negative_controls,
)


def _write_domain_run(root, domain, task, output_text, *, clean=True):
    pack_dir = root / "packs" / domain
    run_dir = root / "runs" / domain
    pack_dir.mkdir(parents=True)
    run_dir.mkdir(parents=True)
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({
        "domain": domain,
        "tasks": [task],
    }))
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({
        "pack": str(pack_dir),
        "domain": domain,
    }))
    record = {
        "domain": domain,
        "task_id": task["id"],
        "lanes": {
            "production_selected": {
                "deliverable": output_text,
                "artifacts": {},
                "artifact_validation": None,
                "domain_validation": {
                    "passed": clean,
                    "score": 1.0 if clean else 0.0,
                    "issues": [] if clean else ["include_missing"],
                    "checks": [],
                },
            }
        },
    }
    (run_dir / "records.jsonl").write_text(json.dumps(record) + "\n")
    return {"domain": domain, "run_dir": str(run_dir)}


def _write_matrix(path, runs):
    path.write_text(json.dumps({"runs": runs}))


def test_cross_domain_negative_control_passes_when_wrong_domains_fail(tmp_path):
    alpha_task = {
        "id": "alpha_holdout",
        "title": "Alpha",
        "requested_artifacts": [],
        "required_sections": ["Alpha Section"],
        "must_include": ["alpha-token"],
    }
    beta_task = {
        "id": "beta_holdout",
        "title": "Beta",
        "requested_artifacts": [],
        "required_sections": ["Beta Section"],
        "must_include": ["beta-token"],
    }
    runs = [
        _write_domain_run(tmp_path, "alpha", alpha_task, "## Alpha Section\nalpha-token"),
        _write_domain_run(tmp_path, "beta", beta_task, "## Beta Section\nbeta-token"),
    ]
    matrix_path = tmp_path / "matrix.json"
    _write_matrix(matrix_path, runs)

    payload = audit_cross_domain_negative_controls(
        matrix_path,
        min_domain_runs=2,
        min_cross_validations=2,
    )

    assert payload["status"] == "cross_domain_negative_control_passed"
    assert payload["summary"]["cross_domain_validations"] == 2
    assert payload["summary"]["wrong_domain_passes"] == 0


def test_cross_domain_negative_control_fails_when_wrong_domain_passes(tmp_path):
    alpha_task = {
        "id": "alpha_holdout",
        "title": "Alpha",
        "requested_artifacts": [],
        "must_include": ["alpha-token"],
    }
    permissive_beta_task = {
        "id": "beta_holdout",
        "title": "Beta",
        "requested_artifacts": [],
        "must_include": ["alpha-token"],
    }
    runs = [
        _write_domain_run(tmp_path, "alpha", alpha_task, "alpha-token"),
        _write_domain_run(tmp_path, "beta", permissive_beta_task, "alpha-token"),
    ]
    matrix_path = tmp_path / "matrix.json"
    _write_matrix(matrix_path, runs)

    payload = audit_cross_domain_negative_controls(
        matrix_path,
        min_domain_runs=2,
        min_cross_validations=2,
    )

    assert payload["status"] == "cross_domain_negative_control_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_wrong_domain_outputs_pass_target_validators"]["passed"] is False
    assert payload["summary"]["wrong_domain_passes"] == 2


def test_cross_domain_negative_control_requires_clean_source_outputs(tmp_path):
    alpha_task = {
        "id": "alpha_holdout",
        "title": "Alpha",
        "requested_artifacts": [],
        "must_include": ["alpha-token"],
    }
    beta_task = {
        "id": "beta_holdout",
        "title": "Beta",
        "requested_artifacts": [],
        "must_include": ["beta-token"],
    }
    runs = [
        _write_domain_run(tmp_path, "alpha", alpha_task, "alpha-token", clean=False),
        _write_domain_run(tmp_path, "beta", beta_task, "beta-token"),
    ]
    matrix_path = tmp_path / "matrix.json"
    _write_matrix(matrix_path, runs)

    payload = audit_cross_domain_negative_controls(
        matrix_path,
        min_domain_runs=2,
        min_cross_validations=2,
    )

    assert payload["status"] == "cross_domain_negative_control_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["own_domain_selected_outputs_clean"]["passed"] is False
