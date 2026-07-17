import hashlib
import json

from scripts.domain_learning_external_evidence_kit import audit_external_evidence_kit, write_field_guide


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def _write_reviewer_bundle(path, *, leak_answer_key=False, bad_checksum=False):
    path.mkdir()
    rows = []
    template = []
    for idx in range(8):
        rows.append({
            "item_id": f"domain::{idx}",
            "domain": "domain",
            "task_id": f"task_{idx}",
            "title": f"Task {idx}",
            "prompt": "Do the work.",
            "rubric": ["Useful"],
            "review_questions": ["Which is better?"],
            "response_a": "A",
            "response_b": "B",
        })
        template.append({
            "reviewer_id": "",
            "item_id": f"domain::{idx}",
            "choice": "",
            "confidence": None,
            "notes": "",
        })
    _write_jsonl(path / "review_items.jsonl", rows)
    _write_jsonl(path / "review_results_template.jsonl", template)
    (path / "review_packet.md").write_text("# Review\n")
    (path / "REVIEWER_INSTRUCTIONS.md").write_text(
        "The answer key is intentionally not included. "
        "Write a 30+ character rationale note for each item.\n"
    )
    (path / "reviewer_manifest_template.json").write_text(json.dumps({
        "reviewers": [{
            "reviewer_id": "replace_with_same_id_used_in_review_results",
            "reviewer_type": "domain_expert",
            "domain_expertise": "Brief description.",
            "independent": True,
            "blind_to_answer_key": True,
            "conflict_of_interest": "none",
        }]
    }))
    if leak_answer_key:
        (path / "answer_key.json").write_text("{}")
    checksums = {}
    for item in path.iterdir():
        if item.is_file() and item.name != "PUBLIC_MANIFEST.json":
            digest = hashlib.sha256(item.read_bytes()).hexdigest()
            checksums[item.name] = "bad" if bad_checksum and item.name == "review_packet.md" else digest
    (path / "PUBLIC_MANIFEST.json").write_text(json.dumps({
        "public_files": [
            "REVIEWER_INSTRUCTIONS.md",
            "review_items.jsonl",
            "review_packet.md",
            "review_results_template.jsonl",
            "reviewer_manifest_template.json",
        ],
        "private_files_excluded": ["answer_key.json"],
        "checksums": checksums,
    }))


def _write_real_user_template(path):
    path.mkdir()
    (path / "source").mkdir()
    (path / "README.md").write_text(
        "Use at least 2 supported source files, 8 training examples, and 16 held-out tasks.\n"
        "Run scripts/domain_learning_real_user_pack_audit.py before proof.\n"
    )
    (path / "source" / "README.md").write_text("Replace with real sources.\n")
    (path / "user_domain_manifest.json").write_text(json.dumps({
        "domain_id": "replace_with_real_domain_id",
        "material_status": "real_anonymized",
        "anonymization": {"attestation": False},
        "consent": {"permission_to_use_for_eval": False},
    }))
    _write_jsonl(path / "training_examples.jsonl", [{"id": "replace_with", "input": "", "ideal_output": ""}])
    (path / "heldout_tasks.json").write_text(json.dumps({"tasks": []}))


def _write_pipeline(path):
    path.write_text(json.dumps({
        "status": "real_user_pipeline_not_ready",
        "goal_complete": False,
        "pack_dir": "docs/domain_packs/_templates/real_user_pack",
        "child_statuses": {},
        "next_commands": {
            "make_manifest": "cmd",
            "run_trial": "cmd",
            "build_matrix": "cmd",
            "proof_audit": "cmd",
            "rerun_pipeline_with_artifacts": "cmd",
        },
    }))
    return path


def _write_dossier(path, *, overclaim=False, include_interaction=False):
    open_requirements = [] if overclaim else [
        "blind_human_or_expert_review",
        "real_or_anonymized_user_domain_material",
    ]
    if include_interaction and not overclaim:
        open_requirements.append("user_perspective_interaction_review")
    path.write_text(json.dumps({
        "status": "external_proof_admitted" if overclaim else "core_proof_ready_external_admission_open",
        "passed": True,
        "goal_complete": overclaim,
        "external_complete": overclaim,
        "evidence_summary": {
            "external_open_requirements": open_requirements
        },
    }))
    return path


