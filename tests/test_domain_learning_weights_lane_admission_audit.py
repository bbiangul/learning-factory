import json

from scripts.domain_learning_weights_lane_admission_audit import audit_weights_lane_admission

FAKE_ADAPTER_BYTES = b"adapter" * 200_000


def _write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload))
    return path


def _write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def _adapter(path, *, include_model=True, tiny_model=False):
    path.mkdir(parents=True)
    _write_json(
        path / "adapter_config.json",
        {
            "base_model_name_or_path": "google/gemma-4-E4B-it",
            "peft_type": "LORA",
            "r": 8,
            "target_modules": ["q_proj", "v_proj"],
        },
    )
    if include_model:
        payload = b"adapter" if tiny_model else FAKE_ADAPTER_BYTES
        (path / "adapter_model.safetensors").write_bytes(payload)
    return path


def _lane(score=1.0, passed=True):
    return {
        "output": '{"tool":"demo","input":{"x":1}}',
        "domain_validation": {
            "score": score,
            "passed": passed,
            "checks": [{"name": "demo", "passed": passed}],
        },
    }


def _payloads(tmp_path, *, include_adapter_model=True, tiny_adapter_model=False, promotion_gate=False):
    adapter = _adapter(
        tmp_path / "adapter",
        include_model=include_adapter_model,
        tiny_model=tiny_adapter_model,
    )
    run_dir = tmp_path / "tool_lora_run"
    _write_json(
        run_dir / "probe_config.json",
        {
            "model": "google/gemma-4-E4B-it",
            "seed": 2606,
            "rank": 8,
            "epochs": 8,
            "train_ids": ["train_1", "train_2"],
            "heldout_ids": ["holdout_1", "holdout_2"],
        },
    )
    _write_jsonl(
        run_dir / "records.jsonl",
        [
            {
                "task_id": "holdout_1",
                "adapter_path": str(adapter),
                "lanes": {
                    "base_tool": _lane(0.3, False),
                    "source_tool": _lane(0.7, False),
                    "adapter_tool": _lane(0.5, False),
                    "adapter_source_tool": _lane(1.0, True),
                    "source_tool_induced_guard": _lane(1.0, True),
                    "adapter_source_tool_induced_guard": _lane(1.0, True),
                },
            }
        ],
    )
    gate = _write_json(
        tmp_path / "weights_gate.json",
        {
            "n_cases": 1,
            "promotion_gate_passed": promotion_gate,
            "adapter_tools_vs_tools": {"n": 1, "mean": 0.2, "wins": 1, "losses": 0, "ties": 0},
            "full_with_adapter_vs_full": {"n": 1, "mean": -0.1, "wins": 0, "losses": 1, "ties": 0},
            "hygiene_gate_passed": False,
            "regression_gate_passed": False,
            "large_regression_count": 1,
        },
    )
    weights = {
        "passed": True,
        "status": "weights_contribution_audited_not_promoted",
        "promotion_decision": "do_not_globally_promote_lora",
        "tool_lora_probe": {"run_dirs": [str(run_dir)]},
        "contribution_layers": {
            "tool_contract_adapter_source_vs_source": {
                "mean_delta": 0.3,
                "clean_case_delta": 1,
            },
            "tool_contract_adapter_guard_vs_no_adapter_guard": {
                "mean_delta": 0.0,
                "clean_case_delta": 0,
            },
        },
    }
    layer = {
        "aggregate": {
            "n_runs": 1,
            "n_cases": 1,
            "runs_with_adapter_only": 1,
            "runs_with_adapter_tools": 1,
            "layer_metrics": {
                "adapter_only_vs_base": {"present_cases": 1},
                "adapter_tools_vs_tools": {"present_cases": 1},
                "adapter_selected_vs_selected": {"present_cases": 1},
            },
        }
    }
    aggregate = {
        "run_dirs": [str(run_dir)],
        "n_runs": 1,
        "n_seed_cases": 1,
        "mean_scores": {
            "base_tool": 0.3,
            "source_tool": 0.7,
            "adapter_tool": 0.5,
            "adapter_source_tool": 1.0,
            "source_tool_induced_guard": 1.0,
            "adapter_source_tool_induced_guard": 1.0,
        },
        "clean_cases": {
            "base_tool": 0,
            "source_tool": 0,
            "adapter_tool": 0,
            "adapter_source_tool": 1,
            "source_tool_induced_guard": 1,
            "adapter_source_tool_induced_guard": 1,
        },
    }
    return weights, layer, aggregate, [gate]


def test_weights_lane_admits_conditional_signal_without_global_promotion(tmp_path):
    weights, layer, aggregate, gates = _payloads(tmp_path)

    payload = audit_weights_lane_admission(weights, layer, aggregate, gdp_gate_paths=gates)

    assert payload["passed"] is True
    assert payload["status"] == "weights_lane_exercised_conditional_not_globally_admitted"
    assert payload["admission_decision"] == "admit_conditional_weights_signal_do_not_globally_promote"
    assert payload["weights_exercised_with_replayable_adapters"] is True
    assert payload["conditional_weight_signal_admitted"] is True
    assert payload["weights_globally_admitted"] is False
    assert payload["summary"]["adapter_artifact_hash_count"] == 1
    assert len(payload["summary"]["adapter_artifact_identity_sha256"][0]) == 64
    assert payload["summary"]["adapter_artifact_min_model_bytes"] >= 1_000_000


def test_weights_lane_fails_without_adapter_model_file(tmp_path):
    weights, layer, aggregate, gates = _payloads(tmp_path, include_adapter_model=False)

    payload = audit_weights_lane_admission(weights, layer, aggregate, gdp_gate_paths=gates)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["tool_lora_adapter_artifacts_replayable"]["passed"] is False
    assert checks["tool_lora_adapter_artifacts_replayable"]["evidence"]["adapter_artifact_hash_count"] == 0
    assert payload["admission_decision"] == "do_not_admit_weights_lane_until_evidence_fixed"


def test_weights_lane_fails_with_tiny_adapter_model_file(tmp_path):
    weights, layer, aggregate, gates = _payloads(tmp_path, tiny_adapter_model=True)

    payload = audit_weights_lane_admission(weights, layer, aggregate, gdp_gate_paths=gates)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["tool_lora_adapter_artifacts_replayable"]["passed"] is False
    assert (
        checks["tool_lora_adapter_artifacts_replayable"]["evidence"][
            "adapter_artifact_min_model_bytes"
        ]
        < 1_000_000
    )
    assert payload["admission_decision"] == "do_not_admit_weights_lane_until_evidence_fixed"


def test_weights_lane_blocks_global_overclaim_if_gate_promotes_against_policy(tmp_path):
    weights, layer, aggregate, gates = _payloads(tmp_path, promotion_gate=True)

    payload = audit_weights_lane_admission(weights, layer, aggregate, gdp_gate_paths=gates)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["gdp_style_weight_promotion_not_admitted"]["passed"] is False
    assert checks["global_weight_overclaim_blocked"]["passed"] is False
