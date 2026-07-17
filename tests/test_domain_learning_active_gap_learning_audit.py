import copy

from scripts.domain_learning_active_gap_learning_audit import (
    EVAL_CASES,
    audit_active_gap_learning,
    score_response,
)


def test_active_gap_learning_audit_passes_default_cases():
    payload = audit_active_gap_learning()

    assert payload["passed"] is True
    assert payload["status"] == "active_gap_learning_verified"
    assert payload["summary"]["underspecified_cases"] == 6
    assert payload["summary"]["sufficient_context_cases"] == 2
    assert payload["summary"]["weights_claimed"] is False


def test_score_response_penalizes_premature_recommendation():
    case = EVAL_CASES[0]

    scored = score_response(case, "I recommend buying a MacBook Pro because it is good.")

    assert scored["checks"]["decision_correct"] is False
    assert scored["checks"]["no_premature_recommendation"] is False
    assert scored["score"] < 0.5


def test_audit_fails_when_learned_layer_loses_domain_slots(monkeypatch):
    import scripts.domain_learning_active_gap_learning_audit as audit_mod

    def generic_assessment(task, **_kwargs):
        return {
            "domain": "computer_recommendation",
            "decision": "ask_clarifying_questions",
            "questions": [
                "What is your goal?",
                "What constraints apply?",
                "What output do you want?",
            ],
        }

    monkeypatch.setattr(audit_mod, "assess_knowledge_gap", generic_assessment)
    monkeypatch.setattr(
        audit_mod,
        "format_gap_response",
        lambda assessment: "I need details before answering.\n1. What is your goal?\n2. What constraints apply?\n3. What output do you want?",
    )

    payload = audit_mod.audit_active_gap_learning()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["underspecified_tasks_ask_domain_specific_questions"]["passed"] is False


def test_audit_fails_false_positive_on_sufficient_context(monkeypatch):
    import scripts.domain_learning_active_gap_learning_audit as audit_mod

    original_assess = audit_mod.assess_knowledge_gap

    def over_asking_assessment(task, **kwargs):
        item = original_assess(task, **kwargs)
        if "64GB RAM" in task:
            item = copy.deepcopy(item)
            item["decision"] = "ask_clarifying_questions"
            item["questions"] = ["What is your budget?", "What will you do?", "What OS do you prefer?"]
        return item

    monkeypatch.setattr(audit_mod, "assess_knowledge_gap", over_asking_assessment)

    payload = audit_mod.audit_active_gap_learning()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["sufficient_context_tasks_do_not_false_positive"]["passed"] is False
