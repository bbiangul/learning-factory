"""Compile and verify a reusable formula skill from v316 source material.

The compiler sees the external handbook card and frozen TRAIN examples only. It
never reads the author oracle or held-out rows during `--phase compile`. A
frontier model may propose the JSON expression; the bounded production verifier
admits it only if every training example passes. `--phase eval` then measures the
locked expression on natural-language held-out prompts and through Engine routing.
"""
from __future__ import annotations

import argparse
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
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.formula_skill import (  # noqa: E402
    compile_formula_spec, execute_formula_spec, validate_formula_spec,
)


OUT = ROOT / "docs/runs/v319_cognitive_core_formula_compiler_20260710"
COMPILER_MODEL = "google/gemini-2.5-pro"
SPEC_PATH = OUT / "formula_spec_locked.json"
LOCK_PATH = OUT / "LOCK.sha256"


def _material() -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    packet, _, effective_hash = _effective_packet()
    domain = next(item for item in packet["domains"] if item["kind"] == "numeric")
    train_rows = [
        json.loads(line) for line in (V317 / "corpus_locked.jsonl").read_text().splitlines()
        if line.strip()
    ]
    examples = [
        {"inputs": row["values"], "expected": row["expected"]}
        for row in train_rows if row["domain_id"] == domain["id"]
    ]
    return domain, examples, effective_hash


def compile_phase() -> dict[str, Any]:
    if LOCK_PATH.exists():
        raise SystemExit(f"formula spec already frozen at {SPEC_PATH}")
    domain, examples, effective_hash = _material()
    OUT.mkdir(parents=True, exist_ok=True)
    v317_prereg = json.loads((V317 / "preregistration.json").read_text())
    prereg = {
        "protocol": "verified_formula_compiler_v1",
        "created_before_compiler_output": True,
        "created_before_heldout_read": True,
        "compiler_model": COMPILER_MODEL,
        "effective_external_packet_sha256": effective_hash,
        "source_sha256": _sha(domain["source"]),
        "training_examples_sha256": _sha(examples),
        "training_examples": len(examples),
        "heldout_sha256_from_prior_preregistration": v317_prereg["heldout_sha256"],
        "compiler_input": "authoritative source plus frozen training examples only",
        "admission": "bounded expression and 144/144 deterministic training verification",
        "heldout_gate": "natural prompt execution >= 0.90 and Engine route >= 0.90",
        "claim_boundary": "formula DSL only; not universal program synthesis",
    }
    (OUT / "preregistration.json").write_text(json.dumps(prereg, indent=2) + "\n")

    responses = []
    def generate(prompt: str, **kwargs) -> str:
        response = _call(
            COMPILER_MODEL, prompt,
            max_tokens=min(int(kwargs.get("max_new_tokens", 1800)), 3000),
            reasoning_effort="low",
        )
        responses.append(response)
        (OUT / f"compiler_response_{len(responses)}.json").write_text(
            json.dumps(response, indent=2, ensure_ascii=False) + "\n"
        )
        return response["content"]

    spec = compile_formula_spec(
        domain["source"], examples, generate,
        unit=domain["unit"], output_label="Tempering Index",
        tolerance=domain["tolerance"], retries=2,
    )
    # Preserve provenance alongside the deployable fields; validation ignores it
    # when the spec is installed and re-checks the executable core.
    payload = {
        "protocol": prereg["protocol"],
        "effective_external_packet_sha256": effective_hash,
        "compiler_models": sorted({r.get("model_returned") or COMPILER_MODEL for r in responses}),
        "compiler_calls": [
            {key: response.get(key) for key in
             ("model_requested", "model_returned", "usage", "latency_s")}
            for response in responses
        ],
        "spec": spec,
    }
    digest = _sha(payload)
    SPEC_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    LOCK_PATH.write_text(digest + "\n")
    print(json.dumps({
        "status": "frozen", "formula_spec_sha256": digest,
        "compiler_models": payload["compiler_models"],
        "verification": spec["verification"],
        "expression_nodes_bounded": True,
    }, indent=2), flush=True)
    return payload


