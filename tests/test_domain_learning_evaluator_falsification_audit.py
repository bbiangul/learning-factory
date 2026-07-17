import json

from scripts.domain_learning_evaluator_falsification_audit import audit_matrix
from scripts.tool_call_lora_probe import validate


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def test_evaluator_falsification_audits_normal_domain_mutations(tmp_path):
    pack = tmp_path / "pack"
    run = tmp_path / "run"
    pack.mkdir()
    run.mkdir()
    (pack / "heldout_tasks.json").write_text(json.dumps({
        "domain": "demo_domain",
        "tasks": [
            {
                "id": "task_1",
                "title": "Demo Task",
                "requested_artifacts": ["pdf"],
                "required_sections": ["Decision"],
                "must_include": ["Alpha metric"],
                "forbidden_terms": ["invented_table"],
                "rubric": ["source-backed"],
            }
        ],
    }))
    (run / "manifest_snapshot.json").write_text(json.dumps({"pack": str(pack)}))
    lane = {
        "deliverable": "## Decision\nAlpha metric is source-backed.",
        "artifacts": {"pdf": "demo.pdf"},
        "domain_validation": {
            "score": 1.0,
            "passed": True,
            "issues": [],
            "checks": [],
        },
    }
    _write_jsonl(run / "records.jsonl", [{
        "task_id": "task_1",
        "title": "Demo Task",
        "lanes": {
            "base": {"domain_validation": {"score": 0.1, "passed": False, "issues": [], "checks": []}},
            "production_selected": lane,
        },
    }])

    payload = audit_matrix({"runs": [{"domain": "demo_domain", "run_dir": str(run)}]})

    assert payload["passed"] is True
    assert payload["aggregate"]["cases"] == 1
    assert payload["aggregate"]["false_positive_mutations"] == 0
    assert payload["aggregate"]["mutation_count"] == 4
    mutation_names = {
        row["mutation"]
        for row in payload["runs"][0]["cases"][0]["mutations"]
    }
    assert mutation_names == {
        "drop_artifacts",
        "remove_required_token",
        "inject_forbidden_token",
        "inject_placeholder_meta",
    }


def test_evaluator_falsification_audits_tool_contract_mutations(tmp_path):
    run = tmp_path / "tool_run"
    run.mkdir()
    case = {
        "id": "mira_capacity_holdout_001",
        "contract_id": "mira_capacity",
        "split": "heldout",
        "prompt": "MiraOps: South bay has 4 benches live, maker pace 35, and bench cap 8. It must finish 1260 tiles in 6 lamp hours.",
        "input": {"f7": 1260, "q2": 6, "m9": 35, "r4": 4, "z6": 8},
    }
    output = '{"tool":"ops_capacity_v1","input":{"f7":1260,"q2":6,"m9":35,"r4":4,"z6":8}}'
    _write_jsonl(run / "records.jsonl", [{
        "task_id": case["id"],
        "contract_id": case["contract_id"],
        "prompt": case["prompt"],
        "expected_input": case["input"],
        "expected_result": {
            "required_operators": 6,
            "operator_gap": 2,
            "risk": "amber",
            "cap_exceeded": False,
        },
        "lanes": {
            "base_tool": {"domain_validation": {"score": 0.1, "passed": False, "checks": []}},
            "source_tool_induced_guard": {
                "output": output,
                "domain_validation": validate(case, output),
            },
        },
    }])

    payload = audit_matrix({"runs": [{"domain": "tool_demo", "run_dir": str(run)}]})

    assert payload["passed"] is True
    assert payload["aggregate"]["cases"] == 1
    assert payload["aggregate"]["mutation_count"] == 3
    assert payload["aggregate"]["caught_mutations"] == 3
    assert payload["aggregate"]["false_positive_mutations"] == 0
