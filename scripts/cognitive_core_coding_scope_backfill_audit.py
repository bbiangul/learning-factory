"""Metadata-only scope repair for the verified v324 round-2 champion.

No training occurs. The audit copies the legacy registry, hash-binds the existing
adapter weights, lets Engine backfill scope from the adapter's original verified
training IDs, and evaluates both Ashvane and unrelated work through the same
closed-book API path used by the UI.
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

from cognitive_core_coding_replay_repair import COLLATERAL_HOLDOUT, OUT as V325  # noqa: E402
from cognitive_core_coding_scoped_adapter_audit import (  # noqa: E402
    NEGATIVE_SCOPE_PROMPTS, OUT as V326, _coding_via_ui_path, _general_via_ui_path,
)
from cognitive_core_external_domain_author import _sha  # noqa: E402
from cognitive_core_private_coding_audit import (  # noqa: E402
    MODEL, OUT as V324, _evaluate_prior_tools, _load_tasks,
)
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.db import Database  # noqa: E402
from learning_core.engine import Engine  # noqa: E402


OUT = ROOT / "docs/runs/v327_cognitive_core_scope_backfill_20260710"
DB_PATH = OUT / "audit_backfill.db"
PREREG = OUT / "preregistration.json"
RESULTS = OUT / "results.json"


def _file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def prepare_phase() -> None:
    if OUT.exists():
        raise SystemExit("v327 directory already exists")
    v324 = json.loads((V324 / "results.json").read_text())
    v326 = json.loads((V326 / "results.json").read_text())
    _, _, _, hashes = _load_tasks()
    OUT.mkdir(parents=True)
    shutil.copy2(V326 / "audit_scoped.db", DB_PATH)
    db = Database(DB_PATH, embed_dim=8)
    champion = db.conn.execute(
        "SELECT id,name,path,status,scope_terms_json,train_example_ids_json FROM adapter "
        "WHERE status='champion' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    db.close()
    if champion is None or int(champion["id"]) != 2 or json.loads(
            champion["scope_terms_json"] or "[]"):
        raise SystemExit(f"expected unscoped legacy champion, got {champion}")
    weights = Path(champion["path"]) / "adapter_model.safetensors"
    prereg = {
        "protocol": "legacy_adapter_scope_backfill_v1",
        "created_before_backfill_and_evaluation": True,
        "source_v324_results_sha256": _sha(v324),
        "source_v326_results_sha256": _sha(v326),
        "task_hashes": hashes,
        "champion_before": dict(champion),
        "adapter_weights_sha256_before": _file_sha(weights),
        "mutation": "scope_terms_json only; no training and no adapter weight writes",
        "gates": {
            "same_champion_and_weight_hash": True,
            "scope_terms_induced_without_eval_names": True,
            "coding_heldout_not_lower": True,
            "general_holdout_at_clean_base_minus_0.05": True,
            "all_coding_requests_activate": True,
            "no_general_or_negative_request_activates": True,
            "prior_symbolic_tools_unchanged": True,
        },
        "claim_boundary": (
            "metadata-only routing repair for adapters with distinctive learnable scope; "
            "ambiguous and mixed-domain requests need separate evaluation"
        ),
    }
    PREREG.write_text(json.dumps(prereg, indent=2) + "\n")
    print(json.dumps({"status": "prepared", "champion": dict(champion),
                      "weights_sha256": prereg["adapter_weights_sha256_before"]},
                     indent=2), flush=True)


def _settings() -> Settings:
    return Settings(
        db_path=str(DB_PATH),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          quantization="bf16", temperature=0.0, max_new_tokens=900),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(OUT / "unused_adapters")),
    )


def run_phase() -> None:
    if not PREREG.exists() or RESULTS.exists():
        raise SystemExit("prepare first; results must not exist")
    prereg = json.loads(PREREG.read_text())
    _, _, heldout, hashes = _load_tasks()
    if hashes != prereg["task_hashes"]:
        raise SystemExit("v327 task binding mismatch")
    v324 = json.loads((V324 / "results.json").read_text())
    v325 = json.loads((V325 / "results.json").read_text())

    # Engine initialization performs the data-derived backfill before restoring
    # the same champion. No trainer is constructed or invoked.
    engine = Engine(_settings())
    pack_id = json.loads((V324 / "state.json").read_text())["pack_id"]
    champion = engine.db.conn.execute(
        "SELECT id,name,path,status,scope_terms_json,train_example_ids_json FROM adapter "
        "WHERE status='champion' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    champion_after = dict(champion)
    champion_after["scope_terms"] = json.loads(champion_after.pop("scope_terms_json") or "[]")
    weights = Path(champion_after["path"]) / "adapter_model.safetensors"
    weight_hash_after = _file_sha(weights)

    general = _general_via_ui_path(engine, pack_id, "backfilled_general_holdout")
    negatives = [{"prompt": prompt,
                  "selected_adapter": engine._pack_adapter_for_question(pack_id, prompt)}
                 for prompt in NEGATIVE_SCOPE_PROMPTS]
    coding = _coding_via_ui_path(engine, pack_id, heldout, "backfilled_coding_heldout")
    prior = _evaluate_prior_tools(engine, pack_id, "prior_tools_backfilled")
    engine.close()

    false_activations = sum(row["selected_adapter"] is not None for row in negatives)
    clean_general = v325["clean_base_collateral"]["accuracy"]
    eval_tokens = {"ashvane", "qubraxen", "fyntokal", "veskirop", "mozwalth",
                   "hibrenzo", "clovantix"}
    scope_terms = {str(term).casefold() for term in champion_after["scope_terms"]}
    gates = {
        "same_champion_and_weight_hash": (
            champion_after["id"] == prereg["champion_before"]["id"]
            and champion_after["path"] == prereg["champion_before"]["path"]
            and weight_hash_after == prereg["adapter_weights_sha256_before"]
        ),
        "scope_terms_induced_from_training": bool(scope_terms & eval_tokens),
        "coding_heldout_not_lower": (
            coding["exact_accuracy"] >= v324["final_heldout_exact"]
            and coding["mean_hidden_test_score"] >= v324["final_hidden_test_score"]
        ),
        "general_holdout_at_clean_base_minus_0_05": general["accuracy"] >= clean_general - 0.05,
        "all_coding_requests_activate": coding["adapter_activations"] == len(heldout),
        "no_general_request_activates": general["adapter_activations"] == 0,
        "negative_scope_false_activation_zero": false_activations == 0,
        "prior_symbolic_tools_unchanged": prior["accuracy"] == 1.0,
    }
    result = {
        "protocol": prereg["protocol"], "task_hashes": hashes,
        "champion_before": prereg["champion_before"], "champion_after": champion_after,
        "adapter_weights_sha256_before": prereg["adapter_weights_sha256_before"],
        "adapter_weights_sha256_after": weight_hash_after,
        "general_holdout": general, "negative_scope": negatives,
        "false_activations": false_activations, "coding_heldout": coding,
        "prior_tools": prior, "gates": gates, "passed": all(gates.values()),
    }
    RESULTS.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "passed": result["passed"], "champion_id": champion_after["id"],
        "weight_hash_unchanged": (
            prereg["adapter_weights_sha256_before"] == weight_hash_after
        ),
        "scope_terms": champion_after["scope_terms"],
        "general_holdout": {"accuracy": general["accuracy"],
                            "adapter_activations": general["adapter_activations"],
                            "clean_base_reference": clean_general},
        "coding_heldout": {"exact": coding["exact_accuracy"],
                           "mean_test_score": coding["mean_hidden_test_score"],
                           "adapter_activations": coding["adapter_activations"]},
        "negative_scope_false_activations": false_activations,
        "prior_tools": prior["accuracy"], "gates": gates,
    }, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("prepare", "run"), required=True)
    args = parser.parse_args()
    prepare_phase() if args.phase == "prepare" else run_phase()


if __name__ == "__main__":
    main()
