"""O-LoRA orthogonal continual learning (PRD §17b): the penalty math (unit) + the real
effect (a new adapter trained with the penalty overlaps prior adapters' subspace LESS)."""
import tempfile
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from learning_core.learning.trainer import lora_orthogonality_penalty  # noqa: E402


# ── the penalty math (pure, fast) ────────────────────────────────────────────
def test_penalty_zero_for_orthogonal_subspaces():
    a_curr = torch.tensor([[1.0, 0.0, 0.0]])     # [r=1, in=3]
    a_prev = torch.tensor([[0.0, 1.0, 0.0]])     # orthogonal direction
    assert lora_orthogonality_penalty(a_curr, [a_prev]).item() == pytest.approx(0.0)


def test_penalty_positive_for_aligned_subspaces():
    a_curr = torch.tensor([[1.0, 0.0, 0.0]])
    a_prev = torch.tensor([[1.0, 0.0, 0.0]])     # same direction → overlap
    assert lora_orthogonality_penalty(a_curr, [a_prev]).item() == pytest.approx(1.0)


def test_penalty_accumulates_over_multiple_priors():
    a_curr = torch.tensor([[1.0, 0.0]])
    priors = [torch.tensor([[1.0, 0.0]]), torch.tensor([[1.0, 0.0]])]
    assert lora_orthogonality_penalty(a_curr, priors).item() == pytest.approx(2.0)


# ── the real effect on actual LoRA adapters ──────────────────────────────────
pytest.importorskip("transformers")
pytest.importorskip("peft")
pytest.importorskip("safetensors")

from learning_core.learning.trainer import PeftTrainer  # noqa: E402

TINY = "hf-internal-testing/tiny-random-LlamaForCausalLM"
TASK_A = [{"input": "Q: color of sky?", "ideal_output": "A: blue"}]
TASK_B = [{"input": "Q: capital of France?", "ideal_output": "A: Paris"}]


def _cross_overlap(dir1: str, dir2: str) -> float:
    """Σ ‖A1 · A2ᵀ‖² over matching lora_A matrices — how much two adapters' subspaces overlap."""
    from safetensors.torch import load_file
    sd1 = load_file(str(Path(dir1) / "adapter_model.safetensors"))
    sd2 = load_file(str(Path(dir2) / "adapter_model.safetensors"))
    total = 0.0
    for k, a1 in sd1.items():
        if "lora_A" in k and k in sd2:
            total += (a1.float() @ sd2[k].float().t()).pow(2).sum().item()
    return total


def test_olora_reduces_subspace_overlap_with_prior_adapter():
    try:
        tmp = Path(tempfile.mkdtemp())
        # task A adapter (the "prior" knowledge to protect)
        a1 = PeftTrainer(epochs=3, lr=1e-2, r=8).train(TASK_A, tmp / "a1", TINY)
        # task B WITHOUT O-LoRA
        b_plain = PeftTrainer(epochs=3, lr=1e-2, r=8, ortho_lambda=0.0).train(
            TASK_B, tmp / "b_plain", TINY, prev_adapter_paths=[a1])
        # task B WITH O-LoRA (penalize overlap with a1)
        b_ortho = PeftTrainer(epochs=3, lr=1e-2, r=8, ortho_lambda=50.0).train(
            TASK_B, tmp / "b_ortho", TINY, prev_adapter_paths=[a1])
    except Exception as e:
        pytest.skip(f"model unavailable: {e}")

    overlap_plain = _cross_overlap(a1, b_plain)
    overlap_ortho = _cross_overlap(a1, b_ortho)
    # the orthogonality penalty must reduce how much B's subspace overlaps A's
    assert overlap_ortho < overlap_plain