def eval_phase() -> dict[str, Any]:
    payload = json.loads(SPEC_PATH.read_text())
    if _sha(payload) != LOCK_PATH.read_text().strip():
        raise SystemExit("formula spec lock violation")
    spec = validate_formula_spec(payload["spec"])
    domain, _, effective_hash = _material()
    if payload["effective_external_packet_sha256"] != effective_hash:
        raise SystemExit("external packet binding mismatch")
    heldout = json.loads((V317 / "heldout_locked.json").read_text())
    cases = [row for row in heldout if row["domain_id"] == domain["id"]]

    direct_rows = []
    for case in cases:
        result = execute_formula_spec(spec, case["prompt"])
        parsed = result.get("value") if result.get("ok") else None
        passed = parsed is not None and abs(parsed - case["expected"]) <= spec["tolerance"]
        direct_rows.append({"case_id": case["id"], "template_index": case["template_index"],
                            "expected": case["expected"], "result": result,
                            "passed": passed})

    with tempfile.TemporaryDirectory(prefix="formula_engine_") as work:
        settings = Settings(
            db_path=str(Path(work) / "core.db"), model=ModelConfig(runtime="stub"),
            embedding=EmbeddingConfig(runtime="stub", dim=8),
            grader=GraderConfig(runtime="stub"),
            adapter=AdapterConfig(registry_dir=str(Path(work) / "adapters")),
        )
        engine = Engine(settings)
        pack = engine.db.create_domain_pack("externally authored numeric work")
        installed = engine.install_formula_tool(
            pack, name=domain["title"] + " Tempering Index", spec=spec,
            triggers=[domain["title"], "tempering", "index"],
        )
        engine_rows = []
        for case in cases:
            answer = engine.ask(case["prompt"], domain_pack_id=pack)
            numbers = __import__("re").findall(r"-?\d+(?:[.,]\d+)?", answer["answer"])
            parsed = float(numbers[-1].replace(",", ".")) if numbers else None
            passed = (answer["route"] == "tool" and parsed is not None
                      and abs(parsed - case["expected"]) <= spec["tolerance"])
            engine_rows.append({"case_id": case["id"], "expected": case["expected"],
                                "answer": answer, "parsed": parsed, "passed": passed})
        learned_tool_count = engine.db.conn.execute(
            "SELECT COUNT(*) c FROM learned_tool WHERE kind='formula_expr'"
        ).fetchone()["c"]
        engine.close()

    direct_accuracy = round(sum(row["passed"] for row in direct_rows) / len(direct_rows), 3)
    engine_accuracy = round(sum(row["passed"] for row in engine_rows) / len(engine_rows), 3)
    results = {
        "protocol": payload["protocol"],
        "formula_spec_sha256": _sha(payload),
        "n": len(cases),
        "direct_natural_prompt_accuracy": direct_accuracy,
        "engine_tool_route_accuracy": engine_accuracy,
        "learned_tool_count": learned_tool_count,
        "direct_rows": direct_rows,
        "engine_rows": engine_rows,
        "gates": {
            "training_verification_144_of_144": payload["spec"]["verification"] == {
                "passed": 144, "total": 144,
            },
            "heldout_direct": direct_accuracy >= 0.90,
            "heldout_engine": engine_accuracy >= 0.90,
        },
    }
    results["passed"] = all(results["gates"].values())
    (OUT / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: results[key] for key in (
        "passed", "n", "direct_natural_prompt_accuracy", "engine_tool_route_accuracy",
        "learned_tool_count", "gates",
    )}, indent=2), flush=True)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("compile", "eval"), required=True)
    args = parser.parse_args()
    compile_phase() if args.phase == "compile" else eval_phase()


if __name__ == "__main__":
    main()
