"""v340 compatibility revision of the frozen v339 real-issue audit.

No scientific setting changes. v339 stopped before training because its runner
expected the legacy integer staging return. This wrapper hash-locks the current
structured staging result while reusing the already-frozen v339 clean baseline.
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
OUT = ROOT / "docs/runs/v340_real_issue_multiseed_20260711"
SOURCE_OUT = ROOT / "docs/runs/v339_real_issue_multiseed_20260711"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bind_paths() -> None:
    audit.OUT = OUT
    audit.PREREG = OUT / "preregistration.json"
    audit.EXECUTION = OUT / "execution_manifest.json"
    audit.STATE = OUT / "state.json"
    audit.BASELINE_DB = OUT / "baseline.db"


def prepare() -> None:
    _bind_paths()
    audit.prepare_phase()
    source_baseline = SOURCE_OUT / "baseline.json"
    if not source_baseline.exists():
        raise SystemExit("the completed frozen v339 baseline is required")
    shutil.copy2(source_baseline, OUT / "baseline.json")
    prereg = json.loads(audit.PREREG.read_text())
    prereg.update({
        "protocol": "real_public_repository_issue_multiseed_v2",
        "created_before_local_baseline": False,
        "created_before_training": True,
        "supersedes": "v339 runner staging-return mismatch",
        "scientific_settings_changed_from_v339": False,
        "baseline_reused_from": str(source_baseline),
        "baseline_sha256": _sha(source_baseline),
    })
    audit.PREREG.write_text(json.dumps(prereg, indent=2, sort_keys=True) + "\n")
    execution = json.loads(audit.EXECUTION.read_text())
    execution.update({
        "wrapper_sha256": _sha(Path(__file__)),
        "preregistration_sha256": _sha(audit.PREREG),
        "baseline_sha256": _sha(OUT / "baseline.json"),
        "revision": "structured staging result compatibility only",
    })
    audit.EXECUTION.write_text(json.dumps(execution, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "v340_frozen", "preregistration": prereg,
                      "execution": execution}, indent=2))


def _assert_wrapper_frozen() -> None:
    _bind_paths()
    if not audit.EXECUTION.exists():
        raise SystemExit("run v340 --phase prepare first")
    execution = json.loads(audit.EXECUTION.read_text())
    if execution.get("wrapper_sha256") != _sha(Path(__file__)):
        raise SystemExit("v340 compatibility wrapper changed after freeze")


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
