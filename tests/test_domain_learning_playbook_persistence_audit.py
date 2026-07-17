from learning_core.learning.knowledge_gap import induce_playbook_from_examples

import scripts.domain_learning_playbook_persistence_audit as audit_mod
from scripts.domain_learning_playbook_persistence_audit import audit_playbook_persistence


def test_playbook_persistence_audit_passes_default_cases():
    payload = audit_playbook_persistence()

    assert payload["passed"] is True
    assert payload["status"] == "playbook_persistence_verified"
    assert payload["summary"]["domain_count"] >= 6
    assert payload["summary"]["persisted_before_restart"] == payload["summary"]["domain_count"]
    assert payload["summary"]["loaded_after_restart"] == payload["summary"]["domain_count"]
    assert (
        payload["summary"]["underspecified_correct_after_restart"]
        == payload["summary"]["domain_count"]
    )
    assert (
        payload["summary"]["sufficient_context_correct_after_restart"]
        == payload["summary"]["domain_count"]
    )
    assert payload["summary"]["weights_claimed"] is False


def test_playbook_persistence_audit_fails_when_learning_is_not_persisted(monkeypatch):
    original_engine = audit_mod.Engine

    class NonPersistingEngine(original_engine):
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
            self._knowledge_gap_playbooks = [
                item for item in self._knowledge_gap_playbooks if item.domain != playbook.domain
            ]
            self._knowledge_gap_playbooks.insert(0, playbook)
            return {
                "playbook": self._serialize_gap_playbook(playbook),
                "registered_playbooks": len(self._knowledge_gap_playbooks),
            }

    monkeypatch.setattr(audit_mod, "Engine", NonPersistingEngine)

    payload = audit_playbook_persistence()

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["playbooks_persisted_before_restart"]["passed"] is False
    assert checks["playbooks_reloaded_after_restart"]["passed"] is False
