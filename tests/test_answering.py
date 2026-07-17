"""P1 cited answering + Source validation + correction capture (PRD §11.4, §6, §5.1)."""
import pytest

from learning_core.db import Database
from learning_core.learning.answering import (SourceValidator, generate_cited_answer,
                                              record_correction)
from learning_core.llm.embedder import StubEmbedder
from learning_core.llm.gateway import StubLLM

DIM = 32


@pytest.fixture
def ctx(tmp_path):
    db = Database(tmp_path / "t.db", embed_dim=DIM)
    emb = StubEmbedder(dim=DIM)
    llm = StubLLM()
    pack = db.create_domain_pack("p")
    for text in ["Shear and bending govern beam design.",
                 "Columns buckle under axial compression."]:
        db.add_chunk(text=text, embedding=emb.embed([text])[0], domain_pack_id=pack)
    yield db, emb, llm, pack
    db.close()


def test_answer_is_grounded_and_cited(ctx):
    db, emb, llm, pack = ctx
    res = generate_cited_answer(db, llm, emb, "how do beams behave under shear and bending?")
    assert res["citations"], "should cite the chunks it used"
    # the grounded stub answer reflects retrieved context
    assert "bending" in res["answer"].lower() or "shear" in res["answer"].lower()


def test_source_validator_accepts_supported_answer(ctx):
    db, emb, llm, pack = ctx
    res = generate_cited_answer(db, llm, emb, "shear and bending in beams")
    v = SourceValidator().validate(res["answer"], res["retrieved"])
    assert v["supported"] is True


def test_source_validator_rejects_unsupported_answer(ctx):
    db, emb, llm, pack = ctx
    res = generate_cited_answer(db, llm, emb, "shear and bending in beams")
    # an answer unrelated to any chunk must fail entailment
    v = SourceValidator().validate("The capital of France is Paris.", res["retrieved"])
    assert v["supported"] is False


def test_correction_creates_memory_lesson_and_evalcase(ctx):
    db, emb, llm, pack = ctx
    ids = record_correction(db, question="Is a beam OK in shear?",
                            correction="Check shear reinforcement near supports",
                            domain_pack_id=pack)
    assert ids["memory_id"] and ids["lesson_id"] and ids["eval_case_id"]
    # all start as draft — only the validator promotes them (PRD §11)
    assert db.conn.execute("SELECT status FROM lesson WHERE id=?",
                           (ids["lesson_id"],)).fetchone()["status"] == "draft"
    assert db.conn.execute("SELECT status FROM eval_case WHERE id=?",
                           (ids["eval_case_id"],)).fetchone()["status"] == "draft"
    # the eval case is authored by the user and would catch the regression
    ec = db.conn.execute("SELECT author, pass_criteria_json FROM eval_case WHERE id=?",
                         (ids["eval_case_id"],)).fetchone()
    assert ec["author"] == "user"
    assert "Check shear reinforcement" in ec["pass_criteria_json"]
