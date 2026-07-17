import json

from scripts.domain_learning_real_user_pack_audit import audit_real_user_pack

SOURCE_A = (
    "Studio standard: cite sources, include a risk table, name material constraints, "
    "describe tradeoffs, mark unresolved client decisions, separate known site facts "
    "from assumptions, explain accessibility implications, call out schedule risks, "
    "summarize which recommendations require owner confirmation before permit review, "
    "and document how each recommendation changes if budget, phasing, or occupancy "
    "constraints shift during the design meeting."
)
SOURCE_B = (
    "Envelope guidance: compare at least two massing options, describe daylight and "
    "circulation consequences, flag code-risk caveats, document coordination dependencies, "
    "cite the anonymized studio handbook, and include a concise recommendation with "
    "open issues for structural, mechanical, and client review. Each work sample should "
    "also identify review assumptions, alternate material paths, and unresolved tradeoffs "
    "that need user confirmation."
)


def _write_pack(
    pack_dir,
    *,
    manifest=True,
    pii=False,
    br_pii=False,
    overlap=False,
    near_overlap=False,
    placeholder=False,
    demo_identity=False,
    bad_source_origin=False,
    short_source=False,
    duplicate_source=False,
):
    pack_dir.mkdir()
    (pack_dir / "source").mkdir()
    if manifest:
        (pack_dir / "user_domain_manifest.json").write_text(json.dumps({
            "domain_id": "client_architecture_studio_2026q3"
            if not demo_identity
            else "real_architect_sample",
            "material_status": "real_anonymized",
            "user_role": "licensed_architect"
            if not demo_identity
            else "demo_architect",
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
            "source_origin": "user_supplied" if not bad_source_origin else "synthetic_fixture",
        }))
    source_text = SOURCE_A
    constraints_text = SOURCE_A if duplicate_source else SOURCE_B
    if short_source:
        source_text = "Stub source."
        constraints_text = "Tiny note."
    if pii:
        source_text += " Contact jane@example.com."
    if br_pii:
        source_text += " Brazilian identifier 123.456.789-10."
    if placeholder:
        source_text += " Replace with real material."
    (pack_dir / "source" / "handbook.md").write_text(source_text)
    (pack_dir / "source" / "constraints.md").write_text(constraints_text)

    training_rows = [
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
    heldout_prompt = "Prepare a source-cited concept memo for a real anonymized clinic."
    if overlap:
        heldout_prompt = training_rows[0]["input"]
    if near_overlap:
        heldout_prompt = "Write a precedent note for the clinic."
    heldout_tasks = {
        "domain": "real_architect_sample",
        "tasks": [
            {
                "id": "holdout_001",
                "title": "Clinic Concept Memo",
                "requested_artifacts": ["pdf"],
                "prompt": heldout_prompt,
                "rubric": ["Provides a PDF.", "Cites sources."],
            },
            {
                "id": "holdout_002",
                "title": "Library Constraint Matrix",
                "requested_artifacts": ["docx"],
                "prompt": "Prepare a source-cited constraint matrix for a real anonymized library.",
                "rubric": ["Provides a DOCX.", "Includes risks."],
            },
        ],
    }
    (pack_dir / "training_examples.jsonl").write_text("\n".join(json.dumps(row) for row in training_rows) + "\n")
    (pack_dir / "heldout_tasks.json").write_text(json.dumps(heldout_tasks))


def test_real_user_pack_audit_passes_attested_anonymized_pack(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(pack_dir)

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_ready"
    assert payload["passed"] is True
    assert payload["goal_requirement_satisfied"] is True


def test_real_user_pack_audit_rejects_synthetic_pack_without_manifest(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(pack_dir, manifest=False)

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_not_ready"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["required_files_present"]["passed"] is False


def test_real_user_pack_audit_detects_pii_prompt_overlap_and_placeholders(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(pack_dir, pii=True, overlap=True, placeholder=True)

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_not_ready"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_obvious_raw_pii_patterns"]["passed"] is False
    assert checks["no_exact_prompt_or_title_overlap"]["passed"] is False
    assert checks["no_template_placeholders"]["passed"] is False


def test_real_user_pack_audit_rejects_demo_identity_bad_origin_and_short_sources(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(
        pack_dir,
        demo_identity=True,
        bad_source_origin=True,
        short_source=True,
    )

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_not_ready"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["manifest_identity_is_specific_and_non_demo"]["passed"] is False
    assert checks["source_origin_attested"]["passed"] is False
    assert checks["source_files_are_substantive_not_stubs"]["passed"] is False


def test_real_user_pack_audit_rejects_duplicate_source_material(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(pack_dir, duplicate_source=True)

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_not_ready"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_files_are_not_near_duplicates"]["passed"] is False


def test_real_user_pack_audit_rejects_insufficient_total_source_words(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(pack_dir)

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
        min_total_source_words=10_000,
    )

    assert payload["status"] == "real_user_pack_not_ready"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_files_are_substantive_not_stubs"]["passed"] is False


def test_real_user_pack_audit_detects_brazilian_pii_and_near_overlap(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(pack_dir, br_pii=True, near_overlap=True)

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_not_ready"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_obvious_raw_pii_patterns"]["passed"] is False
    assert checks["no_near_duplicate_training_heldout_overlap"]["passed"] is False
    assert "br_cpf_like" in checks["no_obvious_raw_pii_patterns"]["evidence"]["pii_findings"]["source/handbook.md"]


def test_real_user_pack_audit_rejects_non_gdp_style_heldout_tasks(tmp_path):
    pack_dir = tmp_path / "pack"
    _write_pack(pack_dir)
    heldout = json.loads((pack_dir / "heldout_tasks.json").read_text())
    heldout["tasks"][0]["prompt"] = "Question?"
    heldout["tasks"][0]["requested_artifacts"] = []
    heldout["tasks"][0]["rubric"] = ["Answer it."]
    (pack_dir / "heldout_tasks.json").write_text(json.dumps(heldout))

    payload = audit_real_user_pack(
        pack_dir,
        min_training_examples=2,
        min_heldout_tasks=2,
        min_source_files=2,
    )

    assert payload["status"] == "real_user_pack_not_ready"
    assert payload["passed"] is False
    assert payload["summary"]["gdp_style_ready_heldout_tasks"] == 1
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["heldout_tasks_are_gdp_style_work_samples"]["passed"] is False
    issue_names = {
        item["issue"]
        for item in checks["heldout_tasks_are_gdp_style_work_samples"]["evidence"]["issues"][0]["issues"]
    }
    assert {"prompt_too_short", "missing_action_verb", "missing_requested_artifacts", "rubric_too_shallow"}.issubset(issue_names)
