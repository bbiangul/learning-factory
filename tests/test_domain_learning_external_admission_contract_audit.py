import json

from scripts.domain_learning_external_admission_contract_audit import (
    FALSE_POSITIVE_REQUIRED,
    RECEIPT_MISSING,
    audit_external_admission_contract,
)


def _write(path, payload):
    path.write_text(json.dumps(payload))
    return path


def _checks(*, failed=None):
    failed = failed or set()
    return [{"name": name, "passed": name not in failed} for name in FALSE_POSITIVE_REQUIRED]


def _paths(tmp_path, *, missing_interaction_text=False, receipt_complete=False, failed_fp=None):
    completion = _write(tmp_path / "completion.json", {
        "status": "core_synthetic_objective_verified_external_open",
        "passed": True,
        "goal_complete": False,
        "summary": {
            "external_requirements_satisfied": 0,
            "external_requirements": 3,
            "external_open_requirements": [
                "real_or_anonymized_user_domain_material",
                "blind_human_or_domain_expert_review",
                "user_perspective_interaction_review",
            ],
        },
    })
    dossier = _write(tmp_path / "dossier.json", {
        "status": "core_proof_ready_external_admission_open",
        "passed": True,
        "goal_complete": False,
        "external_complete": False,
        "evidence_summary": {
            "external_open_requirements": [
                "blind_human_or_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
        },
    })
    kit = _write(tmp_path / "kit.json", {
        "status": "external_evidence_collection_ready",
        "passed": True,
        "goal_complete": False,
        "handoff_summary": {
            "reviewer_items": 24,
            "reviewer_bundle": "standard_bundle",
            "interaction_reviewer_items": 7,
            "interaction_reviewer_bundle": "interaction_bundle",
            "standard_reviewer_manifest_return": "reviewer_manifest.json",
            "interaction_reviewer_manifest_return": "interaction_reviewer_manifest.json",
            "distinct_review_track_reviewer_ids_required": True,
            "real_user_template": "docs/domain_packs/_templates/real_user_pack",
            "pipeline_status": "real_user_pipeline_not_ready",
        },
    })
    receipt = _write(tmp_path / "receipt.json", {
        "status": "returned_evidence_receipt_clean",
        "ready_for_intake": True,
        "goal_evidence_complete_candidate": bool(receipt_complete),
        "review_evidence_state": "complete_candidate" if receipt_complete else "not_supplied",
        "interaction_review_evidence_state": "not_supplied",
        "real_user_evidence_state": "not_supplied",
        "missing_for_goal": [] if receipt_complete else sorted(RECEIPT_MISSING),
        "blocking_issues": [],
    })
    pipeline = _write(tmp_path / "pipeline.json", {
        "status": "external_return_pipeline_waiting",
        "passed": True,
        "goal_complete": False,
        "child_statuses": {
            "completion": {"core_synthetic_objective_complete": True},
            "external_evidence_kit": {"passed": True},
        },
    })
    false_positive = _write(tmp_path / "false_positive.json", {
        "status": "external_return_false_positive_audit_passed",
        "passed": True,
        "goal_complete": False,
        "fixture_only": True,
        "checks": _checks(failed={failed_fp} if failed_fp else set()),
    })
    field_guide = tmp_path / "FIELD_GUIDE.md"
    interaction_line = "" if missing_interaction_text else "interaction_reviewer_manifest.json\n"
    field_guide.write_text(
        "review_results/\n"
        "reviewer_manifest.json\n"
        "Do not send answer_key.json\n"
        "30+ character rationale\n"
        "interaction_review_results/\n"
        f"{interaction_line}"
        "Use distinct reviewer IDs for the user-loop review\n"
        "real_user_pack\n"
        "domain_proof_matrix.json\n"
        "domain_proof_audit.json\n"
        "at least 40 words\n"
        "100 total\n"
        "held-out tasks excluded\n"
        "rerun V220 external return pipeline\n"
    )
    inbox_readme = tmp_path / "README.md"
    inbox_readme.write_text(
        "review_results/\n"
        "reviewer_manifest.json\n"
        "interaction_review_results/\n"
        f"{interaction_line}"
        "real_user_pack\n"
        "domain_proof_matrix.json\n"
        "domain_proof_audit.json\n"
        "answer_key.json\n"
        "user-loop\n"
        "distinct\n"
        "rerun V220 external return pipeline\n"
    )
    return {
        "completion": completion,
        "dossier": dossier,
        "collection_kit": kit,
        "return_pipeline": pipeline,
        "receipt": receipt,
        "false_positive": false_positive,
        "field_guide": field_guide,
        "inbox_readme": inbox_readme,
    }


def _checks_by_name(payload):
    return {item["name"]: item for item in payload["checks"]}


def test_external_admission_contract_passes(tmp_path):
    payload = audit_external_admission_contract(_paths(tmp_path))

    assert payload["status"] == "external_admission_contract_verified"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["summary"]["receipt_missing_count"] == 3


def test_external_admission_contract_fails_missing_interaction_manifest_text(tmp_path):
    payload = audit_external_admission_contract(_paths(tmp_path, missing_interaction_text=True))

    assert payload["passed"] is False
    assert _checks_by_name(payload)["user_loop_review_return_contract_complete"]["passed"] is False


def test_external_admission_contract_fails_bad_receipt_state(tmp_path):
    payload = audit_external_admission_contract(_paths(tmp_path, receipt_complete=True))

    assert payload["passed"] is False
    assert _checks_by_name(payload)["receipt_reports_current_missing_evidence_without_admission"]["passed"] is False


def test_external_admission_contract_fails_missing_false_positive_guard(tmp_path):
    payload = audit_external_admission_contract(
        _paths(tmp_path, failed_fp="answer_key_leak_blocks_intake")
    )

    assert payload["passed"] is False
    assert _checks_by_name(payload)["false_positive_contract_covers_bad_returns"]["passed"] is False
