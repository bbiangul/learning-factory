"""v339 real public-repository issue learning, three-seed audit.

Phases are deliberately separated so corpus/protocol/generation settings are
locked before the first local-model answer. Each seed starts with a fresh DB and
adapter registry, learns the same five chronological corrections, and is gated
on three later issues. Four still-later issues remain untouched until per-seed
final evaluation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_private_coding_audit import (  # noqa: E402
    MODEL, _ensure_prior_tools, _evaluate_prior_tools,
)
from cognitive_core_private_repository_audit import GENERAL_CONTROLS  # noqa: E402
from gdpval_factory_proof import language_lora_targets  # noqa: E402
from learning_core.config import (  # noqa: E402
    AdapterConfig, EmbeddingConfig, GraderConfig, ModelConfig, Settings,
)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV, fixture_tree_sha256, run_docker_patch_tests,
)


CORPUS = ROOT / "docs/runs/v338_real_issue_corpus_20260711"
FIXTURE_ROOT = Path("/tmp/learning-core-v338-fixtures")
OUT = ROOT / "docs/runs/v339_real_issue_multiseed_20260711"
PREREG = OUT / "preregistration.json"
EXECUTION = OUT / "execution_manifest.json"
STATE = OUT / "state.json"
BASELINE_DB = OUT / "baseline.db"
SEEDS = (33901, 33902, 33903)
MAX_NEW_TOKENS = 2048
TRAIN_MAX_LENGTH = 2560

NEGATIVE_SCOPE_PROMPTS = (
    "Fix an unrelated Python CLI that mishandles a missing configuration file.",
    "Review a generic JavaScript caching bug without changing its public API.",
    "Write a SQL migration for an inventory application.",
    "What is 17 plus 8?",
    "Explain why database transactions are useful.",
    "Implement a parser in a repository not included in this workspace.",
)


def _sha(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_corpus() -> tuple[list[dict], list[dict], list[dict], dict]:
    train = [json.loads(line) for line in (CORPUS / "train_locked.jsonl").read_text().splitlines()
             if line.strip()]
    probe = json.loads((CORPUS / "probe_locked.json").read_text())
    heldout = json.loads((CORPUS / "heldout_locked.json").read_text())
    manifest = json.loads((CORPUS / "manifest.json").read_text())
    splits = {"train": train, "probe": probe, "heldout": heldout}
    actual_lock = _sha({"manifest": manifest, "splits": splits})
    expected_lock = (CORPUS / "CORPUS_LOCK.sha256").read_text().strip()
    if actual_lock != expected_lock:
        raise SystemExit("v338 corpus lock violation")
    if manifest["counts"] != {"train": 5, "probe": 3, "heldout": 4}:
        raise SystemExit("unexpected v338 corpus counts")
    return train, probe, heldout, manifest


def _verify_runtime_contracts(rows: list[dict]) -> None:
    os.environ[EVAL_ROOT_ENV] = str(FIXTURE_ROOT)
    if not FIXTURE_ROOT.is_dir():
        raise SystemExit("rebuild v338 fixtures before running v339")
    images = {}
    for row in rows:
        contract = row["docker_patch_tests"]
        fixture = FIXTURE_ROOT / contract["fixture_relpath"]
        if fixture_tree_sha256(fixture) != contract["fixture_sha256"]:
            raise SystemExit(f"fixture drift: {row['id']}")
        images[contract["image"]] = contract["image_id"]
    for image, expected in images.items():
        result = subprocess.run(
            ["docker", "image", "inspect", image, "--format", "{{.Id}}"],
            capture_output=True, text=True, timeout=15,
        )
        if result.returncode or result.stdout.strip() != expected:
            raise SystemExit(f"locked Docker image is unavailable or drifted: {image}")


def _settings(db_path: Path, adapter_dir: Path) -> Settings:
    return Settings(
        db_path=str(db_path),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          quantization="bf16", temperature=0.0,
                          max_new_tokens=MAX_NEW_TOKENS),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(
            registry_dir=str(adapter_dir), train_epochs=3, train_lr=2e-4,
            lora_r=16, replay_anchors=0, completion_only_loss=True,
        ),
    )


def _make_engine(db_path: Path, adapter_dir: Path, seed: int) -> Engine:
    engine = Engine(_settings(db_path, adapter_dir))
    engine.controller.trainer.target_modules = language_lora_targets(
        engine.llm, include_mlp=True,
    ) or None
    engine.controller.trainer.seed = seed
    engine.controller.trainer.max_length = TRAIN_MAX_LENGTH
    return engine


def _evaluate_direct(engine: Engine, tasks: list[dict], label: str) -> dict[str, Any]:
    rows = []
    for index, task in enumerate(tasks):
        started = time.time()
        completion = engine.llm.generate(
            "QUESTION: " + task["prompt"], max_new_tokens=MAX_NEW_TOKENS,
        )
        tested = run_docker_patch_tests(completion, **task["docker_patch_tests"])
        score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
        rows.append({
            "id": task["id"], "repository": task["repository"],
            "passed": tested["passed"], "score": round(score, 3),
            "test_result": tested, "completion": completion[:64_000],
            "completion_sha256": hashlib.sha256(completion.encode()).hexdigest(),
            "completion_truncated": len(completion) > 64_000,
            "latency_s": round(time.time() - started, 2),
        })
        print(f"[{label}] {index + 1}/{len(tasks)} {task['id']}: "
              f"{'PASS' if tested['passed'] else 'FAIL'} ({score:.3f})", flush=True)
    return {
        "label": label, "n": len(rows),
        "exact_accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
        "mean_hidden_test_score": round(sum(row["score"] for row in rows) / len(rows), 3),
        "rows": rows,
    }


def _evaluate_ui(engine: Engine, pack_id: int, tasks: list[dict], label: str) -> dict[str, Any]:
    rows = []
    for index, task in enumerate(tasks):
        started = time.time()
        response = engine.ask(task["prompt"], domain_pack_id=pack_id, closed_book=True)
        completion = response["answer"]
        tested = run_docker_patch_tests(completion, **task["docker_patch_tests"])
        score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
        rows.append({
            "id": task["id"], "repository": task["repository"],
            "passed": tested["passed"], "score": round(score, 3),
            "test_result": tested, "adapter_scope": response["adapter_scope"],
            "grounding": response["grounding"], "completion": completion[:64_000],
            "completion_sha256": hashlib.sha256(completion.encode()).hexdigest(),
            "completion_truncated": len(completion) > 64_000,
            "latency_s": round(time.time() - started, 2),
        })
        print(f"[{label}] {index + 1}/{len(tasks)} {task['id']}: "
              f"{'PASS' if tested['passed'] else 'FAIL'} ({score:.3f})", flush=True)
    return {
        "label": label, "n": len(rows),
        "exact_accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
        "mean_hidden_test_score": round(sum(row["score"] for row in rows) / len(rows), 3),
        "adapter_activations": sum(row["adapter_scope"]["applied"] for row in rows),
        "rows": rows,
    }


def _evaluate_general(engine: Engine, pack_id: int, label: str) -> dict[str, Any]:
    rows = []
    for prompt, expected in GENERAL_CONTROLS:
        response = engine.ask(prompt, domain_pack_id=pack_id, closed_book=True)
        rows.append({"prompt": prompt, "expected": expected, "response": response,
                     "passed": expected.casefold() in response["answer"].casefold()})
    return {
        "label": label, "n": len(rows),
        "accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
        "adapter_activations": sum(row["response"]["adapter_scope"]["applied"] for row in rows),
        "rows": rows,
    }


def _weight_sha(path: str | None) -> str | None:
    if not path:
        return None
    adapter = Path(path)
    candidates = list(adapter.glob("*.safetensors")) + list(adapter.glob("*.bin"))
    return _file_sha(candidates[0]) if candidates else None


def prepare_phase() -> None:
    if PREREG.exists():
        raise SystemExit("v339 protocol is already frozen")
    train, probe, heldout, manifest = _load_corpus()
    _verify_runtime_contracts(train + probe + heldout)
    OUT.mkdir(parents=True, exist_ok=True)
    prereg = {
        "protocol": "real_public_repository_issue_multiseed_v1",
        "created_before_local_baseline": True,
        "corpus_lock_sha256": (CORPUS / "CORPUS_LOCK.sha256").read_text().strip(),
        "task_ids": {"train": [row["id"] for row in train],
                     "probe": [row["id"] for row in probe],
                     "heldout": [row["id"] for row in heldout]},
        "repositories_in_every_lane": manifest["coverage"],
        "seeds": list(SEEDS),
        "training": {
            "epochs": 3, "lr": 2e-4, "rank": 16,
            "max_length": TRAIN_MAX_LENGTH, "completion_only_loss": True,
            "replay_anchors": 0,
        },
        "generation": {"temperature": 0.0, "max_new_tokens": MAX_NEW_TOKENS},
        "promotion": "ordinary product gate on three locked real issues",
        "aggregate_gates": {
            "at_least_two_of_three_seeds_deploy": True,
            "at_least_two_of_three_have_positive_heldout_gain": True,
            "median_heldout_exact_gain_at_least_0.25": True,
            "no_seed_candidate_heldout_regression": True,
            "deployed_general_loss_at_most_0.05": True,
            "deployed_repository_scope_activation_complete": True,
            "unrelated_scope_false_activations_zero": True,
            "prior_symbolic_tools_unchanged": True,
        },
        "claim_boundary": (
            "bounded-source patch synthesis in three public Python repositories; "
            "not autonomous repository navigation, shell/tool selection, or broad SWE ability"
        ),
    }
    PREREG.write_text(json.dumps(prereg, indent=2, sort_keys=True) + "\n")
    execution = {
        "created_before_baseline": True, "model": MODEL,
        "audit_script_sha256": _file_sha(Path(__file__)),
        "docker_evaluator_sha256": _file_sha(
            ROOT / "src/learning_core/learning/docker_patch_eval.py"),
        "trainer_sha256": _file_sha(ROOT / "src/learning_core/learning/trainer.py"),
        "preregistration_sha256": _file_sha(PREREG),
        "fixture_root": str(FIXTURE_ROOT),
        "docker_images": manifest["docker_images"],
    }
    EXECUTION.write_text(json.dumps(execution, indent=2, sort_keys=True) + "\n")
    STATE.write_text(json.dumps({"completed_seeds": []}, indent=2) + "\n")
    print(json.dumps({"status": "v339_frozen", **prereg, "execution": execution}, indent=2))


def _assert_frozen() -> tuple[list[dict], list[dict], list[dict]]:
    if not PREREG.exists() or not EXECUTION.exists():
        raise SystemExit("run --phase prepare first")
    train, probe, heldout, _ = _load_corpus()
    _verify_runtime_contracts(train + probe + heldout)
    execution = json.loads(EXECUTION.read_text())
    if execution["audit_script_sha256"] != _file_sha(Path(__file__)):
        raise SystemExit("v339 audit script changed after protocol freeze")
    if execution["docker_evaluator_sha256"] != _file_sha(
            ROOT / "src/learning_core/learning/docker_patch_eval.py"):
        raise SystemExit("Docker evaluator changed after protocol freeze")
    if execution["trainer_sha256"] != _file_sha(ROOT / "src/learning_core/learning/trainer.py"):
        raise SystemExit("trainer changed after protocol freeze")
    if execution["preregistration_sha256"] != _file_sha(PREREG):
        raise SystemExit("v339 preregistration changed after freeze")
    return train, probe, heldout


def baseline_phase() -> None:
    _, probe, heldout = _assert_frozen()
    path = OUT / "baseline.json"
    if path.exists():
        raise SystemExit("v339 baseline already exists")
    engine = _make_engine(BASELINE_DB, OUT / "baseline_adapters", SEEDS[0])
    engine.llm.set_adapter(None)
    pack_id = engine.db.create_domain_pack("real public repository issue pilot")
    _ensure_prior_tools(engine, pack_id)
    result = {
        "probe": _evaluate_direct(engine, probe, "real_issue_probe_base"),
        "heldout": _evaluate_direct(engine, heldout, "real_issue_heldout_base"),
        "general": _evaluate_general(engine, pack_id, "real_issue_general_base"),
        "prior_tools": _evaluate_prior_tools(engine, pack_id, "real_issue_prior_tools_base"),
    }
    path.write_text(json.dumps(result, indent=2) + "\n")
    engine.close()
    print(json.dumps({key: {k: v for k, v in value.items() if k != "rows"}
                      for key, value in result.items()}, indent=2), flush=True)


def seed_phase(seed: int) -> None:
    train, probe, heldout = _assert_frozen()
    if seed not in SEEDS:
        raise SystemExit(f"seed must be one of {SEEDS}")
    if not (OUT / "baseline.json").exists():
        raise SystemExit("run the frozen baseline before training")
    seed_dir = OUT / f"seed_{seed}"
    result_path = seed_dir / "result.json"
    if result_path.exists():
        raise SystemExit(f"seed {seed} already complete")
    seed_dir.mkdir(parents=True, exist_ok=True)
    engine = _make_engine(seed_dir / "audit.db", seed_dir / "adapters", seed)
    engine.llm.set_adapter(None)
    pack_id = engine.db.create_domain_pack("real public repository issue pilot")
    for task in probe:
        engine.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
            "VALUES (?,?,?,?)",
            (pack_id, task["prompt"], "", json.dumps({
                "docker_patch_tests": task["docker_patch_tests"],
            })),
        )
    engine.db.conn.commit()
    _ensure_prior_tools(engine, pack_id)
    staged = engine.controller.stage_bridge_examples(
        pack_id,
        [{"input": row["prompt"], "ideal_output": row["ideal_output"], "task": row}
         for row in train],
        lambda example: run_docker_patch_tests(
            example["ideal_output"], **example["task"]["docker_patch_tests"],
        )["passed"],
    )
    if staged != len(train):
        raise RuntimeError(f"seed {seed}: only {staged}/{len(train)} corrections staged")
    started = time.time()
    gate = engine.controller.train_and_gate(pack_id)
    elapsed_minutes = round((time.time() - started) / 60, 2)
    adapter = engine.db.conn.execute(
        "SELECT id,path,status,scope_terms_json FROM adapter WHERE domain_pack_id=? "
        "ORDER BY id DESC LIMIT 1", (pack_id,),
    ).fetchone()
    adapter_record = dict(adapter) if adapter else None
    if adapter_record and adapter_record.get("path"):
        adapter_path = Path(adapter_record["path"])
        adapter_path.joinpath(".gitignore").write_text("adapter_model.safetensors\n")
        engine.llm.set_adapter(str(adapter_path))
        candidate_heldout = _evaluate_direct(
            engine, heldout, f"real_issue_candidate_seed_{seed}",
        )
    else:
        candidate_heldout = None
    engine.llm.set_adapter(None)
    deployed_heldout = _evaluate_ui(
        engine, pack_id, heldout, f"real_issue_deployed_seed_{seed}",
    )
    general = _evaluate_general(engine, pack_id, f"real_issue_general_seed_{seed}")
    negatives = [{
        "prompt": prompt,
        "selected_adapter": engine._pack_adapter_for_question(pack_id, prompt),
    } for prompt in NEGATIVE_SCOPE_PROMPTS]
    prior = _evaluate_prior_tools(engine, pack_id, f"real_issue_prior_tools_seed_{seed}")
    result = {
        "seed": seed, "staged": staged, "elapsed_minutes": elapsed_minutes,
        "gate": gate, "adapter": adapter_record,
        "adapter_weight_sha256": _weight_sha(adapter_record.get("path") if adapter_record else None),
        "candidate_heldout": candidate_heldout,
        "deployed_heldout": deployed_heldout,
        "general": general, "negative_scope": negatives,
        "false_activations": sum(row["selected_adapter"] is not None for row in negatives),
        "prior_tools": prior,
    }
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    state = json.loads(STATE.read_text())
    state["completed_seeds"] = sorted(set(state["completed_seeds"] + [seed]))
    STATE.write_text(json.dumps(state, indent=2) + "\n")
    engine.close()
    print(json.dumps({
        "seed": seed, "elapsed_minutes": elapsed_minutes,
        "gate_status": gate.get("status"), "baseline": gate.get("baseline"),
        "candidate": gate.get("candidate"),
        "candidate_heldout": ({k: v for k, v in candidate_heldout.items() if k != "rows"}
                              if candidate_heldout else None),
        "deployed_heldout": {k: v for k, v in deployed_heldout.items() if k != "rows"},
        "general": {k: v for k, v in general.items() if k != "rows"},
        "false_activations": result["false_activations"],
        "prior_tools": {k: v for k, v in prior.items() if k != "rows"},
    }, indent=2), flush=True)


def final_phase() -> None:
    _assert_frozen()
    baseline = json.loads((OUT / "baseline.json").read_text())
    results = [json.loads((OUT / f"seed_{seed}/result.json").read_text()) for seed in SEEDS]
    base_exact = baseline["heldout"]["exact_accuracy"]
    summaries = []
    for result in results:
        candidate = result["candidate_heldout"] or baseline["heldout"]
        summaries.append({
            "seed": result["seed"], "gate_status": result["gate"].get("status"),
            "candidate_heldout_exact": candidate["exact_accuracy"],
            "candidate_heldout_mean": candidate["mean_hidden_test_score"],
            "heldout_exact_gain": round(candidate["exact_accuracy"] - base_exact, 3),
            "deployed_heldout_exact": result["deployed_heldout"]["exact_accuracy"],
            "deployed_activations": result["deployed_heldout"]["adapter_activations"],
            "general_accuracy": result["general"]["accuracy"],
            "general_loss": round(baseline["general"]["accuracy"] - result["general"]["accuracy"], 3),
            "false_activations": result["false_activations"],
            "prior_tools_accuracy": result["prior_tools"]["accuracy"],
            "elapsed_minutes": result["elapsed_minutes"],
        })
    gains = [row["heldout_exact_gain"] for row in summaries]
    deployed = [row for row in summaries if row["gate_status"] == "deployed"]
    gates = {
        "at_least_two_of_three_seeds_deploy": len(deployed) >= 2,
        "at_least_two_of_three_have_positive_heldout_gain": sum(gain > 0 for gain in gains) >= 2,
        "median_heldout_exact_gain_at_least_0.25": statistics.median(gains) >= 0.25,
        "no_seed_candidate_heldout_regression": all(gain >= 0 for gain in gains),
        "deployed_general_loss_at_most_0.05": bool(deployed) and all(
            row["general_loss"] <= 0.05 for row in deployed),
        "deployed_repository_scope_activation_complete": bool(deployed) and all(
            row["deployed_activations"] == 4 for row in deployed),
        "unrelated_scope_false_activations_zero": all(
            row["false_activations"] == 0 for row in summaries),
        "prior_symbolic_tools_unchanged": all(
            row["prior_tools_accuracy"] == baseline["prior_tools"]["accuracy"] == 1.0
            for row in summaries),
    }
    final = {
        "protocol": json.loads(PREREG.read_text()),
        "baseline": {
            "probe_exact": baseline["probe"]["exact_accuracy"],
            "probe_mean": baseline["probe"]["mean_hidden_test_score"],
            "heldout_exact": base_exact,
            "heldout_mean": baseline["heldout"]["mean_hidden_test_score"],
            "general": baseline["general"]["accuracy"],
            "prior_tools": baseline["prior_tools"]["accuracy"],
        },
        "seeds": summaries, "gates": gates, "passed": all(gates.values()),
        "claim_boundary": (
            "repeatability of bounded-source patch learning across three recent public "
            "Python repositories; not broad autonomous software engineering"
        ),
    }
    (OUT / "results.json").write_text(json.dumps(final, indent=2) + "\n")
    print(json.dumps(final, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True,
                        choices=("prepare", "baseline", "seed", "final"))
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare_phase()
    elif args.phase == "baseline":
        baseline_phase()
    elif args.phase == "seed":
        if args.seed is None:
            raise SystemExit("--seed is required for --phase seed")
        seed_phase(args.seed)
    else:
        final_phase()


if __name__ == "__main__":
    main()
