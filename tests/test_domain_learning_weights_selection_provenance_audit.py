import json

from scripts.domain_learning_weights_selection_provenance_audit import (
    audit_weights_selection_provenance,
)

FAKE_ADAPTER_BYTES = b"adapter" * 200_000


def _lane(score=1.0, *, selected_from=None):
    lane = {
        "domain_validation": {"score": score, "passed": True},
        "artifact_validation": {"passed": True},
    }
    if selected_from:
        lane["selected_from"] = selected_from
    return lane


def _write_records(run_dir, *, adapter_dir, mismatch=False, tiny_adapter_model=False):
    adapter_dir.mkdir(parents=True)
    (adapter_dir / "adapter_config.json").write_text(json.dumps({
        "base_model_name_or_path": "google/gemma-4-E4B-it",
        "peft_type": "LORA",
        "r": 8,
        "target_modules": ["q_proj", "v_proj"],
    }))
    payload = b"adapter" if tiny_adapter_model else FAKE_ADAPTER_BYTES
    (adapter_dir / "adapter_model.safetensors").write_bytes(payload)
    records = [
        {
            "domain": "demo_domain",
            "task_id": "case_1",
            "adapter_path": str(adapter_dir),
            "lanes": {
                "base": _lane(0.2),
                "full_sql_tool": _lane(0.9),
                "full_with_adapter_sql_tool": _lane(1.0),
                "full_selected": _lane(0.9, selected_from="full_sql_tool"),
                "full_with_adapter_selected": _lane(1.0, selected_from="full_with_adapter_sql_tool"),
                "production_selected": _lane(1.0, selected_from="full_with_adapter_selected"),
            },
        },
        {
            "domain": "demo_domain",
            "task_id": "case_2",
            "adapter_path": str(adapter_dir),
            "lanes": {
                "base": _lane(0.2),
                "full_sql_tool": _lane(1.0),
                "full_with_adapter_sql_tool": _lane(1.0),
                "full_selected": _lane(1.0, selected_from="full_sql_tool"),
                "full_with_adapter_selected": _lane(1.0, selected_from="full_with_adapter_sql_tool"),
                "production_selected": _lane(1.0, selected_from="full_selected"),
            },
        },
    ]
    run_dir.mkdir(parents=True)
    (run_dir / "records.jsonl").write_text("\n".join(json.dumps(row) for row in records) + "\n")
    selected_counts = (
        {"full_sql_tool": 2}
        if mismatch
        else {"full_sql_tool": 1, "full_with_adapter_sql_tool": 1}
    )
    return {
        "run_dir": str(run_dir),
        "domain": "demo_domain",
        "n_cases": 2,
        "selected_from_counts": selected_counts,
        "adapter_selected_from_counts": {"full_with_adapter_sql_tool": 2},
    }


def _payloads(tmp_path, *, mismatch=False, missing_artifact=False, tiny_adapter_model=False):
    run_dir = tmp_path / "run"
    adapter_dir = tmp_path / "adapter"
    run = _write_records(
        run_dir,
        adapter_dir=adapter_dir,
        mismatch=mismatch,
        tiny_adapter_model=tiny_adapter_model,
    )
    if missing_artifact:
        (adapter_dir / "adapter_model.safetensors").unlink()
    matrix = {
        "aggregate": {"n_cases": 2},
        "runs": [run],
    }
    routing = {
        "status": "weights_routing_decision_verified",
        "passed": True,
        "summary": {
            "selected_adapter_cases_non_tool": 1,
            "weights_global_promotion": False,
            "routing_decision": "use_weights_selectively_when_same_surface_adapter_leaf_wins",
        },
    }
    return matrix, routing


def test_weights_selection_provenance_audit_passes_tiny_matrix(tmp_path):
    payload = audit_weights_selection_provenance(*_payloads(tmp_path))

    assert payload["passed"] is True
    assert payload["status"] == "weights_selection_provenance_verified"
    assert payload["summary"]["production_adapter_count"] == 1
    assert payload["summary"]["shadow_adapter_count"] == 2
    assert payload["summary"]["adapter_artifact_hash_count"] == 1
    assert len(payload["summary"]["adapter_artifact_identity_sha256"][0]) == 64
    assert payload["summary"]["adapter_artifact_min_model_bytes"] >= 1_000_000


def test_weights_selection_provenance_audit_fails_stale_counts(tmp_path):
    payload = audit_weights_selection_provenance(*_payloads(tmp_path, mismatch=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["matrix_counts_recompute_from_raw_records"]["passed"] is False


def test_weights_selection_provenance_audit_fails_missing_adapter_artifact(tmp_path):
    payload = audit_weights_selection_provenance(*_payloads(tmp_path, missing_artifact=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["adapter_selected_records_have_replayable_artifacts"]["passed"] is False


def test_weights_selection_provenance_audit_fails_tiny_adapter_artifact(tmp_path):
    payload = audit_weights_selection_provenance(*_payloads(tmp_path, tiny_adapter_model=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["adapter_selected_records_have_replayable_artifacts"]["passed"] is False
    assert (
        checks["adapter_selected_records_have_replayable_artifacts"]["evidence"][
            "adapter_artifact_min_model_bytes"
        ]
        < 1_000_000
    )
