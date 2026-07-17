#!/usr/bin/env python3
"""Clone a Learning Factory campaign and replace only its promotion tasks.

The source database is opened read-only. Adapter/job/history rows are cleared
from the clone while approved lessons, corrections, inner checks, and pack data
remain intact. New locked tasks come from an explicit JSON artifact so the
follow-up split can be hashed before any model run.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-db", type=Path, required=True)
    parser.add_argument("--output-db", type=Path, required=True)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument(
        "--training-ids", type=Path,
        help="Optional JSON list limiting the cloned approved training rows",
    )
    args = parser.parse_args()

    if args.output_db.exists():
        raise SystemExit(f"refusing to replace existing output: {args.output_db}")
    tasks = json.loads(args.tasks.read_text())
    if not isinstance(tasks, list) or not tasks:
        raise SystemExit("tasks artifact must contain a non-empty JSON list")
    training_ids = None
    if args.training_ids is not None:
        raw_ids = json.loads(args.training_ids.read_text())
        if (not isinstance(raw_ids, list) or not raw_ids
                or any(not isinstance(value, int) for value in raw_ids)):
            raise SystemExit("training-ids artifact must contain a non-empty integer list")
        training_ids = sorted(set(raw_ids))

    args.output_db.parent.mkdir(parents=True, exist_ok=True)
    source_uri = f"file:{args.source_db.resolve()}?mode=ro"
    with sqlite3.connect(source_uri, uri=True) as source, sqlite3.connect(args.output_db) as out:
        source.backup(out)

    with sqlite3.connect(args.output_db) as conn:
        conn.execute("PRAGMA foreign_keys=ON")
        pack_ids = [row[0] for row in conn.execute("SELECT id FROM domain_pack ORDER BY id")]
        if len(pack_ids) != 1:
            raise SystemExit(f"expected exactly one domain pack, found {len(pack_ids)}")
        pack_id = pack_ids[0]
        with conn:
            conn.execute("DELETE FROM adapter")
            conn.execute("DELETE FROM learning_job")
            conn.execute("DELETE FROM gdpval_task")
            conn.execute("UPDATE domain_pack SET score_history_json='[]'")
            if training_ids is not None:
                placeholders = ",".join("?" for _ in training_ids)
                conn.execute(
                    f"DELETE FROM adapter_training_example WHERE id NOT IN ({placeholders})",
                    training_ids,
                )
            for task in tasks:
                rubric = task.get("rubric")
                if not isinstance(task.get("prompt"), str) or not isinstance(rubric, dict):
                    raise SystemExit("every task needs a string prompt and object rubric")
                conn.execute(
                    "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,"
                    "rubric_json,locked) VALUES (?,?,?,?,1)",
                    (
                        pack_id,
                        task["prompt"],
                        task.get("reference_deliverable"),
                        json.dumps(rubric, ensure_ascii=False, sort_keys=True),
                    ),
                )
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        counts = {
            "packs": conn.execute("SELECT COUNT(*) FROM domain_pack").fetchone()[0],
            "approved_examples": conn.execute(
                "SELECT COUNT(*) FROM adapter_training_example"
            ).fetchone()[0],
            "inner_checks": conn.execute("SELECT COUNT(*) FROM eval_case").fetchone()[0],
            "locked_tasks": conn.execute("SELECT COUNT(*) FROM gdpval_task").fetchone()[0],
            "adapters": conn.execute("SELECT COUNT(*) FROM adapter").fetchone()[0],
            "jobs": conn.execute("SELECT COUNT(*) FROM learning_job").fetchone()[0],
        }
    print(json.dumps({"integrity": integrity, **counts}, indent=2))


if __name__ == "__main__":
    main()
