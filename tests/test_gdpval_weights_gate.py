import json

from scripts.gdpval_weights_gate import evaluate


LANES = ["base", "tools_only", "adapter_only", "adapter_tools", "full", "full_with_adapter"]


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def _lane_record(passed=True):
    return {"artifact_validation": {"passed": passed, "issues": [] if passed else ["bad_artifact"]}}


def _make_run(tmp_path, *, scores, validators=None, artifact_passed=True):
    records = []
    judge_rows = []
    for idx, row_scores in enumerate(scores, 1):
        task_id = f"task-{idx}"
        records.append({
            "occupation": "Test",
            "held_out_task_id": task_id,
            "lanes": {lane: _lane_record(artifact_passed) for lane in LANES},
        })
        for lane, score in row_scores.items():
            judge_rows.append({
                "held_out_task_id": task_id,
                "lane": lane,
                "score": score,
            })
    _write_jsonl(tmp_path / "records.jsonl", records)
    _write_jsonl(tmp_path / "judge.jsonl", judge_rows)
    if validators is not None:
        (tmp_path / "task_validation_summary.json").write_text(json.dumps(validators))
    return tmp_path


def test_weights_gate_passes_when_adapter_improves_same_surfaces(tmp_path):
    run_dir = _make_run(tmp_path, scores=[
        {"base": 0.2, "tools_only": 0.3, "adapter_only": 0.25, "adapter_tools": 0.5, "full": 0.45, "full_with_adapter": 0.7},
        {"base": 0.3, "tools_only": 0.4, "adapter_only": 0.35, "adapter_tools": 0.55, "full": 0.5, "full_with_adapter": 0.65},
    ])

    gate = evaluate(run_dir)

    assert gate["adapter_tools_gate_passed"] is True
    assert gate["full_with_adapter_gate_passed"] is True
    assert gate["hygiene_gate_passed"] is True
    assert gate["promotion_gate_passed"] is True


def test_weights_gate_fails_on_regression_and_validator_failure(tmp_path):
    validators = {
        "rows": [{
            "held_out_task_id": "task-1",
            "validators": {
                "overpassql": {
                    "full_with_adapter": {"passed": False, "issues": ["syntax"]},
                }
            },
        }]
    }
    run_dir = _make_run(tmp_path, scores=[
        {"base": 0.2, "tools_only": 0.5, "adapter_only": 0.2, "adapter_tools": 0.3, "full": 0.7, "full_with_adapter": 0.4},
    ], validators=validators)

    gate = evaluate(run_dir)

    assert gate["adapter_tools_gate_passed"] is False
    assert gate["full_with_adapter_gate_passed"] is False
    assert gate["task_validator_failure_count"] == 1
    assert gate["large_regression_count"] == 1
    assert gate["promotion_gate_passed"] is False
