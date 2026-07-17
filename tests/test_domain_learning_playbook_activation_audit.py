from learning_core.learning.knowledge_gap import induce_playbook_from_examples

import scripts.domain_learning_playbook_activation_audit as audit_mod
from scripts.domain_learning_playbook_activation_audit import audit_playbook_activation


def test_playbook_activation_audit_passes_default_cases():
    payload = audit_playbook_activation()

    assert payload["passed"] is True
    assert payload["status"] == "playbook_activation_verified"
    assert payload["summary"]["domain_count"] >= 6
    assert payload["summary"]["registered_playbooks"] == payload["summary"]["domain_count"]
    assert payload["summary"]["underspecified_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["sufficient_context_correct"] == payload["summary"]["domain_count"]
    assert payload["summary"]["weights_claimed"] is False


def test_playbook_activation_audit_fails_when_learning_is_detached(monkeypatch):
    original_engine = audit_mod.Engine

    class DetachedEngine(original_engine):
        def learn_knowledge_gap_playbook(
            self,
            *,
            domain: str,
            examples: list[dict],
            label: str | None = None,
            keywords: list[str] | None = None,
        ) -> dict:
            playbook = induce_playbook_from_examples(
                domain=domain,
                label=label,
                examples=examples,
                keywords=keywords or (),
            )
            return {
                "playbook": self._serialize_gap_playbook(playbook),
                "registered_playbooks": len(self._knowledge_gap_playbooks),
            }

    monkeypatch.setattr(audit_mod, "Engine", DetachedEngine)

    payload = audit_playbook_activation()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["learned_playbooks_registered"]["passed"] is False
    assert checks["ordinary_diagnosis_uses_learned_playbooks"]["passed"] is False
