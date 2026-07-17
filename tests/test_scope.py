from fastapi.testclient import TestClient

from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine
from learning_core.learning.scope import (
    assess_named_policy_scope,
    named_policy_references,
)


def test_named_policy_extraction_is_narrow_and_domain_neutral():
    assert named_policy_references("Apply the Neral rule and the Zorren policy.") == (
        "Neral", "Zorren"
    )
    assert named_policy_references("What is our return policy?") == ()


def test_scope_accepts_learned_or_inline_definitions_and_rejects_absent_names():
    material = ["NERAL RULE v1: compute R from dusk and dawn."]
    assert assess_named_policy_scope("Apply the Neral rule.", material)["passed"] is True
    assert assess_named_policy_scope(
        "ZORREN RULE: compute X = 2*a. Apply the Zorren rule.", material
    )["passed"] is True
    scope = assess_named_policy_scope(
        "Under the Zorren rule, decide. The definition has not been supplied.", material
    )
    assert scope["passed"] is False and scope["unknown"] == ["Zorren"]


def test_engine_refuses_unknown_named_rule_but_allows_learned_rule(tmp_path):
    engine = Engine(Settings(
        db_path=str(tmp_path / "scope.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    ))
    try:
        client = TestClient(create_app(engine))
        pack = client.post("/packs", json={"name": "scope"}).json()["id"]
        client.post(f"/packs/{pack}/ingest", json={
            "chunks": ["NERAL RULE v1: compute R from dusk and dawn."]
        })
        engine.runner.process_one()

        unknown = client.post(f"/packs/{pack}/ask", json={
            "question": "Under the Zorren rule, decide. The definition has not been supplied."
        }).json()
        known = client.post(f"/packs/{pack}/ask", json={
            "question": "Under the Neral rule, decide."
        }).json()

        assert unknown["route"] == "knowledge_scope_guard"
        assert unknown["unknown_policies"] == ["Zorren"]
        assert "VERDICT: UNKNOWN" in unknown["answer"]
        assert "teach_suggestion" not in unknown
        assert known["route"] != "knowledge_scope_guard"
    finally:
        engine.close()
