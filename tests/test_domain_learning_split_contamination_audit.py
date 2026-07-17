import json

import scripts.domain_learning_split_contamination_audit as audit_mod
from scripts.domain_learning_split_contamination_audit import audit_matrix


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def _domain_run(tmp_path, *, leak=False, near_duplicate=False, answer_leak=False):
    pack = tmp_path / "pack"
    run = tmp_path / "run"
    pack.mkdir()
    run.mkdir()
    heldout_prompt = "Prepare a source-backed clinic zoning memo for parcel A."
    train_input = "Write a source-backed school zoning note for parcel B."
    if leak:
        train_input = heldout_prompt
    if near_duplicate:
        train_input = "Prepare a source-backed clinic zoning memo for parcel B."
    train_output = "Approved example."
    if answer_leak:
        train_output += ' {"claim_id": "C-999", "decision": "approve"}'
    _write_jsonl(pack / "training_examples.jsonl", [{
        "id": "train_1",
        "input": train_input,
        "ideal_output": train_output,
    }])
    (pack / "heldout_tasks.json").write_text(json.dumps({
        "domain": "demo",
        "tasks": [
            {
                "id": "holdout_1",
                "title": "Clinic Memo",
                "prompt": heldout_prompt,
                "requested_artifacts": ["docx"],
                "required_sections": ["Decision"],
                "decision_validation": {
                    "required_rows": [{"claim_id": "C-999", "decision": "approve"}]
                },
                "rubric": ["source-backed"],
            }
        ],
    }))
    (run / "manifest_snapshot.json").write_text(json.dumps({"pack": str(pack)}))
    _write_jsonl(run / "records.jsonl", [{"task_id": "holdout_1", "lanes": {"base": {}}}])
    return {"domain": "demo", "run_dir": str(run)}


def test_split_contamination_audit_passes_clean_domain_pack(tmp_path):
    payload = audit_matrix({"runs": [_domain_run(tmp_path)]})

    assert payload["passed"] is True
    assert payload["aggregate"]["near_duplicate_count"] == 0
    assert payload["aggregate"]["answer_leak_count"] == 0


def test_split_contamination_audit_detects_exact_prompt_leak(tmp_path):
    payload = audit_matrix({"runs": [_domain_run(tmp_path, leak=True)]})

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_exact_prompt_title_or_prompt_overlap"]["passed"] is False


def test_split_contamination_audit_detects_near_duplicate_prompt(tmp_path):
    payload = audit_matrix(
        {"runs": [_domain_run(tmp_path, near_duplicate=True)]},
        near_jaccard_threshold=0.70,
        near_sequence_threshold=0.70,
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_high_similarity_train_heldout_prompts"]["passed"] is False


def test_split_contamination_audit_detects_answer_row_leak(tmp_path):
    payload = audit_matrix({"runs": [_domain_run(tmp_path, answer_leak=True)]})

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_hidden_answer_row_leaks"]["passed"] is False


def test_split_contamination_audit_detects_tool_config_overlap(tmp_path):
    run = tmp_path / "tool_run"
    run.mkdir()
    (run / "probe_config.json").write_text(json.dumps({
        "contracts": ["mira_capacity"],
        "train_ids": ["mira_capacity_train_001"],
        "heldout_ids": ["mira_capacity_holdout_001"],
    }))
    # Make the record id look valid so the failure is specifically the injected overlap.
    _write_jsonl(run / "records.jsonl", [
        {"task_id": f"mira_capacity_holdout_{idx:03d}", "lanes": {"base_tool": {}}}
        for idx in range(1, 13)
    ])
    # Monkey-patch by making the config overlap; audit should catch config overlap even
    # when canonical prompt/input tuples are clean.
    (run / "probe_config.json").write_text(json.dumps({
        "contracts": ["mira_capacity"],
        "train_ids": ["mira_capacity_train_001", "mira_capacity_holdout_001"],
        "heldout_ids": ["mira_capacity_holdout_001"],
    }))

    payload = audit_matrix({"runs": [{"domain": "tool_demo", "run_dir": str(run)}]})

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_train_heldout_id_overlap"]["passed"] is False


def test_split_contamination_audit_detects_tool_input_tuple_overlap(tmp_path, monkeypatch):
    run = tmp_path / "tool_run"
    run.mkdir()
    monkeypatch.setattr(audit_mod, "CONTRACTS", {
        "toy_contract": {
            "train_cases": [
                ("train_001", "Compute capacity for the alpha route.", {"route": "alpha", "units": 12})
            ],
            "heldout_cases": [
                ("holdout_001", "Summarize maintenance needs for beta route.", {"route": "alpha", "units": 12})
            ],
        }
    })
    (run / "probe_config.json").write_text(json.dumps({
        "contracts": ["toy_contract"],
        "train_ids": ["toy_contract_train_001"],
        "heldout_ids": ["toy_contract_holdout_001"],
    }))
    _write_jsonl(run / "records.jsonl", [
        {"task_id": "toy_contract_holdout_001", "lanes": {"base_tool": {}}}
    ])

    payload = audit_matrix({"runs": [{"domain": "tool_demo", "run_dir": str(run)}]})

    assert payload["passed"] is False
    assert payload["aggregate"]["input_tuple_overlap_count"] == 1
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["tool_contract_inputs_disjoint"]["passed"] is False
