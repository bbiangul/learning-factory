#!/usr/bin/env python3
"""Create one auditable linear interpolation between two MLX LoRA adapters."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import mlx.core as mx


def adapter_file(path: Path) -> Path:
    return path if path.is_file() else path / "adapters.safetensors"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--champion", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--alpha", type=float, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 0.0 <= args.alpha <= 1.0:
        raise ValueError("alpha must be between zero and one")

    champion_file = adapter_file(args.champion)
    candidate_file = adapter_file(args.candidate)
    champion = mx.load(str(champion_file))
    candidate = mx.load(str(candidate_file))
    if set(champion) != set(candidate):
        missing = sorted(set(champion) ^ set(candidate))
        raise ValueError(f"adapter tensor keys differ: {missing[:10]}")

    blended = {}
    for key in sorted(champion):
        if champion[key].shape != candidate[key].shape:
            raise ValueError(f"shape mismatch for {key}")
        blended[key] = champion[key] + args.alpha * (
            candidate[key] - champion[key]
        )
    mx.eval(*blended.values())

    args.output.mkdir(parents=True, exist_ok=True)
    mx.save_safetensors(
        str(args.output / "adapters.safetensors"), blended,
        metadata={"alpha": str(args.alpha)},
    )
    candidate_config = args.candidate / "adapter_config.json"
    if candidate_config.exists():
        shutil.copy2(candidate_config, args.output / "adapter_config.json")
    (args.output / "interpolation.json").write_text(json.dumps({
        "champion": str(args.champion.resolve()),
        "candidate": str(args.candidate.resolve()),
        "alpha": args.alpha,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
