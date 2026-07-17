"""Source-update audit for the generic verified formula tool.

A deterministic, domain-neutral mutator changes the first eligible numeric
constant that appears uniquely in both the external source and expression. The
compiler sees the updated source and updated TRAIN examples only. Evaluation
opens held-out inputs only after the replacement spec is locked.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _call, _sha  # noqa: E402
from cognitive_core_multidomain_audit import OUT as V317, _effective_packet  # noqa: E402
from cognitive_core_formula_compiler_audit import OUT as V319  # noqa: E402
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.formula_skill import (  # noqa: E402
    compile_formula_spec, evaluate_expression, execute_formula_spec,
    validate_formula_spec,
)


OUT = ROOT / "docs/runs/v320_cognitive_core_formula_update_20260710"
COMPILER_MODEL = "google/gemini-2.5-pro"
SPEC_PATH = OUT / "updated_formula_spec_locked.json"
LOCK_PATH = OUT / "LOCK.sha256"


def _numeric_domain() -> tuple[dict[str, Any], str]:
    packet, _, effective_hash = _effective_packet()
    return next(item for item in packet["domains"] if item["kind"] == "numeric"), effective_hash


def _mutate_first_unique_constant(source: str, expression: Any) -> tuple[str, Any, dict[str, Any]]:
    mutated = copy.deepcopy(expression)
    candidates: list[tuple[list[Any], float]] = []

    def walk(node: Any, path: list[Any]) -> None:
        if isinstance(node, bool):
            return
        if isinstance(node, (int, float)):
            text = str(node)
            if 0.1 <= abs(float(node)) < 10 and source.count(text) == 1:
                candidates.append((path, float(node)))
            return
        if isinstance(node, list):
            for index, child in enumerate(node):
                walk(child, path + [index])
        elif isinstance(node, dict):
            for key, child in node.items():
                walk(child, path + [key])

    walk(mutated, [])
    if not candidates:
        raise RuntimeError("no uniquely source-bound numeric constant to mutate")
    _first_path, old = candidates[0]
    new = round(old + 0.06, 2)
    paths = [path for path, value in candidates if value == old]
    for path in paths:
        cursor = mutated
        for part in path[:-1]:
            cursor = cursor[part]
        cursor[path[-1]] = new
    old_text = str(int(old)) if old.is_integer() else str(old)
    new_text = str(int(new)) if new.is_integer() else str(new)
    if source.count(old_text) != 1:
        raise RuntimeError("selected constant is not unique in source")
    updated_source = (
        "AUTHORITATIVE UPDATE v2 — this replaces the prior formula in full.\n"
        + source.replace(old_text, new_text, 1)
    )
    return updated_source, mutated, {"paths": paths, "occurrences": len(paths),
                                     "old": old, "new": new,
                                     "source_old": old_text, "source_new": new_text}


def _training_inputs(domain_id: str) -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in (V317 / "corpus_locked.jsonl").read_text().splitlines()
            if line.strip()]
    return [row["values"] for row in rows if row["domain_id"] == domain_id]


def compile_phase() -> dict[str, Any]:
    if LOCK_PATH.exists():
        raise SystemExit(f"updated spec already frozen at {SPEC_PATH}")
    domain, effective_hash = _numeric_domain()
    source, oracle, mutation = _mutate_first_unique_constant(domain["source"], domain["oracle"])
    inputs = _training_inputs(domain["id"])
    examples = [{"inputs": values, "expected": evaluate_expression(oracle, values)}
                for values in inputs]
    OUT.mkdir(parents=True, exist_ok=True)
    prereg = {
        "protocol": "verified_formula_source_update_v1",
        "created_before_compiler_output": True,
        "created_before_heldout_read": True,
        "effective_external_packet_sha256": effective_hash,
        "prior_formula_spec_sha256": (V319 / "LOCK.sha256").read_text().strip(),
        "mutation": mutation,
        "updated_source_sha256": _sha(source),
        "updated_training_examples_sha256": _sha(examples),
        "updated_training_examples": len(examples),
        "compiler_model": COMPILER_MODEL,
        "gates": "new spec >=0.90; old spec <=0.25 against v2; Engine new route >=0.90",
    }
    (OUT / "preregistration.json").write_text(json.dumps(prereg, indent=2) + "\n")
    (OUT / "updated_source.txt").write_text(source + "\n")

    responses = []
    def generate(prompt: str, **kwargs) -> str:
        response = _call(COMPILER_MODEL, prompt,
                         max_tokens=min(int(kwargs.get("max_new_tokens", 1800)), 3000),
                         reasoning_effort="low")
        responses.append(response)
        (OUT / f"compiler_response_{len(responses)}.json").write_text(
            json.dumps(response, indent=2, ensure_ascii=False) + "\n")
        return response["content"]

    spec = compile_formula_spec(
        source, examples, generate, unit=domain["unit"],
        output_label="Tempering Index", tolerance=domain["tolerance"], retries=2,
    )
    payload = {
        "protocol": prereg["protocol"], "preregistration_sha256": _sha(prereg),
        "effective_external_packet_sha256": effective_hash,
        "mutation": mutation, "updated_source_sha256": _sha(source),
        "compiler_models": sorted({r.get("model_returned") or COMPILER_MODEL for r in responses}),
        "compiler_calls": [{key: response.get(key) for key in
                            ("model_requested", "model_returned", "usage", "latency_s")}
                           for response in responses],
        "spec": spec,
    }
    digest = _sha(payload)
    SPEC_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    LOCK_PATH.write_text(digest + "\n")
    print(json.dumps({"status": "frozen", "updated_spec_sha256": digest,
                      "mutation": mutation, "verification": spec["verification"]},
                     indent=2), flush=True)
    return payload


def _parse_answer(text: str) -> float | None:
    import re
    matches = re.findall(r"-?\d+(?:[.,]\d+)?", text or "")
    return float(matches[-1].replace(",", ".")) if matches else None


def eval_phase() -> dict[str, Any]:
    payload = json.loads(SPEC_PATH.read_text())
    if _sha(payload) != LOCK_PATH.read_text().strip():
        raise SystemExit("updated formula lock violation")
    domain, effective_hash = _numeric_domain()
    if effective_hash != payload["effective_external_packet_sha256"]:
        raise SystemExit("external packet binding mismatch")
    source, updated_oracle, mutation = _mutate_first_unique_constant(domain["source"], domain["oracle"])
    if mutation != payload["mutation"] or _sha(source) != payload["updated_source_sha256"]:
        raise SystemExit("mutation replay mismatch")
    new_spec = validate_formula_spec(payload["spec"])
    old_payload = json.loads((V319 / "formula_spec_locked.json").read_text())
    if _sha(old_payload) != (V319 / "LOCK.sha256").read_text().strip():
        raise SystemExit("prior formula lock violation")
    old_spec = validate_formula_spec(old_payload["spec"])
    heldout = json.loads((V317 / "heldout_locked.json").read_text())
    cases = [row for row in heldout if row["domain_id"] == domain["id"]]
    rows = []
    for case in cases:
        expected = evaluate_expression(updated_oracle, case["values"])
        old_value = evaluate_expression(old_spec["expression"], case["values"])
        direct = execute_formula_spec(new_spec, case["prompt"])
        rows.append({"case_id": case["id"], "expected_v2": expected,
                     "old_value": old_value, "new_result": direct,
                     "old_passed": abs(old_value - expected) <= new_spec["tolerance"],
                     "new_passed": direct.get("ok") and
                         abs(direct["value"] - expected) <= new_spec["tolerance"]})

    with tempfile.TemporaryDirectory(prefix="formula_update_") as work:
        engine = Engine(Settings(
            db_path=str(Path(work) / "core.db"), model=ModelConfig(runtime="stub"),
            embedding=EmbeddingConfig(runtime="stub", dim=8),
            grader=GraderConfig(runtime="stub"),
            adapter=AdapterConfig(registry_dir=str(Path(work) / "adapters")),
        ))
        pack = engine.db.create_domain_pack("formula update")
        old_tool = engine.install_formula_tool(
            pack, name=domain["title"] + " v1", spec=old_spec,
            triggers=[domain["title"], "tempering", "index"],
        )
        engine.db.conn.execute("UPDATE learned_tool SET enabled=0 WHERE id=?",
                               (old_tool["tool_id"],))
        new_tool = engine.install_formula_tool(
            pack, name=domain["title"] + " v2", spec=new_spec,
            triggers=[domain["title"], "tempering", "index"],
        )
        engine_rows = []
        for case, row in zip(cases, rows):
            answer = engine.ask(case["prompt"], domain_pack_id=pack)
            parsed = _parse_answer(answer["answer"])
            passed = (answer["route"] == "tool" and parsed is not None
                      and abs(parsed - row["expected_v2"]) <= new_spec["tolerance"])
            engine_rows.append({"case_id": case["id"], "answer": answer,
                                "parsed": parsed, "passed": passed})
        enabled = [dict(row) for row in engine.db.conn.execute(
            "SELECT id, name, enabled FROM learned_tool ORDER BY id"
        ).fetchall()]
        engine.close()

    new_accuracy = round(sum(row["new_passed"] for row in rows) / len(rows), 3)
    old_accuracy = round(sum(row["old_passed"] for row in rows) / len(rows), 3)
    engine_accuracy = round(sum(row["passed"] for row in engine_rows) / len(engine_rows), 3)
    results = {
        "protocol": payload["protocol"], "updated_spec_sha256": _sha(payload),
        "mutation": mutation, "n": len(rows),
        "old_spec_accuracy_on_v2": old_accuracy,
        "new_spec_accuracy_on_v2": new_accuracy,
        "engine_replacement_accuracy": engine_accuracy,
        "installed_tools": enabled, "rows": rows, "engine_rows": engine_rows,
        "gates": {
            "new_spec": new_accuracy >= 0.90,
            "old_spec_discriminated": old_accuracy <= 0.25,
            "engine_replacement": engine_accuracy >= 0.90,
            "one_enabled_tool": sum(item["enabled"] for item in enabled) == 1,
        },
    }
    results["passed"] = all(results["gates"].values())
    (OUT / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: results[key] for key in (
        "passed", "mutation", "n", "old_spec_accuracy_on_v2",
        "new_spec_accuracy_on_v2", "engine_replacement_accuracy", "gates",
    )}, indent=2), flush=True)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("compile", "eval"), required=True)
    args = parser.parse_args()
    compile_phase() if args.phase == "compile" else eval_phase()


if __name__ == "__main__":
    main()
