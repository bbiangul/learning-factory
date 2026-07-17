"""v344 same-material frontier control for v342's four real heldouts."""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import statistics
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _call  # noqa: E402
from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV, run_docker_patch_tests,
)


CORPUS = ROOT / "docs/runs/v341_real_issue_compact_corpus_20260711"
LOCAL = ROOT / "docs/runs/v342_real_issue_multiseed_20260711/results.json"
OUT = ROOT / "docs/runs/v344_real_issue_frontier_20260711"
PREREG = OUT / "preregistration.json"
CACHE = OUT / "frontier_records.jsonl"
MODEL = "anthropic/claude-sonnet-5"
MAX_TOKENS = 2048
FIXTURES = Path("/tmp/learning-core-v338-fixtures")


def _sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _tasks() -> list[dict]:
    return json.loads((CORPUS / "heldout_locked.json").read_text())


def preregister() -> None:
    if PREREG.exists():
        raise SystemExit("v344 already preregistered")
    tasks = _tasks()
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "protocol": "real_issue_same_material_frontier_v1",
        "created_before_frontier_outputs": True,
        "model": MODEL, "temperature": 0.0, "max_tokens": MAX_TOKENS,
        "corpus_lock_sha256": (CORPUS / "CORPUS_LOCK.sha256").read_text().strip(),
        "heldout_ids": [task["id"] for task in tasks],
        "heldout_sha256": _sha(tasks),
        "lane": "one independent call per issue with the exact bounded prompt used by local inference",
        "local_reference_sha256": hashlib.sha256(LOCAL.read_bytes()).hexdigest(),
        "gates": {
            "at_least_one_executable_patch": True,
            "frontier_accuracy_greater_than_local": True,
        },
        "limitations": [
            "Only four heldout issues and one frontier model.",
            "The frontier receives no chronological correction corpus; it answers each issue directly.",
            "Some issue reports contain suggested fix directions.",
        ],
    }
    PREREG.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps(payload, indent=2))


def _one(task: dict) -> dict:
    response = _call(MODEL, task["prompt"], max_tokens=MAX_TOKENS,
                     reasoning_effort="low", temperature=0.0)
    tested = run_docker_patch_tests(response["content"], **task["docker_patch_tests"])
    score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
    return {
        "id": task["id"], "repository": task["repository"],
        "passed": tested["passed"], "score": score, "test_result": tested,
        "completion": response["content"],
        "completion_sha256": hashlib.sha256(response["content"].encode()).hexdigest(),
        "model_requested": response.get("model_requested"),
        "model_returned": response.get("model_returned"),
        "usage": response.get("usage"), "latency_s": response.get("latency_s"),
    }


def run() -> None:
    if not PREREG.exists():
        raise SystemExit("run --phase prereg first")
    prereg = json.loads(PREREG.read_text())
    tasks = _tasks()
    if prereg["heldout_sha256"] != _sha(tasks):
        raise SystemExit("v344 heldout lock violation")
    os.environ[EVAL_ROOT_ENV] = str(FIXTURES)
    cached = {}
    if CACHE.exists():
        for line in CACHE.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                cached[row["id"]] = row
    missing = [task for task in tasks if task["id"] not in cached]
    if missing:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = {pool.submit(_one, task): task for task in missing}
            for future in concurrent.futures.as_completed(futures):
                row = future.result()
                cached[row["id"]] = row
                with CACHE.open("a") as handle:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                print(f"[frontier] {row['id']}: {'PASS' if row['passed'] else 'FAIL'} "
                      f"({row['score']:.3f})", flush=True)
    rows = [cached[task["id"]] for task in tasks]
    exact = sum(row["passed"] for row in rows) / len(rows)
    mean = sum(row["score"] for row in rows) / len(rows)
    local = json.loads(LOCAL.read_text())
    local_exact = statistics.mean(row["candidate_heldout_exact"] for row in local["seeds"])
    gates = {
        "at_least_one_executable_patch": any(row["passed"] for row in rows),
        "frontier_accuracy_greater_than_local": exact > local_exact,
    }
    result = {
        "protocol": prereg, "frontier_exact_accuracy": round(exact, 3),
        "frontier_mean_hidden_test_score": round(mean, 3),
        "local_three_seed_mean_exact_accuracy": round(local_exact, 3),
        "total_cost_usd": round(sum(float((row.get("usage") or {}).get("cost") or 0)
                                    for row in rows), 6),
        "mean_latency_s": round(statistics.mean(float(row.get("latency_s") or 0)
                                                 for row in rows), 3),
        "gates": gates, "passed": all(gates.values()), "rows": rows,
    }
    (OUT / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True, choices=("prereg", "run"))
    args = parser.parse_args()
    preregister() if args.phase == "prereg" else run()


if __name__ == "__main__":
    main()
