"""v342 resource-feasible revision of the real-issue multi-seed audit.

v340 reached training but OOMed before epoch 1. v341 removed only three
documentation hunks from one verified correction. This wrapper locks that corpus
and the previously demonstrated 1,792-token training envelope. Probe, heldout,
seeds, generation, promotion, and aggregate success gates are unchanged.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import cognitive_core_real_issue_multiseed_audit as audit
from learning_core.learning.controller import SelfImprovementController


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/runs/v342_real_issue_multiseed_20260711"
CORPUS = ROOT / "docs/runs/v341_real_issue_compact_corpus_20260711"
SOURCE_BASELINE = ROOT / "docs/runs/v339_real_issue_multiseed_20260711/baseline.json"
TRAIN_MAX_LENGTH = 1792


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bind_paths() -> None:
    audit.CORPUS = CORPUS
    audit.TRAIN_MAX_LENGTH = TRAIN_MAX_LENGTH
    audit.OUT = OUT
    audit.PREREG = OUT / "preregistration.json"
    audit.EXECUTION = OUT / "execution_manifest.json"
    audit.STATE = OUT / "state.json"
    audit.BASELINE_DB = OUT / "baseline.db"


def prepare() -> None:
    _bind_paths()
    audit.prepare_phase()
    if not SOURCE_BASELINE.exists():
        raise SystemExit("the completed frozen v339 baseline is required")
    # Probe and heldout hashes are unchanged by v341's training-only compaction.
    source_manifest = json.loads(
        (ROOT / "docs/runs/v338_real_issue_corpus_20260711/manifest.json").read_text()
    )
    compact_manifest = json.loads((CORPUS / "manifest.json").read_text())
    for lane in ("probe", "heldout"):
        if source_manifest["split_sha256"][lane] != compact_manifest["split_sha256"][lane]:
            raise SystemExit(f"v341 changed the baseline-visible {lane} lane")
    shutil.copy2(SOURCE_BASELINE, OUT / "baseline.json")
    prereg = json.loads(audit.PREREG.read_text())
    prereg.update({
        "protocol": "real_public_repository_issue_multiseed_v3",
        "created_before_local_baseline": False,
        "created_before_training": True,
        "supersedes": "v340 MPS OOM before epoch 1",
        "baseline_reused_from": str(SOURCE_BASELINE),
        "baseline_sha256": _sha(SOURCE_BASELINE),
        "resource_revision": {
            "training_max_length": TRAIN_MAX_LENGTH,
            "compact_corpus_lock": (CORPUS / "CORPUS_LOCK.sha256").read_text().strip(),
            "probe_and_heldout_unchanged": True,
            "seeds_generation_and_gates_unchanged": True,
        },
    })
    audit.PREREG.write_text(json.dumps(prereg, indent=2, sort_keys=True) + "\n")
    execution = json.loads(audit.EXECUTION.read_text())
    execution.update({
        "created_before_baseline": False,
        "wrapper_sha256": _sha(Path(__file__)),
        "compaction_script_sha256": _sha(
            ROOT / "scripts/cognitive_core_real_issue_compact_corpus_v341.py"),
        "preregistration_sha256": _sha(audit.PREREG),
        "baseline_sha256": _sha(OUT / "baseline.json"),
        "revision": "verified training-only compaction plus 1792-token hardware envelope",
    })
    audit.EXECUTION.write_text(json.dumps(execution, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "v342_frozen", "preregistration": prereg,
                      "execution": execution}, indent=2))


def _assert_wrapper_frozen() -> None:
    _bind_paths()
    if not audit.EXECUTION.exists():
        raise SystemExit("run v342 --phase prepare first")
    execution = json.loads(audit.EXECUTION.read_text())
    if execution.get("wrapper_sha256") != _sha(Path(__file__)):
        raise SystemExit("v342 wrapper changed after freeze")
    if execution.get("compaction_script_sha256") != _sha(
            ROOT / "scripts/cognitive_core_real_issue_compact_corpus_v341.py"):
        raise SystemExit("v341 compaction script changed after v342 freeze")


def seed(seed_value: int) -> None:
    _assert_wrapper_frozen()
    original = SelfImprovementController.stage_bridge_examples

    def structured_count(self, *args, **kwargs):
        result = original(self, *args, **kwargs)
        return int(result["staged"]) if isinstance(result, dict) else int(result)

    SelfImprovementController.stage_bridge_examples = structured_count
    try:
        audit.seed_phase(seed_value)
    finally:
        SelfImprovementController.stage_bridge_examples = original


def final() -> None:
    _assert_wrapper_frozen()
    audit.final_phase()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True, choices=("prepare", "seed", "final"))
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    elif args.phase == "seed":
        if args.seed is None:
            raise SystemExit("--seed is required for --phase seed")
        seed(args.seed)
    else:
        final()


if __name__ == "__main__":
    main()
