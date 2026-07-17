import copy
import json

from scripts.domain_learning_matrix_integrity_audit import audit_matrix_integrity
from scripts.domain_learning_proof_matrix import aggregate, summarize_run


def _lane(score, *, passed=True):
    return {
        "deliverable": "ok",
        "artifacts": {},
        "domain_validation": {
            "score": score,
            "passed": passed,
            "issues": [],
            "checks": [],
        },
    }


def _matrix(tmp_path):
    run_dir = tmp_path / "tool_run"
    run_dir.mkdir()
    (run_dir / "probe_config.json").write_text(json.dumps({"seed": 7}))
    rows = []
    for idx in range(2):
        rows.append({
            "domain": "tool_call_lora_probe_v2",
            "task_id": f"task_{idx}",
            "lanes": {
                "base_tool": _lane(0.2, passed=False),
                "source_tool": _lane(0.6, passed=False),
                "source_tool_induced_guard": _lane(1.0, passed=True),
                "adapter_tool": _lane(0.4, passed=False),
                "adapter_source_tool": _lane(0.8, passed=False),
                "adapter_source_tool_induced_guard": _lane(1.0, passed=True),
            },
        })
    (run_dir / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    summary = summarize_run(run_dir)
    return {"aggregate": aggregate([summary]), "runs": [summary]}


def test_matrix_integrity_passes_when_matrix_recomputes_from_raw_records(tmp_path):
    matrix = _matrix(tmp_path)

    payload = audit_matrix_integrity(matrix)

    assert payload["passed"] is True
    assert payload["status"] == "matrix_integrity_verified"
    assert payload["summary"]["aggregate_diff_count"] == 0
    assert payload["summary"]["run_diff_count"] == 0
    assert payload["summary"]["proof_critical_issues"] == []


def test_matrix_integrity_fails_when_aggregate_is_stale(tmp_path):
    matrix = _matrix(tmp_path)
    stale = copy.deepcopy(matrix)
    stale["aggregate"]["user_selected_wins_vs_base"] = 1

    payload = audit_matrix_integrity(stale)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["recomputed_aggregate_matches_recorded_matrix"]["passed"] is False
    assert checks["proof_critical_matrix_claims_hold"]["passed"] is False


def test_matrix_integrity_fails_when_run_summary_is_stale(tmp_path):
    matrix = _matrix(tmp_path)
    stale = copy.deepcopy(matrix)
    stale["runs"][0]["selected_from_counts"] = {"source_tool": 2}

    payload = audit_matrix_integrity(stale)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["recomputed_runs_match_recorded_matrix"]["passed"] is False


def test_matrix_integrity_fails_when_run_input_is_missing(tmp_path):
    matrix = _matrix(tmp_path)
    missing = copy.deepcopy(matrix)
    missing["runs"][0]["run_dir"] = str(tmp_path / "missing_run")

    payload = audit_matrix_integrity(missing)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["matrix_run_inputs_exist"]["passed"] is False
