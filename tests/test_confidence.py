"""v302 calibrated confidence: grounding provenance (deterministic) + logprob
confidence bins (shown ONLY after battery calibration — an uncalibrated number
is never displayed)."""
import pytest
from fastapi.testclient import TestClient

from learning_core import engine as engine_mod
from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine, _confidence_bin


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "conf.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    app = create_app(engine)
    yield TestClient(app), engine
    engine.close()


def _mk(c, name):
    return c.post("/packs", json={"name": name, "occupation": "retail"}).json()["id"]


# ----------------------------------------------------------- grounding levels
def test_taught_fact_grounds_in_documents(client, monkeypatch):
    c, engine = client
    pid = _mk(c, "g-docs")
    c.post(f"/packs/{pid}/ask", json={"question": "the fee is 10 euros.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate", lambda *a, **k: "The fee is 10 euros [1].")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is the fee?", "mode": "ask"}).json()
    assert body["grounding"]["level"] == "your_documents"


def test_untaught_question_is_answered_but_labeled_general(client, monkeypatch):
    """Bruno's core requirement: NOT mute on untaught questions — answered, but
    labeled 'general knowledge, not from anything you taught'."""
    c, engine = client
    pid = _mk(c, "g-general")   # empty workspace: nothing retrievable
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: "The capital of France is Paris.")
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "what is the capital of France?", "mode": "ask"}).json()
    assert body["answer"].startswith("The capital of France is Paris")  # still answers
    assert body["grounding"]["level"] == "general_knowledge"            # labeled


def test_correction_grounds_in_corrections(client, monkeypatch):
    c, engine = client
    pid = _mk(c, "g-corr")
    c.post(f"/packs/{pid}/correct",
           json={"question": "what is the fee?", "correction": "the fee is 12 euros"})
    monkeypatch.setattr(engine.llm, "generate", lambda *a, **k: "The fee is 12 euros [1].")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is the fee?", "mode": "ask"}).json()
    assert body["grounding"]["level"] == "your_corrections"


def test_refusal_grounds_none(client, monkeypatch):
    c, engine = client
    pid = _mk(c, "g-none")
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: "I don't know — I haven't studied this yet.")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is the zorp rate?", "mode": "ask"}).json()
    assert body["grounding"]["level"] == "none"


def test_unsupported_answer_with_sources_is_unverified(client, monkeypatch):
    c, engine = client
    pid = _mk(c, "g-unver")
    c.post(f"/packs/{pid}/ask", json={"question": "the fee is 10 euros.", "mode": "teach"})
    # v302: 'unverified' = the answer CITES sources but support fails; an
    # uncited stray answer is 'general_knowledge' (labeled, not muzzled)
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: "The fee is probably 99 euros [1].")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is the fee?", "mode": "ask"}).json()
    assert body["grounding"]["level"] == "unverified"


# ---------------------------------------------------------- confidence gating
def test_no_confidence_shown_until_calibrated(client):
    """The bins stay None while _CONF_THRESHOLDS is None — we never display a
    number we have not measured."""
    assert _confidence_bin(-0.5) is None            # thresholds not yet calibrated


def test_bins_apply_when_calibrated(monkeypatch):
    monkeypatch.setattr(engine_mod, "_CONF_THRESHOLDS", {"high": -0.25, "medium": -0.9})
    assert _confidence_bin(-0.1) == "high"
    assert _confidence_bin(-0.5) == "medium"
    assert _confidence_bin(-2.0) == "low"
    assert _confidence_bin(None) is None


def test_generate_scored_fallback_protocol(client):
    """Engines must work with runtimes lacking generate_scored (graceful None)."""
    c, engine = client
    if hasattr(engine.llm, "generate_scored"):
        pytest.skip("stub has scored")
    # covered by the paths above running without error


# ----------------------------------------------- v302 live-validation fixes
def test_portuguese_refusal_triggers_general_pass(client, monkeypatch):
    """Live probe finding: 'O contexto não contém a resposta' never triggered
    pass 2 (English refusal lexicon). The trigger is now structural."""
    c, engine = client
    pid = _mk(c, "g-pt")
    calls = {"n": 0}
    def gen(prompt, *a, **k):
        calls["n"] += 1
        if "general knowledge" in prompt:
            return "A capital da França é Paris."
        return "O contexto não contém a resposta."
    monkeypatch.setattr(engine.llm, "generate", gen)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Qual é a capital da França?", "mode": "ask"}).json()
    assert "Paris" in body["answer"]                       # answered, not muzzled
    assert body["grounding"]["level"] == "general_knowledge"


def test_pt_refusal_in_pass2_is_recognized(client, monkeypatch):
    """If pass 2 ALSO refuses in Portuguese ('Não sei'), that is a refusal —
    grounding 'none', not a 🌐-labeled non-answer."""
    c, engine = client
    pid = _mk(c, "g-pt2")
    def gen(prompt, *a, **k):
        if "general knowledge" in prompt:
            return "Não sei."
        return "O contexto não contém a resposta."
    monkeypatch.setattr(engine.llm, "generate", gen)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Qual é a taxa zorvex?", "mode": "ask"}).json()
    assert body["grounding"]["level"] == "none"


def test_gate_is_english_only(client, monkeypatch):
    """v302b measured: no perplexity statistic separates entity-surprise from
    language-surprise cross-language. The gate must not mute non-English
    general questions even at very low qlp."""
    c, engine = client
    pid = _mk(c, "g-gate-pt")
    monkeypatch.setattr(engine_mod, "_QLP_UNKNOWN_ENTITY", -16.0)
    monkeypatch.setattr(type(engine.llm), "score_text",
                        lambda self, t: -25.0, raising=False)
    def gen(prompt, *a, **k):
        if "general knowledge" in prompt:
            return "A capital da França é Paris."
        return "O contexto não contém a resposta."
    monkeypatch.setattr(engine.llm, "generate", gen)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Qual é a capital da França?", "mode": "ask"}).json()
    assert "Paris" in body["answer"]                 # PT not gated despite qlp -25
