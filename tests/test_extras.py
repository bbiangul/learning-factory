"""LLM-judge grader (§12), accumulation-triggered cadence (§13), lesson extractor (§6.3)."""
import pytest

from learning_core.config import GraderConfig
from learning_core.db import Database
from learning_core.learning.controller import maybe_trigger_training
from learning_core.learning.evaluator import Judge, LLMJudge, get_judge
from learning_core.learning.jobs import JobRunner
from learning_core.learning.lessons import extract_lessons_from_episodes
from learning_core.learning.tools import log_episode

DIM = 8


class FakeLLM:
    def __init__(self, out):
        self.out = out
    def generate(self, prompt, **kw):
        return self.out


@pytest.fixture
def db(tmp_path):
    d = Database(tmp_path / "t.db", embed_dim=DIM)
    yield d
    d.close()


# ── LLM-judge ───────────────────────────────────────────────────────────────
def test_llm_judge_parses_score():
    j = LLMJudge(FakeLLM("I'd rate this 8 out of 10"))
    assert j.score("ans", "ref", {}) == pytest.approx(0.8)


def test_llm_judge_clamps_and_handles_no_number():
    assert LLMJudge(FakeLLM("no number here")).score("a", "r", {}) == 0.0
    assert LLMJudge(FakeLLM("12")).score("a", "r", {}) == 1.0  # clamped to 1.0


def test_get_judge_defaults_to_stub_keyword_judge():
    j = get_judge(GraderConfig(runtime="stub"), FakeLLM("8"))
    assert isinstance(j, Judge) and not isinstance(j, LLMJudge)


def test_get_judge_uses_llm_when_configured():
    j = get_judge(GraderConfig(runtime="transformers"), FakeLLM("8"))
    assert isinstance(j, LLMJudge)


# ── training cadence ──────────────────────────────────────────────────────────
def test_cadence_triggers_at_threshold(db):
    runner = JobRunner(db)
    pack = db.create_domain_pack("p")
    # below threshold → no job
    db.conn.execute("INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output) "
                    "VALUES (?,?,?)", (pack, "a", "b"))
    db.conn.commit()
    assert maybe_trigger_training(db, runner, pack, threshold_n=2) is None
    # reach threshold → job enqueued
    db.conn.execute("INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output) "
                    "VALUES (?,?,?)", (pack, "c", "d"))
    db.conn.commit()
    jid = maybe_trigger_training(db, runner, pack, threshold_n=2)
    assert jid is not None
    assert db.conn.execute("SELECT type FROM learning_job WHERE id=?", (jid,)).fetchone()["type"] == "train"


def test_cadence_ignores_already_trained_examples(db):
    runner = JobRunner(db)
    pack = db.create_domain_pack("p")
    for x in "abc":
        db.conn.execute("INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output) "
                        "VALUES (?,?,?)", (pack, x, x))
    db.conn.commit()
    ids = [r["id"] for r in db.conn.execute("SELECT id FROM adapter_training_example")]
    # an adapter already trained on all of them → nothing new to learn
    import json
    db.conn.execute("INSERT INTO adapter(domain_pack_id, name, train_example_ids_json) "
                    "VALUES (?,?,?)", (pack, "a1", json.dumps(ids)))
    db.conn.commit()
    assert maybe_trigger_training(db, runner, pack, threshold_n=2) is None


# ── lesson extractor ──────────────────────────────────────────────────────────
def test_extract_lessons_from_failed_episodes(db):
    log_episode(db, task="ask", user_request="hard question", result="weak answer",
                success_score=0.0)
    log_episode(db, task="ask", user_request="easy", result="good", success_score=1.0)
    ids = extract_lessons_from_episodes(db)
    assert len(ids) == 1  # only the failed episode
    row = db.conn.execute("SELECT status, should_apply_when FROM lesson WHERE id=?",
                          (ids[0],)).fetchone()
    assert row["status"] == "draft"
    assert "hard question" in row["should_apply_when"]
