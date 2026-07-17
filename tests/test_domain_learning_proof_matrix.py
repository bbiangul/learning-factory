import json

from scripts.domain_learning_proof_matrix import aggregate, summarize_run, trace_selected_source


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


def test_proof_matrix_separates_production_selection_from_weights(tmp_path):
    rows = [
        {
            "domain": "demo",
            "task_id": "a",
            "title": "A",
            "lanes": {
                "base": _lane(0.2),
                "tools_only": _lane(0.3),
                "adapter_tools": _lane(0.31),
                "full": _lane(0.6, passed=False),
                "full_selected": _lane(0.7, passed=False),
                "full_with_adapter_selected": _lane(0.8, passed=True),
                "production_selected": {
                    **_lane(0.8, passed=True),
                    "selected_from": "full_with_adapter_selected",
                },
            },
        },
        {
            "domain": "demo",
            "task_id": "b",
            "title": "B",
            "lanes": {
                "base": _lane(0.4),
                "tools_only": _lane(0.45),
                "adapter_tools": _lane(0.44),
                "full": _lane(0.7, passed=False),
                "full_selected": _lane(0.85, passed=True),
                "full_with_adapter_selected": _lane(0.82, passed=True),
                "production_selected": {
                    **_lane(0.85, passed=True),
                    "selected_from": "full_selected",
                },
            },
        },
    ]
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    summary = summarize_run(tmp_path)
    payload = aggregate([summary])

    assert summary["gate"]["production_quality_gate_passed"] is True
    assert summary["gate"]["weights_gate_passed"] is False
    assert summary["user_selected_strict_passes"] == 2
    assert payload["n_cases"] == 2
    assert payload["user_selected_wins_vs_base"] == 2
    assert payload["weights_promoted_runs"] == 0


def test_trace_selected_source_follows_nested_selection_wrappers():
    lanes = {
        "full_constrained_repaired": _lane(0.95),
        "full_selected": {
            **_lane(0.95),
            "selected_from": "full_constrained_repaired",
        },
        "production_selected": {
            **_lane(0.95),
            "selected_from": "full_selected",
        },
    }

    assert trace_selected_source(lanes, "production_selected", lanes["production_selected"]) == "full_constrained_repaired"


def test_proof_matrix_summarizes_tool_contract_run(tmp_path):
    config = {
        "seed": 7,
        "train_ids": ["train_a"],
        "heldout_ids": ["tool_holdout_a", "tool_holdout_b"],
    }
    rows = []
    for task_id, base_score in [("tool_holdout_a", 0.2), ("tool_holdout_b", 0.4)]:
        rows.append({
            "domain": "tool_call_lora_probe_v2",
            "contract_id": "demo_contract",
            "task_id": task_id,
            "prompt": "Demo prompt",
            "expected_input": {},
            "lanes": {
                "base_tool": _lane(base_score, passed=False),
                "source_tool": _lane(0.6, passed=False),
                "source_tool_repaired": _lane(0.8, passed=False),
                "source_tool_numeric_guard": _lane(1.0, passed=True),
                "adapter_tool": _lane(0.5, passed=False),
                "adapter_source_tool": _lane(0.9, passed=False),
                "adapter_source_tool_numeric_guard": _lane(1.0, passed=True),
            },
        })
    (tmp_path / "probe_config.json").write_text(json.dumps(config))
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    summary = summarize_run(tmp_path)

    assert summary["domain"] == "tool_call_lora_probe_v2_seed7"
    assert summary["lane_means"]["base"] == 0.3
    assert summary["lane_means"]["source_tool_numeric_guard"] == 1.0
    assert summary["user_selected_mean"] == 1.0
    assert summary["user_selected_wins_vs_base"] == 2
    assert summary["gate"]["production_quality_gate_passed"] is True
    assert summary["gate"]["weights_gate_passed"] is False
    assert summary["selected_from_counts"] == {"source_tool_numeric_guard": 2}


def test_proof_matrix_summarizes_induced_guard_tool_contract_run(tmp_path):
    config = {
        "seed": 9,
        "train_ids": ["train_a"],
        "heldout_ids": ["tool_holdout_a", "tool_holdout_b"],
    }
    rows = []
    for task_id, base_score in [("tool_holdout_a", 0.1), ("tool_holdout_b", 0.2)]:
        rows.append({
            "domain": "tool_call_lora_probe_v2",
            "contract_id": "demo_contract",
            "task_id": task_id,
            "prompt": "Demo prompt",
            "expected_input": {"x": 1},
            "expected_result": {"y": 1},
            "lanes": {
                "base_tool": _lane(base_score, passed=False),
                "source_tool": _lane(0.5, passed=False),
                "source_tool_induced_guard": _lane(1.0, passed=True),
                "adapter_tool": _lane(0.3, passed=False),
                "adapter_source_tool": _lane(0.7, passed=False),
                "adapter_source_tool_induced_guard": _lane(1.0, passed=True),
            },
        })
    (tmp_path / "probe_config.json").write_text(json.dumps(config))
    (tmp_path / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")

    summary = summarize_run(tmp_path)

    assert summary["domain"] == "tool_call_lora_probe_v2_seed9"
    assert summary["lane_means"]["tools_only"] == 1.0
    assert summary["lane_means"]["adapter_tools"] == 1.0
    assert summary["selected_from_counts"] == {"source_tool_induced_guard": 2}
    assert summary["gate"]["production_quality_gate_passed"] is True
