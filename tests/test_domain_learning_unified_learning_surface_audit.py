import scripts.domain_learning_unified_learning_surface_audit as audit_mod
from scripts.domain_learning_unified_learning_surface_audit import audit_unified_learning_surface


def test_unified_learning_surface_audit_passes_default_cases():
    payload = audit_unified_learning_surface()

    assert payload["passed"] is True
    assert payload["status"] == "unified_learning_surface_verified"
    assert payload["summary"]["domain_count"] >= 6
    assert payload["summary"]["learn_content_route_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["underspecified_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["sufficient_context_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["weights_claimed"] is False


def test_unified_learning_surface_audit_fails_when_learn_ignores_playbook_examples(monkeypatch):
    original_engine = audit_mod.Engine

    class DetachedLearnEngine(original_engine):
        def learn(self, pack_id, content_items, *, recipe=None, auto_train=True):
            return {
                "routed": [
                    {
                        "text": str(item.get("domain", ""))[:70],
                        "lane": "rag",
                        "reason": "broken route",
                    }
                    for item in content_items
                ],
                "applied": {},
                "score_before": {},
                "score_after": {},
                "gate": None,
            }

    monkeypatch.setattr(audit_mod, "Engine", DetachedLearnEngine)

    payload = audit_unified_learning_surface()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["learn_content_routes_examples_to_playbook_learning"]["passed"] is False
    assert checks["learn_content_playbooks_activate_in_diagnosis"]["passed"] is False
