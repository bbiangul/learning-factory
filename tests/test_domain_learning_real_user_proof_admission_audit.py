import json

from scripts.domain_learning_real_user_proof_admission_audit import audit_real_user_proof_admission


def _pack_intake(tmp_path, *, passed=True):
    pack_dir = tmp_path / "real_pack"
    pack_dir.mkdir()
    return {
        "status": "real_user_pack_ready" if passed else "real_user_pack_not_ready",
        "passed": passed,
        "goal_requirement_satisfied": passed,
        "pack_dir": str(pack_dir),
        "criteria": {"min_heldout_tasks": 16},
    }


def _matrix(tmp_path, *, pack_dir, n_cases=16):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "manifest_snapshot.json").write_text(json.dumps({"pack": str(pack_dir)}))
    lane_means = {
        "base": 0.30,
        "source_grounded": 0.70,
        "tools_only": 0.65,
        "adapter_only": 0.40,
        "adapter_tools": 0.72,
        "full": 0.85,
    }
    return {
        "aggregate": {
            "n_runs": 1,
            "n_cases": n_cases,
            "base_mean": 0.30,
            "user_selected_mean": 0.90,
            "user_selected_delta_vs_base": 0.60,
            "user_selected_wins_vs_base": n_cases,
            "production_clean_runs": 1,
            "production_clean_cases": n_cases,
        },
        "runs": [
            {
                "run_dir": str(run_dir),
                "domain": "real_pack",
                "n_cases": n_cases,
                "lane_means": lane_means,
            }
        ],
    }


def test_real_user_proof_admission_waits_for_proof_artifacts(tmp_path):
    payload = audit_real_user_proof_admission(_pack_intake(tmp_path, passed=True))

    assert payload["status"] == "real_user_pack_ready_for_proof"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["proof_artifacts_present"]["passed"] is False


def test_real_user_proof_admission_rejects_wrong_pack_linkage(tmp_path):
    intake = _pack_intake(tmp_path, passed=True)
    wrong_pack = tmp_path / "wrong_pack"
    wrong_pack.mkdir()

    payload = audit_real_user_proof_admission(
        intake,
        _matrix(tmp_path, pack_dir=wrong_pack),
        {"status": "real_user_system_proof_verified", "passed": True},
    )

    assert payload["status"] == "real_user_proof_not_ready"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["proof_runs_use_intake_pack"]["passed"] is False


def test_real_user_proof_admission_passes_same_pack_proof(tmp_path):
    intake = _pack_intake(tmp_path, passed=True)

    payload = audit_real_user_proof_admission(
        intake,
        _matrix(tmp_path, pack_dir=intake["pack_dir"]),
        {"status": "real_user_system_proof_verified", "passed": True},
    )

    assert payload["status"] == "real_user_proof_admitted"
    assert payload["passed"] is True
    assert payload["goal_requirement_satisfied"] is True


def test_real_user_proof_admission_rejects_missing_layer_lanes(tmp_path):
    intake = _pack_intake(tmp_path, passed=True)
    matrix = _matrix(tmp_path, pack_dir=intake["pack_dir"])
    del matrix["runs"][0]["lane_means"]["adapter_tools"]

    payload = audit_real_user_proof_admission(
        intake,
        matrix,
        {"status": "real_user_system_proof_verified", "passed": True},
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["layer_isolation_lanes_present"]["passed"] is False
