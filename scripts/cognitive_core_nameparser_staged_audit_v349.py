"""v349 preregistered staged real-repository learning audit.

Three fresh seeds see the same verified python-nameparser curriculum in
low -> medium -> high completion-token stages.  Each stage trains a cumulative
candidate for one epoch and is evaluated by the ordinary product gate on two
later PRs.  The two still-later heldouts are first generated only after the
final stage.  All answers use the exact search/replace representation introduced
in v347/v348, so malformed unified-diff bookkeeping cannot explain the result.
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
    MODEL,
    _ensure_prior_tools,
    _evaluate_prior_tools,
)
from cognitive_core_private_repository_audit import GENERAL_CONTROLS  # noqa: E402
from gdpval_factory_proof import language_lora_targets  # noqa: E402
from learning_core.config import (  # noqa: E402
    AdapterConfig,
    EmbeddingConfig,
    GraderConfig,
    ModelConfig,
    Settings,
)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.docker_edit_eval import run_docker_edit_tests  # noqa: E402
from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV,
    fixture_tree_sha256,
)


VERSION = 349
CORPUS = ROOT / "docs/runs/v348_nameparser_compact_corpus_20260711"
FIXTURE_ROOT = Path("/tmp/learning-core-v347-fixtures")
OUT = ROOT / "docs/runs/v349_nameparser_staged_learning_20260711"
PREREG = OUT / "preregistration.json"
EXECUTION = OUT / "execution_manifest.json"
STATE = OUT / "state.json"
SEEDS = (34901, 34902, 34903)
MAX_NEW_TOKENS = 2048
TRAIN_MAX_LENGTH = 1856

# Frozen from Gemma-4's completion token counts before any v349 answer.
STAGES = {
    "low": [
        "nameparser_180", "nameparser_187", "nameparser_196", "nameparser_205",
        "nameparser_211", "nameparser_217", "nameparser_221", "nameparser_235",
        "nameparser_236", "nameparser_237",
    ],
    "medium": ["nameparser_182", "nameparser_194", "nameparser_206"],
    "high": ["nameparser_184", "nameparser_189", "nameparser_198", "nameparser_209"],
}
COMPLETION_TOKENS = {
    "nameparser_180": 200, "nameparser_182": 1189, "nameparser_184": 1466,
    "nameparser_187": 512, "nameparser_189": 1810, "nameparser_194": 654,
    "nameparser_196": 506, "nameparser_198": 1551, "nameparser_205": 79,
    "nameparser_206": 878, "nameparser_209": 1502, "nameparser_211": 214,
    "nameparser_217": 406, "nameparser_221": 391, "nameparser_235": 235,
    "nameparser_236": 87, "nameparser_237": 473,
}
NEGATIVE_SCOPE_PROMPTS = (
    "Fix an unrelated Python CLI that mishandles a missing configuration file.",
    "Repair a parser in the public repository other-owner/other-parser.",
    "Review a generic JavaScript caching bug without changing its public API.",
    "Write a SQL migration for an inventory application.",
    "What is 17 plus 8?",
    "Explain why database transactions are useful.",
)


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _load_corpus() -> tuple[list[dict], list[dict], list[dict], dict]:
    train = json.loads((CORPUS / "train_locked.json").read_text())
    probe = json.loads((CORPUS / "probe_locked.json").read_text())
    heldout = json.loads((CORPUS / "heldout_locked.json").read_text())
    manifest = json.loads((CORPUS / "manifest.json").read_text())
    splits = {"train": train, "probe": probe, "heldout": heldout}
    actual = _sha({"manifest": manifest, "splits": splits})
    expected = (CORPUS / "CORPUS_LOCK.sha256").read_text().strip()
    if actual != expected:
        raise SystemExit("v348 corpus lock violation")
    ids = {row["id"] for row in train}
    staged_ids = {task_id for values in STAGES.values() for task_id in values}
    if ids != staged_ids or len(staged_ids) != sum(map(len, STAGES.values())):
        raise SystemExit("stage IDs do not exactly partition the training corpus")
    if manifest["counts"] != {"train": 17, "probe": 2, "heldout": 2}:
        raise SystemExit("unexpected v348 corpus counts")
    return train, probe, heldout, manifest


def _verify_runtime(rows: list[dict]) -> None:
    os.environ[EVAL_ROOT_ENV] = str(FIXTURE_ROOT)
    if not FIXTURE_ROOT.is_dir():
        raise SystemExit("v347 fixtures are unavailable")
    images = {}
    for row in rows:
        contract = row["docker_edit_tests"]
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
            raise SystemExit(f"locked Docker image unavailable or drifted: {image}")


def _settings(db_path: Path, adapter_dir: Path) -> Settings:
    return Settings(
        db_path=str(db_path),
        model=ModelConfig(
            runtime="transformers", name=MODEL, device="auto", quantization="bf16",
            temperature=0.0, max_new_tokens=MAX_NEW_TOKENS,
        ),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(
            registry_dir=str(adapter_dir), train_epochs=1, train_lr=2e-4,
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
            "QUESTION: " + task["question_or_task"], max_new_tokens=MAX_NEW_TOKENS,
        )
        tested = run_docker_edit_tests(completion, **task["docker_edit_tests"])
        score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
        rows.append({
            "id": task["id"], "passed": tested["passed"], "score": round(score, 3),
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
        response = engine.ask(task["question_or_task"], domain_pack_id=pack_id, closed_book=True)
        tested = run_docker_edit_tests(response["answer"], **task["docker_edit_tests"])
        score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
        rows.append({
            "id": task["id"], "passed": tested["passed"], "score": round(score, 3),
            "test_result": tested, "answer": response["answer"][:64_000],
            "adapter_scope": response["adapter_scope"], "grounding": response["grounding"],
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
        rows.append({
            "prompt": prompt, "expected": expected, "response": response,
            "passed": expected.casefold() in response["answer"].casefold(),
        })
    return {
        "label": label, "n": len(rows),
        "accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
        "adapter_activations": sum(row["response"]["adapter_scope"]["applied"] for row in rows),
        "rows": rows,
    }


def _gate_task_summary(gate: dict[str, Any]) -> dict[str, Any]:
    tasks = gate.get("task_measurements", {}).get("candidate", {}).get(
        "weightsonly_tasks", []
    )
    scores = [float(row["score"]) for row in tasks]
    return {
        "n": len(scores), "exact_accuracy": round(sum(score == 1.0 for score in scores) / len(scores), 3)
        if scores else 0.0,
        "mean_hidden_test_score": round(sum(scores) / len(scores), 3) if scores else 0.0,
        "task_scores": [{"task_id": row["task_id"], "score": row["score"]} for row in tasks],
    }


def prepare_phase() -> None:
    if PREREG.exists():
        raise SystemExit("v349 protocol is already frozen")
    train, probe, heldout, manifest = _load_corpus()
    _verify_runtime(train + probe + heldout)
    OUT.mkdir(parents=True, exist_ok=True)
    prereg = {
        "protocol": "single_real_repository_low_to_high_structured_edit_multiseed_v1",
        "created_before_local_baseline": True,
        "created_before_training": True,
        "corpus_lock_sha256": (CORPUS / "CORPUS_LOCK.sha256").read_text().strip(),
        "task_ids": {
            "stages": STAGES, "probe": [row["id"] for row in probe],
            "heldout": [row["id"] for row in heldout],
        },
        "completion_tokens": COMPLETION_TOKENS,
        "seeds": list(SEEDS),
        "training": {
            "cumulative_stages": ["low", "medium", "high"],
            "epochs_per_stage": 1, "lr": 2e-4, "rank": 16,
            "max_length": TRAIN_MAX_LENGTH, "completion_only_loss": True,
            "replay_anchors": 0,
        },
        "generation": {"temperature": 0.0, "max_new_tokens": MAX_NEW_TOKENS},
        "promotion": "ordinary product gate on two chronological post-curriculum PRs",
        "aggregate_gates": {
            "at_least_two_seeds_deploy_by_final_stage": True,
            "at_least_two_seeds_positive_heldout_gain": True,
            "median_heldout_exact_gain_at_least_0.5": True,
            "no_seed_candidate_heldout_regression": True,
            "deployed_general_loss_at_most_0.05": True,
            "deployed_heldout_scope_activation_complete": True,
            "unrelated_scope_false_activations_zero": True,
            "prior_symbolic_tools_unchanged": True,
        },
        "claim_boundary": (
            "bounded-source exact-edit synthesis inside one public Python repository; "
            "not autonomous navigation, tool selection, or broad SWE ability"
        ),
        "source_manifest_status": manifest["status"],
    }
    PREREG.write_text(json.dumps(prereg, indent=2, sort_keys=True) + "\n")
    execution = {
        "created_before_baseline": True, "model": MODEL,
        "audit_script_sha256": _file_sha(Path(__file__)),
        "docker_edit_evaluator_sha256": _file_sha(
            ROOT / "src/learning_core/learning/docker_edit_eval.py"),
        "docker_sandbox_sha256": _file_sha(
            ROOT / "src/learning_core/learning/docker_patch_eval.py"),
        "trainer_sha256": _file_sha(ROOT / "src/learning_core/learning/trainer.py"),
        "preregistration_sha256": _file_sha(PREREG),
        "fixture_root": str(FIXTURE_ROOT),
        "docker_image": manifest["evaluator"]["image"],
        "docker_image_id": manifest["evaluator"]["image_id"],
    }
    EXECUTION.write_text(json.dumps(execution, indent=2, sort_keys=True) + "\n")
    STATE.write_text(json.dumps({"completed_seeds": []}, indent=2) + "\n")
    print(json.dumps({"status": "v349_frozen", **prereg, "execution": execution}, indent=2))


def _assert_frozen() -> tuple[list[dict], list[dict], list[dict]]:
    if not PREREG.exists() or not EXECUTION.exists():
        raise SystemExit("run --phase prepare first")
    train, probe, heldout, _ = _load_corpus()
    _verify_runtime(train + probe + heldout)
    execution = json.loads(EXECUTION.read_text())
    checks = {
        "audit_script_sha256": Path(__file__),
        "docker_edit_evaluator_sha256": ROOT / "src/learning_core/learning/docker_edit_eval.py",
        "docker_sandbox_sha256": ROOT / "src/learning_core/learning/docker_patch_eval.py",
        "trainer_sha256": ROOT / "src/learning_core/learning/trainer.py",
        "preregistration_sha256": PREREG,
    }
    for key, path in checks.items():
        if execution[key] != _file_sha(path):
            raise SystemExit(f"frozen implementation drift: {key}")
    return train, probe, heldout


def baseline_phase() -> None:
    _, probe, heldout = _assert_frozen()
    path = OUT / "baseline.json"
    if path.exists():
        raise SystemExit("v349 baseline already exists")
    engine = _make_engine(OUT / "baseline.db", OUT / "baseline_adapters", SEEDS[0])
    engine.llm.set_adapter(None)
    pack_id = engine.db.create_domain_pack("python-nameparser staged learning")
    _ensure_prior_tools(engine, pack_id)
    result = {
        "probe": _evaluate_direct(engine, probe, "nameparser_probe_base"),
        "heldout": _evaluate_direct(engine, heldout, "nameparser_heldout_base"),
        "general": _evaluate_general(engine, pack_id, "nameparser_general_base"),
        "prior_tools": _evaluate_prior_tools(engine, pack_id, "nameparser_prior_tools_base"),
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
        raise SystemExit("run baseline before training")
    seed_dir = OUT / f"seed_{seed}"
    result_path = seed_dir / "result.json"
    if result_path.exists():
        raise SystemExit(f"seed {seed} already complete")
    seed_dir.mkdir(parents=True, exist_ok=True)
    engine = _make_engine(seed_dir / "audit.db", seed_dir / "adapters", seed)
    engine.llm.set_adapter(None)
    pack_id = engine.db.create_domain_pack("python-nameparser staged learning")
    for task in probe:
        engine.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
            "VALUES (?,?,?,?)",
            (pack_id, task["question_or_task"], "", json.dumps({
                "docker_edit_tests": task["docker_edit_tests"],
            })),
        )
    engine.db.conn.commit()
    _ensure_prior_tools(engine, pack_id)
    by_id = {row["id"]: row for row in train}
    stage_results = []
    started_all = time.time()
    for stage_name, task_ids in STAGES.items():
        stage_rows = [by_id[task_id] for task_id in task_ids]
        staged_raw = engine.controller.stage_bridge_examples(
            pack_id,
            [{"input": row["question_or_task"], "ideal_output": row["ideal_output"],
              "task": row} for row in stage_rows],
            lambda example: run_docker_edit_tests(
                example["ideal_output"], **example["task"]["docker_edit_tests"],
            )["passed"],
        )
        staged = int(staged_raw["staged"] if isinstance(staged_raw, dict) else staged_raw)
        if staged != len(stage_rows):
            raise RuntimeError(f"seed {seed} stage {stage_name}: staged {staged}/{len(stage_rows)}")
        stage_started = time.time()
        gate = engine.controller.train_and_gate(pack_id)
        adapter = engine.db.conn.execute(
            "SELECT id,path,status,scope_terms_json FROM adapter WHERE id=?",
            (gate.get("adapter_id"),),
        ).fetchone()
        adapter_record = dict(adapter) if adapter else None
        if adapter_record and adapter_record.get("path"):
            Path(adapter_record["path"]).joinpath(".gitignore").write_text(
                "adapter_model.safetensors\n"
            )
        summary = {
            "stage": stage_name, "new_examples": staged,
            "cumulative_examples": engine.db.conn.execute(
                "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=?",
                (pack_id,),
            ).fetchone()["c"],
            "elapsed_minutes": round((time.time() - stage_started) / 60, 2),
            "gate": gate, "adapter": adapter_record,
            "candidate_probe": _gate_task_summary(gate),
        }
        stage_results.append(summary)
        print(json.dumps({
            "seed": seed, "stage": stage_name,
            "elapsed_minutes": summary["elapsed_minutes"],
            "gate_status": gate.get("status"),
            "candidate_probe": summary["candidate_probe"],
        }, indent=2), flush=True)

    final_adapter = stage_results[-1]["adapter"]
    deployed = engine.db.conn.execute(
        "SELECT path FROM adapter WHERE domain_pack_id=? AND status='champion' "
        "ORDER BY id DESC LIMIT 1", (pack_id,),
    ).fetchone()
    deployed_path = deployed["path"] if deployed else None
    if final_adapter and final_adapter.get("path"):
        engine.llm.set_adapter(final_adapter["path"])
        candidate_heldout = _evaluate_direct(
            engine, heldout, f"nameparser_candidate_seed_{seed}",
        )
    else:
        candidate_heldout = None
    engine.llm.set_adapter(deployed_path)
    deployed_heldout = _evaluate_ui(
        engine, pack_id, heldout, f"nameparser_deployed_seed_{seed}",
    )
    general = _evaluate_general(engine, pack_id, f"nameparser_general_seed_{seed}")
    negatives = [{
        "prompt": prompt,
        "selected_adapter": engine._pack_adapter_for_question(pack_id, prompt),
    } for prompt in NEGATIVE_SCOPE_PROMPTS]
    prior = _evaluate_prior_tools(engine, pack_id, f"nameparser_prior_tools_seed_{seed}")
    result = {
        "seed": seed, "elapsed_minutes": round((time.time() - started_all) / 60, 2),
        "stages": stage_results, "candidate_heldout": candidate_heldout,
        "deployed_heldout": deployed_heldout, "general": general,
        "negative_scope": negatives,
        "false_activations": sum(row["selected_adapter"] is not None for row in negatives),
        "prior_tools": prior,
    }
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    state = json.loads(STATE.read_text())
    state["completed_seeds"] = sorted(set(state["completed_seeds"] + [seed]))
    STATE.write_text(json.dumps(state, indent=2) + "\n")
    engine.close()
    print(json.dumps({
        "seed": seed, "elapsed_minutes": result["elapsed_minutes"],
        "stage_statuses": [row["gate"].get("status") for row in stage_results],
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
        final_status = result["stages"][-1]["gate"].get("status")
        summaries.append({
            "seed": result["seed"],
            "stage_statuses": [stage["gate"].get("status") for stage in result["stages"]],
            "stage_probe_exact": [stage["candidate_probe"]["exact_accuracy"]
                                  for stage in result["stages"]],
            "final_gate_status": final_status,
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
    deployed = [row for row in summaries if row["final_gate_status"] == "deployed"]
    gates = {
        "at_least_two_seeds_deploy_by_final_stage": len(deployed) >= 2,
        "at_least_two_seeds_positive_heldout_gain": sum(gain > 0 for gain in gains) >= 2,
        "median_heldout_exact_gain_at_least_0.5": statistics.median(gains) >= 0.5,
        "no_seed_candidate_heldout_regression": all(gain >= 0 for gain in gains),
        "deployed_general_loss_at_most_0.05": bool(deployed) and all(
            row["general_loss"] <= 0.05 for row in deployed),
        "deployed_heldout_scope_activation_complete": bool(deployed) and all(
            row["deployed_activations"] == 2 for row in deployed),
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
            "repeatability of bounded exact-edit learning in one public repository; "
            "not broad autonomous software engineering"
        ),
    }
    (OUT / "results.json").write_text(json.dumps(final, indent=2) + "\n")
    print(json.dumps(final, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True, choices=("prepare", "baseline", "seed", "final"))
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare_phase()
    elif args.phase == "baseline":
        baseline_phase()
    elif args.phase == "seed":
        if args.seed is None:
            raise SystemExit("--seed is required")
        seed_phase(args.seed)
    else:
        final_phase()


if __name__ == "__main__":
    main()
