import json

from scripts.domain_learning_selection_integrity_audit import audit_selection_integrity


def _lane(score, *, passed=True, artifacts=None):
    return {
        "deliverable": "ok",
        "artifacts": artifacts or {},
        "domain_validation": {
            "score": score,
            "passed": passed,
            "issues": [],
            "checks": [],
        },
    }


def _matrix(tmp_path, rows):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return {
        "aggregate": {
            "n_runs": 1,
            "n_cases": len(rows),
            "production_clean_cases": len(rows),
            "user_selected_wins_vs_base": len(rows),
            "user_selected_delta_vs_base": 0.6,
        },
        "runs": [{"domain": "demo", "run_dir": str(run_dir)}],
    }


def test_selection_integrity_passes_nested_selection_wrappers(tmp_path):
    artifact = {"docx": "artifact.docx"}
    matrix = _matrix(tmp_path, [{
        "task_id": "case_1",
        "lanes": {
            "base": _lane(0.2, passed=False),
            "full": _lane(0.6, passed=False),
            "full_constrained_repaired": _lane(1.0, artifacts=artifact),
            "full_selected": {
                **_lane(1.0, artifacts=artifact),
                "selected_from": "full_constrained_repaired",
                "selected_leaf_from": "full_constrained_repaired",
            },
            "full_with_adapter": _lane(0.7),
            "full_with_adapter_selected": {
                **_lane(0.7),
                "selected_from": "full_with_adapter",
                "selected_leaf_from": "full_with_adapter",
            },
            "production_selected": {
                **_lane(1.0, artifacts=artifact),
                "selected_from": "full_selected",
                "selected_leaf_from": "full_constrained_repaired",
            },
        },
    }])

    payload = audit_selection_integrity(matrix)

    assert payload["passed"] is True
    assert payload["status"] == "selection_integrity_verified"
    assert payload["summary"]["terminal_leaves"] == {"full_constrained_repaired": 1}


def test_selection_integrity_rejects_unapproved_alias_source(tmp_path):
    matrix = _matrix(tmp_path, [{
        "task_id": "case_1",
        "lanes": {
            "base": _lane(0.2, passed=False),
            "full": _lane(0.6),
            "source_grounded": _lane(1.0),
            "full_selected": {
                **_lane(1.0),
                "selected_from": "source_grounded",
                "selected_leaf_from": "source_grounded",
            },
        },
    }])

    payload = audit_selection_integrity(matrix)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_aliases_use_allowed_candidate_sources"]["passed"] is False
    assert payload["summary"]["issue_counts"]["selection_alias_unapproved_source"] == 1


def test_selection_integrity_rejects_wrapper_score_mismatch(tmp_path):
    matrix = _matrix(tmp_path, [{
        "task_id": "case_1",
        "lanes": {
            "base": _lane(0.2, passed=False),
            "full": _lane(0.6),
            "full_repaired": _lane(0.7),
            "full_selected": {
                **_lane(0.9),
                "selected_from": "full_repaired",
                "selected_leaf_from": "full_repaired",
            },
        },
    }])

    payload = audit_selection_integrity(matrix)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_wrappers_match_referenced_lanes"]["passed"] is False
    assert payload["summary"]["issue_counts"]["selection_wrapper_field_mismatch"] == 1


def test_selection_integrity_rejects_dangling_selected_leaf(tmp_path):
    matrix = _matrix(tmp_path, [{
        "task_id": "case_1",
        "lanes": {
            "base": _lane(0.2, passed=False),
            "full": _lane(0.6),
            "full_selected": {
                **_lane(1.0),
                "selected_from": "full_repaired",
                "selected_leaf_from": "missing_leaf",
            },
        },
    }])

    payload = audit_selection_integrity(matrix)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_references_resolve_without_cycles"]["passed"] is False
