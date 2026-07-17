import json

from scripts.domain_learning_real_user_pack_builder import assemble_pack


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def _write_valid_inbox(inbox_dir, *, pii=False, overlap=False):
    inbox_dir.mkdir(parents=True)
    (inbox_dir / "source").mkdir()
    (inbox_dir / "source" / "handbook.md").write_text(
        "Studio handbook: every concept memo cites anonymized source constraints, "
        "lists risks, states owner decisions, names unresolved assumptions, separates "
        "known site facts from inferred assumptions, explains accessibility implications, "
        "tracks schedule sensitivity, and identifies owner confirmation items before "
        "permit review. It also records budget sensitivity, phasing assumptions, "
        "occupancy constraints, fallback recommendation paths, evidence gaps, unresolved "
        "review questions, and handoff notes for the next stakeholder meeting."
        + (" Contact jane@example.com." if pii else "")
    )
    (inbox_dir / "source" / "constraints.md").write_text(
        "Constraint policy: document assumptions, exclusions, owner decisions, "
        "site constraints, material limits, review handoff requirements, coordination "
        "dependencies for structural and mechanical review, code-risk caveats, and "
        "a cited recommendation path for each work sample. It should identify alternate "
        "material paths, reviewer assumptions, and owner decisions that could change "
        "the recommendation, plus risks that require follow-up before final delivery."
    )
    (inbox_dir / "user_domain_manifest.json").write_text(json.dumps({
        "domain_id": "client_architecture_studio_2026q3",
        "material_status": "real_anonymized",
        "user_role": "licensed_architect",
        "anonymization": {
            "attestation": True,
            "method": "Names and client identifiers were replaced before ingestion.",
            "removed_identifiers": ["client names", "site addresses"],
        },
        "consent": {
            "permission_to_use_for_eval": True,
            "permission_to_train_adapters": True,
        },
        "split_policy": "Heldout tasks are frozen before proof and excluded from training examples.",
        "source_origin": "user_supplied",
    }))
    training_rows = [
        {
            "id": "train_001",
            "input": "Draft a precedent note for a small clinic.",
            "ideal_output": "A cited precedent note with risks and assumptions.",
        },
        {
            "id": "train_002",
            "input": "Prepare a zoning constraint matrix for a library.",
            "ideal_output": "A source-cited matrix with owner decisions.",
        },
    ]
    heldout_prompt = "Prepare a source-cited concept memo for an anonymized clinic."
    if overlap:
        heldout_prompt = training_rows[0]["input"]
    heldout_tasks = {
        "domain": "client_architecture_studio_2026q3",
        "tasks": [
            {
                "id": "holdout_001",
                "title": "Clinic Concept Memo",
                "requested_artifacts": ["pdf"],
                "prompt": heldout_prompt,
                "rubric": ["Cites sources.", "Lists risks.", "Produces the requested artifact."],
            },
            {
                "id": "holdout_002",
                "title": "Library Constraint Matrix",
                "requested_artifacts": ["docx"],
                "prompt": "Create a constraint matrix for an anonymized library expansion.",
                "rubric": ["Separates facts from assumptions.", "Includes owner decisions."],
            },
        ],
    }
    _write_jsonl(inbox_dir / "training_examples.jsonl", training_rows)
    (inbox_dir / "heldout_tasks.json").write_text(json.dumps(heldout_tasks))


def test_builder_initializes_and_waits_with_placeholder_inbox(tmp_path):
    payload = assemble_pack(
        inbox_dir=tmp_path / "inbox",
        pack_dir=tmp_path / "assembled_pack",
        out_dir=tmp_path / "out",
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_builder_waiting_for_material"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["pack_goal_requirement_satisfied"] is False
    assert (tmp_path / "inbox" / "README.md").exists()
    assert (tmp_path / "out" / "real_user_pack_builder_audit.json").exists()


def test_builder_assembles_ready_pack_when_inputs_pass_intake(tmp_path):
    inbox_dir = tmp_path / "inbox"
    _write_valid_inbox(inbox_dir)

    payload = assemble_pack(
        inbox_dir=inbox_dir,
        pack_dir=tmp_path / "assembled_pack",
        out_dir=tmp_path / "out",
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_ready_for_proof"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["pack_goal_requirement_satisfied"] is True
    assert payload["pack_audit_summary"]["status"] == "real_user_pack_ready"
    assert payload["pack_audit_summary"]["failed_checks"] == []


def test_builder_surfaces_pack_audit_failures(tmp_path):
    inbox_dir = tmp_path / "inbox"
    _write_valid_inbox(inbox_dir, pii=True, overlap=True)

    payload = assemble_pack(
        inbox_dir=inbox_dir,
        pack_dir=tmp_path / "assembled_pack",
        out_dir=tmp_path / "out",
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_builder_waiting_for_material"
    assert payload["pack_goal_requirement_satisfied"] is False
    assert "no_obvious_raw_pii_patterns" in payload["pack_audit_summary"]["failed_checks"]
    assert "no_exact_prompt_or_title_overlap" in payload["pack_audit_summary"]["failed_checks"]


def test_builder_reports_malformed_pack_files_without_crashing(tmp_path):
    inbox_dir = tmp_path / "inbox"
    _write_valid_inbox(inbox_dir)
    (inbox_dir / "training_examples.jsonl").write_text("{not json}\n")

    payload = assemble_pack(
        inbox_dir=inbox_dir,
        pack_dir=tmp_path / "assembled_pack",
        out_dir=tmp_path / "out",
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_builder_waiting_for_material"
    assert payload["passed"] is True
    assert payload["pack_goal_requirement_satisfied"] is False
    assert payload["pack_audit_summary"]["failed_checks"] == ["real_user_pack_audit_completed"]
