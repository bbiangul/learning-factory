import json

from scripts.tool_call_lora_probe_aggregate import aggregate_runs


def _record(task_id, contract_id, base_score, source_score, adapter_source_score):
    lanes = {}
    for lane, score in {
        "base_tool": base_score,
        "base_tool_repaired": base_score,
        "source_tool": source_score,
        "source_tool_repaired": source_score,
        "adapter_tool": base_score,
        "adapter_tool_repaired": base_score,
        "adapter_source_tool": adapter_source_score,
        "adapter_source_tool_repaired": adapter_source_score,
    }.items():
        lanes[lane] = {
            "domain_validation": {
                "score": score,
                "passed": score == 1.0,
                "parsed_plan": {"tool": "demo"},
                "checks": [{"name": "demo", "passed": score == 1.0}],
            }
        }
    return {"task_id": task_id, "contract_id": contract_id, "lanes": lanes}


def test_aggregate_runs_counts_means_and_failures(tmp_path):
    run1 = tmp_path / "run1"
    run2 = tmp_path / "run2"
    run1.mkdir()
    run2.mkdir()
    (run1 / "records.jsonl").write_text(
        json.dumps(_record("case1", "contract_a", 0.2, 0.5, 1.0)) + "\n"
    )
    (run2 / "records.jsonl").write_text(
        json.dumps(_record("case1", "contract_a", 0.2, 1.0, 0.8)) + "\n"
    )

    summary = aggregate_runs([run1, run2])

    assert summary["n_runs"] == 2
    assert summary["n_seed_cases"] == 2
    assert summary["mean_scores"]["base_tool"] == 0.2
    assert summary["clean_case_totals"]["source_tool"] == "1/2"
    assert summary["clean_case_totals"]["adapter_source_tool"] == "1/2"
    assert summary["wins_vs_base_tool"]["adapter_source_tool"] == 2
    assert "case1" in summary["adapter_source_failures"]
