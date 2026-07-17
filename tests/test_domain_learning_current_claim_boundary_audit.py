from copy import deepcopy

from scripts.domain_learning_current_claim_boundary_audit import audit_current_claim_boundary


PAPER = """# Proving a Local Learning Factory for GDPval-Style Work

## 2026-07-01 Current Proof Boundary

The current boundary is V211/V210/V224/V226/V227/V228/V230/V231/V232/V233/V234. V211 reports 9 runs,
96 cases, base mean 0.342, selected mean 1.000, +0.658 lift, 96/96 selected
wins, 96/96 production-clean cases, 33/33 core requirements, and 0/3 external
requirements.

This is local GDP-style and local/synthetic proof, not an official GDPval
leaderboard result. External proof still open until real/anonymized user
material, blind human/domain expert review, and user-perspective interaction
review are admitted.

V230 isolates the weights benefit boundary. LoRA/weights are selectively routed
and gated, not globally promoted.

V231 verifies the contribution budget as non-additive evidence, not a pie chart.

V232 verifies per-domain layer budgets across the six GDP-style non-tool domains.

V233 verifies reusable flywheel assets from synthetic/local verified outcomes.

V234 verifies the external admission contract while keeping returned external
evidence unadmitted.
"""


def _completion():
    return {
        "status": "core_synthetic_objective_verified_external_open",
        "passed": True,
        "goal_complete": False,
        "core_synthetic_objective_complete": True,
        "external_admission_complete": False,
        "summary": {
            "runs": 9,
            "cases": 96,
            "base_mean": 0.342,
            "selected_mean": 1.0,
            "selected_delta_vs_base": 0.658,
            "selected_wins_vs_base": 96,
            "production_clean_cases": 96,
            "core_requirements_satisfied": 33,
            "core_requirements": 33,
            "external_requirements_satisfied": 0,
            "external_requirements": 3,
            "external_open_requirements": [
                "real_or_anonymized_user_domain_material",
                "blind_human_or_domain_expert_review",
                "user_perspective_interaction_review",
            ],
        },
    }


def _dossier():
    return {
        "status": "core_proof_ready_external_admission_open",
        "passed": True,
        "goal_complete": False,
        "external_complete": False,
    }


def _critique():
    return {
        "status": "adversarial_critique_readiness_verified",
        "passed": True,
        "summary": {
            "external_complete": False,
            "completion_goal_complete": False,
            "open_external_gates": 3,
            "unanswered": 0,
            "external_open_requirements": [
                "blind_human_or_domain_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
        },
    }


def _domain_balance():
    return {
        "status": "domain_balance_verified",
        "passed": True,
        "summary": {
            "non_tool_cases": 24,
            "selected_wins_vs_base_non_tool": 24,
            "min_domain_delta_vs_base": 0.515,
            "weights_global_promotion": False,
        },
    }


def _gate_readiness():
    return {
        "status": "external_gate_closure_readiness_verified",
        "passed": True,
        "goal_complete": False,
        "summary": {
            "completion_open_requirements": [
                "blind_human_or_domain_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
            "dossier_open_requirements": [
                "blind_human_or_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
            "kit_open_requirements": [
                "blind_human_or_expert_review",
                "real_or_anonymized_user_domain_material",
                "user_perspective_interaction_review",
            ],
            "admission_contract_status": "external_admission_contract_verified",
            "admission_contract_required_return_groups": [
                "real_user_same_pack_proof",
                "standard_blind_review",
                "user_loop_interaction_review",
            ],
            "admission_contract_false_positive_checks_passed": True,
            "false_positive_required_checks_passed": 10,
            "false_positive_required_checks": 10,
            "non_fixture_scenario_failures": [],
            "scenario_expectation_failures": [],
        },
    }


def _docs(text=PAPER):
    return {"docs/paper_draft_revised_20260627.md": text}


def _audit(docs=None):
    return audit_current_claim_boundary(
        _completion(),
        _dossier(),
        _critique(),
        _domain_balance(),
        _gate_readiness(),
        docs or _docs(),
    )


def test_current_claim_boundary_accepts_current_scoped_claims():
    payload = _audit()

    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["v211_core_verified_external_open"]["passed"] is True
    assert checks["paper_matches_current_boundary"]["passed"] is True
    assert checks["forbidden_current_overclaims_absent"]["passed"] is True


def test_current_claim_boundary_rejects_official_gdpval_overclaim():
    text = PAPER + "\nThis is an official GDPval leaderboard result.\n"
    payload = _audit(_docs(text))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["forbidden_current_overclaims_absent"]["passed"] is False
    assert checks["forbidden_current_overclaims_absent"]["evidence"]["findings"][0]["assertion"] == (
        "official_gdpval_leaderboard"
    )


def test_current_claim_boundary_rejects_external_completion_overclaim():
    text = PAPER + "\nExternal admission complete after V227.\n"
    payload = _audit(_docs(text))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["forbidden_current_overclaims_absent"]["passed"] is False
    assert any(
        finding["assertion"] == "external_admission_complete"
        for finding in checks["forbidden_current_overclaims_absent"]["evidence"]["findings"]
    )


def test_current_claim_boundary_rejects_stale_paper_missing_current_artifacts():
    stale = """# Proving a Local Learning Factory for GDPval-Style Work

This local GDP-style and local/synthetic draft says V211/V230 has 9 runs and 96
cases, base mean 0.342, selected mean 1.000, +0.658, 33/33, and 0/3. It is
not an official GDPval leaderboard result. External proof still open.
LoRA/weights are gated and not globally promoted.
"""
    payload = _audit(_docs(stale))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["docs_reference_current_boundary_artifacts"]["passed"] is False
    assert checks["paper_matches_current_boundary"]["passed"] is False


def test_current_claim_boundary_fails_if_v211_claims_goal_complete():
    completion = _completion()
    completion["goal_complete"] = True

    payload = audit_current_claim_boundary(
        completion,
        _dossier(),
        _critique(),
        _domain_balance(),
        _gate_readiness(),
        _docs(),
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["v211_core_verified_external_open"]["passed"] is False


def test_current_claim_boundary_fails_if_domain_balance_promotes_weights():
    domain_balance = deepcopy(_domain_balance())
    domain_balance["summary"]["weights_global_promotion"] = True

    payload = audit_current_claim_boundary(
        _completion(),
        _dossier(),
        _critique(),
        domain_balance,
        _gate_readiness(),
        _docs(),
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["v226_domain_balance_prevents_aggregate_masking"]["passed"] is False


def test_current_claim_boundary_fails_if_admission_contract_is_not_in_gate_readiness():
    gate_readiness = deepcopy(_gate_readiness())
    gate_readiness["summary"]["admission_contract_status"] = "external_admission_contract_failed"

    payload = audit_current_claim_boundary(
        _completion(),
        _dossier(),
        _critique(),
        _domain_balance(),
        gate_readiness,
        _docs(),
    )

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["v227_external_gates_ready_but_not_admitted"]["passed"] is False
