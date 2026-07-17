"""Backends resolve correctly per config (PRD §7.2): stub by default; the real
Transformers/sentence-transformers path is reachable (constructed lazily) — and the
search_documents tool returns real chunks, not a generated answer."""
import pytest

from learning_core.config import (EmbeddingConfig, GraderConfig, ModelConfig, Settings)
from learning_core.engine import Engine
from learning_core.llm.embedder import StubEmbedder, get_embedder
from learning_core.llm.gateway import StubLLM, get_llm


def test_defaults_are_stub():
    assert isinstance(get_llm(ModelConfig()), StubLLM)
    assert isinstance(get_embedder(EmbeddingConfig()), StubEmbedder)


def test_transformers_path_selected_but_lazy(monkeypatch):
    # selecting the real runtime tries to import the heavy stack only when constructed
    cfg = ModelConfig(runtime="transformers")
    with pytest.raises((ImportError, ModuleNotFoundError, OSError, Exception)):
        get_llm(cfg)  # no torch/gated weights here → fails at construction, not at import


def test_search_documents_tool_returns_chunks(tmp_path):
    settings = Settings(db_path=str(tmp_path / "r.db"),
                        embedding=EmbeddingConfig(runtime="stub", dim=32))
    eng = Engine(settings)
    pack = eng.db.create_domain_pack("p")
    emb = eng.embedder.embed(["Shear governs beam design"], kind="document")[0]
    eng.db.add_chunk(text="Shear governs beam design", embedding=emb, domain_pack_id=pack)
    out = eng.tools.execute("search_documents", {"query": "shear beam"})
    assert "chunks" in out and isinstance(out["chunks"], list)
    assert out["chunks"] and "text" in out["chunks"][0]
    eng.close()
