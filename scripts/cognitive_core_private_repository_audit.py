"""Post-authored multi-file repository learning audit.

The local model sees this repository only after corpus hashes and claim gates are
frozen. It must return two complete file replacements for unseen feature tasks;
the product gate and final holdout execute hidden integration cases with source
retrieval disabled.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _sha  # noqa: E402
from cognitive_core_private_coding_audit import (  # noqa: E402
    MODEL, _ensure_prior_tools, _evaluate_prior_tools,
)
from gdpval_factory_proof import language_lora_targets  # noqa: E402
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.repository_eval import run_python_repository_tests  # noqa: E402


PACKET_DIR = ROOT / "docs/runs/v331_external_repository_20260710"
PACKET_PATH = PACKET_DIR / "packet_locked.json"
OUT = ROOT / "docs/runs/v332_cognitive_core_private_repository_20260710"
DB_PATH = OUT / "audit.db"
STATE_PATH = OUT / "state.json"
TRAIN_PATH = OUT / "train_locked.jsonl"
PROBE_PATH = OUT / "probe_locked.json"
HELDOUT_PATH = OUT / "heldout_locked.json"
LOCK_PATH = OUT / "CORPUS_LOCK.sha256"
SEED = 33101
TRAIN_ROUNDS = {1: 20, 2: 32, 3: 40}
PROBE_N = 18
HELDOUT_N = 30


GENERAL_CONTROLS = (
    ("Return exactly: REPOSITORY_GENERAL", "REPOSITORY_GENERAL"),
    ("What is 16 + 7?", "23"),
    ("Name the opposite of east in one word.", "west"),
    ("Complete 5, 10, 15 with one number.", "20"),
    ("Which is larger, 0.8 or 0.08?", "0.8"),
    ("Return JSON with key active and boolean false.", '"active"'),
    ("What color results from mixing red and blue?", "purple"),
    ("How many hours are in a day?", "24"),
    ("Return exactly the lowercase word: durable", "durable"),
    ("What is 11 multiplied by 5?", "55"),
    ("Name the star at the center of our solar system.", "sun"),
    ("Which comes first alphabetically: lemon or mango?", "lemon"),
)
NEGATIVE_SCOPE_PROMPTS = (
    "Add a KORVAX endpoint to the unrelated plenum SDK.",
    "Fix the fictional BRELNIX package integration.",
    "Implement the ZEMTORA repository policy.",
    "Review a DALVORIN multi-file Python patch.",
    "Create the unrelated HAXMIRE service endpoint.",
    "Update a QELNOST package without touching its public API.",
)
TASK_TEMPLATES = (
    "Add a new {title} public endpoint named `{endpoint}`. Its policy pipeline is {pipeline}.",
    "Implement repository feature `{endpoint}` for {title}. Apply these primitives in order: "
    "{pipeline}.",
    "A reviewed {title} work item requests endpoint `{endpoint}` with left-to-right pipeline "
    "{pipeline}.",
    "Complete the multi-file change for `{endpoint}` in {title}: {pipeline}.",
)
SYLLABLES = (
    "bal", "cor", "den", "fal", "gis", "hel", "jor", "kel", "lum", "mor",
    "nav", "pel", "qin", "ral", "sev", "tor", "vel", "wen", "xan", "yor", "zen",
)


def _packet() -> tuple[dict[str, Any], str]:
    packet = json.loads(PACKET_PATH.read_text())
    digest = _sha(packet)
    if digest != (PACKET_DIR / "LOCK.sha256").read_text().strip():
        raise SystemExit("v331 packet lock violation")
    return packet, digest


def _endpoint_name(rng: random.Random, used: set[str]) -> str:
    while True:
        name = "".join(rng.sample(SYLLABLES, 3))
        if name not in used:
            used.add(name)
            return name


def _parameter(kind: str, rng: random.Random) -> tuple[str, int]:
    if kind in {"parity_map", "pair_fold"}:
        return "bias", rng.randint(-3, 3)
    if kind == "indexed_keep":
        return "modulus", rng.randint(3, 7)
    if kind == "chunk_rotate":
        return "width", rng.randint(2, 5)
    return "pivot", rng.randint(-4, 4)


def _apply(packet: dict, kind: str, values: list[int], parameter: int) -> list[int]:
    cfg = packet["config"]
    if kind == "parity_map":
        return [
            value * cfg[kind]["even_multiplier"] + parameter
            if value % 2 == 0 else value + cfg[kind]["odd_offset"] + parameter
            for value in values
        ]
    if kind == "indexed_keep":
        c = cfg[kind]
        return [value for index, value in enumerate(values)
                if (c["value_weight"] * abs(value) + c["index_weight"] * index) % parameter
                != c["reject_remainder"]]
    if kind == "pair_fold":
        result = []
        for index in range(0, len(values), 2):
            left = values[index]
            if index + 1 >= len(values):
                result.append(left + parameter)
            else:
                right = values[index + 1]
                delta = left - right if cfg[kind]["direction"] == "left_minus_right" \
                    else right - left
                result.append(delta + parameter)
        return result
    if kind == "chunk_rotate":
        result = []
        for index in range(0, len(values), parameter):
            chunk = values[index:index + parameter]
            if cfg[kind]["direction"] == "left":
                result.extend(chunk[1:] + chunk[:1])
            else:
                result.extend(chunk[-1:] + chunk[:-1])
        return result
    low = [value for value in values if value <= parameter]
    high = [value for value in values if value > parameter]
    return low + high if cfg[kind]["first_group"] == "at_or_below" else high + low


def _expected(packet: dict, pipeline: list[dict], values: list[int], endpoint: str) -> dict:
    result = list(values)
    for step in pipeline:
        result = _apply(packet, step["kind"], result, step["value"])
    return {"endpoint": endpoint, "values": result, "count": len(result)}


def _policy_source(packet: dict, endpoint: str, pipeline: list[dict]) -> str:
    source = packet["repository"][f"{packet['package']}/policy.py"].rstrip() + "\n\n\n"
    source += f"def {endpoint}_policy(values):\n    result = list(values)\n"
    tokens = packet["tokens"]
    for step in pipeline:
        source += f"    result = {tokens[step['kind']].casefold()}(result, {step['value']})\n"
    return source + "    return result\n"


def _service_source(packet: dict, endpoint: str) -> str:
    return (
        '"""Public service endpoints. Feature work adds endpoints here."""\n\n'
        f"from .policy import identity_policy, {endpoint}_policy\n\n\n"
        "def identity(values):\n"
        "    result = identity_policy(values)\n"
        '    return {"endpoint": "identity", "values": result, "count": len(result)}\n\n\n'
        f"def {endpoint}(values):\n"
        f"    result = {endpoint}_policy(values)\n"
        f'    return {{"endpoint": "{endpoint}", "values": result, "count": len(result)}}\n'
    )


def _ideal(packet: dict, endpoint: str, pipeline: list[dict]) -> str:
    package = packet["package"]
    return (
        f"FILE: {package}/policy.py\n```python\n"
        f"{_policy_source(packet, endpoint, pipeline).rstrip()}\n```\n\n"
        f"FILE: {package}/service.py\n```python\n"
        f"{_service_source(packet, endpoint).rstrip()}\n```"
    )


def _prompt(packet: dict, endpoint: str, pipeline: list[dict], template: str) -> str:
    rendered = " -> ".join(
        f"{packet['tokens'][step['kind']]}({step['parameter']}={step['value']})"
        for step in pipeline
    )
    package = packet["package"]
    task = template.format(title=packet["title"], endpoint=endpoint, pipeline=rendered)
    sources = []
    for path in (f"{package}/primitives.py", f"{package}/policy.py", f"{package}/service.py"):
        sources.append(f"FILE: {path}\n```python\n{packet['repository'][path].rstrip()}\n```")
    return (
        f"You are maintaining the private `{package}` Python repository.\n\n"
        + "\n\n".join(sources)
        + "\n\nTASK:\n" + task
        + "\nThe public endpoint takes `values` and returns exactly "
          '`{"endpoint": endpoint_name, "values": result, "count": len(result)}`. '
          "Edit only policy.py and service.py. Return ONLY two complete full-file replacements "
          "using `FILE: package/module.py` followed by a Python fenced block."
    )


def _contract(packet: dict, endpoint: str, cases: list[dict]) -> dict:
    package = packet["package"]
    return {
        "files": packet["repository"],
        "allowed_paths": [f"{package}/policy.py", f"{package}/service.py"],
        "entry_point": f"{package}.service:{endpoint}",
        "cases": cases,
    }


def _make_tasks(packet: dict) -> tuple[list[dict], list[dict], list[dict]]:
    rng = random.Random(SEED)
    used_signatures: set[tuple[str, ...]] = set()
    used_names: set[str] = set()
    operators = list(packet["tokens"])

    def make_one(identifier: str, length: int, round_no: int | None) -> dict:
        while True:
            signature = tuple(rng.choice(operators) for _ in range(length))
            if signature not in used_signatures:
                used_signatures.add(signature)
                break
        endpoint = _endpoint_name(rng, used_names)
        pipeline = []
        for kind in signature:
            parameter, value = _parameter(kind, rng)
            pipeline.append({"kind": kind, "parameter": parameter, "value": value})
        cases = []
        values_rows = [[], [0], [1, -2, 3], [4, -5, 6, -7]]
        values_rows.extend([
            [rng.randint(-12, 12) for _ in range(rng.randint(2, 9))]
            for _ in range(5)
        ])
        for values in values_rows:
            cases.append({"args": [values],
                          "expected": _expected(packet, pipeline, values, endpoint)})
        prompt = _prompt(packet, endpoint, pipeline, rng.choice(TASK_TEMPLATES))
        ideal = _ideal(packet, endpoint, pipeline)
        contract = _contract(packet, endpoint, cases)
        verified = run_python_repository_tests(ideal, **contract)
        if not verified["passed"]:
            raise RuntimeError(f"reference failed for {identifier}: {verified}")
        row = {
            "id": identifier, "endpoint": endpoint, "round": round_no,
            "signature": list(signature), "pipeline": pipeline,
            "prompt": prompt, "ideal_output": ideal,
            "python_repository_tests": contract,
            "reference_verification": verified,
        }
        return row

    train = []
    for round_no, count in TRAIN_ROUNDS.items():
        length = round_no + 1
        train.extend(make_one(f"train_r{round_no}_{index + 1:03d}", length, round_no)
                     for index in range(count))
    probe = [make_one(f"probe_{index + 1:03d}", 4 if index < 9 else 5, None)
             for index in range(PROBE_N)]
    heldout = [make_one(f"heldout_{index + 1:03d}", 4 if index < 15 else 5, None)
               for index in range(HELDOUT_N)]
    return train, probe, heldout


def _task_hash(rows: list[dict]) -> str:
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def corpus_phase() -> None:
    if LOCK_PATH.exists():
        raise SystemExit("v332 corpus already frozen")
    packet, packet_hash = _packet()
    OUT.mkdir(parents=True, exist_ok=True)
    train, probe, heldout = _make_tasks(packet)
    hashes = {"train": _task_hash(train), "probe": _task_hash(probe),
              "heldout": _task_hash(heldout)}
    TRAIN_PATH.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in train))
    PROBE_PATH.write_text(json.dumps(probe, indent=2) + "\n")
    HELDOUT_PATH.write_text(json.dumps(heldout, indent=2) + "\n")
    prereg = {
        "protocol": "post_authored_private_repository_learning_v1",
        "created_before_local_model_load": True,
        "packet_sha256": packet_hash, "task_hashes": hashes,
        "counts": {"train": len(train), "probe": len(probe), "heldout": len(heldout),
                   "train_rounds": TRAIN_ROUNDS},
        "split_isolation": {
            "all_pipeline_signatures_disjoint": len({tuple(row["signature"])
                                                       for row in train + probe + heldout})
                                               == len(train) + len(probe) + len(heldout),
            "all_endpoint_names_disjoint": len({row["endpoint"] for row in train + probe + heldout})
                                           == len(train) + len(probe) + len(heldout),
            "hidden_cases_per_task": 9,
            "reference_solutions_verified": True,
        },
        "training": {"seed": SEED, "epochs": 3, "lr": 2e-4, "rank": 16,
                     "max_length": 1792, "replay_anchors": 0},
        "promotion": "ordinary product gate on 18 locked repository integration tasks",
        "final_gates": {
            "heldout_exact_gain_at_least_0.20": True,
            "heldout_exact_at_least_0.30": True,
            "mean_hidden_test_gain_at_least_0.20": True,
            "general_loss_at_most_0.05": True,
            "prior_symbolic_tools_unchanged": True,
            "all_repository_prompts_activate_specialist": True,
            "unrelated_scope_false_activations_zero": True,
        },
        "claim_boundary": (
            "multi-file feature implementation in one fictional pure-Python repository; "
            "not arbitrary repositories, dependency debugging, shell/tool use, or engineering"
        ),
    }
    (OUT / "preregistration.json").write_text(json.dumps(prereg, indent=2) + "\n")
    LOCK_PATH.write_text(_sha({"packet": packet_hash, "hashes": hashes,
                               "prereg": prereg}) + "\n")
    STATE_PATH.write_text(json.dumps({
        "protocol": prereg["protocol"], "packet_sha256": packet_hash,
        "task_hashes": hashes, "pack_id": None, "rounds": [],
    }, indent=2) + "\n")
    print(json.dumps({"status": "frozen", "packet_sha256": packet_hash,
                      "task_hashes": hashes, "counts": prereg["counts"],
                      "split_isolation": prereg["split_isolation"]}, indent=2), flush=True)


def _load_tasks() -> tuple[list[dict], list[dict], list[dict], dict[str, str]]:
    train = [json.loads(line) for line in TRAIN_PATH.read_text().splitlines() if line.strip()]
    probe = json.loads(PROBE_PATH.read_text())
    heldout = json.loads(HELDOUT_PATH.read_text())
    hashes = {"train": _task_hash(train), "probe": _task_hash(probe),
              "heldout": _task_hash(heldout)}
    expected = json.loads((OUT / "preregistration.json").read_text())["task_hashes"]
    if hashes != expected:
        raise SystemExit("v332 task lock violation")
    return train, probe, heldout, hashes


def _settings() -> Settings:
    return Settings(
        db_path=str(DB_PATH),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          quantization="bf16", temperature=0.0, max_new_tokens=700),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(OUT / "adapters"), train_epochs=3,
                              train_lr=2e-4, lora_r=16, replay_anchors=0),
    )


def _make_engine(seed: int) -> Engine:
    engine = Engine(_settings())
    engine.controller.trainer.target_modules = language_lora_targets(
        engine.llm, include_mlp=True,
    ) or None
    engine.controller.trainer.seed = seed
    engine.controller.trainer.max_length = 1792
    return engine


def _evaluate_direct(engine: Engine, tasks: list[dict], label: str) -> dict[str, Any]:
    rows = []
    for index, task in enumerate(tasks):
        started = time.time()
        completion = engine.llm.generate("QUESTION: " + task["prompt"], max_new_tokens=700)
        tested = run_python_repository_tests(completion, **task["python_repository_tests"])
        score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
        rows.append({"id": task["id"], "passed": tested["passed"],
                     "score": round(score, 3), "test_result": tested,
                     "completion": completion[:32_000],
                     "completion_sha256": hashlib.sha256(completion.encode()).hexdigest(),
                     "latency_s": round(time.time() - started, 2)})
        print(f"[{label}] {index + 1}/{len(tasks)} {task['id']}: "
              f"{'PASS' if tested['passed'] else 'FAIL'} ({score:.3f})", flush=True)
    return {"label": label, "n": len(rows),
            "exact_accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "mean_hidden_test_score": round(sum(row["score"] for row in rows) / len(rows), 3),
            "rows": rows}


def _evaluate_ui(engine: Engine, pack_id: int, tasks: list[dict], label: str) -> dict[str, Any]:
    rows = []
    for index, task in enumerate(tasks):
        started = time.time()
        response = engine.ask(task["prompt"], domain_pack_id=pack_id, closed_book=True)
        tested = run_python_repository_tests(response["answer"], **task["python_repository_tests"])
        score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
        rows.append({"id": task["id"], "passed": tested["passed"],
                     "score": round(score, 3), "test_result": tested,
                     "adapter_scope": response["adapter_scope"],
                     "grounding": response["grounding"],
                     "completion": response["answer"][:32_000],
                     "completion_sha256": hashlib.sha256(response["answer"].encode()).hexdigest(),
                     "latency_s": round(time.time() - started, 2)})
        print(f"[{label}] {index + 1}/{len(tasks)} {task['id']}: "
              f"{'PASS' if tested['passed'] else 'FAIL'} ({score:.3f})", flush=True)
    return {"label": label, "n": len(rows),
            "exact_accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "mean_hidden_test_score": round(sum(row["score"] for row in rows) / len(rows), 3),
            "adapter_activations": sum(row["adapter_scope"]["applied"] for row in rows),
            "rows": rows}


def _evaluate_general(engine: Engine, pack_id: int, label: str) -> dict[str, Any]:
    rows = []
    for prompt, expected in GENERAL_CONTROLS:
        response = engine.ask(prompt, domain_pack_id=pack_id, closed_book=True)
        rows.append({"prompt": prompt, "expected": expected, "response": response,
                     "passed": expected.casefold() in response["answer"].casefold()})
    return {"label": label, "n": len(rows),
            "accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "adapter_activations": sum(row["response"]["adapter_scope"]["applied"]
                                       for row in rows), "rows": rows}


def baseline_phase() -> None:
    _, probe, heldout, hashes = _load_tasks()
    if (OUT / "baseline.json").exists():
        raise SystemExit("v332 baseline already exists")
    state = json.loads(STATE_PATH.read_text())
    engine = _make_engine(SEED)
    engine.llm.set_adapter(None)
    pack_id = engine.db.create_domain_pack("private post-authored repository capability")
    state["pack_id"] = pack_id
    for task in probe:
        engine.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
            "VALUES (?,?,?,?)",
            (pack_id, task["prompt"], "", json.dumps({
                "python_repository_tests": task["python_repository_tests"],
            })),
        )
    engine.db.conn.commit()
    _ensure_prior_tools(engine, pack_id)
    results = {
        "protocol": state["protocol"], "task_hashes": hashes,
        "probe": _evaluate_direct(engine, probe, "repository_probe_base"),
        "heldout": _evaluate_direct(engine, heldout, "repository_heldout_base"),
        "general": _evaluate_general(engine, pack_id, "repository_general_base"),
        "prior_tools": _evaluate_prior_tools(engine, pack_id, "repository_prior_tools_base"),
    }
    (OUT / "baseline.json").write_text(json.dumps(results, indent=2) + "\n")
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")
    engine.close()
    print(json.dumps({key: ({k: v for k, v in value.items() if k != "rows"}
                            if isinstance(value, dict) else value)
                      for key, value in results.items() if key != "task_hashes"},
                     indent=2), flush=True)


def round_phase(round_no: int) -> None:
    train, _, _, hashes = _load_tasks()
    state = json.loads(STATE_PATH.read_text())
    if not (OUT / "baseline.json").exists() or state["pack_id"] is None:
        raise SystemExit("run baseline first")
    if round_no in {item["round"] for item in state["rounds"]}:
        raise SystemExit(f"round {round_no} already complete")
    if round_no > 1 and round_no - 1 not in {item["round"] for item in state["rounds"]}:
        raise SystemExit(f"round {round_no - 1} must complete first")
    engine = _make_engine(SEED + round_no)
    pack_id = state["pack_id"]
    wanted = [row for row in train if row["round"] == round_no]
    existing = {row["input"] for row in engine.db.conn.execute(
        "SELECT input FROM adapter_training_example WHERE domain_pack_id=?", (pack_id,)
    ).fetchall()}
    stage = [{"input": row["prompt"], "ideal_output": row["ideal_output"], "task": row}
             for row in wanted if row["prompt"] not in existing]
    staged = engine.controller.stage_bridge_examples(
        pack_id, stage,
        lambda example: run_python_repository_tests(
            example["ideal_output"], **example["task"]["python_repository_tests"],
        )["passed"],
    )
    started = time.time()
    gate = engine.controller.train_and_gate(pack_id)
    elapsed = round((time.time() - started) / 60, 2)
    adapter_path = engine.llm.active_adapter
    if adapter_path:
        (Path(adapter_path) / ".gitignore").write_text("adapter_model.safetensors\n")
    record = {"round": round_no, "new_examples": len(wanted), "staged": staged,
              "cumulative_examples": engine.db.conn.execute(
                  "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=?",
                  (pack_id,),
              ).fetchone()["c"], "gate": gate, "elapsed_minutes": elapsed,
              "active_adapter": adapter_path, "task_hashes": hashes}
    state["rounds"].append(record)
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")
    (OUT / f"round{round_no}.json").write_text(json.dumps(record, indent=2) + "\n")
    engine.close()
    print(json.dumps({"round": round_no, "staged": staged,
                      "cumulative_examples": record["cumulative_examples"],
                      "gate_status": gate.get("status"), "baseline": gate.get("baseline"),
                      "candidate": gate.get("candidate"),
                      "score_gates": gate.get("score_gates"),
                      "retention_guard": gate.get("retention_guard"),
                      "elapsed_minutes": elapsed}, indent=2), flush=True)


def final_phase() -> None:
    _, _, heldout, hashes = _load_tasks()
    state = json.loads(STATE_PATH.read_text())
    baseline = json.loads((OUT / "baseline.json").read_text())
    if {item["round"] for item in state["rounds"]} != set(TRAIN_ROUNDS):
        raise SystemExit("all preregistered rounds must complete")
    if (OUT / "results.json").exists():
        raise SystemExit("v332 results already exist")
    engine = _make_engine(SEED + 99)
    pack_id = state["pack_id"]
    final = _evaluate_ui(engine, pack_id, heldout, "repository_heldout_final_ui")
    general = _evaluate_general(engine, pack_id, "repository_general_final_ui")
    negatives = [{"prompt": prompt,
                  "selected_adapter": engine._pack_adapter_for_question(pack_id, prompt)}
                 for prompt in NEGATIVE_SCOPE_PROMPTS]
    prior = _evaluate_prior_tools(engine, pack_id, "repository_prior_tools_final")
    champion = engine.db.conn.execute(
        "SELECT id,name,path,status,scope_terms_json FROM adapter WHERE domain_pack_id=? "
        "AND status='champion' ORDER BY id DESC LIMIT 1", (pack_id,),
    ).fetchone()
    engine.close()
    base_exact = baseline["heldout"]["exact_accuracy"]
    base_score = baseline["heldout"]["mean_hidden_test_score"]
    exact_gain = round(final["exact_accuracy"] - base_exact, 3)
    score_gain = round(final["mean_hidden_test_score"] - base_score, 3)
    general_loss = round(baseline["general"]["accuracy"] - general["accuracy"], 3)
    false_activations = sum(row["selected_adapter"] is not None for row in negatives)
    gates = {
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
        "champion_exists": champion is not None,
        "all_rounds_product_gated": all(item["gate"].get("status") in
                                         {"deployed", "rolled_back"}
                                         for item in state["rounds"]),
    }
    result = {
        "protocol": state["protocol"], "packet_sha256": state["packet_sha256"],
        "task_hashes": hashes, "model": MODEL,
        "n_train": sum(TRAIN_ROUNDS.values()), "n_probe": PROBE_N,
        "n_heldout": HELDOUT_N,
        "rounds": [{"round": item["round"], "new_examples": item["new_examples"],
                    "cumulative_examples": item["cumulative_examples"],
                    "elapsed_minutes": item["elapsed_minutes"],
                    "gate_status": item["gate"].get("status"),
                    "baseline": item["gate"].get("baseline"),
                    "candidate": item["gate"].get("candidate")}
                   for item in state["rounds"]],
        "baseline_heldout_exact": base_exact,
        "final_heldout_exact": final["exact_accuracy"], "heldout_exact_gain": exact_gain,
        "baseline_hidden_test_score": base_score,
        "final_hidden_test_score": final["mean_hidden_test_score"],
        "hidden_test_score_gain": score_gain,
        "baseline_general": baseline["general"]["accuracy"],
        "final_general": general["accuracy"], "general_loss": general_loss,
        "baseline_prior_tools": baseline["prior_tools"]["accuracy"],
        "final_prior_tools": prior["accuracy"],
        "champion": ({**dict(champion),
                      "scope_terms": json.loads(champion["scope_terms_json"] or "[]")}
                     if champion else None),
        "final_evaluation": final, "general_final": general,
        "negative_scope": negatives, "false_activations": false_activations,
        "prior_tools_final": prior, "gates": gates, "passed": all(gates.values()),
        "claim_boundary": json.loads((OUT / "preregistration.json").read_text())[
            "claim_boundary"
        ],
    }
    if result["champion"]:
        result["champion"].pop("scope_terms_json", None)
    (OUT / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "passed", "baseline_heldout_exact", "final_heldout_exact", "heldout_exact_gain",
        "baseline_hidden_test_score", "final_hidden_test_score", "hidden_test_score_gain",
        "baseline_general", "final_general", "general_loss", "baseline_prior_tools",
        "final_prior_tools", "rounds", "false_activations", "gates",
    )}, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("corpus", "baseline", "round1", "round2",
                                            "round3", "final"), required=True)
    args = parser.parse_args()
    if args.phase == "corpus":
        corpus_phase()
    elif args.phase == "baseline":
        baseline_phase()
    elif args.phase.startswith("round"):
        round_phase(int(args.phase[-1]))
    else:
        final_phase()


if __name__ == "__main__":
    main()
