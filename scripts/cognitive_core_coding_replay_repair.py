"""Repair the v324 private-coding champion's collateral general regression.

v324 is immutable: it proved a large private-coding gain but failed its full gate
because ordinary controls fell 0.917 -> 0.750. This follow-up starts from the
deployed round-2 champion and its first 80 verified corrections, adds 24 disjoint
replay anchors, and uses the production collateral-retention guard. A second
general holdout below is disjoint from both anchors and gate probes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _sha  # noqa: E402
from cognitive_core_private_coding_audit import (  # noqa: E402
    HELDOUT_N, MODEL, OUT as V324, _evaluate_code, _evaluate_prior_tools,
    _load_tasks,
)
from gdpval_factory_proof import language_lora_targets  # noqa: E402
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.db import Database  # noqa: E402
from learning_core.engine import Engine  # noqa: E402


OUT = ROOT / "docs/runs/v325_cognitive_core_coding_replay_repair_20260710"
DB_PATH = OUT / "audit_repair.db"
PREREG = OUT / "preregistration.json"
RESULTS = OUT / "results.json"
SEED = 32501
REPLAY_ANCHORS = 24

# Never used by GENERAL_ANCHORS or GENERAL_RETENTION_PROBES in controller.py.
COLLATERAL_HOLDOUT = (
    ("Return exactly: GENERAL_OMEGA", "GENERAL_OMEGA"),
    ("What is 12 + 5?", "17"),
    ("Name the opposite of south in one word.", "north"),
    ("Complete 1, 3, 5 with one number.", "7"),
    ("Which is larger, 0.6 or 0.06?", "0.6"),
    ("Return JSON with key status and value ready.", '"status"'),
    ("What color results from mixing red and yellow?", "orange"),
    ("How many months are in a year?", "12"),
    ("Return exactly the lowercase word: resilient", "resilient"),
    ("What is 12 multiplied by 4?", "48"),
    ("Name the shape with three sides.", "triangle"),
    ("Which comes first alphabetically: grape or kiwi?", "grape"),
)


def _file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def prepare_phase() -> None:
    if OUT.exists():
        raise SystemExit("v325 repair directory already exists")
    v324_results = json.loads((V324 / "results.json").read_text())
    train, _, _, task_hashes = _load_tasks()
    OUT.mkdir(parents=True)
    shutil.copy2(V324 / "audit.db", DB_PATH)
    db = Database(DB_PATH, embed_dim=8)
    round3 = [row["prompt"] for row in train if row["round"] == 3]
    db.conn.execute(
        "DELETE FROM adapter_training_example WHERE input IN (%s)" %
        ",".join("?" for _ in round3), round3,
    )
    db.conn.commit()
    count = db.conn.execute("SELECT COUNT(*) c FROM adapter_training_example").fetchone()["c"]
    champion = db.conn.execute(
        "SELECT id,name,path,status FROM adapter WHERE status='champion' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    db.close()
    if count != 80 or champion is None or int(champion["id"]) != int(v324_results["champion"]["id"]):
        raise SystemExit(f"repair snapshot mismatch: examples={count}, champion={champion}")
    prereg = {
        "protocol": "private_coding_replay_repair_v1",
        "created_before_repair_training": True,
        "source_v324_results_sha256": _sha(v324_results),
        "external_packet_sha256": v324_results["external_packet_sha256"],
        "task_hashes": task_hashes,
        "copied_db_sha256_after_round3_example_removal": _file_sha(DB_PATH),
        "starting_champion": dict(champion),
        "starting_verified_corrections": count,
        "repair": {
            "replay_anchors": REPLAY_ANCHORS,
            "training_seed": SEED,
            "epochs": 3, "rank": 16, "lr": 2e-4,
            "production_retention_gate": 12,
            "external_collateral_holdout": len(COLLATERAL_HOLDOUT),
        },
        "gates": {
            "candidate_deployed": True,
            "coding_probe_mean_not_lower": True,
            "promotion_retention_has_no_regressions": True,
            "external_general_holdout_at_clean_base_minus_0.05": True,
            "private_coding_heldout_not_lower_than_v324": True,
            "prior_symbolic_tools_unchanged": True,
        },
        "claim_boundary": (
            "repair of measured collateral regression for one private coding domain; "
            "not a universal forgetting solution"
        ),
    }
    PREREG.write_text(json.dumps(prereg, indent=2) + "\n")
    print(json.dumps({"status": "prepared", "examples": count,
                      "champion": dict(champion), "db_sha256": _file_sha(DB_PATH)},
                     indent=2), flush=True)


def _settings() -> Settings:
    return Settings(
        db_path=str(DB_PATH),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          quantization="bf16", temperature=0.0, max_new_tokens=900),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(
            registry_dir=str(OUT / "adapters"), train_epochs=3, train_lr=2e-4,
            lora_r=16, replay_anchors=REPLAY_ANCHORS,
        ),
    )


def _evaluate_general(engine: Engine, label: str) -> dict[str, Any]:
    rows = []
    for prompt, expected in COLLATERAL_HOLDOUT:
        answer = engine.llm.generate("QUESTION: " + prompt, max_new_tokens=180)
        rows.append({"prompt": prompt, "expected": expected, "answer": answer,
                     "passed": expected.casefold() in answer.casefold()})
    return {"label": label, "n": len(rows),
            "accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "rows": rows}


def run_phase() -> None:
    if not PREREG.exists() or RESULTS.exists():
        raise SystemExit("prepare first; results must not already exist")
    prereg = json.loads(PREREG.read_text())
    _, _, heldout, hashes = _load_tasks()
    if hashes != prereg["task_hashes"]:
        raise SystemExit("v325 task binding mismatch")
    v324_results = json.loads((V324 / "results.json").read_text())

    engine = Engine(_settings())
    engine.controller.trainer.target_modules = language_lora_targets(
        engine.llm, include_mlp=True,
    ) or None
    engine.controller.trainer.seed = SEED
    engine.controller.trainer.max_length = 1536
    pack_id = json.loads((V324 / "state.json").read_text())["pack_id"]
    champion_path = engine.llm.active_adapter
    if not champion_path:
        raise SystemExit("repair snapshot did not restore the v324 champion")

    engine.llm.set_adapter(None)
    clean_general = _evaluate_general(engine, "collateral_clean_base")
    engine.llm.set_adapter(champion_path)
    starting_general = _evaluate_general(engine, "collateral_v324_champion")

    gate = engine.controller.train_and_gate(pack_id)
    active_path = engine.llm.active_adapter
    if active_path and str(active_path).startswith(str(OUT)):
        (Path(active_path) / ".gitignore").write_text("adapter_model.safetensors\n")
    repaired_general = _evaluate_general(engine, "collateral_after_repair_gate")
    prior = _evaluate_prior_tools(engine, pack_id, "prior_tools_after_repair")

    if gate["status"] == "deployed":
        coding_heldout = _evaluate_code(engine, heldout, "heldout_replay_repaired")
        heldout_reused = False
    else:
        coding_heldout = v324_results["final_evaluation"]
        heldout_reused = True
    engine.close()

    code_baseline = gate["baseline"]["weightsonly"]
    code_candidate = gate["candidate"]["weightsonly"]
    general_floor = clean_general["accuracy"] - 0.05
    gates = {
        "candidate_deployed": gate["status"] == "deployed",
        "coding_probe_mean_not_lower": code_candidate >= code_baseline,
        "promotion_retention_has_no_regressions": not gate["retention_guard"]["regressions"],
        "external_general_holdout_at_clean_base_minus_0_05": (
            repaired_general["accuracy"] >= general_floor
        ),
        "private_coding_heldout_not_lower_than_v324": (
            coding_heldout["exact_accuracy"] >= v324_results["final_heldout_exact"]
            and coding_heldout["mean_hidden_test_score"] >=
            v324_results["final_hidden_test_score"]
        ),
        "prior_symbolic_tools_unchanged": prior["accuracy"] == 1.0,
    }
    result = {
        "protocol": prereg["protocol"], "task_hashes": hashes,
        "gate": gate, "gate_status": gate["status"],
        "coding_probe_baseline": code_baseline,
        "coding_probe_candidate": code_candidate,
        "clean_base_collateral": clean_general,
        "v324_champion_collateral": starting_general,
        "post_repair_collateral": repaired_general,
        "coding_heldout": coding_heldout, "coding_heldout_reused": heldout_reused,
        "prior_tools": prior, "active_adapter": active_path,
        "gates": gates, "passed": all(gates.values()),
    }
    RESULTS.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "passed": result["passed"], "gate_status": gate["status"],
        "coding_probe": {"baseline": code_baseline, "candidate": code_candidate},
        "promotion_retention": {
            "baseline": gate["retention_guard"]["baseline_passed"],
            "candidate": gate["retention_guard"]["candidate_passed"],
            "regressions": len(gate["retention_guard"]["regressions"]),
        },
        "collateral_holdout": {
            "clean_base": clean_general["accuracy"],
            "v324_champion": starting_general["accuracy"],
            "after_repair": repaired_general["accuracy"],
        },
        "coding_heldout": {
            "exact": coding_heldout["exact_accuracy"],
            "mean_test_score": coding_heldout["mean_hidden_test_score"],
            "reused": heldout_reused,
        },
        "prior_tools": prior["accuracy"], "gates": gates,
    }, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("prepare", "run"), required=True)
    args = parser.parse_args()
    prepare_phase() if args.phase == "prepare" else run_phase()


if __name__ == "__main__":
    main()
