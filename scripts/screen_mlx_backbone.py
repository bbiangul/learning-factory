#!/usr/bin/env python3
"""Read-only base-model screen on one existing Learning Factory eval surface.

This intentionally bypasses Engine._restore_champion_adapter(): a candidate
backbone must be measured with no learned adapter before it can enter a fresh,
isolated learning campaign. The database and locked tasks are only read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

from learning_core.config import load_settings
from learning_core.db import Database
from learning_core.learning.controller import SelfImprovementController
from learning_core.learning.evaluator import get_judge
from learning_core.llm.embedder import get_embedder
from learning_core.llm.gateway import get_llm


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="Learning Factory YAML")
    parser.add_argument("--model", required=True, help="MLX Hugging Face model ID")
    parser.add_argument("--pack-id", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--include-whole-system",
        action="store_true",
        help="Also run retrieval-assisted scoring; weights-only is always run.",
    )
    parser.add_argument(
        "--memory-limit-gib",
        type=float,
        help=(
            "Optional MLX allocator and physical-footprint ceiling. The "
            "screen exits fail-closed if the process crosses it."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    started = time.monotonic()
    memory_limits = None
    watchdog = None
    if args.memory_limit_gib is not None:
        if args.memory_limit_gib <= 0:
            raise ValueError("--memory-limit-gib must be positive")
        from learning_core.learning.mlx_lora_runner import (
            GIB,
            configure_mlx_memory,
            start_memory_watchdog,
        )

        limit = int(args.memory_limit_gib * GIB)
        os.environ["LEARNING_CORE_MLX_MEMORY_LIMIT_BYTES"] = str(limit)
        memory_limits = configure_mlx_memory()
        watchdog = start_memory_watchdog(limit)
        print(
            "[screen] MLX guard: "
            f"compile={'disabled' if memory_limits['compile_disabled'] else 'enabled'}, "
            f"memory_limit={args.memory_limit_gib:.1f} GiB, "
            f"cache_limit={memory_limits['cache_limit'] / GIB:.1f} GiB",
            flush=True,
        )
    settings = load_settings(args.config)
    settings.model.runtime = "mlx"
    settings.model.name = args.model

    db = Database(settings.abs_db_path(), embed_dim=settings.embedding.dim)
    llm = get_llm(settings.model)
    if llm.active_adapter is not None:
        raise RuntimeError("base screen must start without an adapter")
    embedder = get_embedder(settings.embedding)
    judge = get_judge(settings.grader, llm)
    controller = SelfImprovementController(db, llm, embedder, settings, judge=judge)

    print(f"[screen] model loaded: {args.model}", flush=True)
    weights = controller.grader.score(
        db,
        args.pack_id,
        controller._weights_only_answer,
        trajectory_answer_fn=controller._native_trajectory_answer,
    )
    print(
        f"[screen] weights-only: {weights['score']:.6f} "
        f"across {weights['n']} locked tasks",
        flush=True,
    )

    whole = None
    if args.include_whole_system:
        whole = controller.grader.score(
            db,
            args.pack_id,
            lambda prompt, max_new_tokens=None: controller._whole_system_answer(
                prompt,
                pack_id=args.pack_id,
                max_new_tokens=max_new_tokens,
            ),
            trajectory_answer_fn=controller._native_trajectory_answer,
        )
        print(
            f"[screen] whole-system: {whole['score']:.6f} "
            f"across {whole['n']} locked tasks",
            flush=True,
        )

    retention = controller._retention_quality()
    print(
        f"[screen] retention: {retention['passed']}/{retention['n']}",
        flush=True,
    )

    payload = {
        "schema": "learning-factory-mlx-backbone-screen/v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "config": str(Path(args.config).resolve()),
        "database": str(settings.abs_db_path()),
        "database_sha256_at_completion": hashlib.sha256(
            settings.abs_db_path().read_bytes()
        ).hexdigest(),
        "pack_id": args.pack_id,
        "model": args.model,
        "runtime": settings.model.runtime,
        "active_adapter": llm.active_adapter,
        "temperature": settings.model.temperature,
        "context_window": settings.model.context_window,
        "max_new_tokens": settings.model.max_new_tokens,
        "platform": platform.platform(),
        "resource_guard": memory_limits,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "weightsonly": {
            "score": weights["score"],
            "n": weights["n"],
            "tasks": weights["per_task"],
        },
        "wholesystem": None
        if whole is None
        else {
            "score": whole["score"],
            "n": whole["n"],
            "tasks": whole["per_task"],
        },
        "retention": retention,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[screen] wrote {args.output}", flush=True)
    if watchdog is not None:
        watchdog.set()


if __name__ == "__main__":
    main()
