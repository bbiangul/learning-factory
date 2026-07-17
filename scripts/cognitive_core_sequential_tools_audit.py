"""Freeze a second learned skill, then test immediate cross-domain retention.

The classification compiler sees the external Varnholt handbook and the 96
frozen TRAIN examples only.  The held-out rows stay unopened until the proposed
bounded expression has passed every training example and is hash-locked.

Evaluation installs the previously frozen Brenwick numeric skill, measures it,
installs the new Varnholt decision skill into the same Engine/domain pack, then
measures both skills.  This is a sequential interference test for reusable
symbolic skills; it is not a claim about months-long LoRA continual learning.
"""
from __future__ import annotations

import argparse
import json
import re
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


OUT = ROOT / "docs/runs/v322_cognitive_core_sequential_tools_20260710"
NUMERIC = ROOT / "docs/runs/v319_cognitive_core_formula_compiler_20260710"
COMPILER_MODEL = "google/gemini-2.5-pro"
SPEC_PATH = OUT / "varnholt_formula_spec_locked.json"
LOCK_PATH = OUT / "LOCK.sha256"


def _classification_material() -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    packet, _, effective_hash = _effective_packet()
    domain = next(item for item in packet["domains"] if item["kind"] == "classification")
    rows = [
        json.loads(line) for line in (V317 / "corpus_locked.jsonl").read_text().splitlines()
        if line.strip()
    ]
    examples = [
        {"inputs": row["values"], "expected": row["expected"]}
        for row in rows if row["domain_id"] == domain["id"]
    ]
    return domain, examples, effective_hash


def compile_phase() -> dict[str, Any]:
    if LOCK_PATH.exists():
        raise SystemExit(f"classification spec already frozen at {SPEC_PATH}")
    domain, examples, effective_hash = _classification_material()
    if len(examples) != 96:
        raise SystemExit(f"expected 96 frozen classification examples, got {len(examples)}")
    OUT.mkdir(parents=True, exist_ok=True)
    prior_prereg = json.loads((V317 / "preregistration.json").read_text())
    prereg = {
        "protocol": "sequential_verified_tools_v1",
        "created_before_compiler_output": True,
        "created_before_heldout_read_by_this_script": True,
        "compiler_model": COMPILER_MODEL,
        "effective_external_packet_sha256": effective_hash,
        "classification_source_sha256": _sha(domain["source"]),
        "classification_training_examples_sha256": _sha(examples),
        "classification_training_examples": len(examples),
        "heldout_sha256_from_prior_preregistration": prior_prereg["heldout_sha256"],
        "compiler_input": "authoritative classification source plus frozen TRAIN examples only",
        "admission": "bounded expression and 96/96 deterministic training verification",
        "sequence": [
            "install frozen Brenwick numeric skill and measure it",
            "install locked Varnholt classification skill into the same pack",
            "measure Varnholt and remeasure Brenwick",
        ],
        "gates": {
            "varnholt_direct_heldout": ">= 0.90",
            "varnholt_engine_after_second_install": ">= 0.90",
            "brenwick_before_second_install": ">= 0.90",
            "brenwick_after_second_install": ">= 0.90",
            "brenwick_accuracy_drop": "<= 0.00",
        },
        "claim_boundary": (
            "immediate retention of two bounded symbolic skills; not universal learning, "
            "open-ended expertise, delayed retention, or weights-based continual learning"
        ),
    }
    (OUT / "preregistration.json").write_text(json.dumps(prereg, indent=2) + "\n")

    responses: list[dict[str, Any]] = []

    def generate(prompt: str, **kwargs) -> str:
        response = _call(
            COMPILER_MODEL, prompt,
            max_tokens=min(int(kwargs.get("max_new_tokens", 1800)), 3000),
            reasoning_effort="low", temperature=0.1,
        )
        responses.append(response)
        (OUT / f"compiler_response_{len(responses)}.json").write_text(
            json.dumps(response, indent=2, ensure_ascii=False) + "\n"
        )
        return response["content"]

    spec = compile_formula_spec(
        domain["source"], examples, generate,
        output_type="text", output_label="classification", retries=2,
    )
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
    summary = {
        "status": "frozen", "classification_spec_sha256": digest,
        "compiler_models": payload["compiler_models"],
        "verification": spec["verification"], "expression_nodes_bounded": True,
    }
    print(json.dumps(summary, indent=2), flush=True)
    return payload


def _engine_settings(work: str) -> Settings:
    root = Path(work)
    return Settings(
        db_path=str(root / "core.db"), model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(root / "adapters")),
    )


def _numeric_pass(answer: dict[str, Any], expected: float, tolerance: float) -> bool:
    numbers = re.findall(r"-?\d+(?:[.,]\d+)?", answer.get("answer", ""))
    parsed = float(numbers[-1].replace(",", ".")) if numbers else None
    return (answer.get("route") == "tool" and parsed is not None
            and abs(parsed - expected) <= tolerance)


def _decision_pass(answer: dict[str, Any], expected: str) -> bool:
    return answer.get("route") == "tool" and re.search(
        rf"(?<![A-Z]){re.escape(expected)}(?![A-Z])", answer.get("answer", ""), re.I,
    ) is not None


