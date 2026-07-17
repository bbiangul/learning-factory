from scripts.domain_learning_external_validity_status_audit import audit_external_validity_status


def _goal_status(core_open=False):
    requirements = [
        {"requirement": "deliberately_weak_base_model", "satisfied": not core_open},
        {"requirement": "factory_materially_stronger_than_base", "satisfied": True},
        {"requirement": "real_or_anonymized_user_domain_material", "satisfied": False},
        {"requirement": "blind_human_or_expert_review", "satisfied": False},
    ]
    return {
        "status": "system_proof_verified_external_validity_open",
        "goal_complete": False,
        "satisfied_count": sum(1 for item in requirements if item["satisfied"]),
        "requirement_count": len(requirements),
        "open_requirements": [
            item["requirement"] for item in requirements if not item["satisfied"]
        ],
        "requirements": requirements,
    }


def _consensus(passed=False):
    return {
        "status": "blind_review_consensus_passed" if passed else "waiting_for_reviews",
        "passed": passed,
        "goal_requirement_satisfied": passed,
        "reviewers": ["r1", "r2"] if passed else [],
        "review_rows_received": 16 if passed else 0,
        "criteria": {"min_reviewers": 2},
    }


def _pack_intake(passed=False):
    return {
        "status": "real_user_pack_ready" if passed else "real_user_pack_not_ready",
        "passed": passed,
        "goal_requirement_satisfied": passed,
        "summary": {"heldout_tasks": 16 if passed else 1},
    }


def test_external_validity_status_keeps_current_v38_v39_open():
    payload = audit_external_validity_status(
        _goal_status(),
        _consensus(passed=False),
        _pack_intake(passed=False),
    )

    assert payload["goal_complete"] is False
    assert payload["status"] == "external_validity_open"
    assert payload["open_requirements"] == [
        "blind_human_or_expert_review",
        "real_or_anonymized_user_domain_material",
    ]


def test_external_validity_status_requires_real_user_proof_after_intake():
    payload = audit_external_validity_status(
        _goal_status(),
        _consensus(passed=True),
        _pack_intake(passed=True),
    )

    assert payload["goal_complete"] is False
    assert payload["status"] == "external_validity_ready_for_real_user_proof"
    requirements = {item["requirement"]: item for item in payload["requirements"]}
    assert requirements["blind_human_or_expert_review"]["status"] == "satisfied"
    assert requirements["real_or_anonymized_user_domain_material"]["status"] == "ready_for_proof"


def test_external_validity_status_can_complete_with_consensus_and_real_user_proof():
    payload = audit_external_validity_status(
        _goal_status(),
        _consensus(passed=True),
        _pack_intake(passed=True),
        {"status": "real_user_proof_admitted", "passed": True, "goal_requirement_satisfied": True},
    )

    assert payload["goal_complete"] is True
    assert payload["status"] == "goal_complete"
    assert payload["open_requirements"] == []


def test_external_validity_status_can_require_user_loop_interaction_review():
    payload = audit_external_validity_status(
        _goal_status(),
        _consensus(passed=True),
        _pack_intake(passed=True),
        {"status": "real_user_proof_admitted", "passed": True, "goal_requirement_satisfied": True},
        interaction_review_consensus=_consensus(passed=False),
    )

    assert payload["goal_complete"] is False
    assert payload["status"] == "external_validity_open"
    assert payload["open_requirements"] == ["user_perspective_interaction_review"]

    complete = audit_external_validity_status(
        _goal_status(),
        _consensus(passed=True),
        _pack_intake(passed=True),
        {"status": "real_user_proof_admitted", "passed": True, "goal_requirement_satisfied": True},
        interaction_review_consensus=_consensus(passed=True),
    )

    assert complete["goal_complete"] is True
    assert complete["open_requirements"] == []


def test_external_validity_status_does_not_hide_open_core_proof():
    payload = audit_external_validity_status(
        _goal_status(core_open=True),
        _consensus(passed=True),
        _pack_intake(passed=True),
        {"status": "real_user_proof_admitted", "passed": True, "goal_requirement_satisfied": True},
    )

    assert payload["goal_complete"] is False
    assert payload["status"] == "core_proof_open"
    assert "synthetic_core_system_proof" in payload["open_requirements"]
