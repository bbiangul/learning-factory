import copy
import json

from scripts.domain_learning_selection_policy_audit import audit_selection_policy


def _lane(score, *, passed=True, issues=None, artifacts=None):
    return {
        "deliverable": "ok",
        "artifacts": artifacts or {},
        "domain_validation": {
            "score": score,
            "passed": passed,
            "issues": issues or [],
            "checks": [],
        },
        "artifact_validation": {"passed": True},
    }


def _matrix(tmp_path, lanes):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "records.jsonl").write_text(json.dumps({"task_id": "case_1", "lanes": lanes}) + "\n")
    return {
        "aggregate": {"n_runs": 1, "n_cases": 1},
        "runs": [{"domain": "demo", "run_dir": str(run_dir)}],
    }


def _selection_integrity(passed=True):
    return {"status": "selection_integrity_verified" if passed else "selection_integrity_failed", "passed": passed}


def _valid_lanes():
    full = _lane(0.96, passed=False, issues=["meta_or_placeholder_language"])
    repaired = _lane(0.90, passed=True)
    selected = copy.deepcopy(repaired)
    selected["selected_from"] = "full_repaired"
    selected["selected_leaf_from"] = "full_repaired"
    selected["candidate_scores"] = {"full": 0.96, "full_repaired": 0.90}
    production = copy.deepcopy(selected)
    production["selected_from"] = "full_selected"
    production["selected_leaf_from"] = "full_repaired"
    return {
        "base": _lane(0.2, passed=False),
        "full": full,
        "full_repaired": repaired,
        "full_selected": selected,
        "production_selected": production,
    }


def test_selection_policy_audit_passes_valid_policy_selection(tmp_path):
    payload = audit_selection_policy(_matrix(tmp_path, _valid_lanes()), _selection_integrity())

    assert payload["passed"] is True
    assert payload["status"] == "selection_policy_verified"
    assert payload["summary"]["issue_counts"] == {}


def test_selection_policy_audit_allows_optional_unmaterialized_alias(tmp_path):
    lanes = _valid_lanes()
    lanes.pop("production_selected")

    payload = audit_selection_policy(_matrix(tmp_path, lanes), _selection_integrity())

    assert payload["passed"] is True
    assert payload["summary"]["issue_counts"] == {}
    assert payload["summary"]["optional_missing_alias_counts"] == {"production_selected": 1}


def test_selection_policy_audit_fails_wrong_selected_candidate(tmp_path):
    lanes = _valid_lanes()
    bad = copy.deepcopy(lanes["full"])
    bad["selected_from"] = "full"
    bad["selected_leaf_from"] = "full"
    lanes["full_selected"] = bad

    payload = audit_selection_policy(_matrix(tmp_path, lanes), _selection_integrity())

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_aliases_match_policy"]["passed"] is False
    assert payload["summary"]["issue_counts"]["selection_policy_mismatch"] >= 1


def test_selection_policy_audit_fails_payload_mismatch(tmp_path):
    lanes = _valid_lanes()
    lanes["full_selected"]["domain_validation"]["score"] = 0.91

    payload = audit_selection_policy(_matrix(tmp_path, lanes), _selection_integrity())

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_aliases_match_policy"]["passed"] is False
    assert payload["summary"]["issue_counts"]["selection_payload_mismatch"] >= 1


def test_selection_policy_audit_requires_prior_integrity(tmp_path):
    payload = audit_selection_policy(_matrix(tmp_path, _valid_lanes()), _selection_integrity(passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selection_integrity_already_passed"]["passed"] is False
