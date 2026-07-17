import json

from scripts.domain_learning_real_user_proof_pipeline import run_pipeline


def _write_pack(pack_dir):
    pack_dir.mkdir()
    (pack_dir / "source").mkdir()
    (pack_dir / "user_domain_manifest.json").write_text(json.dumps({
        "domain_id": "client_architecture_studio_2026q3",
        "material_status": "real_anonymized",
        "user_role": "licensed_architect",
        "anonymization": {
            "attestation": True,
            "method": "Names and client identifiers replaced before ingestion.",
            "removed_identifiers": ["client names", "addresses"],
        },
        "consent": {
            "permission_to_use_for_eval": True,
            "permission_to_train_adapters": False,
        },
        "split_policy": "Heldout tasks are frozen before runs and excluded from training examples.",
        "source_origin": "user_supplied",
    }))
    (pack_dir / "source" / "handbook.md").write_text(
        "Studio standard: cite anonymized source notes, include a risk table, "
        "state material constraints, summarize unresolved design decisions, separate "
        "known site facts from assumptions, call out accessibility implications, "
        "explain schedule risks, and identify which recommendations require owner "
        "confirmation before permit review. It also records budget sensitivity, "
        "phasing assumptions, occupancy constraints, and fallback recommendation paths."
    )
    (pack_dir / "source" / "constraints.md").write_text(
        "Envelope guidance: compare at least two massing options, describe daylight "
        "and circulation consequences, flag code-risk caveats, document coordination "
        "dependencies, cite the anonymized studio handbook, and include open issues "
        "for structural, mechanical, and client review. The memo should identify "
        "alternate material paths, reviewer assumptions, and owner decisions that "
        "could change the recommendation."
    )
    rows = [
        {
            "id": "train_001",
            "input": "Write a precedent note for a clinic.",
            "ideal_output": "A source-cited note with risks.",
        },
        {
            "id": "train_002",
            "input": "Draft a constraint matrix for a library.",
            "ideal_output": "A matrix with source citations.",
        },
    ]
    tasks = {
        "domain": "real_architect_sample",
        "tasks": [
            {
                "id": "holdout_001",
                "title": "Clinic Concept Memo",
                "requested_artifacts": ["pdf"],
                "prompt": "Prepare a source-cited concept memo for an anonymized clinic.",
                "rubric": ["Provides a PDF.", "Cites sources."],
            },
            {
                "id": "holdout_002",
                "title": "Library Constraint Matrix",
                "requested_artifacts": ["docx"],
                "prompt": "Prepare a source-cited constraint matrix for an anonymized library.",
                "rubric": ["Provides a DOCX.", "Includes risks."],
            },
        ],
    }
    (pack_dir / "training_examples.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    (pack_dir / "heldout_tasks.json").write_text(json.dumps(tasks))


def _goal_status(path):
    requirements = [
        {"requirement": "deliberately_weak_base_model", "satisfied": True},
        {"requirement": "factory_materially_stronger_than_base", "satisfied": True},
        {"requirement": "real_or_anonymized_user_domain_material", "satisfied": False},
        {"requirement": "blind_human_or_expert_review", "satisfied": False},
    ]
    payload = {
        "status": "system_proof_verified_external_validity_open",
        "goal_complete": False,
        "satisfied_count": 2,
        "requirement_count": len(requirements),
        "open_requirements": [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_expert_review",
        ],
        "requirements": requirements,
    }
    path.write_text(json.dumps(payload))
    return path


def _blind_consensus(path, *, passed):
    payload = {
        "status": "blind_review_consensus_passed" if passed else "waiting_for_reviews",
        "passed": passed,
        "goal_requirement_satisfied": passed,
        "reviewers": ["reviewer_1", "reviewer_2"] if passed else [],
        "review_rows_received": 4 if passed else 0,
        "criteria": {"min_reviewers": 2},
    }
    path.write_text(json.dumps(payload))
    return path


def _matrix(path, run_dir, *, pack_dir, n_cases=2):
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
    payload = {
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
                "domain": "real_architect_sample",
                "n_cases": n_cases,
                "lane_means": lane_means,
            }
        ],
    }
    path.write_text(json.dumps(payload))
    return path


def _proof_audit(path):
    path.write_text(json.dumps({"status": "real_user_system_proof_verified", "passed": True}))
    return path


def test_real_user_pipeline_waits_for_proof_artifacts(tmp_path):
    pack_dir = tmp_path / "real_pack"
    _write_pack(pack_dir)

    payload = run_pipeline(
        pack_dir=pack_dir,
        out_dir=tmp_path / "out",
        goal_status_path=_goal_status(tmp_path / "goal.json"),
        blind_review_consensus_path=_blind_consensus(tmp_path / "blind.json", passed=False),
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
        min_heldout_cases=2,
    )

    assert payload["status"] == "real_user_pack_ready_for_proof_run"
    assert payload["goal_complete"] is False
    assert payload["child_statuses"]["pack_intake"]["goal_requirement_satisfied"] is True
    assert payload["child_statuses"]["proof_admission"]["status"] == "real_user_pack_ready_for_proof"
    assert (tmp_path / "out" / "real_user_external_pipeline.json").exists()
    assert "rerun_pipeline_with_artifacts" in payload["next_commands"]


def test_real_user_pipeline_completes_only_with_same_pack_proof_and_consensus(tmp_path):
    pack_dir = tmp_path / "real_pack"
    _write_pack(pack_dir)
    matrix = _matrix(tmp_path / "matrix.json", tmp_path / "run", pack_dir=pack_dir)
    proof_audit = _proof_audit(tmp_path / "proof_audit.json")

    payload = run_pipeline(
        pack_dir=pack_dir,
        out_dir=tmp_path / "out",
        goal_status_path=_goal_status(tmp_path / "goal.json"),
        blind_review_consensus_path=_blind_consensus(tmp_path / "blind.json", passed=True),
        matrix_path=matrix,
        proof_audit_path=proof_audit,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
        min_heldout_cases=2,
    )

    assert payload["status"] == "real_user_external_validity_complete"
    assert payload["passed"] is True
    assert payload["goal_complete"] is True
    assert payload["child_statuses"]["proof_admission"]["goal_requirement_satisfied"] is True


def test_real_user_pipeline_rejects_wrong_pack_proof(tmp_path):
    pack_dir = tmp_path / "real_pack"
    wrong_pack = tmp_path / "wrong_pack"
    _write_pack(pack_dir)
    wrong_pack.mkdir()
    matrix = _matrix(tmp_path / "matrix.json", tmp_path / "run", pack_dir=wrong_pack)
    proof_audit = _proof_audit(tmp_path / "proof_audit.json")

    payload = run_pipeline(
        pack_dir=pack_dir,
        out_dir=tmp_path / "out",
        goal_status_path=_goal_status(tmp_path / "goal.json"),
        blind_review_consensus_path=_blind_consensus(tmp_path / "blind.json", passed=True),
        matrix_path=matrix,
        proof_audit_path=proof_audit,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
        min_heldout_cases=2,
    )

    assert payload["status"] == "real_user_pipeline_not_ready"
    assert payload["goal_complete"] is False
    admission = json.loads((tmp_path / "out" / "real_user_proof_admission_audit.json").read_text())
    checks = {item["name"]: item for item in admission["checks"]}
    assert checks["proof_runs_use_intake_pack"]["passed"] is False
