"""Private, post-authored coding-domain learning audit.

This benchmark is generated only from the hash-locked v323 Ashvane packet. It
tests whether the real local core learns a fictional sequence SDK from verified
worked corrections, then writes executable Python for unseen compositions with
the handbook and retrieval absent.

Phases are fail-closed and resumable:

  --phase corpus    freeze TRAIN/probe/heldout tasks before local model load
  --phase baseline  measure the clean local model and prior symbolic skills
  --phase round1    stage/verify first 40 corrections and run the product gate
  --phase round2    cumulative 80-example product gate
  --phase round3    cumulative 120-example product gate
  --phase final     open final heldout lane, controls, and claim gates
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _sha  # noqa: E402
from gdpval_factory_proof import language_lora_targets  # noqa: E402
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.db import Database  # noqa: E402
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.code_eval import run_python_function_tests  # noqa: E402


PACKET_DIR = ROOT / "docs/runs/v323_external_coding_domain_20260710"
OUT = ROOT / "docs/runs/v324_cognitive_core_private_coding_20260710"
PACKET_PATH = PACKET_DIR / "packet_locked.json"
MODEL = "google/gemma-4-E4B-it"
SEED = 32301
TRAIN_N = 120
PROBE_N = 18
HELDOUT_N = 36
TRAIN_PATH = OUT / "train_locked.jsonl"
PROBE_PATH = OUT / "probe_locked.json"
HELDOUT_PATH = OUT / "heldout_locked.json"
CORPUS_LOCK = OUT / "CORPUS_LOCK.sha256"
DB_PATH = OUT / "audit.db"
STATE_PATH = OUT / "state.json"


TRAIN_TEMPLATES = (
    "You are extending the {title} integration. Implement transform(values) for this "
    "operator pipeline: {pipeline}.",
    "Complete a private-SDK work item for {title}. The required left-to-right pipeline is "
    "{pipeline}. Write transform(values).",
    "A code review requests a standalone transform(values) using the learned {title} "
    "operators in this order: {pipeline}.",
    "Implement the following {title} sequence job as transform(values): {pipeline}.",
)
HELDOUT_TEMPLATES = (
    "Ship a Python function named transform for an unseen {title} workflow. Apply, in order, "
    "{pipeline}.",
    "The {title} runtime needs a new composition: {pipeline}. Return its complete "
    "transform(values) implementation.",
    "Without restating the handbook, write transform(values) for this {title} chain: "
    "{pipeline}.",
    "Produce the standalone Python implementation for a fresh {title} pipeline. Operators: "
    "{pipeline}.",
)
OUTPUT_CONTRACT = (
    " The input is a list of signed integers and the function must return a new list. "
    "Use only Python built-ins. Output ONLY one ```python code block containing the "
    "complete function, with no prose."
)

GENERAL_CONTROLS = (
    ("Return exactly: GENERAL_ALPHA", "GENERAL_ALPHA"),
    ("What is 7 + 8?", "15"),
    ("Name the opposite of north in one word.", "south"),
    ("Complete 2, 4, 6, 8 with one number.", "10"),
    ("Which is larger, 0.7 or 0.07?", "0.7"),
    ("Return JSON with key ok and boolean true.", '"ok"'),
    ("What color results from mixing blue and yellow?", "green"),
    ("How many days are in a week?", "7"),
    ("Return exactly the lowercase word: ordinary", "ordinary"),
    ("What is 9 multiplied by 6?", "54"),
    ("Name the planet humans live on.", "earth"),
    ("Which comes first alphabetically: apple or pear?", "apple"),
)


def _packet() -> tuple[dict[str, Any], str]:
    packet = json.loads(PACKET_PATH.read_text())
    digest = _sha(packet)
    if digest != (PACKET_DIR / "LOCK.sha256").read_text().strip():
        raise SystemExit("v323 external coding packet lock violation")
    return packet, digest


def _param(primitive: str, rng: random.Random) -> dict[str, int]:
    return {
        "parity_shift": {"boost": rng.randint(-3, 3)},
        "indexed_filter": {"modulus": rng.randint(3, 7)},
        "chunk_rotate": {"width": rng.randint(2, 5)},
        "neighbor_delta": {"bias": rng.randint(-3, 3)},
        "stable_weave": {"pivot": rng.randint(-3, 3)},
        "window_fold": {"width": rng.randint(2, 4)},
    }[primitive]


def _pipeline_signature(pipeline: list[dict[str, Any]]) -> str:
    return "|".join(f"{item['primitive']}:{sorted(item['params'].items())}" for item in pipeline)


def _pipeline_text(packet: dict[str, Any], pipeline: list[dict[str, Any]]) -> str:
    return " -> ".join(
        f"{packet['tokens'][item['primitive']]}("
        + ", ".join(f"{key}={value}" for key, value in item["params"].items()) + ")"
        for item in pipeline
    )


def apply_pipeline(packet: dict[str, Any], pipeline: list[dict[str, Any]],
                   values: list[int]) -> list[int]:
    seq = list(values)
    cfg = packet["config"]
    for item in pipeline:
        primitive, params = item["primitive"], item["params"]
        if primitive == "parity_shift":
            c = cfg[primitive]
            boost = params["boost"]
            seq = [
                x // c["even_divisor"] + c["even_offset"] + boost
                if x % 2 == 0 else x * c["odd_multiplier"] + c["odd_offset"] + boost
                for x in seq
            ]
        elif primitive == "indexed_filter":
            c = cfg[primitive]
            mod = params["modulus"]
            seq = [x for i, x in enumerate(seq)
                   if (c["value_weight"] * abs(x) + c["index_weight"] * i) % mod
                   != c["reject_remainder"]]
        elif primitive == "chunk_rotate":
            width = params["width"]
            out: list[int] = []
            for start in range(0, len(seq), width):
                chunk = seq[start:start + width]
                if len(chunk) > 1:
                    chunk = (chunk[1:] + chunk[:1] if cfg[primitive]["direction"] == "left"
                             else chunk[-1:] + chunk[:-1])
                out.extend(chunk)
            seq = out
        elif primitive == "neighbor_delta":
            if seq:
                old = seq
                bias = params["bias"]
                direction = cfg[primitive]["direction"]
                seq = [cfg[primitive]["first_scale"] * old[0] + bias]
                seq.extend(
                    ((old[i] - old[i - 1]) if direction == "current_minus_previous"
                     else (old[i - 1] - old[i])) + bias
                    for i in range(1, len(old))
                )
        elif primitive == "stable_weave":
            pivot = params["pivot"]
            low = [x for x in seq if x <= pivot]
            high = [x for x in seq if x > pivot]
            first_low = cfg[primitive]["first_group"] == "at_or_below"
            out = []
            i = j = 0
            while i < len(low) or j < len(high):
                order = ("low", "high") if first_low else ("high", "low")
                for group in order:
                    if group == "low" and i < len(low):
                        out.append(low[i]); i += 1
                    elif group == "high" and j < len(high):
                        out.append(high[j]); j += 1
            seq = out
        elif primitive == "window_fold":
            width = params["width"]
            c = cfg[primitive]
            limit = len(seq) if c["include_partial"] else max(0, len(seq) - width + 1)
            windows = [seq[i:i + width] for i in range(limit)]
            if c["mode"] == "sum":
                seq = [sum(window) for window in windows]
            else:
                seq = [sum(value if j % 2 == 0 else -value
                           for j, value in enumerate(window)) for window in windows]
        else:  # pragma: no cover - packet validator fixes the primitive set
            raise ValueError(primitive)
    return seq


def reference_code(packet: dict[str, Any], pipeline: list[dict[str, Any]]) -> str:
    cfg = packet["config"]
    lines = ["def transform(values):", "    seq = list(values)"]
    for index, item in enumerate(pipeline):
        primitive, params = item["primitive"], item["params"]
        lines.append(f"    # learned operator {index + 1}")
        if primitive == "parity_shift":
            c, boost = cfg[primitive], params["boost"]
            lines.append(
                "    seq = [(x // " + str(c["even_divisor"]) + " + (" +
                str(c["even_offset"]) + ") + (" + str(boost) + ") if x % 2 == 0 else "
                "x * " + str(c["odd_multiplier"]) + " + (" + str(c["odd_offset"]) +
                ") + (" + str(boost) + ")) for x in seq]"
            )
        elif primitive == "indexed_filter":
            c, mod = cfg[primitive], params["modulus"]
            lines.append(
                f"    seq = [x for i, x in enumerate(seq) if ({c['value_weight']} * abs(x) "
                f"+ {c['index_weight']} * i) % {mod} != {c['reject_remainder']}]"
            )
        elif primitive == "chunk_rotate":
            width = params["width"]
            lines.extend(["    out = []", f"    for start in range(0, len(seq), {width}):",
                          f"        chunk = seq[start:start + {width}]", "        if len(chunk) > 1:"])
            lines.append("            chunk = chunk[1:] + chunk[:1]" if
                         cfg[primitive]["direction"] == "left" else
                         "            chunk = chunk[-1:] + chunk[:-1]")
            lines.extend(["        out.extend(chunk)", "    seq = out"])
        elif primitive == "neighbor_delta":
            bias = params["bias"]
            expr = ("old[i] - old[i - 1]" if
                    cfg[primitive]["direction"] == "current_minus_previous" else
                    "old[i - 1] - old[i]")
            lines.extend([
                "    if seq:", "        old = seq",
                f"        seq = [{cfg[primitive]['first_scale']} * old[0] + ({bias})]",
                f"        seq.extend(({expr}) + ({bias}) for i in range(1, len(old)))",
            ])
        elif primitive == "stable_weave":
            pivot = params["pivot"]
            first_low = cfg[primitive]["first_group"] == "at_or_below"
            order = (("low", "high") if first_low else ("high", "low"))
            lines.extend([
                f"    low = [x for x in seq if x <= {pivot}]",
                f"    high = [x for x in seq if x > {pivot}]",
                "    out = []", "    i = j = 0",
                "    while i < len(low) or j < len(high):",
            ])
            for group in order:
                if group == "low":
                    lines.extend(["        if i < len(low):", "            out.append(low[i])",
                                  "            i += 1"])
                else:
                    lines.extend(["        if j < len(high):", "            out.append(high[j])",
                                  "            j += 1"])
            lines.append("    seq = out")
        elif primitive == "window_fold":
            width, c = params["width"], cfg[primitive]
            limit = "len(seq)" if c["include_partial"] else f"max(0, len(seq) - {width} + 1)"
            if c["mode"] == "sum":
                lines.append(f"    seq = [sum(seq[i:i + {width}]) for i in range({limit})]")
            else:
                lines.append(
                    "    seq = [sum(value if j % 2 == 0 else -value for j, value in "
                    f"enumerate(seq[i:i + {width}])) for i in range({limit})]"
                )
    lines.append("    return seq")
    return "```python\n" + "\n".join(lines) + "\n```"


def _test_inputs(seed: int) -> list[list[int]]:
    rng = random.Random(seed)
    cases = [[], [0], [1], [-1, 0, 1], [2, -3, 4, -5]]
    for length in (3, 6, 10, 12):
        cases.append([rng.randint(-12, 12) for _ in range(length)])
    return cases


def _make_tasks(packet: dict[str, Any]) -> tuple[list[dict], list[dict], list[dict]]:
    rng = random.Random(SEED)
    primitives = list(packet["tokens"])
    seen: set[str] = set()

    def one(split: str, index: int, depth: int, template: str) -> dict[str, Any]:
        for attempt in range(100):
            first = primitives[(index + attempt) % len(primitives)]
            rest = [p for p in primitives if p != first]
            rng.shuffle(rest)
            chosen = [first] + rest[:depth - 1]
            pipeline = [{"primitive": p, "params": _param(p, rng)} for p in chosen]
            signature = _pipeline_signature(pipeline)
            if signature not in seen:
                seen.add(signature)
                break
        else:
            raise RuntimeError("could not generate a unique pipeline")
        pipeline_text = _pipeline_text(packet, pipeline)
        prompt = template.format(title=packet["title"], pipeline=pipeline_text) + OUTPUT_CONTRACT
        inputs = _test_inputs(SEED * 1000 + len(seen))
        tests = [{"args": [values], "expected": apply_pipeline(packet, pipeline, values)}
                 for values in inputs]
        return {
            "id": f"{split}_{index + 1:03d}", "split": split,
            "pipeline": pipeline, "pipeline_signature": signature,
            "prompt": prompt, "ideal_output": reference_code(packet, pipeline),
            "python_tests": {"entry_point": "transform", "cases": tests},
        }

    train: list[dict] = []
    for i in range(TRAIN_N):
        round_no = i // 40 + 1
        depth = (1 + (i % 2)) if round_no == 1 else (3 if round_no == 2 else 4 + (i % 2))
        row = one("train", i, depth, TRAIN_TEMPLATES[i % len(TRAIN_TEMPLATES)])
        row["round"] = round_no
        train.append(row)
    probe = [one("probe", i, 2 + (i % 3), HELDOUT_TEMPLATES[i % len(HELDOUT_TEMPLATES)])
             for i in range(PROBE_N)]
    heldout = [one("heldout", i, 3 + (i % 3),
                   HELDOUT_TEMPLATES[(i + 1) % len(HELDOUT_TEMPLATES)])
               for i in range(HELDOUT_N)]
    return train, probe, heldout


def _task_hashes(train: list[dict], probe: list[dict], heldout: list[dict]) -> dict[str, str]:
    return {"train": _sha(train), "probe": _sha(probe), "heldout": _sha(heldout)}


def _load_tasks() -> tuple[list[dict], list[dict], list[dict], dict[str, str]]:
    train = [json.loads(line) for line in TRAIN_PATH.read_text().splitlines() if line.strip()]
    probe = json.loads(PROBE_PATH.read_text())
    heldout = json.loads(HELDOUT_PATH.read_text())
    hashes = _task_hashes(train, probe, heldout)
    if _sha(hashes) != CORPUS_LOCK.read_text().strip():
        raise SystemExit("v324 coding corpus lock violation")
    return train, probe, heldout, hashes


def corpus_phase() -> None:
    if CORPUS_LOCK.exists() or DB_PATH.exists():
        raise SystemExit("v324 corpus or audit database already exists")
    packet, packet_hash = _packet()
    train, probe, heldout = _make_tasks(packet)
    OUT.mkdir(parents=True, exist_ok=True)
    # Verify every reference program against all hidden cases before freezing.
    for row in train + probe + heldout:
        result = run_python_function_tests(
            row["ideal_output"], entry_point="transform",
            cases=row["python_tests"]["cases"],
        )
        if not result["passed"]:
            raise SystemExit(f"invalid reference program {row['id']}: {result}")
    TRAIN_PATH.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in train))
    PROBE_PATH.write_text(json.dumps(probe, indent=2, ensure_ascii=False) + "\n")
    HELDOUT_PATH.write_text(json.dumps(heldout, indent=2, ensure_ascii=False) + "\n")
    hashes = _task_hashes(train, probe, heldout)
    CORPUS_LOCK.write_text(_sha(hashes) + "\n")

    db = Database(DB_PATH, embed_dim=8)
    pack_id = db.create_domain_pack("private post-authored coding capability")
    for row in probe:
        db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,"
            "rubric_json,locked) VALUES (?,?,?,?,1)",
            (pack_id, row["prompt"], "", json.dumps({"python_tests": row["python_tests"]})),
        )
    db.conn.commit()
    db.close()
    state = {"protocol": "private_coding_continual_learning_v1", "pack_id": pack_id,
             "rounds": [], "packet_sha256": packet_hash, "task_hashes": hashes}
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")
    counts = {
        "train_rounds": Counter(row["round"] for row in train),
        "train_operator_uses": Counter(item["primitive"] for row in train
                                       for item in row["pipeline"]),
        "probe_operator_uses": Counter(item["primitive"] for row in probe
                                       for item in row["pipeline"]),
        "heldout_operator_uses": Counter(item["primitive"] for row in heldout
                                         for item in row["pipeline"]),
    }
    prereg = {
        "protocol": state["protocol"], "created_before_local_model_load": True,
        "external_packet_sha256": packet_hash, "task_hashes": hashes,
        "model": MODEL, "seed": SEED,
        "splits": {"train": TRAIN_N, "probe_gate": PROBE_N, "heldout": HELDOUT_N},
        "training": "three cumulative product-gated rounds: 40, 80, 120 verified corrections",
        "evaluation": "greedy code generation; nine hidden JSON cases per task; no handbook/retrieval",
        "primary_gate": "final heldout gain >= 0.25, final exact >= 0.60",
        "retention_gate": "general control loss <= 0.05 and prior symbolic tools unchanged",
        "anti_overfit": [
            "packet authored after harness structure; local model not loaded",
            "all reference programs execution-verified before freeze",
            "pipeline signatures disjoint across train/probe/heldout",
            "probe gates but never trains; heldout never gates",
            "production source contains none of the fictional tokens",
        ],
        "claim_boundary": (
            "private SDK composition with executable tests; not arbitrary software engineering, "
            "repository editing, debugging, or broad frontier parity"
        ),
        "counts": {key: dict(value) for key, value in counts.items()},
    }
    (OUT / "preregistration.json").write_text(json.dumps(prereg, indent=2) + "\n")
    print(json.dumps({"status": "frozen", "packet_sha256": packet_hash,
                      "task_hashes": hashes, "counts": prereg["counts"]}, indent=2), flush=True)


def _settings() -> Settings:
    return Settings(
        db_path=str(DB_PATH),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          quantization="bf16", temperature=0.0, max_new_tokens=900),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(
            registry_dir=str(OUT / "adapters"), train_epochs=3,
            train_lr=2e-4, lora_r=16, replay_anchors=0,
        ),
    )


def _make_engine(seed: int) -> Engine:
    engine = Engine(_settings())
    targets = language_lora_targets(engine.llm, include_mlp=True) or None
    engine.controller.trainer.target_modules = targets
    engine.controller.trainer.seed = seed
    engine.controller.trainer.max_length = 1536
    return engine


def _evaluate_code(engine: Engine, tasks: list[dict], label: str) -> dict[str, Any]:
    rows = []
    for index, row in enumerate(tasks):
        started = time.time()
        completion = engine.llm.generate("QUESTION: " + row["prompt"], max_new_tokens=900)
        result = run_python_function_tests(
            completion, entry_point="transform", cases=row["python_tests"]["cases"],
        )
        score = result["pass_count"] / result["total"] if result["total"] else 0.0
        rows.append({"id": row["id"], "passed": result["passed"],
                     "score": round(score, 3), "test_result": result,
                     "completion": completion[:16000],
                     "latency_s": round(time.time() - started, 2)})
        print(f"[{label}] {index + 1}/{len(tasks)} {row['id']}: "
              f"{'PASS' if result['passed'] else 'FAIL'} ({score:.3f})", flush=True)
    exact = sum(bool(row["passed"]) for row in rows) / len(rows)
    test_score = sum(row["score"] for row in rows) / len(rows)
    return {"label": label, "n": len(rows), "exact_accuracy": round(exact, 3),
            "mean_hidden_test_score": round(test_score, 3), "rows": rows}


def _evaluate_general(engine: Engine, label: str) -> dict[str, Any]:
    rows = []
    for prompt, expected in GENERAL_CONTROLS:
        answer = engine.llm.generate("QUESTION: " + prompt, max_new_tokens=180)
        passed = expected.casefold() in answer.casefold()
        rows.append({"prompt": prompt, "expected": expected, "answer": answer,
                     "passed": passed})
    return {"label": label, "n": len(rows),
            "accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "rows": rows}


def _ensure_prior_tools(engine: Engine, pack_id: int) -> None:
    count = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM learned_tool WHERE domain_pack_id=? AND kind='formula_expr'",
        (pack_id,),
    ).fetchone()["c"]
    if count:
        return
    numeric = json.loads((ROOT / "docs/runs/v319_cognitive_core_formula_compiler_20260710/"
                          "formula_spec_locked.json").read_text())["spec"]
    classification = json.loads((ROOT / "docs/runs/v322_cognitive_core_sequential_tools_20260710/"
                                   "varnholt_formula_spec_locked.json").read_text())["spec"]
    engine.install_formula_tool(
        pack_id, name="Brenwick Cask Tempering Index", spec=numeric,
        triggers=["Brenwick", "Cask", "Tempering", "Index"],
    )
    engine.install_formula_tool(
        pack_id, name="Varnholt Grain Silos Classification", spec=classification,
        triggers=["Varnholt", "Grain", "Silos", "classification", "verdict"],
    )


def _evaluate_prior_tools(engine: Engine, pack_id: int, label: str) -> dict[str, Any]:
    held = json.loads((ROOT / "docs/runs/v317_cognitive_core_multidomain_20260710/"
                       "heldout_locked.json").read_text())
    rows = []
    for row in held:
        if row["domain_id"] not in {"brenwick_cask_tempering", "varnholt_grain_silos"}:
            continue
        answer = engine.ask(row["prompt"], domain_pack_id=pack_id)
        passed = (answer.get("route") == "tool" and
                  (row["expected"] in answer["answer"] if isinstance(row["expected"], str)
                   else abs(float(answer["answer"].split("=")[-1].split()[0])
                            - float(row["expected"])) <= 0.01))
        rows.append({"id": row["id"], "domain_id": row["domain_id"],
                     "answer": answer, "passed": passed})
    return {"label": label, "n": len(rows),
            "accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "rows": rows}


def baseline_phase() -> None:
    _, probe, heldout, hashes = _load_tasks()
    if (OUT / "baseline.json").exists():
        raise SystemExit("v324 baseline already exists")
    state = json.loads(STATE_PATH.read_text())
    engine = _make_engine(SEED)
    engine.llm.set_adapter(None)
    _ensure_prior_tools(engine, state["pack_id"])
    results = {
        "protocol": state["protocol"], "task_hashes": hashes,
        "probe": _evaluate_code(engine, probe, "probe_base"),
        "heldout": _evaluate_code(engine, heldout, "heldout_base"),
        "general": _evaluate_general(engine, "general_base"),
        "prior_tools": _evaluate_prior_tools(engine, state["pack_id"], "prior_tools_base"),
    }
    (OUT / "baseline.json").write_text(json.dumps(results, indent=2) + "\n")
    engine.close()
    print(json.dumps({key: ({k: v for k, v in value.items() if k != "rows"}
                            if isinstance(value, dict) else value)
                      for key, value in results.items() if key not in {"task_hashes"}},
                     indent=2), flush=True)


def round_phase(round_no: int) -> None:
    train, _, _, hashes = _load_tasks()
    if not (OUT / "baseline.json").exists():
        raise SystemExit("run baseline before training")
    state = json.loads(STATE_PATH.read_text())
    done = {item["round"] for item in state["rounds"]}
    if round_no in done:
        raise SystemExit(f"round {round_no} already completed")
    if round_no > 1 and round_no - 1 not in done:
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
        lambda ex: run_python_function_tests(
            ex["ideal_output"], entry_point="transform",
            cases=ex["task"]["python_tests"]["cases"],
        )["passed"],
    )
    started = time.time()
    gate = engine.controller.train_and_gate(pack_id)
    elapsed = round((time.time() - started) / 60, 2)
    adapter_path = engine.llm.active_adapter
    if adapter_path:
        ignore = Path(adapter_path) / ".gitignore"
        ignore.write_text("adapter_model.safetensors\n")
    record = {"round": round_no, "new_examples": len(wanted), "staged": staged,
              "cumulative_examples": engine.db.conn.execute(
                  "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=?",
                  (pack_id,),
              ).fetchone()["c"],
              "gate": gate, "elapsed_minutes": elapsed,
              "active_adapter": adapter_path, "task_hashes": hashes}
    state["rounds"].append(record)
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")
    (OUT / f"round{round_no}.json").write_text(json.dumps(record, indent=2) + "\n")
    engine.close()
    print(json.dumps({"round": round_no, "staged": staged,
                      "cumulative_examples": record["cumulative_examples"],
                      "gate_status": gate.get("status"),
                      "baseline": gate.get("baseline"), "candidate": gate.get("candidate"),
                      "score_gates": gate.get("score_gates"),
                      "elapsed_minutes": elapsed}, indent=2), flush=True)


def final_phase() -> None:
    _, _, heldout, hashes = _load_tasks()
    baseline = json.loads((OUT / "baseline.json").read_text())
    state = json.loads(STATE_PATH.read_text())
    if {item["round"] for item in state["rounds"]} != {1, 2, 3}:
        raise SystemExit("all three preregistered rounds must finish before final evaluation")
    if (OUT / "results.json").exists():
        raise SystemExit("v324 final results already exist")
    engine = _make_engine(SEED + 99)
    pack_id = state["pack_id"]
    final = _evaluate_code(engine, heldout, "heldout_final_champion")
    general = _evaluate_general(engine, "general_final")
    prior = _evaluate_prior_tools(engine, pack_id, "prior_tools_final")
    champion = engine.db.conn.execute(
        "SELECT id,name,path,status FROM adapter WHERE domain_pack_id=? AND status='champion' "
        "ORDER BY id DESC LIMIT 1", (pack_id,),
    ).fetchone()
    engine.close()
    base_exact = baseline["heldout"]["exact_accuracy"]
    base_score = baseline["heldout"]["mean_hidden_test_score"]
    exact_gain = round(final["exact_accuracy"] - base_exact, 3)
    test_gain = round(final["mean_hidden_test_score"] - base_score, 3)
    general_loss = round(baseline["general"]["accuracy"] - general["accuracy"], 3)
    gates = {
        "heldout_exact_gain_at_least_0_25": exact_gain >= 0.25,
        "heldout_exact_at_least_0_60": final["exact_accuracy"] >= 0.60,
        "hidden_test_score_improved": test_gain > 0,
        "general_loss_at_most_0_05": general_loss <= 0.05,
        "prior_symbolic_tools_unchanged": prior["accuracy"] == baseline["prior_tools"]["accuracy"],
        "champion_exists": champion is not None,
        "all_rounds_product_gated": all(item["gate"].get("status") in
                                         {"deployed", "rolled_back"}
                                         for item in state["rounds"]),
    }
    results = {
        "protocol": state["protocol"], "task_hashes": hashes,
        "external_packet_sha256": state["packet_sha256"], "model": MODEL,
        "n_train": TRAIN_N, "n_probe": PROBE_N, "n_heldout": HELDOUT_N,
        "rounds": [{key: item[key] for key in
                    ("round", "new_examples", "cumulative_examples", "elapsed_minutes")}
                   | {"gate_status": item["gate"].get("status"),
                      "baseline": item["gate"].get("baseline"),
                      "candidate": item["gate"].get("candidate")}
                   for item in state["rounds"]],
        "baseline_heldout_exact": base_exact,
        "final_heldout_exact": final["exact_accuracy"], "heldout_exact_gain": exact_gain,
        "baseline_hidden_test_score": base_score,
        "final_hidden_test_score": final["mean_hidden_test_score"],
        "hidden_test_score_gain": test_gain,
        "baseline_general": baseline["general"]["accuracy"],
        "final_general": general["accuracy"], "general_loss": general_loss,
        "baseline_prior_tools": baseline["prior_tools"]["accuracy"],
        "final_prior_tools": prior["accuracy"],
        "champion": dict(champion) if champion else None,
        "final_evaluation": final, "general_final": general,
        "prior_tools_final": prior, "gates": gates, "passed": all(gates.values()),
        "claim_boundary": (
            "private SDK operator composition with executable hidden tests; does not establish "
            "arbitrary coding, repository-scale work, debugging, or frontier parity"
        ),
    }
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({key: results[key] for key in (
        "passed", "baseline_heldout_exact", "final_heldout_exact", "heldout_exact_gain",
        "baseline_hidden_test_score", "final_hidden_test_score", "hidden_test_score_gain",
        "baseline_general", "final_general", "general_loss",
        "baseline_prior_tools", "final_prior_tools", "rounds", "gates",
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
