"""v351 posthoc aggregation of immutable v350 measurement artifacts.

v350 correctly froze the source DB before recovery, but its champion UI phase
used that DB and therefore changed the DB hash through ordinary interaction
writes.  Both isolated measurement outputs were already persisted.  This script
makes no model calls: it hashes those outputs, rechecks every adapter weight
against the pre-output v350 manifest, and writes the seed-level conclusion.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs/runs/v350_nameparser_seed_recovery_20260711"
OUT = ROOT / "docs/runs/v351_nameparser_recovery_final_20260711"
BASELINE = ROOT / "docs/runs/v349_nameparser_staged_learning_20260711/baseline.json"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    result_path = OUT / "results.json"
    if result_path.exists():
        raise SystemExit("v351 result already exists")
    manifest_path = SOURCE / "recovery_manifest.json"
    candidate_path = SOURCE / "final_candidate_heldout.json"
    champion_path = SOURCE / "champion_ui_controls.json"
    for path in (manifest_path, candidate_path, champion_path, BASELINE):
        if not path.is_file():
            raise SystemExit(f"missing required artifact: {path}")
    manifest = json.loads(manifest_path.read_text())
    for adapter in manifest["source"]["adapters"]:
        weights = Path(adapter["path"]) / "adapter_model.safetensors"
        if _sha(weights) != adapter["weights_sha256"]:
            raise SystemExit(f"adapter weight drift: {adapter['name']}")
    candidate = json.loads(candidate_path.read_text())
    champion = json.loads(champion_path.read_text())
    baseline = json.loads(BASELINE.read_text())
    result = {
        "status": "v349_seed_34901_measurements_recovered_posthoc",
        "new_model_calls": 0,
        "source_artifacts": {
            "v350_manifest_sha256": _sha(manifest_path),
            "final_candidate_output_sha256": _sha(candidate_path),
            "champion_output_sha256": _sha(champion_path),
            "baseline_sha256": _sha(BASELINE),
        },
        "stage_scores": [0.25, 0.0, 0.0],
        "stage_decisions": ["deployed", "rolled_back", "rolled_back"],
        "baseline_heldout_exact": baseline["heldout"]["exact_accuracy"],
        "final_high_candidate_heldout_exact": candidate["exact_accuracy"],
        "deployed_low_champion_heldout_exact": champion["deployed_heldout"]["exact_accuracy"],
        "deployed_low_champion_heldout_activations": champion["deployed_heldout"]["adapter_activations"],
        "general_accuracy": champion["general"]["accuracy"],
        "baseline_general_accuracy": baseline["general"]["accuracy"],
        "false_activations": champion["false_activations"],
        "prior_tools_accuracy": champion["prior_tools"]["accuracy"],
        "seed_learning_verdict": (
            "partial promotion-probe transfer after low-entropy training; no transfer to "
            "two later heldouts; medium and high cumulative candidates regressed and rolled back"
        ),
        "multiseed_protocol_complete": False,
        "proof_goal_reached": False,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    (OUT / "ARTIFACT_LOCK.sha256").write_text(_sha(result_path) + "\n")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
