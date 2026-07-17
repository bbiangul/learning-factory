#!/usr/bin/env python3
"""Evaluate an unregistered MLX adapter against a recorded fresh baseline."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from learning_core.config import load_settings
from learning_core.engine import Engine
from learning_core.learning.controller import IMPROVE_EPS
from learning_core.learning.evaluator import (
    catastrophic_task_regression_guard,
    score_gate,
)


def _recorded_result(args: argparse.Namespace) -> dict:
    if args.baseline_result is not None:
        return json.loads(args.baseline_result.read_text())
    if args.baseline_job_id is None:
        raise SystemExit("--baseline-job-id is required with --baseline-db")
    with sqlite3.connect(args.baseline_db) as conn:
        row = conn.execute(
            "SELECT result_json FROM learning_job WHERE id=?",
            (args.baseline_job_id,),
        ).fetchone()
    if row is None or not row[0]:
        raise SystemExit("baseline learning job has no recorded result")
    return json.loads(row[0])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--pack-id", type=int, required=True)
    parser.add_argument("--adapter", type=Path, required=True)
    baseline_source = parser.add_mutually_exclusive_group(required=True)
    baseline_source.add_argument("--baseline-result", type=Path)
    baseline_source.add_argument("--baseline-db", type=Path)
    parser.add_argument("--baseline-job-id", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    recorded = _recorded_result(args)
    baseline = recorded["baseline"]
    baseline_detail = recorded["task_measurements"]["baseline"]
    baseline_inner = recorded["inner"]["baseline"]
    baseline_retention = recorded["retention_guard"]

    engine = Engine(load_settings(args.config))
    engine.llm.set_adapter(str(args.adapter))
    candidate_detail = engine.controller._measure_detailed(args.pack_id)
    candidate = {
        key: candidate_detail[key] for key in ("wholesystem", "weightsonly")
    }
    candidate_inner = engine.controller._inner_passed(args.pack_id)["passed"]
    candidate_retention = engine.controller._retention_quality()

    whole_gate = score_gate(
        baseline_detail["wholesystem_tasks"],
        candidate_detail["wholesystem_tasks"], eps=IMPROVE_EPS,
    )
    weights_gate = score_gate(
        baseline_detail["weightsonly_tasks"],
        candidate_detail["weightsonly_tasks"], eps=IMPROVE_EPS,
    )
    working_task_guard = {
        "wholesystem": catastrophic_task_regression_guard(
            baseline_detail["wholesystem_tasks"],
            candidate_detail["wholesystem_tasks"], eps=IMPROVE_EPS,
        ),
        "weightsonly": catastrophic_task_regression_guard(
            baseline_detail["weightsonly_tasks"],
            candidate_detail["weightsonly_tasks"], eps=IMPROVE_EPS,
        ),
    }
    working_task_guard["passed"] = (
        working_task_guard["wholesystem"]["passed"]
        and working_task_guard["weightsonly"]["passed"]
    )
    retention_regressions = [
        {
            "prompt": row["prompt"],
            "expected": row["expected"],
            "candidate_answer": candidate_retention["rows"][index]["answer"],
        }
        for index, row in enumerate(baseline_retention["baseline_rows"])
        if row["passed"] and not candidate_retention["rows"][index]["passed"]
    ]
    no_regression = (
        candidate["wholesystem"] >= baseline["wholesystem"] - IMPROVE_EPS
        and candidate["weightsonly"] >= baseline["weightsonly"] - IMPROVE_EPS
        and candidate_inner >= baseline_inner
        and not retention_regressions
        and working_task_guard["passed"]
    )
    result = {
        "status": "research_pass" if no_regression and (
            whole_gate["passed"] or weights_gate["passed"]
        ) else "research_fail",
        "adapter": str(args.adapter.resolve()),
        "baseline": baseline,
        "candidate": candidate,
        "whole_gate": whole_gate,
        "weights_gate": weights_gate,
        "working_task_guard": working_task_guard,
        "inner": {"baseline": baseline_inner, "candidate": candidate_inner},
        "retention": {
            "baseline_passed": baseline_retention["baseline_passed"],
            "candidate_passed": candidate_retention["passed"],
            "regressions": retention_regressions,
        },
        "no_regression": no_regression,
        "task_measurements": candidate_detail,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": result["status"],
        "candidate": candidate,
        "inner": result["inner"],
        "whole_gate": {key: whole_gate[key] for key in (
            "wins", "losses", "mean_delta", "passed"
        )},
        "weights_gate": {key: weights_gate[key] for key in (
            "wins", "losses", "mean_delta", "passed"
        )},
    }, indent=2))


if __name__ == "__main__":
    main()
