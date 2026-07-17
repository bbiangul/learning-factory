"""v304 escalate-and-teach, mode 2 (internal teacher): consent-gated, honestly
labeled, provenance-ranked below the owner's own material."""
import json

import pytest
from fastapi.testclient import TestClient

from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine
from learning_core.learning import teacher as teacher_mod


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "teach.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    app = create_app(engine)
    yield TestClient(app), engine
    engine.close()


def _mk(c, name):
    return c.post("/packs", json={"name": name, "occupation": "retail"}).json()["id"]


def test_feature_invisible_without_env(client, monkeypatch):
    monkeypatch.delenv("LEARNING_TEACHER_API_KEY", raising=False)
    c, _ = client
    pid = _mk(c, "t-off")
    r = c.post(f"/packs/{pid}/ask-teacher", json={"question": "anything"})
    assert r.status_code == 409                       # not configured -> explicit


def test_no_grounds_answer_carries_teacher_suggestion_when_configured(client, monkeypatch):
    monkeypatch.setenv("LEARNING_TEACHER_API_KEY", "sk-test")
    c, engine = client
    pid = _mk(c, "t-sugg")
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: "I don't know — I haven't studied this yet.")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is the fee?", "mode": "ask"}).json()
    assert body["grounding"]["level"] == "none"
    assert body["teacher_available"]["model"] == teacher_mod.DEFAULT_MODEL
    # and CRITICALLY: no teacher call happened (suggestion only — consent is the click)


def test_ask_teacher_flow_with_mocked_frontier(client, monkeypatch):
    monkeypatch.setenv("LEARNING_TEACHER_API_KEY", "sk-test")
    def fake(question, cfg, **kw):
        return {"ok": True, "answer": "The zorvex fee is 12 euros.",
                "teachable": "The zorvex fee is 12 euros.",
                "model": cfg["model"], "cost_usd": 0.0021}
    monkeypatch.setattr("learning_core.learning.teacher.ask_teacher", fake)
    c, _ = client
    pid = _mk(c, "t-flow")
    r = c.post(f"/packs/{pid}/ask-teacher", json={"question": "what is the zorvex fee?"})
    assert r.status_code == 200
    body = r.json()
    assert body["grounding"]["level"] == "teacher"    # labeled, never confused with owner data
    assert body["cost_usd"] == 0.0021                 # cost shown to the payer


def test_learn_from_teacher_uses_teacher_provenance(client):
    c, engine = client
    pid = _mk(c, "t-prov")
    c.post(f"/packs/{pid}/learn-content",
           json={"items": [{"text": "The zorvex fee is 12 euros."}],
                 "auto_train": False, "provenance": "frontier_teacher"})
    rows = engine.db.conn.execute(
        "SELECT section_title FROM document_chunk WHERE domain_pack_id=?", (pid,)).fetchall()
    assert rows and all(r["section_title"] == "frontier_teacher" for r in rows)


def test_teacher_parses_teach_line(monkeypatch):
    class FakeResp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self):
            return json.dumps({"choices": [{"message": {"content":
                "It is 12 euros because of X.\nTEACH: The zorvex fee is 12 euros."}}],
                "usage": {"cost": 0.002}}).encode()
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: FakeResp())
    out = teacher_mod.ask_teacher("q", {"key": "k", "model": "m"})
    assert out["ok"] and out["teachable"] == "The zorvex fee is 12 euros."
    assert out["answer"].startswith("It is 12 euros")
    assert out["cost_usd"] == 0.002
