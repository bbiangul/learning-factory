#!/usr/bin/env python3
"""Scale an MLX LoRA adapter's effective model delta by an exact factor."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import mlx.core as mx


def adapter_file(path: Path) -> Path:
    return path if path.is_file() else path / "adapters.safetensors"


def paired_lora_keys(keys: set[str]) -> tuple[list[str], list[str]]:
    a_keys = sorted(key for key in keys if key.endswith(".lora_a"))
    b_keys = sorted(key for key in keys if key.endswith(".lora_b"))
    if not a_keys and not b_keys:
        raise ValueError("adapter has no paired .lora_a/.lora_b tensors")
    missing = []
    for key in a_keys:
        pair = key.removesuffix(".lora_a") + ".lora_b"
        if pair not in keys:
            missing.append(pair)
    for key in b_keys:
        pair = key.removesuffix(".lora_b") + ".lora_a"
        if pair not in keys:
            missing.append(pair)
    if missing:
        raise ValueError(f"unpaired LoRA tensors: {sorted(set(missing))[:10]}")
    other = sorted(keys - set(a_keys) - set(b_keys))
    if other:
        raise ValueError(f"unsupported non-LoRA tensors: {other[:10]}")
    return a_keys, b_keys


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--strength", type=float, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 0.0 <= args.strength <= 1.0:
        raise ValueError("strength must be between zero and one")
    if args.output.exists():
        raise FileExistsError(f"refusing to replace existing output: {args.output}")

    source_file = adapter_file(args.adapter)
    weights = mx.load(str(source_file))
    a_keys, b_keys = paired_lora_keys(set(weights))

    # For LoRA, delta(x) = scale * (x @ A) @ B. Keeping A unchanged and
    # multiplying B by strength scales the effective model delta linearly.
    scaled = {
        key: value * args.strength if key in b_keys else value
        for key, value in weights.items()
    }
    mx.eval(*scaled.values())

    args.output.mkdir(parents=True)
    mx.save_safetensors(
        str(args.output / "adapters.safetensors"),
        scaled,
        metadata={
            "learning_factory_operation": "scale_lora_delta",
            "strength": str(args.strength),
        },
    )
    source_dir = source_file.parent
    config = source_dir / "adapter_config.json"
    if config.exists():
        shutil.copy2(config, args.output / "adapter_config.json")
    (args.output / "scaling.json").write_text(json.dumps({
        "schema": "learning-factory-mlx-lora-scaling/v1",
        "source": str(source_file.resolve()),
        "strength": args.strength,
        "scaled_factor": "lora_b",
        "a_tensors": len(a_keys),
        "b_tensors": len(b_keys),
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
