"""Full probe: all 8 v283 phase1 legal tasks + v283 parse_duration coding task,
generated with the data-iteration-bridge adapter ON (as the server ran) vs OFF
(clean base, the reported configuration). Quantifies the cross-tenant adapter
bleed's effect on the factory's scores."""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path("/Users/brunobiangulo/projects/selflearning")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from learning_core.config import load_settings  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

import head2head_v282 as h2h  # noqa: E402
import head2head_v283 as h3  # noqa: E402

ADAPTER = str(ROOT / "docs/runs/v277x_bridge_data_iteration_20260706/adapter")
OUT = ROOT / "docs/runs/v284_adapter_probe_results_20260705.json"

settings = load_settings(str(ROOT / "docs/runs/v276_interactive_20260705/server_config.yaml"))
conn = sqlite3.connect(str(ROOT / "docs/runs/v276_interactive_20260705/server.db"))
conn.row_factory = sqlite3.Row

p1 = json.loads((ROOT / "docs/runs/v283_crossover_20260705/phase1_legal_rescore.json").read_text())
tasks = {t["id"]: t for t in h2h.build_legal_tasks()}


def ask_prompt(question: str, chunk_ids: list[int]) -> str:
    parts = []
    for i, cid in enumerate(chunk_ids):
        text = conn.execute("SELECT text FROM document_chunk WHERE id=?", (cid,)).fetchone()["text"]
        parts.append(f"[{i + 1}] {text}")
    numbered = "\n".join(parts)
    return (f"QUESTION: {question}\nAnswer using only the context; cite sources as [n].\n"
            f"CONTEXT:\n{numbered}")


llm = TransformersLLM(settings.model)
results = {}

for tid, task in tasks.items():
    row = p1[tid]["factory"]
    prompt = ask_prompt(task["prompt"], [c["chunk_id"] for c in row["retrieved"]])
    stored = row["text"]
    llm.set_adapter(ADAPTER)
    on = llm.generate(prompt)
    llm.set_adapter(None)
    base = llm.generate(prompt)
    results[tid] = {
        "stored_matches_adapter_on": on.strip() == stored.strip(),
        "score_stored": h2h.score_legal(task, stored)["score"],
        "score_adapter_on": h2h.score_legal(task, on)["score"],
        "score_base": h2h.score_legal(task, base)["score"],
        "base_text_head": base[:400],
    }
    print(tid, {k: v for k, v in results[tid].items() if k != "base_text_head"}, flush=True)
    OUT.write_text(json.dumps(results, indent=1))

# coding: parse_duration attempt 1 (pack 15 had zero chunks -> empty context)
ctask = h3.CODING_TASKS_V283[0]
cod = json.loads((ROOT / "docs/runs/v283_crossover_20260705/coding_results.json").read_text())
stored_code = cod["parse_duration"]["factory"]["attempts"][0]["code"]
prompt = ask_prompt(ctask["spec"] + h2h.CODE_INSTRUCTION, [])
llm.set_adapter(ADAPTER)
on = llm.generate(prompt)
llm.set_adapter(None)
base = llm.generate(prompt)
results["parse_duration_attempt1"] = {
    "stored_code_matches_adapter_on": h2h.extract_python(on) == stored_code,
    "tests_adapter_on": h2h.run_tests(ctask, h2h.extract_python(on))["passed"],
    "tests_base": h2h.run_tests(ctask, h2h.extract_python(base))["passed"],
    "base_code": h2h.extract_python(base)[:1500],
}
print("parse_duration_attempt1",
      {k: v for k, v in results["parse_duration_attempt1"].items() if k != "base_code"}, flush=True)
OUT.write_text(json.dumps(results, indent=1))
means = {
    "stored": round(sum(r["score_stored"] for k, r in results.items() if k in tasks) / 8, 3),
    "adapter_on": round(sum(r["score_adapter_on"] for k, r in results.items() if k in tasks) / 8, 3),
    "base": round(sum(r["score_base"] for k, r in results.items() if k in tasks) / 8, 3),
}
results["_legal_means"] = means
OUT.write_text(json.dumps(results, indent=1))
print("legal means:", means)
