"""v333: heldout/UI audit for the saturated v332 round-1 champion.

The original three-round v332 protocol remains incomplete and untouched. This
separate extension is frozen after round 1 reached 1.0 on every promotion task,
but before the deployed candidate is evaluated on the 30-task heldout lane.
No training occurs here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _sha  # noqa: E402
from cognitive_core_private_coding_audit import _evaluate_prior_tools  # noqa: E402
from cognitive_core_private_repository_audit import (  # noqa: E402
    GENERAL_CONTROLS, HELDOUT_N, MODEL, NEGATIVE_SCOPE_PROMPTS, OUT as V332,
    _evaluate_general, _evaluate_ui, _task_hash,
)
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.db import Database  # noqa: E402
from learning_core.engine import Engine  # noqa: E402


OUT = ROOT / "docs/runs/v333_cognitive_core_repository_saturation_20260710"
DB_PATH = OUT / "audit_saturated.db"
PREREG = OUT / "preregistration.json"
RESULTS = OUT / "results.json"


def _file_sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def prepare_phase() -> None:
    if OUT.exists():
        raise SystemExit("v333 directory already exists")
    baseline = json.loads((V332 / "baseline.json").read_text())
    round1 = json.loads((V332 / "round1.json").read_text())
    state = json.loads((V332 / "state.json").read_text())
    heldout = json.loads((V332 / "heldout_locked.json").read_text())
    prereg332 = json.loads((V332 / "preregistration.json").read_text())
    if round1["gate"]["status"] != "deployed" or round1["gate"]["candidate"][
            "weightsonly"] != 1.0:
        raise SystemExit("v332 round 1 is not a saturated deployed champion")
    if [row["round"] for row in state["rounds"]] != [1]:
        raise SystemExit("v333 must freeze immediately after v332 round 1")
    if _task_hash(heldout) != prereg332["task_hashes"]["heldout"]:
        raise SystemExit("v332 heldout lock mismatch")
    OUT.mkdir(parents=True)
    shutil.copy2(V332 / "audit.db", DB_PATH)
    db = Database(DB_PATH, embed_dim=8)
    champion = db.conn.execute(
        "SELECT id,name,path,status,scope_terms_json,train_example_ids_json FROM adapter "
        "WHERE status='champion' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    adapter_count = db.conn.execute("SELECT COUNT(*) c FROM adapter").fetchone()["c"]
    example_count = db.conn.execute(
        "SELECT COUNT(*) c FROM adapter_training_example"
    ).fetchone()["c"]
    db.close()
    if champion is None or adapter_count != 1 or example_count != 20:
        raise SystemExit("unexpected v332 round-1 registry state")
    weight_path = Path(champion["path"]) / "adapter_model.safetensors"
    prereg = {
        "protocol": "repository_saturation_stop_heldout_v1",
        "created_before_candidate_heldout_evaluation": True,
        "source_v332_preregistration_sha256": _sha(prereg332),
        "source_v332_baseline_sha256": _sha(baseline),
        "source_v332_round1_sha256": _sha(round1),
        "task_hashes": prereg332["task_hashes"],
        "champion_before": dict(champion),
        "adapter_weights_sha256_before": _file_sha(weight_path),
        "saturation_reason": (
            "round-1 promotion score is 1.0 on all 18 tasks; the unchanged product gate "
            "cannot register a positive median/mean gain from later rounds"
        ),
        "no_training": True,
        "heldout_n": HELDOUT_N,
        "gates": {
            "same_champion_and_weight_hash": True,
            "heldout_exact_gain_at_least_0.20": True,
            "heldout_exact_at_least_0.30": True,
            "mean_hidden_test_gain_at_least_0.20": True,
            "general_loss_at_most_0.05": True,
            "general_adapter_activations_zero": True,
            "all_repository_prompts_activate_specialist": True,
            "unrelated_scope_false_activations_zero": True,
            "prior_symbolic_tools_unchanged": True,
        },
        "claim_boundary": (
            "transfer from 20 length-2 repository corrections to disjoint length-4/5 "
            "two-file feature tasks in one fictional repository; v332 three-round protocol "
            "is not claimed complete"
        ),
    }
    PREREG.write_text(json.dumps(prereg, indent=2) + "\n")
    print(json.dumps({"status": "prepared", "champion": dict(champion),
                      "weight_sha256": prereg["adapter_weights_sha256_before"],
                      "heldout_hash": prereg["task_hashes"]["heldout"]},
                     indent=2), flush=True)


def _settings() -> Settings:
    return Settings(
        db_path=str(DB_PATH),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          quantization="bf16", temperature=0.0, max_new_tokens=700),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(OUT / "unused_adapters")),
    )


def run_phase() -> None:
    if not PREREG.exists() or RESULTS.exists():
        raise SystemExit("prepare first; results must not exist")
    prereg = json.loads(PREREG.read_text())
    baseline = json.loads((V332 / "baseline.json").read_text())
    round1 = json.loads((V332 / "round1.json").read_text())
    state = json.loads((V332 / "state.json").read_text())
    heldout = json.loads((V332 / "heldout_locked.json").read_text())
    if _task_hash(heldout) != prereg["task_hashes"]["heldout"]:
        raise SystemExit("v333 heldout task mismatch")
    engine = Engine(_settings())
    pack_id = state["pack_id"]
    champion = engine.db.conn.execute(
        "SELECT id,name,path,status,scope_terms_json,train_example_ids_json FROM adapter "
        "WHERE status='champion' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    champion_after = dict(champion)
    champion_after["scope_terms"] = json.loads(
        champion_after.pop("scope_terms_json") or "[]"
    )
    weight_path = Path(champion_after["path"]) / "adapter_model.safetensors"
    weight_hash_after = _file_sha(weight_path)
    final = _evaluate_ui(engine, pack_id, heldout, "saturated_repository_heldout_ui")
    general = _evaluate_general(engine, pack_id, "saturated_repository_general_ui")
    negatives = [{"prompt": prompt,
                  "selected_adapter": engine._pack_adapter_for_question(pack_id, prompt)}
                 for prompt in NEGATIVE_SCOPE_PROMPTS]
    prior = _evaluate_prior_tools(engine, pack_id, "saturated_repository_prior_tools")
    adapter_count = engine.db.conn.execute("SELECT COUNT(*) c FROM adapter").fetchone()["c"]
    example_count = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM adapter_training_example"
    ).fetchone()["c"]
    engine.close()

    base_exact = baseline["heldout"]["exact_accuracy"]
    base_score = baseline["heldout"]["mean_hidden_test_score"]
    exact_gain = round(final["exact_accuracy"] - base_exact, 3)
    score_gain = round(final["mean_hidden_test_score"] - base_score, 3)
    general_loss = round(baseline["general"]["accuracy"] - general["accuracy"], 3)
    false_activations = sum(row["selected_adapter"] is not None for row in negatives)
    gates = {
        "same_champion_and_weight_hash": (
            champion_after["id"] == prereg["champion_before"]["id"]
            and champion_after["path"] == prereg["champion_before"]["path"]
            and weight_hash_after == prereg["adapter_weights_sha256_before"]
            and adapter_count == 1 and example_count == 20
        ),
        "heldout_exact_gain_at_least_0_20": exact_gain >= 0.20,
        "heldout_exact_at_least_0_30": final["exact_accuracy"] >= 0.30,
        "mean_hidden_test_gain_at_least_0_20": score_gain >= 0.20,
        "general_loss_at_most_0_05": general_loss <= 0.05,
        "general_adapter_activations_zero": general["adapter_activations"] == 0,
        "all_repository_prompts_activate_specialist": (
            final["adapter_activations"] == len(heldout)
        ),
        "unrelated_scope_false_activations_zero": false_activations == 0,
        "prior_symbolic_tools_unchanged": (
            prior["accuracy"] == baseline["prior_tools"]["accuracy"] == 1.0
        ),
    }
    result = {
        "protocol": prereg["protocol"], "task_hashes": prereg["task_hashes"],
        "round1_probe_baseline": round1["gate"]["baseline"]["weightsonly"],
        "round1_probe_candidate": round1["gate"]["candidate"]["weightsonly"],
        "round1_elapsed_minutes": round1["elapsed_minutes"],
        "champion_before": prereg["champion_before"], "champion_after": champion_after,
        "adapter_weights_sha256_before": prereg["adapter_weights_sha256_before"],
        "adapter_weights_sha256_after": weight_hash_after,
        "baseline_heldout_exact": base_exact,
        "final_heldout_exact": final["exact_accuracy"], "heldout_exact_gain": exact_gain,
        "baseline_hidden_test_score": base_score,
        "final_hidden_test_score": final["mean_hidden_test_score"],
        "hidden_test_score_gain": score_gain,
        "baseline_general": baseline["general"]["accuracy"],
        "final_general": general["accuracy"], "general_loss": general_loss,
        "final_evaluation": final, "general_final": general,
        "negative_scope": negatives, "false_activations": false_activations,
        "prior_tools_final": prior, "gates": gates, "passed": all(gates.values()),
        "claim_boundary": prereg["claim_boundary"],
    }
    RESULTS.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "passed", "round1_probe_baseline", "round1_probe_candidate",
        "round1_elapsed_minutes", "baseline_heldout_exact", "final_heldout_exact",
        "heldout_exact_gain", "baseline_hidden_test_score", "final_hidden_test_score",
        "hidden_test_score_gain", "baseline_general", "final_general", "general_loss",
        "false_activations", "gates",
    )}, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("prepare", "run"), required=True)
    args = parser.parse_args()
    prepare_phase() if args.phase == "prepare" else run_phase()


if __name__ == "__main__":
    main()
