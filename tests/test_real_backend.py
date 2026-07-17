"""Real Transformers + PEFT round-trip (PRD §7.2) with a TINY ungated model — proves the
production path works for real (Gemma is then just a config swap). Skipped automatically when
the [ml] stack isn't installed or the model can't be fetched, so the core suite stays fast."""
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("torch")
pytest.importorskip("transformers")
pytest.importorskip("peft")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.llm.gateway import StubLLM, TransformersLLM, get_llm  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402

# Different ARCHITECTURES — proves the loop is model-agnostic (Gemma is just the default;
# Qwen/Llama/etc. work via the same code path). Tiny ungated models, no GPU needed.
TINY_LLAMA = "hf-internal-testing/tiny-random-LlamaForCausalLM"
TINY_QWEN = "trl-internal-testing/tiny-Qwen2ForCausalLM-2.5"


def _load_or_skip(name):
    try:
        return TransformersLLM(ModelConfig(name=name, device="cpu", temperature=0.0))
    except Exception as e:  # network / hub / arch unavailable in this environment
        pytest.skip(f"{name} unavailable: {e}")


@pytest.mark.parametrize("model_name", [TINY_LLAMA, TINY_QWEN])
def test_real_lora_roundtrip_is_model_agnostic(model_name):
    """Same train→hot-swap→rollback works across architectures (here Llama AND Qwen2)."""
    llm = _load_or_skip(model_name)
    assert isinstance(llm.generate("Q: hello\n", max_new_tokens=4), str)

    tmp = Path(tempfile.mkdtemp())
    path = PeftTrainer(epochs=2, lr=1e-2).train(
        [{"input": "Q: capital of France?", "ideal_output": "A: Paris"}], tmp / "ad", model_name)

    assert (Path(path) / "adapter_model.safetensors").exists()   # real LoRA adapter produced
    assert (Path(path) / "adapter_config.json").exists()

    assert llm.active_adapter is None
    llm.set_adapter(path)                                          # hot-swap on
    assert llm.active_adapter == path
    assert isinstance(llm.generate("Q: capital of France?\n", max_new_tokens=4), str)
    llm.set_adapter(None)                                          # rollback to frozen base
    assert llm.active_adapter is None


def test_rollback_truly_restores_base():
    """Regression test: PeftModel.from_pretrained mutates the base in place, so set_adapter(None)
    must unload() — otherwise rollback silently keeps the adapter. Output after rollback must
    match the original base output (greedy/deterministic)."""
    llm = _load_or_skip(TINY_LLAMA)
    prompt = "Q: capital of France?\n"
    base_out = llm.generate(prompt, max_new_tokens=6)

    tmp = Path(tempfile.mkdtemp())
    path = PeftTrainer(epochs=2, lr=1e-2).train(
        [{"input": "Q: capital of France?", "ideal_output": "A: Paris"}], tmp / "ad", TINY_LLAMA)
    llm.set_adapter(path)
    llm.generate(prompt, max_new_tokens=6)        # adapter active
    llm.set_adapter(None)                          # rollback
    assert llm.active_adapter is None
    assert llm.generate(prompt, max_new_tokens=6) == base_out   # truly back to base


def test_get_llm_factory_returns_transformers_when_configured():
    # the factory wires the real backend for runtime=transformers (construction loads weights)
    llm = get_llm(ModelConfig(runtime="transformers", name=TINY_LLAMA, device="cpu"))
    assert isinstance(llm, TransformersLLM)
    assert not isinstance(llm, StubLLM)
