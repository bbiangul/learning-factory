"""v346 re-score saved real-issue outputs through the repaired product evaluator.

No model calls. v342 remains the original preregistered result; this measures the
effect of accepting conventional diff headers, repeated allowlisted sections,
and hunk recount in the production path.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV, run_docker_patch_tests,
)


CORPUS = ROOT / "docs/runs/v341_real_issue_compact_corpus_20260711"
LOCAL = ROOT / "docs/runs/v342_real_issue_multiseed_20260711"
FRONTIER = ROOT / "docs/runs/v344_real_issue_frontier_20260711/results.json"
OUT = ROOT / "docs/runs/v346_real_issue_product_reeval_20260711"
FIXTURES = Path("/tmp/learning-core-v338-fixtures")
SEEDS = (33901, 33902, 33903)


def _score(answer: str, task: dict) -> dict:
    result = run_docker_patch_tests(answer, **task["docker_patch_tests"])
    return {"applied": result.get("error") != "patch does not apply",
            "passed": result["passed"], "result": result}


def _summary(rows: list[dict]) -> dict:
    return {"n": len(rows), "applied": sum(row["applied"] for row in rows),
            "passed": sum(row["passed"] for row in rows)}


def main() -> None:
    path = OUT / "results.json"
    if path.exists():
        raise SystemExit("v346 product re-evaluation already complete")
    os.environ[EVAL_ROOT_ENV] = str(FIXTURES)
    probe = json.loads((CORPUS / "probe_locked.json").read_text())
    heldout = json.loads((CORPUS / "heldout_locked.json").read_text())
    local_rows = []
    for seed in SEEDS:
        source = json.loads((LOCAL / f"seed_{seed}/result.json").read_text())
        candidate = source["gate"]["task_measurements"]["candidate"]["weightsonly_tasks"]
        for measurement, task in zip(candidate, probe, strict=True):
            local_rows.append({"seed": seed, "lane": "probe", "id": task["id"],
                               **_score(measurement["answer"], task)})
        by_id = {row["id"]: row for row in source["candidate_heldout"]["rows"]}
        for task in heldout:
            local_rows.append({"seed": seed, "lane": "heldout", "id": task["id"],
                               **_score(by_id[task["id"]]["completion"], task)})
    task_by_id = {task["id"]: task for task in heldout}
    frontier_source = json.loads(FRONTIER.read_text())
    frontier_rows = [{"id": row["id"], **_score(row["completion"], task_by_id[row["id"]])}
                     for row in frontier_source["rows"]]
    result = {
        "status": "product_evaluator_repair_reevaluation_complete",
        "evaluator_sha256": hashlib.sha256(
            (ROOT / "src/learning_core/learning/docker_patch_eval.py").read_bytes()).hexdigest(),
        "local": _summary(local_rows), "frontier": _summary(frontier_rows),
        "original_v342_verdict_unchanged": True,
        "rows": {"local": local_rows, "frontier": frontier_rows},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
