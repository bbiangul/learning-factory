import scripts.domain_learning_specialist_interview_audit as audit_mod
from scripts.domain_learning_specialist_interview_audit import audit_specialist_interview


def test_specialist_interview_audit_passes_default_cases():
    payload = audit_specialist_interview()

    assert payload["passed"] is True
    assert payload["status"] == "specialist_interview_verified"
    assert payload["summary"]["domain_count"] >= 7
    assert payload["summary"]["computer_recommendation_cases"] == 1
    assert payload["summary"]["learn_content_route_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["first_interview_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["generic_retrieval_baseline_rejected"] == payload["summary"]["domain_count"]
    assert payload["summary"]["answer_after_context_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["reuse_interview_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["computer_expected_term_hits"] >= 4
    assert payload["summary"]["weights_claimed"] is False


def test_specialist_interview_audit_fails_when_system_answers_underspecified(monkeypatch):
    original_engine = audit_mod.Engine

    class DirectAnswerEngine(original_engine):
        def answer_with_knowledge_gap_guard(self, task, k=4):
            result = super().answer_with_knowledge_gap_guard(task, k=k)
            if result["decision"] == "ask_clarifying_questions":
                return {
                    "decision": "answer",
                    "needs_clarification": False,
                    "assessment": {"decision": "answer", "domain": result["assessment"]["domain"]},
                    "response": "I recommend using a popular option from a best-of list.",
                    "answer": {"answer": "I recommend using a popular option from a best-of list."},
                }
            return result

    monkeypatch.setattr(audit_mod, "Engine", DirectAnswerEngine)

    payload = audit_specialist_interview()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["underspecified_requests_trigger_specialist_interview"]["passed"] is False
    assert checks["learned_interview_reused_on_paraphrase"]["passed"] is False


def test_specialist_interview_audit_fails_when_questions_are_generic(monkeypatch):
    original_engine = audit_mod.Engine

    class GenericQuestionEngine(original_engine):
        def answer_with_knowledge_gap_guard(self, task, k=4):
            result = super().answer_with_knowledge_gap_guard(task, k=k)
            if result["decision"] == "ask_clarifying_questions":
                domain = result["assessment"]["domain"]
                return {
                    **result,
                    "assessment": {**result["assessment"], "domain": domain},
                    "response": (
                        "I need a few details before answering.\n\n"
                        "1. What is your goal?\n"
                        "2. What constraints apply?\n"
                        "3. What output do you want?"
                    ),
                }
            return result

    monkeypatch.setattr(audit_mod, "Engine", GenericQuestionEngine)

    payload = audit_specialist_interview()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["underspecified_requests_trigger_specialist_interview"]["passed"] is False
    assert checks["computer_recommendation_interview_is_specific"]["passed"] is False
