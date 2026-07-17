"""Freeze v348 by removing redundant context from v347 exact edits.

For each already-verified FIND/REPLACE block, remove only identical leading or
trailing lines while the shortened FIND still occurs exactly once in the file
state at that sequential step.  The replacement semantics are therefore
unchanged.  Every compacted answer must pass the original hash-locked fixture
and hidden Docker tests before the derived corpus is frozen.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.learning.docker_edit_eval import (  # noqa: E402
    parse_and_validate_edits,
    run_docker_edit_tests,
)
from learning_core.learning.docker_patch_eval import EVAL_ROOT_ENV  # noqa: E402


SOURCE = ROOT / "docs/runs/v347_nameparser_structured_corpus_20260711"
OUT = ROOT / "docs/runs/v348_nameparser_compact_corpus_20260711"
FIXTURE_ROOT = Path("/tmp/learning-core-v347-fixtures")


def _sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _render(edits: list[dict[str, str]]) -> str:
    blocks = []
    for edit in edits:
        blocks.append(
            f"FILE: {edit['path']}\n<<<<<<< FIND\n{edit['find']}"
            f"=======\n{edit['replace']}>>>>>>> REPLACE"
        )
    return "```edit\n" + "\n\n".join(blocks) + "\n```"


def _shorten(content: str, find: str, replacement: str) -> tuple[str, str]:
    old = find.splitlines(keepends=True)
    new = replacement.splitlines(keepends=True)
    while True:
        candidates: list[tuple[list[str], list[str]]] = []
        if len(old) > 1 and new and old[0] == new[0]:
            candidates.append((old[1:], new[1:]))
        if len(old) > 1 and new and old[-1] == new[-1]:
            candidates.append((old[:-1], new[:-1]))
        valid = [
            (candidate_old, candidate_new)
            for candidate_old, candidate_new in candidates
            if candidate_old and content.count("".join(candidate_old)) == 1
        ]
        if not valid:
            break
        # Deterministic choice: remove the most bytes of redundant context.
        old, new = min(valid, key=lambda pair: len("".join(pair[0])))
    return "".join(old), "".join(new)


def _compact(row: dict[str, Any]) -> dict[str, Any]:
    contract = row["docker_edit_tests"]
    fixture = FIXTURE_ROOT / contract["fixture_relpath"]
    edits = parse_and_validate_edits(row["ideal_output"], contract["allowed_paths"])
    contents: dict[str, str] = {}
    compacted = []
    for edit in edits:
        path = edit["path"]
        content = contents.setdefault(path, fixture.joinpath(path).read_text())
        find, replacement = _shorten(content, edit["find"], edit["replace"])
        if content.count(find) != 1:
            raise RuntimeError(f"compacted FIND lost uniqueness: {row['id']}")
        contents[path] = content.replace(find, replacement, 1)
        compacted.append({"path": path, "find": find, "replace": replacement})
    ideal = _render(compacted)
    result = run_docker_edit_tests(ideal, **contract)
    if not result["passed"]:
        raise RuntimeError(f"compacted historical answer failed {row['id']}: {result}")
    updated = dict(row)
    updated["ideal_output"] = ideal
    updated["edit_blocks"] = len(compacted)
    updated["ideal_chars"] = len(ideal)
    updated["compaction"] = {
        "source_corpus_lock": (SOURCE / "CORPUS_LOCK.sha256").read_text().strip(),
        "original_sha256": hashlib.sha256(row["ideal_output"].encode()).hexdigest(),
        "compact_sha256": hashlib.sha256(ideal.encode()).hexdigest(),
        "original_chars": len(row["ideal_output"]),
        "compact_chars": len(ideal),
        "semantic_revision": False,
        "hidden_tests_passed": True,
    }
    return updated


def freeze() -> None:
    lock = OUT / "CORPUS_LOCK.sha256"
    if lock.exists():
        raise SystemExit("v348 compact corpus already frozen")
    if not FIXTURE_ROOT.is_dir():
        raise SystemExit("v347 fixtures are required")
    os.environ[EVAL_ROOT_ENV] = str(FIXTURE_ROOT)
    splits = {
        lane: json.loads((SOURCE / f"{lane}_locked.json").read_text())
        for lane in ("train", "probe", "heldout")
    }
    compact = {}
    for lane, rows in splits.items():
        compact[lane] = []
        for row in rows:
            updated = _compact(row)
            compact[lane].append(updated)
            print(
                f"{row['id']}: {len(row['ideal_output'])} -> "
                f"{len(updated['ideal_output'])} chars PASS",
                flush=True,
            )
    source_manifest = json.loads((SOURCE / "manifest.json").read_text())
    manifest = {
        **source_manifest,
        "version": 348,
        "status": "dense_nameparser_compact_structured_corpus_frozen",
        "source_corpus_lock": (SOURCE / "CORPUS_LOCK.sha256").read_text().strip(),
        "revision": "unique-FIND-preserving redundant context removal only",
        "counts": {lane: len(rows) for lane, rows in compact.items()},
        "split_sha256": {lane: _sha(rows) for lane, rows in compact.items()},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    for lane, rows in compact.items():
        (OUT / f"{lane}_locked.json").write_text(
            json.dumps(rows, indent=2, sort_keys=True) + "\n"
        )
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    corpus_lock = _sha({"manifest": manifest, "splits": compact})
    lock.write_text(corpus_lock + "\n")
    print(json.dumps({
        "status": manifest["status"],
        "corpus_lock_sha256": corpus_lock,
        "split_sha256": manifest["split_sha256"],
    }, indent=2))


if __name__ == "__main__":
    freeze()
