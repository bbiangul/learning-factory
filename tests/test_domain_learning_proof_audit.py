import json

from scripts.domain_learning_proof_audit import (
    PRODUCTION_LEAF_LANES,
    audit_heldout_split,
    audit_matrix,
    audit_tool_contract_split,
)


def test_proof_audit_detects_heldout_title_leakage(tmp_path):
    pack = tmp_path / "demo"
    pack.mkdir()
    (pack / "heldout_tasks.json").write_text(json.dumps({
        "tasks": [{
            "id": "holdout_001",
            "title": "Secret Heldout Memo",
            "prompt": "Prepare the secret heldout memo.",
            "requested_artifacts": ["docx"],
            "required_sections": ["Objective"],
        }]
    }))
    (pack / "training_examples.jsonl").write_text(json.dumps({
        "id": "train_001",
        "input": "Practice task",
        "ideal_output": "This mentions Secret Heldout Memo by mistake.",
    }) + "\n")

    audit = audit_heldout_split(pack, [{"task_id": "holdout_001"}])

    assert audit["passed"] is False
    assert audit["training_leaks"][0]["field"] == "title"


def test_proof_audit_accepts_clean_heldout_split(tmp_path):
    pack = tmp_path / "demo"
    pack.mkdir()
    (pack / "heldout_tasks.json").write_text(json.dumps({
        "tasks": [{
            "id": "holdout_001",
            "title": "Secret Heldout Memo",
            "prompt": "Prepare the secret heldout memo.",
            "requested_artifacts": ["docx"],
            "required_sections": ["Objective"],
        }]
    }))
    (pack / "training_examples.jsonl").write_text(json.dumps({
        "id": "train_001",
        "input": "Practice task",
        "ideal_output": "A different memo with an objective.",
    }) + "\n")

    audit = audit_heldout_split(pack, [{"task_id": "holdout_001"}])

    assert audit["passed"] is True
    assert audit["training_leaks"] == []


def test_proof_audit_rejects_missing_heldout_records(tmp_path):
    pack = tmp_path / "demo"
    pack.mkdir()
    (pack / "heldout_tasks.json").write_text(json.dumps({
        "tasks": [
            {
                "id": "holdout_001",
                "title": "First memo",
                "prompt": "Prepare the first memo.",
                "requested_artifacts": ["docx"],
                "required_sections": ["Objective"],
            },
            {
                "id": "holdout_002",
                "title": "Second memo",
                "prompt": "Prepare the second memo.",
                "requested_artifacts": ["docx"],
                "required_sections": ["Objective"],
            },
        ]
    }))
    (pack / "training_examples.jsonl").write_text(json.dumps({
        "id": "train_001",
        "input": "Practice task",
        "ideal_output": "A different memo with an objective.",
    }) + "\n")

    audit = audit_heldout_split(pack, [{"task_id": "holdout_001"}])

    assert audit["passed"] is False
    assert audit["missing_record_tasks"] == ["holdout_002"]


def test_proof_audit_rejects_duplicate_heldout_records(tmp_path):
    pack = tmp_path / "demo"
    pack.mkdir()
    (pack / "heldout_tasks.json").write_text(json.dumps({
        "tasks": [{
            "id": "holdout_001",
            "title": "Secret Heldout Memo",
            "prompt": "Prepare the secret heldout memo.",
            "requested_artifacts": ["docx"],
            "required_sections": ["Objective"],
        }]
    }))
    (pack / "training_examples.jsonl").write_text(json.dumps({
        "id": "train_001",
        "input": "Practice task",
        "ideal_output": "A different memo with an objective.",
    }) + "\n")

    audit = audit_heldout_split(pack, [{"task_id": "holdout_001"}, {"task_id": "holdout_001"}])

    assert audit["passed"] is False
    assert audit["duplicate_record_tasks"] == ["holdout_001"]


