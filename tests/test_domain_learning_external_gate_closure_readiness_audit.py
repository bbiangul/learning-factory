import json

from scripts.domain_learning_external_gate_closure_readiness_audit import (
    REQUIRED_ADMISSION_RETURN_GROUPS,
    REQUIRED_FALSE_POSITIVE_CHECKS,
    REQUIRED_KIT_CHECKS,
    REQUIRED_PIPELINE_CHECKS,
    REQUIRED_SCENARIOS,
    audit_external_gate_closure_readiness,
)


def _write(path, payload):
    path.write_text(json.dumps(payload))
    return path


def _checks(names, *, failed=None):
    failed = failed or set()
    return [{"name": name, "passed": name not in failed} for name in names]


def _touch_artifacts(tmp_path):
    artifact_dir = tmp_path / "pipeline_artifacts"
    artifact_dir.mkdir()
    artifacts = {}
    for name in [
        "pipeline",
        "pipeline_markdown",
        "inbox",
        "receipt",
        "receipt_markdown",
        "intake",
        "return_dossier",
        "completion",
        "completion_markdown",
        "external_evidence_kit",
        "external_evidence_field_guide",
    ]:
        path = artifact_dir / f"{name}.json"
        path.write_text("{}")
        artifacts[name] = str(path)
    return artifacts


def _scenarios(*, partial_closes=False):
    rows = {}
    for name in REQUIRED_SCENARIOS:
        expect_goal = name == "all_three_fixture_admits_mechanically"
        goal_complete = partial_closes if name == "standard_review_only_rejected" else expect_goal
        rows[name] = {
            "config": {"expect_goal": expect_goal},
            "summary": {
                "status": "external_return_pipeline_goal_complete" if goal_complete else "external_return_pipeline_received_not_admitted",
                "passed": True,
                "goal_complete": goal_complete,
                "intake_status": "external_evidence_admitted_goal_complete" if goal_complete else "external_evidence_received_not_admitted",
            },
        }
    return rows


def _paths(tmp_path, *, failed_kit_check=None, partial_closes=False, admission_contract_passed=True):
    completion = _write(tmp_path / "completion.json", {
        "status": "core_synthetic_objective_verified_external_open",
        "passed": True,
        "goal_complete": False,
        "core_synthetic_objective_complete": True,
        "external_admission_complete": False,
        "summary": {
            "external_open_requirements": [
                "real_or_anonymized_user_domain_material",
                "blind_human_or_domain_expert_review",
                "user_perspective_interaction_review",
            ]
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
            ]
        },
    })
    kit = _write(tmp_path / "kit.json", {
        "status": "external_evidence_collection_ready",
        "passed": failed_kit_check is None,
        "goal_complete": False,
        "checks": _checks(REQUIRED_KIT_CHECKS, failed={failed_kit_check} if failed_kit_check else set()),
        "handoff_summary": {
            "reviewer_items": 8,
            "interaction_reviewer_items": 7,
            "distinct_review_track_reviewer_ids_required": True,
            "open_requirements": [
                "blind_human_or_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
        },
    })
    pipeline = _write(tmp_path / "pipeline.json", {
        "status": "external_return_pipeline_waiting",
        "passed": True,
        "goal_complete": False,
        "external_evidence_supplied": False,
        "checks": _checks(REQUIRED_PIPELINE_CHECKS),
        "child_statuses": {
            "inbox": {"status": "external_evidence_inbox_waiting", "passed": True, "goal_complete": False},
            "intake": {
                "status": "waiting_for_external_evidence",
                "passed": True,
                "goal_complete": False,
                "external_evidence_supplied": False,
            },
            "completion": {
                "status": "core_synthetic_objective_verified_external_open",
                "passed": True,
                "goal_complete": False,
                "core_synthetic_objective_complete": True,
                "external_admission_complete": False,
            },
            "external_evidence_kit": {
                "status": "external_evidence_collection_ready",
                "passed": True,
                "goal_complete": False,
            },
        },
        "artifacts": _touch_artifacts(tmp_path),
    })
    false_positive = _write(tmp_path / "false_positive.json", {
        "status": "external_return_false_positive_audit_passed",
        "passed": True,
        "goal_complete": False,
        "fixture_only": True,
        "checks": _checks(REQUIRED_FALSE_POSITIVE_CHECKS),
        "scenarios": _scenarios(partial_closes=partial_closes),
    })
    admission_contract = _write(tmp_path / "admission_contract.json", {
        "status": "external_admission_contract_verified",
        "passed": admission_contract_passed,
        "goal_complete": False,
        "summary": {
            "open_external_gates": 3,
            "required_return_groups": sorted(REQUIRED_ADMISSION_RETURN_GROUPS),
            "receipt_missing_count": 3,
            "blocking_issue_count": 0,
            "goal_evidence_complete_candidate": False,
            "false_positive_required_checks": 9,
            "false_positive_required_checks_passed": 9 if admission_contract_passed else 8,
        },
        "allowed_claims": ["The external admission contract is explicit."],
        "forbidden_claims": ["V234 is returned external evidence."],
    })
    critique = _write(tmp_path / "critique.json", {
        "status": "adversarial_critique_readiness_verified",
        "passed": True,
        "goal_complete": False,
        "summary": {
            "open_external_gates": 3,
            "unanswered": 0,
            "external_open_requirements": [
                "blind_human_or_domain_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
        },
    })
    field_guide = tmp_path / "FIELD_GUIDE.md"
    field_guide.write_text(
        "review_results/\n"
        "interaction_review_results/\n"
        "interaction_reviewer_manifest.json\n"
        "Real-user pack scaffold\n"
        "Do not send `answer_key.json`\n"
        "30+ character rationale note\n"
        "Use reviewer IDs distinct\n"
        "Rerun the V220 external return pipeline\n"
    )
    return {
        "completion_audit": completion,
        "external_proof_dossier": dossier,
        "external_evidence_kit": kit,
        "external_return_pipeline": pipeline,
        "external_return_false_positive": false_positive,
        "external_admission_contract": admission_contract,
        "adversarial_critique": critique,
        "field_guide": field_guide,
    }


def test_external_gate_closure_readiness_passes_actionable_open_gates(tmp_path):
    payload = audit_external_gate_closure_readiness(_paths(tmp_path))

    assert payload["status"] == "external_gate_closure_readiness_verified"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["summary"]["kit_required_checks_passed"] == payload["summary"]["kit_required_checks"]


def test_external_gate_closure_readiness_fails_when_collection_kit_regresses(tmp_path):
    payload = audit_external_gate_closure_readiness(
        _paths(tmp_path, failed_kit_check="blind_review_public_bundle_key_free_and_checksum_clean")
    )

    assert payload["status"] == "external_gate_closure_readiness_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["collection_kit_is_actionable_key_free_and_separated"]["passed"] is False


def test_external_gate_closure_readiness_fails_if_partial_return_closes(tmp_path):
    payload = audit_external_gate_closure_readiness(_paths(tmp_path, partial_closes=True))

    assert payload["status"] == "external_gate_closure_readiness_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["false_positive_replay_blocks_partial_or_contaminated_returns"]["passed"] is False


def test_external_gate_closure_readiness_fails_when_admission_contract_regresses(tmp_path):
    payload = audit_external_gate_closure_readiness(_paths(tmp_path, admission_contract_passed=False))

    assert payload["status"] == "external_gate_closure_readiness_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["external_admission_contract_is_explicit_and_non_admitting"]["passed"] is False
