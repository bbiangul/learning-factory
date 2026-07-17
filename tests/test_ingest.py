"""P1 ingest: structure-aware chunking, dedup, and re-ingest versioning (PRD §5.3, §13)."""
import pytest

from learning_core.db import Database
from learning_core.learning.ingest import chunk_text, ingest_text
from learning_core.llm.embedder import StubEmbedder

DIM = 32

DOC = """# Beams
Bending moment and shear force govern beam strength. Reinforcement resists tension.

A second paragraph about the same topic continues here with more detail and words.

# Columns
Columns carry axial load. Slenderness causes buckling under compression.
"""


def test_chunk_tracks_section_titles():
    chunks = chunk_text(DOC, target_chars=120, overlap=20)
    sections = {c["section_title"] for c in chunks}
    assert "Beams" in sections and "Columns" in sections
    # a Columns chunk should mention buckling
    assert any(c["section_title"] == "Columns" and "buckling" in c["text"] for c in chunks)


def test_chunk_respects_target_size():
    chunks = chunk_text(DOC, target_chars=120, overlap=20)
    assert len(chunks) >= 2  # the doc is split, not one blob


@pytest.fixture
def db(tmp_path):
    d = Database(tmp_path / "t.db", embed_dim=DIM)
    yield d
    d.close()


def test_ingest_stores_and_dedups(db):
    emb = StubEmbedder(dim=DIM)
    pack = db.create_domain_pack("p")
    r1 = ingest_text(db, emb, domain_pack_id=pack, text=DOC, source_file="a.md")
    assert r1["chunks_added"] > 0
    # ingesting the SAME content again as a different source → all duplicate-skipped
    r2 = ingest_text(db, emb, domain_pack_id=pack, text=DOC, source_file="b.md")
    assert r2["chunks_added"] == 0 and r2["duplicates_skipped"] == r2["total"]


def test_reingest_supersedes_old_version(db):
    emb = StubEmbedder(dim=DIM)
    pack = db.create_domain_pack("p")
    ingest_text(db, emb, domain_pack_id=pack, text="old content about beams", source_file="a.md")
    old_active = db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE source_file='a.md' AND superseded=0"
    ).fetchone()["c"]
    assert old_active == 1
    # re-ingest a changed version of the SAME source
    ingest_text(db, emb, domain_pack_id=pack, text="new content about beams and shear",
                source_file="a.md")
    active = db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE source_file='a.md' AND superseded=0"
    ).fetchone()["c"]
    superseded = db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE source_file='a.md' AND superseded=1"
    ).fetchone()["c"]
    assert active == 1 and superseded == 1
