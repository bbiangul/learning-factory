"""F53 experience harvest: the flywheel's intake.

A production answer that FAILED its contract bare and PASSED after the
constrained repair is a verified solution to a bare-failure — the corpus
class v307 measured as the only one that ever passes the merit gate. The
engine files it into adapter_training_example (approved_by='experience')
so normal usage accumulates RFT-grade training data for free.
"""
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                  ModelConfig, Settings)
from learning_core.engine import Engine

# a schema sketch ("key": ...) makes the request self-specified (v245), which
# both derives a json contract and bypasses the interview gap-guard
TASK = 'Review clause X. Return JSON like {"verdict": "...", "reason": "..."}.'


def _engine(tmp_path):
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8),
                 grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    return Engine(s)


def _experience_rows(eng, pack):
    return eng.db.conn.execute(
        "SELECT input, ideal_output, approved_by FROM adapter_training_example "
        "WHERE domain_pack_id=? AND approved_by='experience'", (pack,)).fetchall()


def test_repaired_and_verified_answer_is_harvested(tmp_path):
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    calls = []

    def gen(prompt, **kw):
        calls.append(prompt)
        if len(calls) == 1:
            return "here is a verdict but no json"          # draft fails contract
        return '```json\n{"verdict": "ok", "reason": "r"}\n```'   # repair passes

    eng.llm.generate = gen
    res = eng.answer_production(TASK, domain_pack_id=pack)
    assert res["route"] == "repaired"
    assert res.get("experience_harvested") is True
    rows = _experience_rows(eng, pack)
    assert len(rows) == 1
    # deploy-matched: the BARE task is the input; the verified repair the target
    assert rows[0]["input"] == TASK
    assert '"verdict"' in rows[0]["ideal_output"]
    eng.close()


def test_first_try_pass_is_not_harvested(tmp_path):
    # a draft the model already gets right is zero-signal (v306's lesson) — skip
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    eng.llm.generate = lambda p, **kw: '```json\n{"verdict": "ok", "reason": "r"}\n```'
    res = eng.answer_production(TASK, domain_pack_id=pack)
    assert res["route"] == "draft"
    assert "experience_harvested" not in res
    assert _experience_rows(eng, pack) == []
    eng.close()


def test_failed_repair_is_not_harvested(tmp_path):
    # repair that still fails its contract must never enter the store
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    eng.llm.generate = lambda p, **kw: "still no json at all"
    res = eng.answer_production(TASK, domain_pack_id=pack)
    assert not res["contract"]["passed"]
    assert _experience_rows(eng, pack) == []
    eng.close()


def test_fabricated_numbers_block_harvest(tmp_path):
    # F53.1 (live-smoke finding): the contract checks FORMAT, not facts — a
    # fluent repair citing a number that exists nowhere in the task/context is
    # fabrication and must not enter the store
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    calls = []

    def gen(prompt, **kw):
        calls.append(prompt)
        if len(calls) == 1:
            return "draft without json"
        return '```json\n{"verdict": "99.3% uptime is low", "reason": "r"}\n```'

    eng.llm.generate = gen
    res = eng.answer_production(TASK, domain_pack_id=pack)   # TASK has no numbers
    assert res["route"] == "repaired" and res["contract"]["passed"]
    assert res.get("experience_skipped") == "unsupported_numbers"
    assert _experience_rows(eng, pack) == []
    eng.close()


def test_supported_numbers_pass_the_guard(tmp_path):
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    task = ('Review the 99.9% uptime clause. '
            'Return JSON like {"verdict": "...", "reason": "..."}.')
    calls = []

    def gen(prompt, **kw):
        calls.append(prompt)
        if len(calls) == 1:
            return "draft without json"
        return '```json\n{"verdict": "99.9% is fine", "reason": "r"}\n```'

    eng.llm.generate = gen
    res = eng.answer_production(task, domain_pack_id=pack)
    assert res.get("experience_harvested") is True
    eng.close()


def test_no_pack_means_no_harvest(tmp_path):
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    calls = []

    def gen(prompt, **kw):
        calls.append(prompt)
        return ("no json" if len(calls) == 1
                else '```json\n{"verdict": "ok", "reason": "r"}\n```')

    eng.llm.generate = gen
    eng.answer_production(TASK)          # legacy call, pack-less
    assert _experience_rows(eng, pack) == []
    eng.close()
