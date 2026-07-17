#!/usr/bin/env python3
"""Evaluate an explicit locked native-tool task subset with raw evidence.

This is a read-only research helper. It uses the same controller composition
path and mechanical trajectory scorer as the promotion gate, but does not run
unselected tasks or write to the Learning Factory database.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

from learning_core.config import load_settings
from learning_core.engine import Engine
from learning_core.learning.evaluator import score_tool_trajectory_response


def _task_ids(value: str) -> list[int]:
    ids: list[int] = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = (int(piece) for piece in part.split("-", 1))
            ids.extend(range(start, end + 1))
        else:
            ids.append(int(part))
    if not ids:
        raise argparse.ArgumentTypeError("at least one task id is required")
    if len(ids) != len(set(ids)):
        raise argparse.ArgumentTypeError("task ids must be unique")
    return ids


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--task-ids", required=True, type=_task_ids)
    model_mode = parser.add_mutually_exclusive_group()
    model_mode.add_argument("--adapter", type=Path)
    model_mode.add_argument(
        "--clean-base", action="store_true",
        help="explicitly unload the restored champion and evaluate the backbone",
    )
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    engine = Engine(load_settings(args.config))
    if args.adapter is not None:
        engine.llm.set_adapter(str(args.adapter.resolve()))
    elif args.clean_base:
        engine.llm.set_adapter(None)

    placeholders = ",".join("?" for _ in args.task_ids)
    rows = engine.db.conn.execute(
        "SELECT id,prompt,rubric_json FROM gdpval_task "
        f"WHERE id IN ({placeholders}) ORDER BY id",
        tuple(args.task_ids),
    ).fetchall()
    found = [int(row["id"]) for row in rows]
    if found != sorted(args.task_ids):
        raise SystemExit(f"task mismatch: requested={sorted(args.task_ids)} found={found}")

    controller = engine.controller
    policy_path = controller._begin_policy_measurement()
    results = []
    evaluation_started = time.perf_counter()
    try:
        for row in rows:
            rubric = json.loads(row["rubric_json"] or "{}")
            if rubric.get("invalidated") is True:
                raise SystemExit(f"task {row['id']} is invalidated")
            trajectory = rubric.get("tool_trajectory")
            if not trajectory:
                raise SystemExit(f"task {row['id']} is not a native-tool trajectory")
            task_started = time.perf_counter()
            answer = controller._native_trajectory_answer(
                trajectory.get("messages") or [],
                trajectory.get("tools") or [],
                max_new_tokens=int(rubric.get("max_new_tokens") or 512),
            )
            elapsed_seconds = time.perf_counter() - task_started
            target = trajectory.get("target") or {}
            score = score_tool_trajectory_response(answer, target)
            answer_text = json.dumps(answer, ensure_ascii=False, sort_keys=True)
            results.append({
                "task_id": int(row["id"]),
                "prompt": row["prompt"],
                "score": score,
                "answer": answer,
                "target": target,
                "answer_sha256": hashlib.sha256(answer_text.encode()).hexdigest(),
                "elapsed_seconds": elapsed_seconds,
            })
    finally:
        controller._end_policy_measurement(policy_path)

    result = {
        "config": str(Path(args.config).resolve()),
        "adapter": str(args.adapter.resolve()) if args.adapter is not None else None,
        "mode": "clean_base" if args.clean_base else (
            "explicit_adapter" if args.adapter is not None else "restored_champion"
        ),
        "task_ids": args.task_ids,
        "mean": sum(row["score"] for row in results) / len(results),
        "exact": sum(row["score"] == 1.0 for row in results),
        "elapsed_seconds": time.perf_counter() - evaluation_started,
        "results": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "mean": result["mean"],
        "exact": result["exact"],
        "scores": {str(row["task_id"]): row["score"] for row in results},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