def eval_phase() -> dict[str, Any]:
    payload = json.loads(SPEC_PATH.read_text())
    if _sha(payload) != LOCK_PATH.read_text().strip():
        raise SystemExit("classification formula spec lock violation")
    classification_spec = validate_formula_spec(payload["spec"])
    domain, _, effective_hash = _classification_material()
    if payload["effective_external_packet_sha256"] != effective_hash:
        raise SystemExit("external packet binding mismatch")

    numeric_payload = json.loads((NUMERIC / "formula_spec_locked.json").read_text())
    if _sha(numeric_payload) != (NUMERIC / "LOCK.sha256").read_text().strip():
        raise SystemExit("v319 numeric formula lock violation")
    numeric_spec = validate_formula_spec(numeric_payload["spec"])

    # This is the first point at which this audit phase opens held-out contents.
    heldout = json.loads((V317 / "heldout_locked.json").read_text())
    classification_cases = [row for row in heldout if row["domain_id"] == domain["id"]]
    numeric_cases = [row for row in heldout if row["domain_id"] == "brenwick_cask_tempering"]

    direct_rows = []
    for case in classification_cases:
        result = execute_formula_spec(classification_spec, case["prompt"])
        direct_rows.append({
            "case_id": case["id"], "expected": case["expected"], "result": result,
            "passed": result.get("ok") and result.get("value") == case["expected"],
        })

    with tempfile.TemporaryDirectory(prefix="sequential_tools_") as work:
        engine = Engine(_engine_settings(work))
        pack = engine.db.create_domain_pack("sequential externally authored skills")
        numeric_install = engine.install_formula_tool(
            pack, name="Brenwick Cask Tempering Index", spec=numeric_spec,
            triggers=["Brenwick", "Cask", "Tempering", "Index"],
        )
        numeric_before = []
        for case in numeric_cases:
            answer = engine.ask(case["prompt"], domain_pack_id=pack)
            numeric_before.append({
                "case_id": case["id"], "expected": case["expected"], "answer": answer,
                "passed": _numeric_pass(answer, case["expected"], numeric_spec["tolerance"]),
            })

        classification_install = engine.install_formula_tool(
            pack, name="Varnholt Grain Silos Classification", spec=classification_spec,
            triggers=["Varnholt", "Grain", "Silos", "classification", "verdict"],
        )
        classification_after = []
        for case in classification_cases:
            answer = engine.ask(case["prompt"], domain_pack_id=pack)
            classification_after.append({
                "case_id": case["id"], "expected": case["expected"], "answer": answer,
                "passed": _decision_pass(answer, case["expected"]),
            })
        numeric_after = []
        for case in numeric_cases:
            answer = engine.ask(case["prompt"], domain_pack_id=pack)
            numeric_after.append({
                "case_id": case["id"], "expected": case["expected"], "answer": answer,
                "passed": _numeric_pass(answer, case["expected"], numeric_spec["tolerance"]),
            })
        learned_tools = [dict(row) for row in engine.db.conn.execute(
            "SELECT id, name, kind, triggers, enabled FROM learned_tool ORDER BY id"
        ).fetchall()]
        engine.close()

    def accuracy(rows: list[dict[str, Any]]) -> float:
        return round(sum(bool(row["passed"]) for row in rows) / len(rows), 3)

    direct_accuracy = accuracy(direct_rows)
    before_accuracy = accuracy(numeric_before)
    classification_accuracy = accuracy(classification_after)
    after_accuracy = accuracy(numeric_after)
    gates = {
        "classification_training_verification_96_of_96": payload["spec"]["verification"] == {
            "passed": 96, "total": 96,
        },
        "classification_direct_heldout": direct_accuracy >= 0.90,
        "classification_engine_after_second_install": classification_accuracy >= 0.90,
        "numeric_before_second_install": before_accuracy >= 0.90,
        "numeric_after_second_install": after_accuracy >= 0.90,
        "numeric_no_accuracy_drop": before_accuracy - after_accuracy <= 0.0,
        "two_enabled_domain_neutral_tools": len(learned_tools) == 2 and all(
            row["kind"] == "formula_expr" and row["enabled"] == 1 for row in learned_tools
        ),
    }
    results = {
        "protocol": payload["protocol"],
        "classification_spec_sha256": _sha(payload),
        "numeric_spec_sha256": _sha(numeric_payload),
        "n_per_domain": 24,
        "classification_direct_heldout_accuracy": direct_accuracy,
        "numeric_engine_accuracy_before_second_install": before_accuracy,
        "classification_engine_accuracy_after_second_install": classification_accuracy,
        "numeric_engine_accuracy_after_second_install": after_accuracy,
        "numeric_accuracy_drop": round(before_accuracy - after_accuracy, 3),
        "learned_tools": learned_tools,
        "installs": [numeric_install, classification_install],
        "direct_classification_rows": direct_rows,
        "numeric_before_rows": numeric_before,
        "classification_after_rows": classification_after,
        "numeric_after_rows": numeric_after,
        "gates": gates,
        "passed": all(gates.values()),
        "claim_boundary": (
            "immediate retention of two bounded symbolic skills; no delayed, open-ended, "
            "or weights-based continual-learning claim"
        ),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: results[key] for key in (
        "passed", "n_per_domain", "classification_direct_heldout_accuracy",
        "numeric_engine_accuracy_before_second_install",
        "classification_engine_accuracy_after_second_install",
        "numeric_engine_accuracy_after_second_install", "numeric_accuracy_drop", "gates",
    )}, indent=2), flush=True)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("compile", "eval"), required=True)
    args = parser.parse_args()
    compile_phase() if args.phase == "compile" else eval_phase()


if __name__ == "__main__":
    main()