def _write_completion(path, *, overclaim=False, core_complete=True, include_interaction=False):
    open_requirements = [] if overclaim else [
        "real_or_anonymized_user_domain_material",
        "blind_human_or_domain_expert_review",
    ]
    if include_interaction and not overclaim:
        open_requirements.append("user_perspective_interaction_review")
    path.write_text(json.dumps({
        "status": (
            "learning_factory_goal_complete"
            if overclaim
            else "core_synthetic_objective_verified_external_open"
            if core_complete
            else "learning_factory_completion_incomplete"
        ),
        "passed": core_complete,
        "goal_complete": overclaim,
        "core_synthetic_objective_complete": core_complete,
        "external_admission_complete": overclaim,
        "summary": {
            "core_requirements_satisfied": 24 if core_complete else 23,
            "core_requirements": 24,
            "external_requirements_satisfied": 3 if overclaim and include_interaction else 2 if overclaim else 0,
            "external_requirements": 3 if include_interaction else 2,
            "external_open_requirements": open_requirements,
        },
    }))
    return path


def _inputs(tmp_path, include_interaction=False, **reviewer_kwargs):
    reviewer_bundle = tmp_path / "reviewer_bundle"
    real_user_template = tmp_path / "real_user_template"
    _write_reviewer_bundle(reviewer_bundle, **reviewer_kwargs)
    _write_real_user_template(real_user_template)
    blind = tmp_path / "blind.json"
    blind.write_text(json.dumps({"status": "blind_review_ready", "passed": True}))
    pipeline = _write_pipeline(tmp_path / "pipeline.json")
    dossier = _write_dossier(tmp_path / "dossier.json", include_interaction=include_interaction)
    completion = _write_completion(tmp_path / "completion.json", include_interaction=include_interaction)
    inputs = {
        "reviewer_bundle_dir": reviewer_bundle,
        "blind_readiness_path": blind,
        "real_user_template_dir": real_user_template,
        "real_user_pipeline_path": pipeline,
        "external_proof_dossier_path": dossier,
        "completion_audit_path": completion,
    }
    if include_interaction:
        interaction_reviewer_bundle = tmp_path / "interaction_reviewer_bundle"
        _write_reviewer_bundle(interaction_reviewer_bundle)
        interaction_blind = tmp_path / "interaction_blind.json"
        interaction_blind.write_text(json.dumps({"status": "blind_review_ready", "passed": True}))
        interaction_form = tmp_path / "interaction_form.json"
        interaction_form.write_text(json.dumps({"status": "external_reviewer_form_ready", "passed": True}))
        inputs.update({
            "interaction_reviewer_bundle_dir": interaction_reviewer_bundle,
            "interaction_blind_readiness_path": interaction_blind,
            "interaction_reviewer_form_path": interaction_form,
        })
    return inputs


def test_external_evidence_kit_passes_clean_handoff(tmp_path):
    payload = audit_external_evidence_kit(**_inputs(tmp_path))

    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["status"] == "external_evidence_collection_ready"


def test_external_evidence_kit_interaction_handoff_requires_separate_manifest_contract(tmp_path):
    payload = audit_external_evidence_kit(**_inputs(tmp_path, include_interaction=True))
    field_guide = tmp_path / "FIELD_GUIDE.md"
    write_field_guide(payload, field_guide)
    guide = field_guide.read_text()

    assert payload["passed"] is True
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["review_track_return_contract_separates_manifests"]["passed"] is True
    assert payload["handoff_summary"]["distinct_review_track_reviewer_ids_required"] is True
    assert payload["handoff_summary"]["interaction_reviewer_manifest_return"] == "interaction_reviewer_manifest.json"
    assert "Use reviewer IDs distinct from the standard review track" in guide
    assert "30+ character rationale note" in guide
    assert "interaction_reviewer_manifest.json" in guide


def test_external_evidence_kit_fails_answer_key_leak(tmp_path):
    payload = audit_external_evidence_kit(**_inputs(tmp_path, leak_answer_key=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["blind_review_public_bundle_key_free_and_checksum_clean"]["passed"] is False


def test_external_evidence_kit_fails_checksum_drift(tmp_path):
    payload = audit_external_evidence_kit(**_inputs(tmp_path, bad_checksum=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["blind_review_public_bundle_key_free_and_checksum_clean"]["passed"] is False


def test_external_evidence_kit_fails_completed_dossier_overclaim(tmp_path):
    inputs = _inputs(tmp_path)
    _write_dossier(inputs["external_proof_dossier_path"], overclaim=True)

    payload = audit_external_evidence_kit(**inputs)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["external_dossier_open_and_consistent"]["passed"] is False


def test_external_evidence_kit_fails_completion_audit_overclaim(tmp_path):
    inputs = _inputs(tmp_path)
    _write_completion(inputs["completion_audit_path"], overclaim=True)

    payload = audit_external_evidence_kit(**inputs)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["completion_audit_core_ready_external_open"]["passed"] is False
