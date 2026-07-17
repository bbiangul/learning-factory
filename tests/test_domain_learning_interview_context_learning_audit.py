import scripts.domain_learning_interview_context_learning_audit as audit_mod
from scripts.domain_learning_interview_context_learning_audit import (
    audit_interview_context_learning,
)


def test_interview_context_learning_audit_passes_default_cases():
    payload = audit_interview_context_learning()

    assert payload["passed"] is True
    assert payload["status"] == "interview_context_learning_verified"
    assert payload["summary"]["domain_count"] >= 7
    assert payload["summary"]["first_ask_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["context_learning_correct"] == payload["summary"]["domain_count"]
    assert (
        payload["summary"]["answer_from_learned_context_correct"]
        == payload["summary"]["domain_count"]
    )
    assert (
        payload["summary"]["persisted_context_answer_correct_after_restart"]
        == payload["summary"]["domain_count"]
    )
    assert payload["summary"]["generic_reask_after_context"] == 0
    assert payload["summary"]["computer_context_cases"] == 1
    assert payload["summary"]["weights_claimed"] is False


def test_interview_context_learning_audit_fails_when_context_is_not_stored(monkeypatch):
    original_engine = audit_mod.Engine

    class NoContextStoreEngine(original_engine):
        def learn_knowledge_gap_context(self, **kwargs):
            return {
                "context": {
                    "domain": kwargs["domain"],
                    "known_slots": [],
                    "slot_count": 0,
                },
                "registered_contexts": 0,
                "chunks_added": 0,
            }

    monkeypatch.setattr(audit_mod, "Engine", NoContextStoreEngine)

    payload = audit_interview_context_learning()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["interview_answers_are_persisted_as_context"]["passed"] is False
    assert checks["later_underspecified_request_answers_from_learned_context"]["passed"] is False
    assert checks["learned_context_survives_engine_restart"]["passed"] is False


def test_interview_context_learning_audit_fails_when_answer_path_ignores_context(monkeypatch):
    original_engine = audit_mod.Engine

    class ReaskingEngine(original_engine):
        def answer_with_knowledge_gap_guard(self, task, k=4):
            result = super().answer_with_knowledge_gap_guard(task, k=k)
            if result["decision"] == "answer" and result["assessment"].get("learned_context_used"):
                return {
                    "decision": "ask_clarifying_questions",
                    "needs_clarification": True,
                    "assessment": {
                        **result["assessment"],
                        "decision": "ask_clarifying_questions",
                    },
                    "response": "I need a few details before I can answer well.",
                    "answer": None,
                }
            return result

    monkeypatch.setattr(audit_mod, "Engine", ReaskingEngine)

    payload = audit_interview_context_learning()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["later_underspecified_request_answers_from_learned_context"]["passed"] is False
    assert checks["learned_context_survives_engine_restart"]["passed"] is False
