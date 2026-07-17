"""Memory mechanics: trigger matching (§6.2), conflict resolution + forgetting GC (§5.3)."""
import pytest

from learning_core.db import Database
from learning_core.learning.memory import (forget_gc, match_lessons, match_skills,
                                           store_memory)
from learning_core.learning.skills import create_skill
from learning_core.llm.embedder import StubEmbedder

# 768 dims (the real default) so the hashing stub's token-overlap signal isn't drowned by
# collisions — trigger matching needs semantic-ish overlap, not orthogonal one-hot vectors.
DIM = 768


@pytest.fixture
def ctx(tmp_path):
    db = Database(tmp_path / "t.db", embed_dim=DIM)
    emb = StubEmbedder(dim=DIM)
    yield db, emb
    db.close()


def test_match_skills_by_trigger_similarity(ctx):
    db, emb = ctx
    pack = db.create_domain_pack("p")
    s1 = create_skill(db, domain_pack_id=pack, name="beam-check",
                      steps=[{"tool": "x", "expected_postcondition": "y"}],
                      trigger="check shear and bending in a beam")
    create_skill(db, domain_pack_id=pack, name="cook",
                 steps=[{"tool": "x", "expected_postcondition": "y"}],
                 trigger="bake a chocolate cake")
    db.conn.execute("UPDATE skill SET status='approved'")
    db.conn.commit()
    hits = match_skills(db, emb, "how to verify beam shear", domain_pack_id=pack)
    assert hits and hits[0]["skill_id"] == s1


def test_match_skills_threshold_excludes_unrelated(ctx):
    db, emb = ctx
    pack = db.create_domain_pack("p")
    create_skill(db, domain_pack_id=pack, name="cook",
                 steps=[{"tool": "x", "expected_postcondition": "y"}],
                 trigger="bake a chocolate cake")
    db.conn.execute("UPDATE skill SET status='approved'")
    db.conn.commit()
    assert match_skills(db, emb, "quantum chromodynamics lagrangian",
                        domain_pack_id=pack, threshold=0.5) == []


def test_match_lessons_respects_negative_guard(ctx):
    db, emb = ctx
    db.conn.execute(
        "INSERT INTO lesson(correction, should_apply_when, should_not_apply_when, status) "
        "VALUES (?,?,?, 'approved')",
        ("check shear reinforcement", "designing a concrete beam", "designing a steel column"))
    db.conn.commit()
    assert match_lessons(db, emb, "designing a concrete beam")          # applies
    # a task closer to the negative guard should be suppressed
    assert match_lessons(db, emb, "designing a steel column") == []


def test_conflict_resolution_correction_wins(ctx):
    db, emb = ctx
    a = store_memory(db, type="fact", content="deadline is June 10",
                     subject_key="deadline", confidence=0.9)
    b = store_memory(db, type="correction", content="deadline is June 20",
                     subject_key="deadline", confidence=0.5, authority="user")
    assert b["conflict"]["winner"] == b["memory_id"]
    assert db.conn.execute("SELECT status FROM memory WHERE id=?",
                           (a["memory_id"],)).fetchone()["status"] == "deprecated"


def test_forget_gc_deprecates_low_confidence_unused(ctx):
    db, emb = ctx
    keep = store_memory(db, type="fact", content="solid", confidence=0.9)["memory_id"]
    drop = store_memory(db, type="fact", content="flimsy guess", confidence=0.1)["memory_id"]
    out = forget_gc(db)
    assert out["deprecated"] == 1
    assert db.conn.execute("SELECT status FROM memory WHERE id=?", (keep,)).fetchone()["status"] != "deprecated"
    assert db.conn.execute("SELECT status FROM memory WHERE id=?", (drop,)).fetchone()["status"] == "deprecated"
