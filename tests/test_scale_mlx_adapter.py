import pytest

from scripts.scale_mlx_adapter import paired_lora_keys


def test_scale_mlx_adapter_requires_complete_lora_pairs():
    a, b = paired_lora_keys({
        "layer.q.lora_a", "layer.q.lora_b",
        "layer.v.lora_a", "layer.v.lora_b",
    })
    assert a == ["layer.q.lora_a", "layer.v.lora_a"]
    assert b == ["layer.q.lora_b", "layer.v.lora_b"]

    with pytest.raises(ValueError, match="unpaired LoRA tensors"):
        paired_lora_keys({"layer.q.lora_a"})


def test_scale_mlx_adapter_rejects_non_lora_tensors():
    with pytest.raises(ValueError, match="unsupported non-LoRA tensors"):
        paired_lora_keys({
            "layer.q.lora_a", "layer.q.lora_b", "layer.weight",
        })
