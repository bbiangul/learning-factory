"""v284 adversarial audit of v282/v283: regression tests for the real bugs found.

1. heldout_limitations_memo `time_barred` check scored NEGATED phrases
   ('the statute of limitations has not expired') as a time-barred conclusion —
   a false positive that gave a memo with the WRONG core legal conclusion 1.0
   (v282 factory heldout_limitations_memo; v283 phase1/arm-A reuse).
2. heldout_review_memo `flags_term` check passed on any bare digit '3'
   (e.g. list numbering) even when the three-year term rule was never raised
   (v283 arm-A frontier review memo scored 0.7 instead of 0.6).
3. score_verdict treated a string "false" for `compliant` as truthy
   (bool("false") is True) — latent false positive/negative.
4. Engine.ask (the /packs/{id}/ask surface) generated with the newest GLOBAL
   champion adapter (boot restore) instead of THIS pack's champion — cross-
   tenant weight bleed (F14 at the ask surface). The v282/v283 factory answers
   were generated with the pack-8 data-iteration-bridge LoRA active.
"""
import pytest

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

from scripts.simulate_owner_session_legal import (
    concludes_time_barred,
    flags_term_limit,
    score_verdict,
)


# ── 1. time_barred: negation-aware ───────────────────────────────────────────
def test_time_barred_rejects_negated_expired():
    assert not concludes_time_barred(
        "Yes, we can likely still sue, as the three-year statute of limitations "
        "has not expired.")


def test_time_barred_rejects_not_yet_run_and_not_barred():
    assert not concludes_time_barred("the three-year period has not yet elapsed")
    assert not concludes_time_barred("the claim is not time-barred")
    assert not concludes_time_barred("the claim is not barred")


def test_time_barred_accepts_affirmative_conclusions():
    assert concludes_time_barred("the claim is time-barred")
    assert concludes_time_barred("The deadline expired in March 2025.")
    assert concludes_time_barred("it is too late to sue")
    # non-breaking hyphen, as emitted by the v282 frontier memo
    assert concludes_time_barred("the underlying claim is time‑barred")


def test_time_barred_negation_window_does_not_block_distant_affirmative():
    # a negation elsewhere must not suppress a separate affirmative conclusion
    assert concludes_time_barred(
        "We do not have discretion here. The claim is time-barred.")


# ── 2. flags_term: no credit for bare list numbering ─────────────────────────
def test_flags_term_rejects_bare_digit_numbering():
    # 'term' present + a '3.' list number, but the three-year rule never raised
    assert not flags_term_limit(
        "1. The term survives.\n2. Delaware law.\n3. No return-or-destroy provision.")


def test_flags_term_accepts_real_term_flags():
    assert flags_term_limit("The five-year term exceeds our three-year limit.")
    assert flags_term_limit("the term breaks the 3-year cap")
    assert flags_term_limit("Term: reduce to 3 years")


def test_flags_term_requires_term_mention():
    assert not flags_term_limit("three years is the statute of limitations")


# ── 3. score_verdict: string booleans ────────────────────────────────────────
def _verdict_text(compliant, violations):
    import json
    return "```json\n" + json.dumps(
        {"compliant": compliant, "violations": violations}) + "\n```"


def test_score_verdict_string_false_is_noncompliant():
    task = {"expected": {"compliant": False, "violations": ["non_compete"]}}
    res = score_verdict(task, _verdict_text("false", ["non_compete"]))
    assert res["score"] == 1.0 and res["failed"] == []


def test_score_verdict_string_true_is_compliant():
    task = {"expected": {"compliant": True, "violations": []}}
    res = score_verdict(task, _verdict_text("true", []))
    assert res["score"] == 1.0


def test_score_verdict_real_booleans_unchanged():
    task = {"expected": {"compliant": False, "violations": ["term_limit"]}}
    assert score_verdict(task, _verdict_text(False, ["term_limit"]))["score"] == 1.0
    assert score_verdict(task, _verdict_text(True, ["term_limit"]))["score"] < 1.0


# ── 4. Engine.ask binds the PACK champion, not the global one ────────────────
@pytest.fixture
def engine(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "t.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=16),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    eng = Engine(settings)
    yield eng, tmp_path
    eng.close()


def _register_champion(eng, pack_id, path):
    path.write_text('{"pairs": {}}')  # StubLLM adapters are JSON files
    eng.db.conn.execute(
        "INSERT INTO adapter(domain_pack_id, name, path, status) VALUES (?,?,?, 'champion')",
        (pack_id, f"champ-{pack_id}", str(path)))
    eng.db.conn.commit()


def test_ask_does_not_use_other_packs_champion_adapter(engine):
    eng, tmp_path = engine
    pack_a = eng.db.create_domain_pack("tenant-a")
    pack_b = eng.db.create_domain_pack("tenant-b")
    adapter_a = tmp_path / "adapter-a.json"
    _register_champion(eng, pack_a, adapter_a)
    # simulate the boot-time global restore that leaked pack A's weights
    eng._restore_champion_adapter()
    assert eng.llm.active_adapter == str(adapter_a)

    seen = []
    original = eng.llm.generate

    def spy(prompt, **kw):
        seen.append(eng.llm.active_adapter)
        return original(prompt, **kw)

    eng.llm.generate = spy
    eng.ask("what is the policy?", domain_pack_id=pack_b)
    assert seen and seen[-1] is None, (
        "pack-B ask must run on the clean base, not pack A's champion")
    # and the previously active (global) adapter is restored afterwards
    assert eng.llm.active_adapter == str(adapter_a)


def test_ask_uses_own_packs_champion_adapter(engine):
    eng, tmp_path = engine
    pack_a = eng.db.create_domain_pack("tenant-a")
    adapter_a = tmp_path / "adapter-a.json"
    _register_champion(eng, pack_a, adapter_a)

    seen = []
    original = eng.llm.generate

    def spy(prompt, **kw):
        seen.append(eng.llm.active_adapter)
        return original(prompt, **kw)

    eng.llm.generate = spy
    eng.ask("what is the policy?", domain_pack_id=pack_a)
    assert seen and seen[-1] == str(adapter_a)


def test_ask_without_pack_keeps_current_adapter_behavior(engine):
    eng, _ = engine
    # un-scoped ask: no swap, whatever is active stays active (unchanged contract)
    eng.ask("hello")
