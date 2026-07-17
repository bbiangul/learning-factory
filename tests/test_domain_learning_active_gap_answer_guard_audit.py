from scripts.domain_learning_active_gap_answer_guard_audit import audit_active_gap_answer_guard

import scripts.domain_learning_active_gap_answer_guard_audit as audit_mod


def test_active_gap_answer_guard_audit_passes_default_cases():
    payload = audit_active_gap_answer_guard()

    assert payload["passed"] is True
    assert payload["status"] == "active_gap_answer_guard_verified"
    assert payload["summary"]["domain_count"] >= 6
    assert payload["summary"]["learn_content_route_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["ask_first_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["answer_after_context_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["source_grounded_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["weights_claimed"] is False


def test_active_gap_answer_guard_audit_fails_when_model_answers_too_early(monkeypatch):
    original_engine = audit_mod.Engine

    class PrematureAnswerEngine(original_engine):
        def answer_with_knowledge_gap_guard(self, task, k=4):
            return {
                "decision": "answer",
                "needs_clarification": False,
                "assessment": {"decision": "answer", "domain": "generic"},
                "response": "I recommend proceeding with a generic answer.",
                "answer": {"answer": "I recommend proceeding with a generic answer."},
            }

    monkeypatch.setattr(audit_mod, "Engine", PrematureAnswerEngine)

    payload = audit_active_gap_answer_guard()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["underspecified_flow_asks_before_answering"]["passed"] is False


def test_active_gap_answer_guard_audit_fails_when_answer_is_not_source_grounded(monkeypatch):
    original_engine = audit_mod.Engine

    class UngroundedAnswerEngine(original_engine):
        def answer_with_knowledge_gap_guard(self, task, k=4):
            diagnosis = self.diagnose_knowledge_gap(task)
            if diagnosis["assessment"]["decision"] == "ask_clarifying_questions":
                return super().answer_with_knowledge_gap_guard(task, k=k)
            return {
                "decision": "answer",
                "needs_clarification": False,
                "assessment": diagnosis["assessment"],
                "response": "Here is a generic answer without retrieved source context.",
                "answer": {
                    "answer": "Here is a generic answer without retrieved source context.",
                    "retrieved": [],
                    "validation": {"supported": False},
                },
            }

    monkeypatch.setattr(audit_mod, "Engine", UngroundedAnswerEngine)

    payload = audit_active_gap_answer_guard()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["sufficient_context_flow_answers_from_source"]["passed"] is False
    assert checks["answers_are_source_grounded_after_context"]["passed"] is False
