"""F54 night-shift: self-directed practice as the flywheel's idle-time multiplier.

The engine mutates the owner's recent self-specified requests (a derivable
contract is the verifier), runs the production loop, and F53 harvests every
failed-bare-then-verified-repair. Teacher-tail is opt-in via an explicit
budget argument and files ONLY contract-verified teacher answers.
"""
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                  ModelConfig, Settings)
from learning_core.engine import Engine
from learning_core.learning.tools import log_episode

SEED_TASK = 'Review clause X. Return JSON like {"verdict": "...", "reason": "..."}.'
MUTATED = 'Review clause Y about payment terms. Return JSON like {"verdict": "...", "reason": "..."}.'
GOOD_JSON = '```json\n{"verdict": "ok", "reason": "r"}\n```'


def _engine(tmp_path):
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8),
                 grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    return Engine(s)


def _rows(eng, pack, who):
    return eng.db.conn.execute(
        "SELECT input, ideal_output FROM adapter_training_example "
        "WHERE domain_pack_id=? AND approved_by=?", (pack, who)).fetchall()


def _gen_for(mutation_reply: str, draft_reply: str, repair_reply: str):
    def gen(prompt, **kw):
        if "variation #" in prompt.lower():
            return mutation_reply
        if "fails the deliverable contract" in prompt:   # repair_prompt marker
            return repair_reply
        return draft_reply
    return gen


def test_night_shift_harvests_verified_repairs(tmp_path):
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    log_episode(eng.db, task="answer_production", user_request=SEED_TASK)
    eng.llm.generate = _gen_for(MUTATED, "draft without json", GOOD_JSON)
    stats = eng.night_shift(pack, rounds=2)
    assert stats["seeds"] == 1
    # the stub mutates identically every time: the first attempt harvests, the
    # second is recognized as already-harvested and skipped (no re-spend)
    assert stats["attempted"] == 1
    assert stats["harvested"] == 1
    assert stats["mutation_rejected"] >= 1
    rows = _rows(eng, pack, "experience")
    assert len(rows) == 1 and rows[0]["input"] == MUTATED
    eng.close()


def test_mutation_scaffold_prefix_is_stripped(tmp_path):
    # live-smoke finding: the model echoes "REQUEST:" — it must not leak into
    # the stored input (v270 deploy-matching)
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    log_episode(eng.db, task="answer_production", user_request=SEED_TASK)
    eng.llm.generate = _gen_for(f"REQUEST: {MUTATED}", "draft without json", GOOD_JSON)
    stats = eng.night_shift(pack, rounds=1)
    assert stats["harvested"] == 1
    rows = _rows(eng, pack, "experience")
    assert rows[0]["input"] == MUTATED          # prefix gone
    eng.close()


def test_unverifiable_mutations_are_rejected_not_practiced(tmp_path):
    # a mutation with no derivable contract has no verifier — practicing it
    # teaches nothing and must not reach the store
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    log_episode(eng.db, task="answer_production", user_request=SEED_TASK)
    eng.llm.generate = _gen_for("please review something for me", "x", GOOD_JSON)
    stats = eng.night_shift(pack, rounds=4)
    assert stats["attempted"] == 0
    assert stats["mutation_rejected"] > 0          # runaway guard bounded the loop
    assert _rows(eng, pack, "experience") == []
    eng.close()


def test_no_self_specified_seeds_returns_honestly(tmp_path):
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    log_episode(eng.db, task="answer_production", user_request="what is an NDA?")
    stats = eng.night_shift(pack, rounds=2)
    assert stats["status"] == "no_seeds"
    assert stats["harvested"] == 0
    eng.close()


def test_teacher_tail_files_only_contract_verified_answers(tmp_path, monkeypatch):
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    log_episode(eng.db, task="answer_production", user_request=SEED_TASK)
    # draft AND repair both fail -> teacher-tail territory
    eng.llm.generate = _gen_for(MUTATED, "no json", "still no json")
    import learning_core.engine as engine_mod  # noqa: F401
    from learning_core.learning import teacher as teacher_mod
    monkeypatch.setattr(teacher_mod, "teacher_config",
                        lambda: {"key": "k", "model": "m"})
    monkeypatch.setattr(teacher_mod, "ask_teacher",
                        lambda q, cfg, **kw: {"ok": True, "answer": GOOD_JSON,
                                              "cost_usd": 0.0004})
    stats = eng.night_shift(pack, rounds=1, teacher_budget_usd=0.01)
    assert stats["teacher_harvested"] == 1
    assert stats["teacher_spent_usd"] == 0.0004
    rows = _rows(eng, pack, "experience_teacher")
    assert len(rows) == 1 and rows[0]["input"] == MUTATED
    eng.close()


def test_teacher_tail_off_by_default_even_when_configured(tmp_path, monkeypatch):
    eng = _engine(tmp_path)
    pack = eng.db.create_domain_pack("p")
    log_episode(eng.db, task="answer_production", user_request=SEED_TASK)
    eng.llm.generate = _gen_for(MUTATED, "no json", "still no json")
    from learning_core.learning import teacher as teacher_mod
    called = []
    monkeypatch.setattr(teacher_mod, "teacher_config",
                        lambda: {"key": "k", "model": "m"})
    monkeypatch.setattr(teacher_mod, "ask_teacher",
                        lambda q, cfg, **kw: called.append(1) or {"ok": True})
    stats = eng.night_shift(pack, rounds=1)     # no budget -> no consent
    assert called == []
    assert stats["teacher_harvested"] == 0
    eng.close()