def test_proof_audit_accepts_clean_tool_contract_split(tmp_path):
    run = tmp_path / "tool_run"
    run.mkdir()
    (run / "probe_config.json").write_text(json.dumps({
        "train_ids": ["train_001"],
        "heldout_ids": ["holdout_001"],
    }))
    records = [{
        "task_id": "holdout_001",
        "prompt": "Use the tool.",
        "expected_input": {"x": 1},
        "expected_result": {"y": 2},
        "lanes": {"base_tool": {"domain_validation": {"score": 0.1}}},
    }]

    audit = audit_tool_contract_split(run, records)

    assert audit["passed"] is True
    assert audit["train_heldout_overlap"] == []


def test_proof_audit_accepts_hand_authored_decision_tool_production_leaves():
    assert "full_decision_tool" in PRODUCTION_LEAF_LANES
    assert "full_with_adapter_decision_tool" in PRODUCTION_LEAF_LANES


def test_proof_audit_rejects_tool_contract_train_heldout_overlap(tmp_path):
    run = tmp_path / "tool_run"
    run.mkdir()
    (run / "probe_config.json").write_text(json.dumps({
        "train_ids": ["same_id"],
        "heldout_ids": ["same_id"],
    }))
    records = [{
        "task_id": "same_id",
        "prompt": "Use the tool.",
        "expected_input": {"x": 1},
        "expected_result": {"y": 2},
        "lanes": {"base_tool": {"domain_validation": {"score": 0.1}}},
    }]

    audit = audit_tool_contract_split(run, records)

    assert audit["passed"] is False
    assert audit["train_heldout_overlap"] == ["same_id"]


def test_proof_audit_rejects_duplicate_tool_contract_records(tmp_path):
    run = tmp_path / "tool_run"
    run.mkdir()
    (run / "probe_config.json").write_text(json.dumps({
        "train_ids": ["train_001"],
        "heldout_ids": ["holdout_001"],
    }))
    records = [{
        "task_id": "holdout_001",
        "prompt": "Use the tool.",
        "expected_input": {"x": 1},
        "expected_result": {"y": 2},
        "lanes": {"base_tool": {"domain_validation": {"score": 0.1}}},
    }] * 2

    audit = audit_tool_contract_split(run, records)

    assert audit["passed"] is False
    assert audit["duplicate_record_tasks"] == ["holdout_001"]


def test_proof_audit_requires_five_domain_families(tmp_path):
    pack_root = tmp_path / "packs"
    pack_root.mkdir()
    run_dirs = []
    for idx in range(5):
        run_dir = tmp_path / f"demo_seed{idx}"
        run_dir.mkdir()
        (run_dir / "probe_config.json").write_text(json.dumps({
            "train_ids": [f"train_{idx}"],
            "heldout_ids": [f"holdout_{idx}"],
        }))
        (run_dir / "records.jsonl").write_text(json.dumps({
            "task_id": f"holdout_{idx}",
            "prompt": "Use the tool.",
            "expected_input": {"x": idx},
            "expected_result": {"y": idx},
            "lanes": {"base_tool": {"domain_validation": {"score": 0.2}}},
        }) + "\n")
        run_dirs.append(str(run_dir))
    matrix = {
        "aggregate": {
            "n_runs": 5,
            "n_cases": 25,
            "base_mean": 0.2,
            "user_selected_mean": 0.9,
            "user_selected_delta_vs_base": 0.7,
            "user_selected_wins_vs_base": 25,
            "production_clean_runs": 5,
            "production_clean_cases": 25,
            "weights_promoted_runs": 0,
        },
        "runs": [
            {
                "run_dir": run_dir,
                "domain": f"same_domain_seed{idx}",
                "n_cases": 5,
                "lane_means": {
                    "base": 0.2,
                    "source_grounded": 0.5,
                    "tools_only": 0.9,
                    "adapter_only": 0.3,
                    "adapter_tools": 0.9,
                },
                "selected_from_counts": {"source_tool_numeric_guard": 5},
                "gate": {"production_quality_gate_passed": True},
            }
            for idx, run_dir in enumerate(run_dirs)
        ],
    }

    audit = audit_matrix(matrix, pack_root=pack_root)

    coverage = next(check for check in audit["checks"] if check["name"] == "coverage_5_domains_20_cases")
    assert coverage["passed"] is False
