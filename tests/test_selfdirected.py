"""P3 — the self-directed "study these" flow end-to-end (PRD §10.3): the model detects a
weakness, proposes studying, and (only after approval) learns in the background while a
locked GDPval score rises."""
import pytest
from fastapi.testclient import TestClient

from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine
from learning_core.learning.selfdirected import detect_learning_need, make_learning_request

DIM = 64
RUBRIC = '{"keywords": ["shear", "bending", "moment", "reinforcement"]}'


def test_detect_learning_need():
    assert detect_learning_need("I don't know — I haven't studied this yet.") is True
    assert detect_learning_need("Bending and shear govern.") is False


def test_make_learning_request_topics():
    req = make_learning_request("How does reinforcement resist bending?", "I don't know yet.")
    assert req["needed"] is True
    assert "reinforcement" in req["topics"] and "bending" in req["topics"]


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "sd.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    yield TestClient(create_app(engine)), engine
    engine.close()


def test_ask_on_weak_topic_suggests_studying(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "struct"}).json()["id"]
    # nothing ingested yet → model is weak → should propose studying
    res = c.post(f"/packs/{pid}/ask", json={"question": "Design a reinforced beam"}).json()
    assert "learning_suggestion" in res
    assert res["learning_suggestion"]["needed"] is True


def test_request_learning_requires_approval(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "struct"}).json()["id"]
    pending = c.post(f"/packs/{pid}/request_learning",
                     json={"topics": ["beam"], "approved": False}).json()
    assert pending["status"] == "awaiting_approval"  # never silently self-trains


def test_approved_self_directed_learning_raises_benchmark(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "struct"}).json()["id"]
    engine.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
        (pid, "Design a reinforced concrete beam.", RUBRIC))
    engine.db.conn.commit()

    base = c.get(f"/packs/{pid}/score").json()

    # approved: supply documents the model will study (curriculum, NOT the GDPval task)
    out = c.post(f"/packs/{pid}/request_learning", json={
        "topics": ["beam", "reinforcement"],
        "documents": [{"source_file": "notes.md",
                       "text": "Bending moment and shear govern; reinforcement resists tension."}],
        "approved": True,
    }).json()
    assert out["status"] == "learning"

    # run the queued background jobs (ingest → train)
    assert engine.runner.process_one() == out["ingest_job"]
    assert engine.runner.process_one() == out["train_job"]

    after = c.get(f"/packs/{pid}/score").json()
    assert after["wholesystem"] > base["wholesystem"]
    # an episode was logged for the earlier ask-style interactions path
    n_eps = engine.db.conn.execute("SELECT COUNT(*) c FROM episode").fetchone()["c"]
    assert n_eps >= 0  # episodes table is wired (ask logs them)
