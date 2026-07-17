"""Freeze v347: dense chronological real-repository structured-edit corpus.

Selection is fixed before any candidate-model call.  Every admitted task is a
public python-nameparser PR merged in chronological order.  The fixture is the
exact pre-fix tree plus only that PR's test changes.  Admission requires:

* unchanged pre-fix production code fails at least one changed test;
* the historical production change, mechanically encoded as exact FIND/REPLACE
  blocks, applies uniquely and passes all changed tests in the locked image;
* no created/deleted production file and bounded correction/context size.

This deliberately tests one repository and closely related parser/config
subsystems before attempting adjacent-domain or multi-repository transfer.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.learning.docker_edit_eval import run_docker_edit_tests  # noqa: E402
from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV,
    _run_in_docker,
    fixture_tree_sha256,
)


VERSION = 347
REPO = "derek73/python-nameparser"
CLONE = Path("/tmp/cc-real-issues/nameparser")
OUT = ROOT / "docs/runs/v347_nameparser_structured_corpus_20260711"
FIXTURE_ROOT = Path("/tmp/learning-core-v347-fixtures")
IMAGE = "learning-core-eval-nameparser:v337"
IMAGE_ID = "sha256:9c23cf84e3ac4ef769fcf2dbbfab3d7378c84f01922cb090821f019225cf7b26"

# Frozen chronological candidates. Mechanical admission may reject a PR, but
# may never add another one after candidate-model outputs have been observed.
SELECTED = {
    "train": [
        180, 182, 184, 186, 187, 189, 190, 191, 194, 196, 197, 198,
        199, 202, 203, 204, 205, 206, 209, 211, 214, 216, 217, 221,
        222, 235, 236, 237, 240,
    ],
    "probe": [246, 247, 250, 253],
    "heldout": [276, 277],
}
MAX_IDEAL_CHARS = 12_000
MAX_PROMPT_CHARS = 32_000
MAX_BLOCKS = 16
DIFF_CONTEXT = 3
PROMPT_CONTEXT_LINES = 35


def _run(args: list[str], *, cwd: Path | None = None,
         input_text: str | None = None, timeout: int = 180) -> str:
    result = subprocess.run(
        args, cwd=cwd, input=input_text, capture_output=True, text=True,
        timeout=timeout,
    )
    if result.returncode:
        raise RuntimeError(f"command failed ({args}):\n{result.stderr[-4000:]}")
    return result.stdout


def _sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _pr(number: int) -> dict[str, Any]:
    raw = _run([
        "gh", "pr", "view", str(number), "-R", REPO, "--json",
        "number,title,body,url,mergedAt,baseRefOid,headRefOid,files",
    ])
    return json.loads(raw)


def _statuses(base: str, head: str) -> list[tuple[str, str]]:
    rows = []
    raw = _run(["git", "diff", "--name-status", base, head], cwd=CLONE)
    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) == 2:
            rows.append((parts[0], parts[1]))
    return rows


def _diff(base: str, head: str, paths: list[str], *, context: int = 3) -> str:
    return _run([
        "git", "diff", "--no-ext-diff", "--no-color", f"-U{context}",
        base, head, "--", *paths,
    ], cwd=CLONE)


def _archive(base: str, destination: Path) -> None:
    archive = subprocess.run(
        ["git", "archive", base], cwd=CLONE, capture_output=True,
        timeout=120, check=True,
    ).stdout
    destination.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        for member in tar.getmembers():
            path = Path(member.name)
            if path.is_absolute() or ".." in path.parts or member.issym() or member.islnk():
                raise RuntimeError("unsafe git archive member")
        tar.extractall(destination, filter="data")


def _apply_patch(patch: str, destination: Path) -> None:
    _run(
        ["git", "apply", "--whitespace=nowarn", "-"], cwd=destination,
        input_text=patch,
    )


def _parse_hunks(patch: str) -> list[dict[str, str]]:
    """Mechanically translate a conventional git diff into exact edit blocks."""
    edits: list[dict[str, str]] = []
    current_path: str | None = None
    old_parts: list[str] | None = None
    new_parts: list[str] | None = None

    def finish() -> None:
        nonlocal old_parts, new_parts
        if old_parts is None or new_parts is None or current_path is None:
            return
        old = "".join(old_parts)
        new = "".join(new_parts)
        if not old:
            raise ValueError("pure-insertion hunk has no exact FIND anchor")
        edits.append({"path": current_path, "find": old, "replace": new})
        old_parts = new_parts = None

    for line in patch.splitlines(keepends=True):
        match = re.match(r"^diff --git a/(.+) b/(.+)\n?$", line)
        if match:
            finish()
            if match.group(1) != match.group(2):
                raise ValueError("rename is not supported")
            current_path = match.group(1)
            continue
        if line.startswith("@@ "):
            finish()
            old_parts, new_parts = [], []
            continue
        if old_parts is None:
            continue
        if line.startswith(" "):
            old_parts.append(line[1:])
            new_parts.append(line[1:])
        elif line.startswith("-") and not line.startswith("---"):
            old_parts.append(line[1:])
        elif line.startswith("+") and not line.startswith("+++"):
            new_parts.append(line[1:])
        elif line.startswith("\\ No newline at end of file"):
            if old_parts and old_parts[-1].endswith("\n"):
                old_parts[-1] = old_parts[-1][:-1]
            if new_parts and new_parts[-1].endswith("\n"):
                new_parts[-1] = new_parts[-1][:-1]
    finish()
    return edits


def _structured(edits: list[dict[str, str]]) -> str:
    blocks = []
    for edit in edits:
        blocks.append(
            f"FILE: {edit['path']}\n<<<<<<< FIND\n{edit['find']}"
            f"=======\n{edit['replace']}>>>>>>> REPLACE"
        )
    return "```edit\n" + "\n\n".join(blocks) + "\n```"


def _source_context(base: str, edits: list[dict[str, str]]) -> str:
    chunks = []
    for path in dict.fromkeys(edit["path"] for edit in edits):
        source = _run(["git", "show", f"{base}:{path}"], cwd=CLONE)
        lines = source.splitlines()
        spans = []
        for edit in (row for row in edits if row["path"] == path):
            if source.count(edit["find"]) != 1:
                raise ValueError("FIND text is not unique in pre-fix source")
            offset = source.index(edit["find"])
            start_line = source.count("\n", 0, offset) + 1
            find_lines = max(1, edit["find"].count("\n"))
            spans.append([
                max(1, start_line - PROMPT_CONTEXT_LINES),
                min(len(lines), start_line + find_lines + PROMPT_CONTEXT_LINES),
            ])
        merged: list[list[int]] = []
        for start, end in sorted(spans):
            if merged and start <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        for start, end in merged:
            numbered = "\n".join(
                f"{line_number:>5}: {lines[line_number - 1]}"
                for line_number in range(start, end + 1)
            )
            chunks.append(
                f"FILE: {path} (lines {start}-{end})\n```python\n{numbered}\n```"
            )
    return "\n\n".join(chunks)


def _base_test(fixture: Path, commands: list[list[str]]) -> dict[str, Any]:
    rows = []
    for command in commands:
        passed, output = _run_in_docker(
            image=IMAGE, workspace=fixture, workdir="/workspace",
            command=command, timeout_seconds=180, pythonpath="/workspace",
        )
        rows.append({"command": command, "passed": passed, "output": output})
    return {
        "passed": all(row["passed"] for row in rows),
        "pass_count": sum(row["passed"] for row in rows),
        "total": len(rows), "commands": rows,
    }


def _entropy_tier(ideal: str) -> str:
    size = len(ideal)
    if size <= 2_000:
        return "low"
    if size <= 6_000:
        return "medium"
    return "high"


def _admit(number: int, role: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    meta = _pr(number)
    base, head = meta["baseRefOid"], meta["headRefOid"]
    status = _statuses(base, head)
    production = sorted(
        path for state, path in status
        if state == "M" and path.startswith("nameparser/") and path.endswith(".py")
        and path != "nameparser/_version.py"
    )
    tests = sorted(
        path for state, path in status
        if state in {"A", "M"} and path.startswith("tests/") and path.endswith(".py")
    )
    audit: dict[str, Any] = {
        "id": f"nameparser_{number}", "pr": number, "role": role,
        "title": meta["title"], "merged_at": meta["mergedAt"],
        "base": base, "head": head, "production": production, "tests": tests,
    }
    if not production or not tests:
        audit["rejection"] = "needs modified production Python and added/modified tests"
        return None, audit

    fixture = FIXTURE_ROOT / audit["id"]
    _archive(base, fixture)
    try:
        test_patch = _diff(base, head, tests)
        _apply_patch(test_patch, fixture)
    except RuntimeError as exc:
        audit["rejection"] = f"test patch did not apply: {str(exc)[-300:]}"
        return None, audit
    commands = [["python", "-m", "pytest", "-q", path] for path in tests]
    base_result = _base_test(fixture, commands)
    audit["base_result"] = base_result
    if base_result["passed"]:
        audit["rejection"] = "changed tests already pass on pre-fix production"
        return None, audit

    production_patch = _diff(base, head, production, context=DIFF_CONTEXT)
    try:
        edits = _parse_hunks(production_patch)
        ideal = _structured(edits)
    except ValueError as exc:
        audit["rejection"] = str(exc)
        return None, audit
    if len(edits) > MAX_BLOCKS or len(ideal) > MAX_IDEAL_CHARS:
        audit["rejection"] = (
            f"correction exceeds bounds: {len(edits)} blocks, {len(ideal)} chars"
        )
        return None, audit

    try:
        context = _source_context(base, edits)
    except ValueError as exc:
        audit["rejection"] = str(exc)
        return None, audit
    prompt = (
        f"You are maintaining the public Python repository `{REPO}` at commit `{base}`.\n\n"
        f"ISSUE\n{meta['title']}\n\n{(meta['body'] or '').strip()}\n\n"
        f"BOUNDED RELEVANT SOURCE CONTEXT\n{context}\n\n"
        "Return ONLY one fenced `edit` program using exact search/replace blocks in this format:\n"
        "FILE: relative/path.py\n<<<<<<< FIND\nexact old text\n=======\nreplacement text\n>>>>>>> REPLACE\n\n"
        f"You may modify only: {', '.join(production)}. Do not add, delete, or rename files. "
        "Each FIND must match exactly once. Preserve unrelated behavior."
    )
    if len(prompt) > MAX_PROMPT_CHARS:
        audit["rejection"] = f"prompt exceeds bound: {len(prompt)} chars"
        return None, audit

    contract = {
        "fixture_relpath": audit["id"],
        "fixture_sha256": fixture_tree_sha256(fixture),
        "allowed_paths": production,
        "image": IMAGE, "image_id": IMAGE_ID,
        "test_commands": commands, "workdir": ".", "pythonpath": ["."],
        "timeout_seconds": 180,
    }
    historical_result = run_docker_edit_tests(ideal, **contract)
    audit["historical_result"] = historical_result
    audit["edit_blocks"] = len(edits)
    audit["ideal_chars"] = len(ideal)
    audit["prompt_chars"] = len(prompt)
    if not historical_result["passed"]:
        audit["rejection"] = f"historical structured correction failed: {historical_result['error']}"
        return None, audit

    row = {
        **audit,
        "url": meta["url"], "question_or_task": prompt,
        "ideal_output": ideal, "docker_edit_tests": contract,
        "entropy_tier": _entropy_tier(ideal),
        "admission": {
            "base_failed": True, "historical_passed": True,
            "representation": "exact_unique_search_replace",
            "test_patch_sha256": hashlib.sha256(test_patch.encode()).hexdigest(),
            "production_patch_sha256": hashlib.sha256(production_patch.encode()).hexdigest(),
        },
    }
    row.pop("base_result", None)
    row.pop("historical_result", None)
    return row, audit


def freeze() -> None:
    lock_path = OUT / "CORPUS_LOCK.sha256"
    if lock_path.exists():
        raise SystemExit("v347 corpus is already frozen")
    if not CLONE.exists():
        raise SystemExit(f"missing repository clone: {CLONE}")
    if FIXTURE_ROOT.exists():
        shutil.rmtree(FIXTURE_ROOT)
    FIXTURE_ROOT.mkdir(parents=True)
    os.environ[EVAL_ROOT_ENV] = str(FIXTURE_ROOT)

    admitted: dict[str, list[dict[str, Any]]] = {key: [] for key in SELECTED}
    audits = []
    for role, numbers in SELECTED.items():
        for number in numbers:
            row, audit = _admit(number, role)
            audits.append(audit)
            status = "ADMIT" if row else "REJECT"
            print(f"{status} PR {number}: {audit.get('rejection', audit.get('ideal_chars'))}", flush=True)
            if row:
                admitted[role].append(row)

    if len(admitted["heldout"]) < 2 or not admitted["probe"] or len(admitted["train"]) < 10:
        raise RuntimeError(f"insufficient mechanically admitted corpus: "
                           f"{ {key: len(value) for key, value in admitted.items()} }")
    manifest = {
        "version": VERSION,
        "status": "dense_nameparser_structured_corpus_frozen",
        "repository": REPO,
        "selection_frozen_before_model_calls": True,
        "selection": SELECTED,
        "counts": {key: len(value) for key, value in admitted.items()},
        "rejected": [row for row in audits if row.get("rejection")],
        "entropy_counts": {
            tier: sum(row["entropy_tier"] == tier for row in admitted["train"])
            for tier in ("low", "medium", "high")
        },
        "split_sha256": {key: _sha(value) for key, value in admitted.items()},
        "evaluator": {
            "kind": "docker_edit_tests", "exact_unique_find": True,
            "image": IMAGE, "image_id": IMAGE_ID,
            "max_ideal_chars": MAX_IDEAL_CHARS,
            "max_prompt_chars": MAX_PROMPT_CHARS, "max_blocks": MAX_BLOCKS,
        },
    }
    OUT.mkdir(parents=True, exist_ok=True)
    for role, rows in admitted.items():
        (OUT / f"{role}_locked.json").write_text(
            json.dumps(rows, indent=2, sort_keys=True) + "\n"
        )
    (OUT / "admission_audit.json").write_text(
        json.dumps(audits, indent=2, sort_keys=True) + "\n"
    )
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    corpus_lock = _sha({"manifest": manifest, "splits": admitted})
    lock_path.write_text(corpus_lock + "\n")
    print(json.dumps({
        "status": manifest["status"], "counts": manifest["counts"],
        "entropy_counts": manifest["entropy_counts"],
        "corpus_lock_sha256": corpus_lock,
    }, indent=2))


if __name__ == "__main__":
    freeze()
