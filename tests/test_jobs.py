"""Background job runner: queue lifecycle + the 'inference preempts training' rule (§6.6)."""
import pytest

from learning_core.db import Database
from learning_core.learning.jobs import InferenceGate, JobRunner

DIM = 8


@pytest.fixture
def db(tmp_path):
    d = Database(tmp_path / "t.db", embed_dim=DIM)
    yield d
    d.close()


def test_job_runs_and_records_result(db):
    runner = JobRunner(db)
    runner.register("ingest", lambda d, job: {"chunks": 3})
    jid = runner.enqueue("ingest")
    assert runner.process_one() == jid
    row = db.conn.execute("SELECT status, result_json, progress FROM learning_job WHERE id=?",
                          (jid,)).fetchone()
    assert row["status"] == "done"
    assert row["progress"] == 1.0
    assert '"chunks": 3' in row["result_json"]


def test_failing_handler_marks_failed_not_crash(db):
    runner = JobRunner(db)
    def boom(d, job):
        raise RuntimeError("nope")
    runner.register("train", boom)
    jid = runner.enqueue("train")
    runner.process_one()
    row = db.conn.execute("SELECT status, error FROM learning_job WHERE id=?", (jid,)).fetchone()
    assert row["status"] == "failed"
    assert "nope" in row["error"]


def test_inference_preempts_training(db):
    gate = InferenceGate()
    runner = JobRunner(db, gate=gate)
    runner.register("train", lambda d, job: {"trained": True})
    jid = runner.enqueue("train")

    with gate:  # simulate a live inference request in flight
        assert runner.process_one() is None  # training job is NOT started
        assert db.conn.execute("SELECT status FROM learning_job WHERE id=?",
                               (jid,)).fetchone()["status"] == "queued"

    # inference done → training proceeds
    assert runner.process_one() == jid
    assert db.conn.execute("SELECT status FROM learning_job WHERE id=?",
                           (jid,)).fetchone()["status"] == "done"


def test_non_training_jobs_do_not_yield(db):
    gate = InferenceGate()
    runner = JobRunner(db, gate=gate)
    runner.register("grade", lambda d, job: {"ok": True})
    jid = runner.enqueue("grade")
    with gate:  # grade is not a yielding type → runs even under load
        assert runner.process_one() == jid


def test_fifo_order(db):
    runner = JobRunner(db)
    seen = []
    runner.register("ingest", lambda d, job: seen.append(job["id"]) or {})
    a = runner.enqueue("ingest")
    b = runner.enqueue("ingest")
    runner.process_one()
    runner.process_one()
    assert seen == [a, b]
