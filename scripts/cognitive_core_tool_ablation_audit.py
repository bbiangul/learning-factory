"""Ablate weights, source context, and verified execution on v317 numeric work.

No domain formula is encoded here.  The only rule text available to a source-on
lane is the externally authored v316 handbook card.  The production compute lane
must translate it to allowlisted Python; the sandbox, not the language model,
performs arithmetic.  Twelve already-frozen cases cover every held-out template
twice.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _sha  # noqa: E402
from cognitive_core_multidomain_audit import (  # noqa: E402
    MODEL, OUT as V317, PACKET_DIR, _effective_packet, _file_sha256,
)
from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.production import compute_via_code, run_sandboxed_compute  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402


OUT = ROOT / "docs/runs/v318_cognitive_core_tool_ablation_20260710"
SEED = 91_031
ADAPTER = V317 / f"adapter_seed_{SEED}"
LANES = (
    {"id": "base_no_source", "adapter": False, "source": False},
    {"id": "adapter_no_source", "adapter": True, "source": False},
    {"id": "base_with_source", "adapter": False, "source": True},
    {"id": "adapter_with_source", "adapter": True, "source": True},
)


def _selected() -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    packet, _, effective_hash = _effective_packet()
    numeric = next(domain for domain in packet["domains"] if domain["kind"] == "numeric")
    heldout = json.loads((V317 / "heldout_locked.json").read_text())
    cases = [case for case in heldout if case["kind"] == "numeric"][:12]
    if len(cases) != 12 or {case["template_index"] for case in cases} != set(range(6)):
        raise SystemExit("expected two cycles across six numeric templates")
    return numeric, cases, effective_hash


def _csv_request(domain: dict[str, Any], case: dict[str, Any]) -> str:
    fields = [field["name"] for field in domain["fields"]]
    def display(value: Any) -> str:
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)
    return (
        f"Calculate the {domain['title']} numeric index for this record.\n"
        + ",".join(fields) + "\n"
        + ",".join(display(case["values"][field]) for field in fields)
    )


def _parse_tool_number(tool: dict[str, Any] | None) -> float | None:
    if not tool:
        return None
    matches = re.findall(r"-?\d+(?:[.,]\d+)?", tool.get("answer") or "")
    if not matches:
        return None
    try:
        return float(matches[-1].replace(",", "."))
    except ValueError:
        return None


def _freeze(domain: dict[str, Any], cases: list[dict[str, Any]], effective_hash: str) -> dict[str, Any]:
    OUT.mkdir(parents=True, exist_ok=True)
    adapter_sha = _file_sha256(ADAPTER / "adapter_model.safetensors")
    prereg = {
        "protocol": "learned_rule_verified_tool_ablation_v1",
        "created_before_ablation_model_load": True,
        "model": MODEL,
        "adapter_seed": SEED,
        "adapter_model_sha256": adapter_sha,
        "effective_external_packet_sha256": effective_hash,
        "domain_id": domain["id"],
        "case_ids": [case["id"] for case in cases],
        "case_sha256": _sha(cases),
        "lanes": list(LANES),
        "source_on_context_sha256": _sha(domain["source"]),
        "source_off_context": "",
        "retries": 2,
        "tolerance": domain["tolerance"],
        "full_system_gate": "adapter_with_source accuracy >= 0.75",
        "interpretation": (
            "retrieval alone is not learning; source+tool success identifies verified "
            "execution as the productive layer, while adapter-no-source tests whether "
            "weight-internalized rules can drive that tool without retrieval."
        ),
    }
    path = OUT / "preregistration.json"
    if path.exists() and json.loads(path.read_text()) != prereg:
        raise SystemExit("ablation preregistration differs; refusing overwrite")
    path.write_text(json.dumps(prereg, indent=2) + "\n")
    return prereg


def run() -> dict[str, Any]:
    domain, cases, effective_hash = _selected()
    prereg = _freeze(domain, cases, effective_hash)
    cache_path = OUT / "records.jsonl"
    cache: dict[tuple[str, str], dict[str, Any]] = {}
    if cache_path.exists():
        for line in cache_path.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                cache[(row["lane"], row["case_id"])] = row

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=900, quantization="bf16"))
    for lane in LANES:
        llm.set_adapter(str(ADAPTER) if lane["adapter"] else None)
        context = domain["source"] if lane["source"] else ""
        for index, case in enumerate(cases, 1):
            key = (lane["id"], case["id"])
            if key in cache:
                print(f"[{lane['id']} {index:02d}/12] reuse score={cache[key]['score']}", flush=True)
                continue
            request = _csv_request(domain, case)
            started = time.time()
            tool = compute_via_code(request, context, llm.generate,
                                    run_sandboxed_compute, retries=2)
            parsed = _parse_tool_number(tool)
            passed = parsed is not None and abs(parsed - case["expected"]) <= domain["tolerance"]
            row = {
                "lane": lane["id"], "case_id": case["id"],
                "template_index": case["template_index"], "values": case["values"],
                "expected": case["expected"], "request": request,
                "source_used": lane["source"], "adapter_used": lane["adapter"],
                "tool": tool, "parsed": parsed, "score": float(passed),
                "latency_s": round(time.time() - started, 2),
            }
            cache[key] = row
            with cache_path.open("a") as handle:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"[{lane['id']} {index:02d}/12] parsed={parsed} "
                  f"expected={case['expected']} score={int(passed)}", flush=True)

    summaries = {}
    for lane in LANES:
        rows = [cache[(lane["id"], case["id"])] for case in cases]
        summaries[lane["id"]] = {
            "accuracy": round(sum(row["score"] for row in rows) / len(rows), 3),
            "tool_success_rate": round(sum(row["tool"] is not None for row in rows) / len(rows), 3),
            "n": len(rows),
            "mean_latency_s": round(sum(row["latency_s"] for row in rows) / len(rows), 2),
        }
    results = {
        "protocol": prereg["protocol"],
        "preregistration_sha256": _sha(prereg),
        "summaries": summaries,
        "gates": {
            "full_system": summaries["adapter_with_source"]["accuracy"] >= 0.75,
            "weights_can_drive_tool_without_source": summaries["adapter_no_source"]["accuracy"] >= 0.75,
            "source_tool_control": summaries["base_with_source"]["accuracy"],
        },
    }
    results["passed"] = results["gates"]["full_system"]
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2), flush=True)
    return results


if __name__ == "__main__":
    run()
