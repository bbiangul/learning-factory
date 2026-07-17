"""v300: the universal CPU runtime (llama.cpp, 4-bit GGUF) — the cognitive-core
deployment path. Heavy tests (real model download/load) are opt-in; the wiring
tests always run."""
import pytest

from learning_core.config import ModelConfig
from learning_core.llm import gateway


def test_llamacpp_runtime_is_wired():
    """get_llm must dispatch runtime='llamacpp' to LlamaCppLLM (it was a declared
    Literal with no implementation until v300)."""
    assert hasattr(gateway, "LlamaCppLLM")
    import inspect
    src = inspect.getsource(gateway.get_llm)
    assert "llamacpp" in src


def test_set_adapter_is_honest_noop():
    """The runtime is inference-only: set_adapter must never claim an adapter is
    active (engine binds champions on every ask and must not crash)."""
    llm = gateway.LlamaCppLLM.__new__(gateway.LlamaCppLLM)  # no model load
    llm._adapter_path = None
    llm.set_adapter("/some/champion")
    assert llm.active_adapter is None                       # never pretends


@pytest.mark.skipif(
    not pytest.importorskip("llama_cpp", reason="llama-cpp-python not installed"),
    reason="llama_cpp missing")
def test_config_accepts_llamacpp():
    cfg = ModelConfig(runtime="llamacpp", name="google/gemma-4-E4B-it-qat-q4_0-gguf",
                      device="cpu")
    assert cfg.runtime == "llamacpp"
