"""v343 post-hoc diagnostic: recount model-generated unified-diff hunks.

v342 is final and failed under ordinary ``git apply``. This ablation asks a
narrow mechanistic question: if Git recomputes malformed hunk line counts, do
the unchanged generated edits apply and pass the unchanged hidden tests? No
model is called and this result cannot alter v342's preregistered verdict.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV, _run_in_docker, extract_and_validate_patch,
)


CORPUS = ROOT / "docs/runs/v341_real_issue_compact_corpus_20260711"
SOURCE = ROOT / "docs/runs/v342_real_issue_multiseed_20260711"
OUT = ROOT / "docs/runs/v343_real_issue_recount_ablation_20260711"
FIXTURES = Path("/tmp/learning-core-v338-fixtures")
SEEDS = (33901, 33902, 33903)


def _load_tasks(path: str) -> list[dict]:
    return json.loads((CORPUS / path).read_text())


def _run_recount(answer: str, task: dict) -> dict:
    contract = task["docker_patch_tests"]
    try:
        patch = extract_and_validate_patch(answer, contract["allowed_paths"])
    except ValueError as exc:
        return {"applied": False, "passed": False, "error": str(exc), "commands": []}
    fixture = FIXTURES / contract["fixture_relpath"]
    with tempfile.TemporaryDirectory(prefix="learning-core-recount-") as temp:
        workspace = Path(temp) / "workspace"
        shutil.copytree(fixture, workspace)
        applied = subprocess.run(
            ["git", "apply", "--recount", "--check", "--whitespace=nowarn", "-"],
            cwd=workspace, input=patch, capture_output=True, text=True, timeout=15,
        )
        if applied.returncode:
            return {"applied": False, "passed": False,
                    "error": applied.stderr[-4000:], "commands": []}
        subprocess.run(
            ["git", "apply", "--recount", "--whitespace=nowarn", "-"],
            cwd=workspace, input=patch, capture_output=True, text=True,
            timeout=15, check=True,
        )
        suffix = contract["workdir"] if contract["workdir"] != "." else ""
        workdir = "/workspace" + (f"/{suffix}" if suffix else "")
        pythonpath = ":".join(
            "/workspace" + (f"/{path}" if path != "." else "")
            for path in contract.get("pythonpath", [])
        )
        rows = []
        for command in contract["test_commands"]:
            passed, output = _run_in_docker(
                image=contract["image"], workspace=workspace, workdir=workdir,
                command=command, timeout_seconds=contract["timeout_seconds"],
                pythonpath=pythonpath,
            )
            rows.append({"command": command, "passed": passed, "output": output})
        return {"applied": True, "passed": all(row["passed"] for row in rows),
                "error": None, "commands": rows}


def main() -> None:
    result_path = OUT / "results.json"
    if result_path.exists():
        raise SystemExit("v343 recount ablation already complete")
    os.environ[EVAL_ROOT_ENV] = str(FIXTURES)
    probe = _load_tasks("probe_locked.json")
    heldout = _load_tasks("heldout_locked.json")
    rows = []
    for seed in SEEDS:
        source = json.loads((SOURCE / f"seed_{seed}/result.json").read_text())
        candidate_tasks = source["gate"]["task_measurements"]["candidate"]["weightsonly_tasks"]
        for measurement, task in zip(candidate_tasks, probe, strict=True):
            recounted = _run_recount(measurement["answer"], task)
            rows.append({"seed": seed, "lane": "probe", "id": task["id"],
                         "answer_sha256": measurement["answer_sha256"], **recounted})
        by_id = {row["id"]: row for row in source["candidate_heldout"]["rows"]}
        for task in heldout:
            measurement = by_id[task["id"]]
            recounted = _run_recount(measurement["completion"], task)
            rows.append({"seed": seed, "lane": "heldout", "id": task["id"],
                         "answer_sha256": measurement["completion_sha256"], **recounted})
    summary = {
        "status": "posthoc_recount_ablation_complete",
        "source_results_sha256": hashlib.sha256(
            (SOURCE / "results.json").read_bytes()).hexdigest(),
        "n": len(rows), "applied": sum(row["applied"] for row in rows),
        "passed": sum(row["passed"] for row in rows),
        "probe": {
            "n": sum(row["lane"] == "probe" for row in rows),
            "applied": sum(row["lane"] == "probe" and row["applied"] for row in rows),
            "passed": sum(row["lane"] == "probe" and row["passed"] for row in rows),
        },
        "heldout": {
            "n": sum(row["lane"] == "heldout" for row in rows),
            "applied": sum(row["lane"] == "heldout" and row["applied"] for row in rows),
            "passed": sum(row["lane"] == "heldout" and row["passed"] for row in rows),
        },
        "interpretation": (
            "Post-hoc serialization diagnostic only; cannot change v342's failed gates."
        ),
        "rows": rows,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({key: value for key, value in summary.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
