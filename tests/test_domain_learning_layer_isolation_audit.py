import json

from scripts.domain_learning_layer_isolation_audit import audit_matrix, summarize_case


def _lane(score, *, passed=True, selected_from=None):
    lane = {
        "deliverable": "ok",
        "artifacts": {},
        "domain_validation": {
            "score": score,
            "passed": passed,
            "issues": [],
            "checks": [],
        },
    }
    if selected_from:
        lane["selected_from"] = selected_from
    return lane


def test_layer_isolation_summarizes_normal_selected_repair_case():
    rec = {
        "task_id": "task_a",
        "lanes": {
            "base": _lane(0.2, passed=False),
            "source_grounded": _lane(0.5, passed=False),
            "tools_only": _lane(0.3, passed=False),
            "adapter_only": _lane(0.25, passed=False),
            "adapter_tools": _lane(0.35, passed=False),
            "full": _lane(0.7, passed=False),
            "full_constrained_repaired": _lane(1.0, passed=True),
            "full_selected": _lane(1.0, passed=True, selected_from="full_constrained_repaired"),
            "full_with_adapter_selected": _lane(0.95, passed=True),
        },
    }

    summary = summarize_case(rec, "demo")

    assert summary["selected_leaf"] == "full_constrained_repaired"
    assert summary["repair_lane"] == "full_constrained_repaired"
    assert summary["repair_baseline_lane"] == "full"
    assert summary["deltas"]["source_rag_vs_base"] == 0.3
    assert summary["deltas"]["repair_vs_full"] == 0.3
    assert summary["deltas"]["selected_vs_base"] == 0.8
    assert summary["deltas"]["selected_vs_full"] == 0.3
    assert summary["deltas"]["adapter_tools_vs_tools"] == 0.05


def test_layer_isolation_audits_tool_contract_induced_guard(tmp_path):
    run_dir = tmp_path / "tool_run"
    run_dir.mkdir()
    rows = []
    for idx in range(2):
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
    matrix = {
        "runs": [{
            "run_dir": str(run_dir),
            "domain": "tool_call_lora_probe_v2_seed1",
            "gate": {"weights_gate_passed": False},
        }]
    }

    audit = audit_matrix(matrix)

    assert audit["passed"] is False
    assert audit["aggregate"]["selected_wins_vs_base"] == 2
    assert audit["aggregate"]["selected_clean_cases"] == 2
    assert audit["aggregate"]["tool_selected_cases"] == 2
    assert audit["aggregate"]["repair_candidate_cases"] == 2
    assert audit["aggregate"]["layer_metrics"]["source_rag_vs_base"]["positive_cases"] == 2
    assert audit["aggregate"]["layer_metrics"]["repair_vs_full"]["positive_cases"] == 2
    assert audit["aggregate"]["selected_sources"] == {"source_tool_induced_guard": 2}
    assert audit["aggregate"]["repair_sources"] == {"source_tool_induced_guard": 2}
