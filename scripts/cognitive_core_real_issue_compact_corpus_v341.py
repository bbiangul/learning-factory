"""Freeze v341 by compacting one oversized verified training correction.

The historical dashboard PR includes three documentation-only hunks and three
executable ordering hunks. v341 retains the executable hunks byte-for-byte,
removes only the documentation hunks, and requires the compact correction to
pass the unchanged v338 Docker regression contract.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV, run_docker_patch_tests,
)


SOURCE = ROOT / "docs/runs/v338_real_issue_corpus_20260711"
OUT = ROOT / "docs/runs/v341_real_issue_compact_corpus_20260711"
FIXTURE_ROOT = Path("/tmp/learning-core-v338-fixtures")
KEEP_OLD_STARTS = {623, 632, 665}


def _sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _compact_fenced_diff(answer: str) -> str:
    match = re.fullmatch(r"```diff\n(.*)```", answer, re.DOTALL)
    if not match:
        raise RuntimeError("expected one fenced historical diff")
    lines = match.group(1).splitlines(keepends=True)
    header, hunks, current = [], [], None
    for line in lines:
        if line.startswith("@@ "):
            current = [line]
            hunks.append(current)
        elif current is None:
            header.append(line)
        else:
            current.append(line)
    kept = []
    for hunk in hunks:
        start = int(re.match(r"@@ -(\d+)", hunk[0]).group(1))
        if start in KEEP_OLD_STARTS:
            kept.extend(hunk)
    if len(kept) == 0 or len(hunks) != 6:
        raise RuntimeError("historical dashboard hunk structure changed")
    return "```diff\n" + "".join(header + kept).rstrip("\r\n") + "\n```"


def freeze() -> None:
    lock = OUT / "CORPUS_LOCK.sha256"
    if lock.exists():
        raise SystemExit("v341 compact corpus already frozen")
    train = [json.loads(line) for line in (SOURCE / "train_locked.jsonl").read_text().splitlines()
             if line.strip()]
    probe = json.loads((SOURCE / "probe_locked.json").read_text())
    heldout = json.loads((SOURCE / "heldout_locked.json").read_text())
    target = next(row for row in train if row["id"] == "dashboard_1823")
    original = target["ideal_output"]
    compact = _compact_fenced_diff(original)
    target["ideal_output"] = compact
    os.environ[EVAL_ROOT_ENV] = str(FIXTURE_ROOT)
    verification = run_docker_patch_tests(compact, **target["docker_patch_tests"])
    if not verification["passed"]:
        raise RuntimeError(f"compact correction failed unchanged tests: {verification}")
    target["compact_correction"] = {
        "source_corpus_lock": (SOURCE / "CORPUS_LOCK.sha256").read_text().strip(),
        "original_sha256": hashlib.sha256(original.encode()).hexdigest(),
        "compact_sha256": hashlib.sha256(compact.encode()).hexdigest(),
        "original_chars": len(original), "compact_chars": len(compact),
        "kept_old_hunk_starts": sorted(KEEP_OLD_STARTS),
        "removed_old_hunk_starts": [525, 719, 763],
        "verification": verification,
    }
    split = {"train": train, "probe": probe, "heldout": heldout}
    source_manifest = json.loads((SOURCE / "manifest.json").read_text())
    manifest = {
        **source_manifest,
        "version": 341,
        "status": "real_issue_compact_corpus_frozen",
        "source_corpus_lock": (SOURCE / "CORPUS_LOCK.sha256").read_text().strip(),
        "revision": "dashboard_1823 documentation-only training hunks removed",
        "counts": {key: len(value) for key, value in split.items()},
        "split_sha256": {key: _sha(value) for key, value in split.items()},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "train_locked.jsonl").write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in train)
    )
    (OUT / "probe_locked.json").write_text(json.dumps(probe, indent=2, sort_keys=True) + "\n")
    (OUT / "heldout_locked.json").write_text(json.dumps(heldout, indent=2, sort_keys=True) + "\n")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    corpus_lock = _sha({"manifest": manifest, "splits": split})
    lock.write_text(corpus_lock + "\n")
    print(json.dumps({
        "status": manifest["status"], "corpus_lock_sha256": corpus_lock,
        "compaction": target["compact_correction"],
        "split_sha256": manifest["split_sha256"],
    }, indent=2))


if __name__ == "__main__":
    freeze()
