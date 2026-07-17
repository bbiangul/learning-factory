"""Repeated-use comparison: learned local formula tool vs direct frontier calls.

The frontier receives the complete authoritative source on every frozen task—an
intentionally strong direct-answer control. The local side reuses the locked v319
formula learned once from that source and verified examples. This audit measures
accuracy, API cost, and latency; it does not count the human effort that produced
the verified examples and therefore reports that limitation explicitly.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import statistics
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _call, _sha  # noqa: E402
from cognitive_core_multidomain_audit import OUT as V317, _effective_packet  # noqa: E402
from cognitive_core_formula_compiler_audit import OUT as V319  # noqa: E402
from learning_core.learning.formula_skill import execute_formula_spec, validate_formula_spec  # noqa: E402


OUT = ROOT / "docs/runs/v321_cognitive_core_frontier_repeated_use_20260710"
FRONTIER_MODEL = "google/gemini-2.5-pro"
PREREG = OUT / "preregistration.json"
CACHE = OUT / "frontier_records.jsonl"


def _inputs() -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any], str]:
    packet, _, effective_hash = _effective_packet()
    domain = next(item for item in packet["domains"] if item["kind"] == "numeric")
    cases = [row for row in json.loads((V317 / "heldout_locked.json").read_text())
             if row["domain_id"] == domain["id"]]
    learned = json.loads((V319 / "formula_spec_locked.json").read_text())
    if _sha(learned) != (V319 / "LOCK.sha256").read_text().strip():
        raise SystemExit("v319 formula lock violation")
    return domain, cases, learned, effective_hash


def preregister() -> dict[str, Any]:
    domain, cases, learned, effective_hash = _inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "protocol": "frontier_repeated_use_v1",
        "created_before_frontier_outputs": True,
        "frontier_model": FRONTIER_MODEL,
        "frontier_temperature": 0,
        "frontier_lane": "one independent source-pasted call per task, no tools",
        "local_lane": "locked v319 verified expression, no model call per task",
        "effective_external_packet_sha256": effective_hash,
        "formula_spec_sha256": _sha(learned),
        "source_sha256": _sha(domain["source"]),
        "case_ids": [case["id"] for case in cases],
        "cases_sha256": _sha(cases),
        "n": len(cases),
        "accuracy_gate": "local >= frontier",
        "economics_gate": "local one-time compiler API cost <= 24 direct frontier calls",
        "limitations": [
            "Verified-example creation time/cost is not measured.",
            "A long-lived frontier chat or provider prompt cache may reduce repeated source cost.",
            "This is one private numeric domain, not a general frontier-superiority claim.",
        ],
    }
    if PREREG.exists() and json.loads(PREREG.read_text()) != payload:
        raise SystemExit("frontier preregistration differs; refusing overwrite")
    PREREG.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2), flush=True)
    return payload


def _prompt(domain: dict[str, Any], case: dict[str, Any]) -> str:
    return (
        "Use the authoritative private source below to calculate the requested value. "
        "Do the arithmetic carefully. Return a short explanation, then end with exactly "
        f"one line: ANSWER: <number> {domain['unit']}.\n\n"
        f"AUTHORITATIVE SOURCE:\n{domain['source']}\n\nTASK:\n{case['prompt']}"
    )


def _parse(text: str) -> float | None:
    matches = re.findall(r"ANSWER\s*:\s*(-?\d+(?:[.,]\d+)?)", text or "", re.I)
    if not matches:
        return None
    return float(matches[-1].replace(",", "."))


def _frontier_one(domain: dict[str, Any], case: dict[str, Any]) -> dict[str, Any]:
    response = _call(FRONTIER_MODEL, _prompt(domain, case), max_tokens=1200,
                     reasoning_effort="low", temperature=0)
    parsed = _parse(response["content"])
    passed = parsed is not None and abs(parsed - case["expected"]) <= domain["tolerance"]
    return {
        "case_id": case["id"], "expected": case["expected"], "parsed": parsed,
        "passed": passed, "completion": response["content"],
        "model_requested": response["model_requested"],
        "model_returned": response["model_returned"],
        "usage": response["usage"], "latency_s": response["latency_s"],
    }


def run() -> dict[str, Any]:
    if not PREREG.exists():
        raise SystemExit("run --phase prereg before generating frontier outputs")
    prereg = json.loads(PREREG.read_text())
    domain, cases, learned, effective_hash = _inputs()
    if prereg["effective_external_packet_sha256"] != effective_hash \
            or prereg["cases_sha256"] != _sha(cases):
        raise SystemExit("frontier preregistration binding mismatch")
    cache: dict[str, dict[str, Any]] = {}
    if CACHE.exists():
        for line in CACHE.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                cache[row["case_id"]] = row
    missing = [case for case in cases if case["id"] not in cache]
    if missing:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = {pool.submit(_frontier_one, domain, case): case for case in missing}
            for future in concurrent.futures.as_completed(futures):
                row = future.result()
                cache[row["case_id"]] = row
                with CACHE.open("a") as handle:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                print(f"[frontier] {row['case_id']} parsed={row['parsed']} "
                      f"expected={row['expected']} pass={int(row['passed'])}", flush=True)

    spec = validate_formula_spec(learned["spec"])
    local_rows = []
    for case in cases:
        timings = []
        result = None
        for _ in range(25):
            started = time.perf_counter()
            result = execute_formula_spec(spec, case["prompt"])
            timings.append((time.perf_counter() - started) * 1000)
        parsed = result.get("value") if result and result.get("ok") else None
        local_rows.append({
            "case_id": case["id"], "expected": case["expected"], "parsed": parsed,
            "passed": parsed is not None and abs(parsed - case["expected"]) <= spec["tolerance"],
            "median_execution_ms": round(statistics.median(timings), 4),
        })

    frontier_rows = [cache[case["id"]] for case in cases]
    frontier_accuracy = round(sum(row["passed"] for row in frontier_rows) / len(cases), 3)
    local_accuracy = round(sum(row["passed"] for row in local_rows) / len(cases), 3)
    frontier_cost = round(sum(float((row.get("usage") or {}).get("cost") or 0)
                              for row in frontier_rows), 6)
    frontier_latencies = [float(row["latency_s"]) for row in frontier_rows]
    compiler_calls = learned["compiler_calls"]
    compiler_cost = round(sum(float((call.get("usage") or {}).get("cost") or 0)
                              for call in compiler_calls), 6)
    compiler_latency = round(sum(float(call.get("latency_s") or 0) for call in compiler_calls), 3)
    frontier_cost_per_task = frontier_cost / len(cases) if frontier_cost else None
    break_even = (compiler_cost / frontier_cost_per_task
                  if frontier_cost_per_task and frontier_cost_per_task > 0 else None)
    median_local_ms = round(statistics.median(
        row["median_execution_ms"] for row in local_rows), 4)
    results = {
        "protocol": prereg["protocol"], "preregistration_sha256": _sha(prereg),
        "n": len(cases), "frontier_model": FRONTIER_MODEL,
        "frontier_accuracy": frontier_accuracy, "local_tool_accuracy": local_accuracy,
        "frontier_total_cost_usd": frontier_cost,
        "local_one_time_compiler_cost_usd": compiler_cost,
        "frontier_mean_latency_s": round(statistics.mean(frontier_latencies), 3),
        "frontier_median_latency_s": round(statistics.median(frontier_latencies), 3),
        "local_compiler_latency_s": compiler_latency,
        "local_median_execution_ms": median_local_ms,
        "estimated_cost_break_even_tasks": round(break_even, 2) if break_even is not None else None,
        "frontier_rows": frontier_rows, "local_rows": local_rows,
        "gates": {
            "accuracy_not_worse": local_accuracy >= frontier_accuracy,
            "repeated_use_cost": compiler_cost <= frontier_cost,
            "post_learning_latency": median_local_ms / 1000 < statistics.median(frontier_latencies),
        },
        "limitations": prereg["limitations"],
    }
    results["passed"] = all(results["gates"].values())
    (OUT / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: results[key] for key in (
        "passed", "n", "frontier_accuracy", "local_tool_accuracy",
        "frontier_total_cost_usd", "local_one_time_compiler_cost_usd",
        "frontier_mean_latency_s", "local_compiler_latency_s",
        "local_median_execution_ms", "estimated_cost_break_even_tasks", "gates",
    )}, indent=2), flush=True)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("prereg", "run"), required=True)
    args = parser.parse_args()
    preregister() if args.phase == "prereg" else run()


if __name__ == "__main__":
    main()
