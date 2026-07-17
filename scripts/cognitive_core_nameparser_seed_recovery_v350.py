"""v350 process-isolated recovery for the completed v349 seed-34901 weights.

The v349 process survived all three training/gate stages, then was terminated
during post-training UI evaluation after accumulated MPS memory drove swap near
its limit.  The DB and all three immutable adapter artifacts survived.  This
wrapper freezes their hashes, then evaluates the final rolled-back candidate
and deployed low-stage champion in separate fresh processes.  It never trains,
changes stage decisions, or substitutes weights.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import cognitive_core_nameparser_staged_audit_v349 as audit  # noqa: E402
from cognitive_core_private_coding_audit import _evaluate_prior_tools  # noqa: E402
from learning_core.learning.docker_patch_eval import EVAL_ROOT_ENV  # noqa: E402


OUT = ROOT / "docs/runs/v350_nameparser_seed_recovery_20260711"
SOURCE = audit.OUT
SEED = 34901
SEED_DIR = SOURCE / f"seed_{SEED}"
DB_PATH = SEED_DIR / "audit.db"
ADAPTER_DIR = SEED_DIR / "adapters"
PREPARED = OUT / "recovery_manifest.json"
FINAL_CANDIDATE = OUT / "final_candidate_heldout.json"
CHAMPION = OUT / "champion_ui_controls.json"


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rows(command: str) -> list[dict[str, Any]]:
    raw = subprocess.run(
        ["sqlite3", "-json", str(DB_PATH), command], capture_output=True,
        text=True, timeout=30, check=True,
    ).stdout
    return json.loads(raw or "[]")


def _source_state() -> dict[str, Any]:
    adapters = _rows(
        "SELECT id,name,status,path,score_wholesystem,score_weightsonly,scope_terms_json "
        "FROM adapter ORDER BY id"
    )
    if [(row["status"], row["score_weightsonly"]) for row in adapters] != [
        ("champion", 0.25), ("rolled_back", 0.0), ("rolled_back", 0.0),
    ]:
        raise SystemExit("unexpected recovered stage decisions")
    artifacts = []
    for row in adapters:
        path = Path(row["path"])
        weights = path / "adapter_model.safetensors"
        if not weights.is_file():
            raise SystemExit(f"missing recovered adapter weights: {weights}")
        artifacts.append({
            "adapter_id": row["id"], "name": row["name"], "status": row["status"],
            "path": str(path), "weights_sha256": _file_sha(weights),
            "score_wholesystem": row["score_wholesystem"],
            "score_weightsonly": row["score_weightsonly"],
            "scope_terms_json": row["scope_terms_json"],
        })
    return {
        "source_execution_sha256": _file_sha(audit.EXECUTION),
        "source_preregistration_sha256": _file_sha(audit.PREREG),
        "source_db_sha256": _file_sha(DB_PATH), "adapters": artifacts,
    }


def prepare() -> None:
    if PREPARED.exists():
        raise SystemExit("v350 recovery is already frozen")
    audit._assert_frozen()
    if (SEED_DIR / "result.json").exists():
        raise SystemExit("source seed unexpectedly completed; recovery is unnecessary")
    # Persist any surviving WAL pages before locking the DB artifact.
    subprocess.run(
        ["sqlite3", str(DB_PATH), "PRAGMA wal_checkpoint(TRUNCATE);"],
        capture_output=True, text=True, timeout=30, check=True,
    )
    source = _source_state()
    manifest = {
        "protocol": "process_isolated_post_training_recovery_v1",
        "created_before_recovery_outputs": True,
        "seed": SEED,
        "training_reused": True, "training_steps_added": 0,
        "stage_decisions_reused": True,
        "phases": [
            "final rolled-back high candidate on two heldouts in a fresh process",
            "deployed low champion through UI, general, scope, and prior-tool controls in another fresh process",
        ],
        "source": source,
        "recovery_script_sha256": _file_sha(Path(__file__)),
        "evaluator_sha256": _file_sha(ROOT / "src/learning_core/learning/docker_edit_eval.py"),
        "claim_boundary": "post-training measurement recovery only; no new learning claim",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    PREPARED.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2), flush=True)


def _assert_recovery_frozen() -> tuple[list[dict], list[dict], list[dict]]:
    if not PREPARED.exists():
        raise SystemExit("run --phase prepare first")
    manifest = json.loads(PREPARED.read_text())
    if manifest["recovery_script_sha256"] != _file_sha(Path(__file__)):
        raise SystemExit("recovery script changed after freeze")
    if manifest["evaluator_sha256"] != _file_sha(
            ROOT / "src/learning_core/learning/docker_edit_eval.py"):
        raise SystemExit("structured evaluator changed after freeze")
    current = _source_state()
    for key in ("source_execution_sha256", "source_preregistration_sha256",
                "source_db_sha256", "adapters"):
        if current[key] != manifest["source"][key]:
            raise SystemExit(f"recovered artifact drift: {key}")
    return audit._load_corpus()[:3]


def final_candidate() -> None:
    if FINAL_CANDIDATE.exists():
        raise SystemExit("final candidate recovery output already exists")
    _, _, heldout = _assert_recovery_frozen()
    os.environ[EVAL_ROOT_ENV] = str(audit.FIXTURE_ROOT)
    engine = audit._make_engine(DB_PATH, ADAPTER_DIR, SEED)
    path = json.loads(PREPARED.read_text())["source"]["adapters"][2]["path"]
    engine.llm.set_adapter(path)
    result = audit._evaluate_direct(
        engine, heldout, "v350_final_high_candidate_heldout",
    )
    FINAL_CANDIDATE.write_text(json.dumps(result, indent=2) + "\n")
    engine.close()
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))


def champion() -> None:
    if CHAMPION.exists():
        raise SystemExit("champion recovery output already exists")
    _, _, heldout = _assert_recovery_frozen()
    os.environ[EVAL_ROOT_ENV] = str(audit.FIXTURE_ROOT)
    engine = audit._make_engine(DB_PATH, ADAPTER_DIR, SEED)
    pack_id = 1
    engine.llm.set_adapter(None)
    deployed = audit._evaluate_ui(engine, pack_id, heldout, "v350_low_champion_ui")
    general = audit._evaluate_general(engine, pack_id, "v350_low_champion_general")
    negatives = [{
        "prompt": prompt,
        "selected_adapter": engine._pack_adapter_for_question(pack_id, prompt),
    } for prompt in audit.NEGATIVE_SCOPE_PROMPTS]
    prior = _evaluate_prior_tools(engine, pack_id, "v350_low_champion_prior_tools")
    result = {
        "deployed_heldout": deployed, "general": general,
        "negative_scope": negatives,
        "false_activations": sum(row["selected_adapter"] is not None for row in negatives),
        "prior_tools": prior,
    }
    CHAMPION.write_text(json.dumps(result, indent=2) + "\n")
    engine.close()
    print(json.dumps({
        "deployed_heldout": {k: v for k, v in deployed.items() if k != "rows"},
        "general": {k: v for k, v in general.items() if k != "rows"},
        "false_activations": result["false_activations"],
        "prior_tools": {k: v for k, v in prior.items() if k != "rows"},
    }, indent=2))


def final() -> None:
    _assert_recovery_frozen()
    if not FINAL_CANDIDATE.exists() or not CHAMPION.exists():
        raise SystemExit("run both isolated recovery evaluations first")
    baseline = json.loads((SOURCE / "baseline.json").read_text())
    candidate = json.loads(FINAL_CANDIDATE.read_text())
    champion_result = json.loads(CHAMPION.read_text())
    final_result = {
        "status": "v349_seed_34901_post_training_recovered",
        "stage_scores": [0.25, 0.0, 0.0],
        "stage_decisions": ["deployed", "rolled_back", "rolled_back"],
        "baseline_heldout_exact": baseline["heldout"]["exact_accuracy"],
        "final_high_candidate_heldout_exact": candidate["exact_accuracy"],
        "deployed_low_champion_heldout_exact": champion_result["deployed_heldout"]["exact_accuracy"],
        "deployed_low_champion_heldout_activations": champion_result["deployed_heldout"]["adapter_activations"],
        "general_accuracy": champion_result["general"]["accuracy"],
        "baseline_general_accuracy": baseline["general"]["accuracy"],
        "false_activations": champion_result["false_activations"],
        "prior_tools_accuracy": champion_result["prior_tools"]["accuracy"],
        "training_steps_added_by_recovery": 0,
        "multiseed_protocol_complete": False,
    }
    (OUT / "results.json").write_text(json.dumps(final_result, indent=2) + "\n")
    print(json.dumps(final_result, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True,
                        choices=("prepare", "final-candidate", "champion", "final"))
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    elif args.phase == "final-candidate":
        final_candidate()
    elif args.phase == "champion":
        champion()
    else:
        final()


if __name__ == "__main__":
    main()
