from learning_core.learning.knowledge_gap import DomainPlaybook, SlotRequirement

import scripts.domain_learning_playbook_induction_audit as audit_mod
from scripts.domain_learning_playbook_induction_audit import audit_playbook_induction


def test_playbook_induction_audit_passes_default_cases():
    payload = audit_playbook_induction()

    assert payload["passed"] is True
    assert payload["status"] == "playbook_induction_verified"
    assert payload["summary"]["domain_count"] >= 6
    assert payload["summary"]["ask_cases_correct"] == payload["summary"]["underspecified_cases"]
    assert payload["summary"]["sufficient_context_correct"] == payload["summary"]["sufficient_context_cases"]
    assert payload["summary"]["heldout_used_for_induction"] is False
    assert payload["summary"]["weights_claimed"] is False


def test_playbook_induction_audit_fails_weak_inducer(monkeypatch):
    def weak_inducer(*, domain, label=None, examples=None, keywords=(), **kwargs):
        return DomainPlaybook(
            domain=domain,
            label=label or domain,
            keywords=tuple(keywords) or ("task",),
            slots=(
                SlotRequirement(
                    "generic_goal",
                    "What is the goal?",
                    ("goal",),
                ),
            ),
        )

    monkeypatch.setattr(audit_mod, "induce_playbook_from_examples", weak_inducer)

    payload = audit_playbook_induction()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["induced_playbooks_have_domain_slots"]["passed"] is False
    assert checks["induced_slots_align_with_heldout_requirements"]["passed"] is False
