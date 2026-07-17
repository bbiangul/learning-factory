#!/usr/bin/env python3
"""Measure whether MLX adapters reproduce approved native-chat lessons.

This is a diagnostic, not a promotion evaluator.  It replays each lesson only
up to its final assistant turn, asks the selected adapter to complete that turn,
and applies the same structural scorer used by held-out tool trajectories.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import tempfile
from contextlib import ExitStack
from pathlib import Path

from learning_core.config import load_settings
from learning_core.learning.evaluator import score_tool_trajectory_response
from learning_core.llm.gateway import get_llm


def _adapter_arg(value: str) -> tuple[str, Path]:
    label, separator, path = value.partition("=")
    if not separator or not label or not path:
        raise argparse.ArgumentTypeError("adapter must be LABEL=PATH")
    return label, Path(path).expanduser().resolve()


def _loadable_adapter_path(path: Path, stack: ExitStack) -> Path:
    """Make an incremental MLX checkpoint loadable without changing its artifact.

    ``mlx_lm.load`` accepts an adapter directory, while training also preserves
    standalone ``00000NN_adapters.safetensors`` files containing only the
    tensors updated in that run.  Reconstruct the deployable lineage by overlaying
    those tensors on the frozen parent named in ``resume_adapter_file``.  The
    source checkpoint and parent remain byte-for-byte untouched.
    """
    if path.is_dir():
        return path
    if not path.is_file():
        raise SystemExit(f"adapter path does not exist: {path}")
    config = path.parent / "adapter_config.json"
    if not config.is_file():
        raise SystemExit(f"checkpoint has no sibling adapter_config.json: {path}")
    temp_dir = Path(stack.enter_context(tempfile.TemporaryDirectory()))
    shutil.copy2(config, temp_dir / "adapter_config.json")
    config_payload = json.loads(config.read_text())
    parent_file = config_payload.get("resume_adapter_file")
    if parent_file:
        from safetensors.numpy import load_file, save_file

        parent_path = Path(parent_file).expanduser().resolve()
        if not parent_path.is_file():
            raise SystemExit(f"checkpoint parent does not exist: {parent_path}")
        combined = load_file(str(parent_path))
        combined.update(load_file(str(path)))
        save_file(combined, str(temp_dir / "adapters.safetensors"))
    else:
        os.symlink(path, temp_dir / "adapters.safetensors")
    return temp_dir


def _example_ids(value: str) -> list[int]:
    ids = []
    for part in value.split(","):
        part = part.strip()
        if "-" in part:
            start, end = (int(item) for item in part.split("-", 1))
            ids.extend(range(start, end + 1))
        elif part:
            ids.append(int(part))
    if not ids:
        raise argparse.ArgumentTypeError("at least one example id is required")
    return sorted(set(ids))


def _load_examples(db_path: Path, ids: list[int]) -> list[dict]:
    placeholders = ",".join("?" for _ in ids)
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, messages_json, tools_json FROM adapter_training_example "
            f"WHERE id IN ({placeholders}) AND invalidated=0 ORDER BY id",
            ids,
        ).fetchall()
    if [row["id"] for row in rows] != ids:
        found = {row["id"] for row in rows}
        raise SystemExit(f"missing active examples: {sorted(set(ids) - found)}")
    return [dict(row) for row in rows]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--example-ids", required=True, type=_example_ids)
    parser.add_argument("--adapter", required=True, action="append", type=_adapter_arg)
    parser.add_argument("--max-new-tokens", type=int, default=768)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    settings = load_settings(args.config)
    examples = _load_examples(settings.abs_db_path(), args.example_ids)
    llm = get_llm(settings.model)
    results = []
    for label, adapter_path in args.adapter:
        with ExitStack() as stack:
            load_path = _loadable_adapter_path(adapter_path, stack)
            llm.set_adapter(str(load_path))
            rows = []
            for example in examples:
                messages = json.loads(example["messages_json"] or "[]")
                tools = json.loads(example["tools_json"] or "[]")
                if not messages or messages[-1].get("role") != "assistant":
                    raise SystemExit(
                        f"example {example['id']} has no final assistant target"
                    )
                target = messages[-1]
                answer = llm.generate_chat(
                    messages[:-1], tools=tools or None,
                    max_new_tokens=args.max_new_tokens,
                )
                rows.append({
                    "example_id": example["id"],
                    "score": score_tool_trajectory_response(answer, target),
                    "answer": answer,
                    "target": target,
                })
        results.append({
            "label": label,
            "adapter": str(adapter_path),
            "mean_score": sum(row["score"] for row in rows) / len(rows),
            "nonzero": sum(row["score"] > 0 for row in rows),
            "perfect": sum(row["score"] == 1 for row in rows),
            "rows": rows,
        })

    payload = {
        "method": (
            "native chat prefix through the final tool result; final assistant "
            "turn withheld; structural JSON-leaf scorer"
        ),
        "example_ids": args.example_ids,
        "max_new_tokens": args.max_new_tokens,
        "adapters": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps([
        {key: item[key] for key in ("label", "mean_score", "nonzero", "perfect")}
        for item in results
    ], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
