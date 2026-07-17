"""DB layer tests: migrations, the three stores, and hybrid (vec + FTS5 + RRF) retrieval."""
import math

import pytest

from learning_core.db import Database, run_migrations
from learning_core.db.database import _rrf

DIM = 8


def _emb(*vals) -> list[float]:
    """Pad/truncate to DIM and L2-normalize so distances are meaningful."""
    v = list(vals)[:DIM] + [0.0] * max(0, DIM - len(vals))
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


@pytest.fixture
def db(tmp_path):
    d = Database(tmp_path / "t.db", embed_dim=DIM)
    yield d
    d.close()


def test_migrations_create_all_tables(db):
    names = {r["name"] for r in db.conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    for t in ["domain_pack", "document_chunk", "memory", "skill", "episode",
              "lesson", "eval_case", "gdpval_task", "adapter", "learning_job",
              "adapter_training_example", "knowledge_gap_playbook",
              "knowledge_gap_context", "schema_migrations"]:
        assert t in names, f"missing table {t}"
    # virtual tables present
    vnames = {r["name"] for r in db.conn.execute(
        "SELECT name FROM sqlite_master WHERE name IN ('vec_chunks','fts_chunks')")}
    assert vnames == {"vec_chunks", "fts_chunks"}


def test_migrations_idempotent(db):
    # running again applies nothing new
    assert run_migrations(db.conn, embed_dim=DIM) == []


def test_embedding_dim_guard(db):
    with pytest.raises(ValueError):
        db.add_chunk(text="x", embedding=[0.1, 0.2])  # wrong dim


def test_vector_search_orders_by_similarity(db):
    pack = db.create_domain_pack("p")
    db.add_chunk(text="apple", embedding=_emb(1, 0, 0), domain_pack_id=pack)
    db.add_chunk(text="banana", embedding=_emb(0, 1, 0), domain_pack_id=pack)
    db.add_chunk(text="apricot", embedding=_emb(0.9, 0.1, 0), domain_pack_id=pack)
    hits = db.vector_search(_emb(1, 0, 0), k=3)
    assert db.conn.execute("SELECT text FROM document_chunk WHERE id=?",
                           (hits[0][0],)).fetchone()["text"] == "apple"
    # nearest non-identical should be apricot, not banana
    assert db.conn.execute("SELECT text FROM document_chunk WHERE id=?",
                           (hits[1][0],)).fetchone()["text"] == "apricot"


def test_literal_search_finds_exact_term(db):
    pack = db.create_domain_pack("p")
    db.add_chunk(text="The default timeout is 30s for the API", embedding=_emb(0, 0, 1),
                 domain_pack_id=pack)
    db.add_chunk(text="Unrelated text about fruit", embedding=_emb(0, 1, 0),
                 domain_pack_id=pack)
    hits = db.literal_search("timeout", k=5)
    assert len(hits) == 1
    assert "timeout" in db.conn.execute(
        "SELECT text FROM document_chunk WHERE id=?", (hits[0][0],)).fetchone()["text"]


def test_hybrid_search_combines_both_signals(db):
    pack = db.create_domain_pack("p")
    # semantically-near chunk (no exact term) + exact-term chunk (semantically far)
    db.add_chunk(text="fruit and produce", embedding=_emb(1, 0, 0), domain_pack_id=pack)
    db.add_chunk(text="the magic token XYZ123 appears here", embedding=_emb(0, 0, 1),
                 domain_pack_id=pack)
    res = db.hybrid_search("XYZ123", _emb(1, 0, 0), k=2)
    texts = {r["text"] for r in res}
    # literal arm must surface the exact-term chunk; vector arm the near one
    assert any("XYZ123" in t for t in texts)
    assert "fruit and produce" in texts


def test_literal_search_multiword_or(db):
    pack = db.create_domain_pack("p")
    db.add_chunk(text="bending moment governs the beam", embedding=_emb(0, 0, 1),
                 domain_pack_id=pack)
    db.add_chunk(text="unrelated cooking recipe", embedding=_emb(0, 1, 0), domain_pack_id=pack)
    # multi-word query should OR terms, not require an exact phrase
    res = db.hybrid_search("moment bending", _emb(0, 0, 1), k=5)
    assert any("bending moment" in r["text"] for r in res)


def test_hybrid_search_excludes_superseded(db):
    pack = db.create_domain_pack("p")
    cid = db.add_chunk(text="old version says foo", embedding=_emb(1, 0, 0), domain_pack_id=pack)
    db.conn.execute("UPDATE document_chunk SET superseded=1 WHERE id=?", (cid,))
    db.conn.commit()
    res = db.hybrid_search("foo", _emb(1, 0, 0), k=5)
    assert all(r["chunk_id"] != cid for r in res)


def test_rrf_rewards_agreement():
    # id 5 appears high in both rankings → should win
    fused = _rrf([[5, 1, 2], [5, 3, 4]])
    assert fused[0][0] == 5


def test_gdpval_task_locked_by_default(db):
    pack = db.create_domain_pack("p")
    db.conn.execute("INSERT INTO gdpval_task(domain_pack_id, prompt) VALUES (?,?)",
                    (pack, "Produce a structural load report"))
    db.conn.commit()
    row = db.conn.execute("SELECT locked FROM gdpval_task").fetchone()
    assert row["locked"] == 1


def test_knowledge_gap_playbooks_are_upserted_and_listed(db):
    playbook = {
        "domain": "demo_domain",
        "label": "Demo Domain",
        "keywords": ["demo", "handoff"],
        "slots": [
            {
                "key": "structure",
                "question": "Which required sections should I use?",
                "cues": ["required sections"],
                "critical": True,
            }
        ],
    }

    db.upsert_knowledge_gap_playbook(domain="demo_domain", playbook=playbook)
    db.upsert_knowledge_gap_playbook(
        domain="demo_domain",
        playbook={**playbook, "label": "Updated Demo"},
    )

    rows = db.list_knowledge_gap_playbooks()
    assert len(rows) == 1
    assert rows[0]["domain"] == "demo_domain"
    assert rows[0]["label"] == "Updated Demo"


def test_knowledge_gap_contexts_are_upserted_and_listed(db):
    context = {
        "domain": "computer_recommendation",
        "label": "Computer Recommendation",
        "context": "Workload is CAD and rendering; budget is under 2500 USD.",
        "known_slots": ["workload", "budget"],
        "source": "interview_response",
    }

    db.upsert_knowledge_gap_context(domain="computer_recommendation", context=context)
    db.upsert_knowledge_gap_context(
        domain="computer_recommendation",
        context={**context, "known_slots": ["workload", "budget", "portability"]},
    )

    rows = db.list_knowledge_gap_contexts()
    assert len(rows) == 1
    assert rows[0]["domain"] == "computer_recommendation"
    assert rows[0]["known_slots"] == ["workload", "budget", "portability"]
