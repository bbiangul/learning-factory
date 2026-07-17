from scripts.domain_learning_user_perspective_loop_audit import (
    audit_user_perspective_learning_loop,
)


def test_user_perspective_learning_loop_audit_passes():
    payload = audit_user_perspective_learning_loop()

    assert payload["passed"] is True
    assert payload["status"] == "user_perspective_learning_loop_verified"
    summary = payload["summary"]
    assert summary["domain_count"] >= 7
    assert summary["first_learning_plan_correct"] == summary["domain_count"]
    assert summary["later_learning_plan_answerable_from_context"] == summary["domain_count"]
    assert summary["later_answer_from_context_correct"] == summary["domain_count"]
    assert summary["tool_required_domains_correct"] == summary["tool_required_domain_count"]
    assert summary["source_only_shortcut_blocked"] == summary["domain_count"]
    assert summary["weights_claimed"] is False


def test_user_perspective_learning_loop_audit_fails_source_only_shortcut(monkeypatch):
    from scripts import domain_learning_user_perspective_loop_audit as audit

    original = audit.Engine.plan_learning_layers

    def source_only_plan(self, task):
        payload = original(self, task)
        if payload.get("needs_user_input"):
            payload["needs_user_input"] = False
            payload["can_answer_now"] = True
            for action in payload.get("actions", []):
                if action.get("layer") == "ask_user":
                    action["status"] = "not_needed"
                    action["questions"] = []
            payload["nontechnical_summary"] = "I can answer by retrieving sources."
        return payload

    monkeypatch.setattr(audit.Engine, "plan_learning_layers", source_only_plan)

    payload = audit_user_perspective_learning_loop()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["first_plan_exposes_missing_user_context_before_answer"]["passed"] is False
    assert checks["source_rag_not_treated_as_self_learning_by_itself"]["passed"] is False
