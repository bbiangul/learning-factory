import copy
import json

from scripts.domain_learning_layer_isolation_audit import audit_matrix
from scripts.domain_learning_layer_metric_integrity_audit import audit_layer_metric_integrity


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


def _matrix(tmp_path, *, n_cases=24):
    run_dir = tmp_path / "tool_run"
    run_dir.mkdir()
    rows = []
    for idx in range(n_cases):
        rows.append({
            "domain": "tool_call_lora_probe_v2",
            "task_id": f"tool_{idx}",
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
    return {
        "aggregate": {"n_runs": 1, "n_cases": n_cases},
        "runs": [{
            "run_dir": str(run_dir),
            "domain": "tool_call_lora_probe_v2_seed1",
            "gate": {"weights_gate_passed": False},
        }],
    }


def test_layer_metric_integrity_passes_when_recorded_audit_matches_raw_records(tmp_path):
    matrix = _matrix(tmp_path)
    layer = audit_matrix(matrix)

    payload = audit_layer_metric_integrity(matrix, layer)

    assert payload["passed"] is True
    assert payload["status"] == "layer_metric_integrity_verified"
    assert payload["summary"]["aggregate_diff_count"] == 0
    assert payload["summary"]["run_diff_count"] == 0
    assert payload["summary"]["denominator_issues"] == []


def test_layer_metric_integrity_fails_when_aggregate_metric_is_stale(tmp_path):
    matrix = _matrix(tmp_path)
    layer = audit_matrix(matrix)
    stale_layer = copy.deepcopy(layer)
    stale_layer["aggregate"]["layer_metrics"]["source_rag_vs_base"]["mean_delta"] = 0.123

    payload = audit_layer_metric_integrity(matrix, stale_layer)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["recomputed_aggregate_matches_recorded_layer_audit"]["passed"] is False


def test_layer_metric_integrity_fails_when_run_metric_is_stale(tmp_path):
    matrix = _matrix(tmp_path)
    layer = audit_matrix(matrix)
    stale_layer = copy.deepcopy(layer)
    stale_layer["runs"][0]["metrics"]["tools_vs_base"]["positive_cases"] = 23

    payload = audit_layer_metric_integrity(matrix, stale_layer)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["recomputed_runs_match_recorded_layer_audit"]["passed"] is False


def test_layer_metric_integrity_fails_when_proof_metric_has_partial_denominator(tmp_path):
    matrix = _matrix(tmp_path)
    layer = audit_matrix(matrix)
    partial_layer = copy.deepcopy(layer)
    partial_layer["aggregate"]["layer_metrics"]["tools_vs_base"]["present_cases"] = 23

    payload = audit_layer_metric_integrity(matrix, partial_layer)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["proof_critical_metrics_have_complete_paired_denominators"]["passed"] is False
    assert payload["summary"]["denominator_issues"] == [
        {"metric": "tools_vs_base", "present_cases": 23, "expected_cases": 24}
    ]
