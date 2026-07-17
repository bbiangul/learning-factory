"""v345 post-hoc canonical-diff diagnostic for local and frontier outputs.

Accept the common fenced ``--- a/path`` / ``+++ b/path`` form by inserting the
redundant ``diff --git`` file header, then use Git's hunk recount. Paths remain
strictly allowlisted and hidden Docker tests are unchanged. Frozen v342/v344
verdicts remain unchanged.
"""
from __future__ import annotations

import json
import os
import re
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
LOCAL = ROOT / "docs/runs/v342_real_issue_multiseed_20260711"
FRONTIER = ROOT / "docs/runs/v344_real_issue_frontier_20260711/results.json"
OUT = ROOT / "docs/runs/v345_real_issue_canonical_patch_ablation_20260711"
FIXTURES = Path("/tmp/learning-core-v338-fixtures")
SEEDS = (33901, 33902, 33903)


def _canonical_answer(answer: str) -> str:
    match = re.search(r"```(?:diff|patch)\s*\n(.*?)```", answer, re.DOTALL | re.IGNORECASE)
    if not match:
        return answer
    lines = match.group(1).strip("\r\n").splitlines(keepends=True)
    out = []
    for index, line in enumerate(lines):
        if line.startswith("--- a/"):
            previous = out[-1] if out else ""
            if not previous.startswith("diff --git "):
                old = line[4:].split("\t", 1)[0].strip()
                new = ""
                if index + 1 < len(lines) and lines[index + 1].startswith("+++ b/"):
                    new = lines[index + 1][4:].split("\t", 1)[0].strip()
                if new:
                    out.append(f"diff --git {old} {new}\n")
        out.append(line)
    return "```diff\n" + "".join(out).rstrip("\r\n") + "\n```"


def _evaluate(answer: str, task: dict) -> dict:
    canonical = _canonical_answer(answer)
    contract = task["docker_patch_tests"]
    try:
        patch = extract_and_validate_patch(canonical, contract["allowed_paths"])
    except ValueError as exc:
        return {"applied": False, "passed": False, "error": str(exc), "commands": []}
    fixture = FIXTURES / contract["fixture_relpath"]
    with tempfile.TemporaryDirectory(prefix="learning-core-canonical-") as temp:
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
        work_suffix = contract["workdir"] if contract["workdir"] != "." else ""
        workdir = "/workspace" + (f"/{work_suffix}" if work_suffix else "")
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


def _summary(rows: list[dict]) -> dict:
    return {"n": len(rows), "applied": sum(row["applied"] for row in rows),
            "passed": sum(row["passed"] for row in rows)}


def main() -> None:
    result_path = OUT / "results.json"
    if result_path.exists():
        raise SystemExit("v345 canonical patch ablation already complete")
    os.environ[EVAL_ROOT_ENV] = str(FIXTURES)
    probe = json.loads((CORPUS / "probe_locked.json").read_text())
    heldout = json.loads((CORPUS / "heldout_locked.json").read_text())
    local_rows = []
    for seed in SEEDS:
        source = json.loads((LOCAL / f"seed_{seed}/result.json").read_text())
        candidate = source["gate"]["task_measurements"]["candidate"]["weightsonly_tasks"]
        for measurement, task in zip(candidate, probe, strict=True):
            local_rows.append({"side": "local", "seed": seed, "lane": "probe",
                               "id": task["id"], **_evaluate(measurement["answer"], task)})
        by_id = {row["id"]: row for row in source["candidate_heldout"]["rows"]}
        for task in heldout:
            local_rows.append({"side": "local", "seed": seed, "lane": "heldout",
                               "id": task["id"],
                               **_evaluate(by_id[task["id"]]["completion"], task)})
    frontier_source = json.loads(FRONTIER.read_text())
    task_by_id = {task["id"]: task for task in heldout}
    frontier_rows = [
        {"side": "frontier", "lane": "heldout", "id": row["id"],
         **_evaluate(row["completion"], task_by_id[row["id"]])}
        for row in frontier_source["rows"]
    ]
    result = {
        "status": "posthoc_canonical_patch_ablation_complete",
        "local": _summary(local_rows), "frontier": _summary(frontier_rows),
        "interpretation": (
            "Missing diff headers and hunk counts are normalized post hoc; hidden semantics "
            "remain authoritative. Frozen v342/v344 decisions are unchanged."
        ),
        "rows": local_rows + frontier_rows,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
