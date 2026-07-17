"""Named self-evolution baseline: Memento-style case memory (no weight updates).

Reimplements the core method of memory-based agent self-improvement (Memento:
fine-tuning-free continual adaptation via an episodic case bank + retrieval;
arXiv 2508.16153 line of work) on OUR packs, so the factory has a named
external baseline under identical conditions:

- same pack (analytics_sql_v1), same frozen held-out tasks, same validators,
- same base model as the factory runs (google/gemma-4-E4B-it), temperature 0,
- same 13-item practice playground and the same executable practice verifier
  as the compounding runner (v235/v238).

Method: the agent practices; every attempt is stored in an episodic case bank
with its verified reward. At answer time, the top-k most similar cases
(verified first) are retrieved into context as exemplars. No LoRA, no lessons,
no repair, no selection — pure case-based self-evolution.

Lanes evaluated per round on the frozen held-out set:
- memory_only         : task + retrieved cases (the method as published)
- memory_plus_sources : task + pack sources + retrieved cases (strengthened,
                        so the comparison to our source-grounded lanes is fair)

This is a faithful reimplementation of the METHOD, not the authors' code.

Run: .venv/bin/python scripts/baseline_case_memory.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

import domain_learning_compounding_cycles as cc  # noqa: E402
import domain_learning_trial as trial  # noqa: E402
from gdpval_factory_proof import chat  # noqa: E402

DEFAULT_OUT = "docs/runs/v243_baseline_case_memory_20260702"
TOP_K = 2


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9_]+", text.lower()))


def retrieve(bank: list[dict], query: str, k: int = TOP_K) -> list[dict]:
    """Top-k cases by token overlap; verified cases rank above unverified."""
    q = tokens(query)
    scored = sorted(
        bank,
        key=lambda c: (c["verified"], len(q & tokens(c["input"])) / (len(q) + 1)),
        reverse=True,
    )
    return scored[:k]


def exemplar_block(cases: list[dict]) -> str:
    if not cases:
        return ""
    parts = []
    for i, c in enumerate(cases, 1):
        tag = "verified correct" if c["verified"] else "unverified"
        parts.append(f"PAST CASE {i} ({tag}):\nTASK: {c['input']}\nSOLUTION:\n{c['output'][:2200]}")
    return "\n\nRELEVANT PAST CASES FROM MEMORY:\n" + "\n\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=cc.DEFAULT_MODEL)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--out-dir", default=DEFAULT_OUT)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    state_path = out_dir / "state.json"
    state: dict = {"rounds": [], "bank": []}
    if state_path.exists():
        state = json.loads(state_path.read_text())

    pack = trial.load_pack(Path("docs/domain_packs/analytics_sql_v1"))
    items = cc.practice_items(pack)
    sources = trial.source_text(pack)

    print(f"loading model: {args.model}", flush=True)
    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=args.model, device="auto",
                                      temperature=0.0, max_new_tokens=cc.MAX_NEW_TOKENS))
    llm.set_adapter(None)
    print(f"loaded on {llm.device} in {time.time() - t0:.1f}s", flush=True)

    def gen(prompt: str) -> str:
        return trial.clean_domain_markdown(
            llm.generate(chat(llm, prompt), max_new_tokens=cc.MAX_NEW_TOKENS))

    def eval_heldout(bank: list[dict]) -> dict:
        lanes: dict[str, dict] = {"memory_only": {}, "memory_plus_sources": {}}
        for task in pack["tasks"]:
            cases = retrieve(bank, task["prompt"])
            mem = exemplar_block(cases)
            for lane, prompt in (
                ("memory_only", task["prompt"] + mem),
                ("memory_plus_sources",
                 task["prompt"] + "\n\nDOMAIN SOURCES:\n" + sources + mem),
            ):
                rec = cc.eval_lane_record(task, gen(prompt), out_dir, f"{lane}")
                lanes[lane][task["id"]] = rec["domain_validation"]["score"]
                print(f"    {task['id']} {lane}: {rec['domain_validation']['score']:.3f}", flush=True)
        return {
            lane: {"mean": round(sum(v.values()) / len(v), 3), "per_task": v}
            for lane, v in lanes.items()
        }

    while len(state["rounds"]) < args.rounds:
        rnd = len(state["rounds"]) + 1
        pending = state.get("pending")
        if pending and pending.get("round") == rnd:
            passed = pending["practice_pass"]
            print(f"\n=== round {rnd}: resuming at eval (bank={len(state['bank'])}) ===", flush=True)
        else:
            print(f"\n=== round {rnd}: bank={len(state['bank'])} cases "
                  f"({sum(c['verified'] for c in state['bank'])} verified) ===", flush=True)
            # practice with current memory; store every attempt with its verified reward
            new_cases, passed = [], 0
            for item in items:
                cases = retrieve(state["bank"], item["input"])
                text = gen(item["input"] + exemplar_block(cases))
                verdict = cc.verify_practice(item, text)
                passed += verdict["passed"]
                new_cases.append({"input": item["input"], "output": text,
                                  "verified": bool(verdict["passed"]), "round": rnd})
                print(f"  practice {item['id']}: {'PASS' if verdict['passed'] else verdict['failures']}", flush=True)
            state["bank"].extend(new_cases)
            state["pending"] = {"round": rnd, "practice_pass": passed}
            state_path.write_text(json.dumps(state, indent=1))

        print("  [eval] frozen held-out", flush=True)
        scores = eval_heldout(state["bank"])
        state["pending"] = None
        row = {"round": rnd, "practice_pass": passed, "practice_total": len(items),
               "bank_size": len(state["bank"]),
               "bank_verified": sum(c["verified"] for c in state["bank"]), **scores}
        state["rounds"].append(row)
        state_path.write_text(json.dumps(state, indent=1))
        print(f"  round {rnd}: memory_only={scores['memory_only']['mean']} "
              f"memory_plus_sources={scores['memory_plus_sources']['mean']}", flush=True)

    lines = [
        "# Named Baseline: Memento-Style Case Memory on analytics_sql_v1",
        "",
        f"Model: `{args.model}` (same base as the factory runs) | rounds: {len(state['rounds'])}",
        "",
        "Faithful method reimplementation: episodic case bank grown by practice,",
        "verified-first top-2 retrieval as in-context exemplars, no weight updates,",
        "no lessons, no repair, no selection. Same playground, verifier, frozen",
        "held-out tasks, and scoring as v235/v238.",
        "",
        "| round | practice pass | bank (verified) | memory_only | memory_plus_sources |",
        "|---|---|---|---|---|",
    ]
    for r in state["rounds"]:
        lines.append(f"| {r['round']} | {r['practice_pass']}/{r['practice_total']} | "
                     f"{r['bank_size']} ({r['bank_verified']}) | "
                     f"{r['memory_only']['mean']} | {r['memory_plus_sources']['mean']} |")
    lines += [
        "",
        "Factory reference on the same pack/held-out (v235, cycle 3): base 0.400,",
        "skill_only 0.619, full 0.722, learning_selected 0.770; official matrix",
        "production route (with tools/repair/selection): 1.000.",
        "",
    ]
    (out_dir / "report.md").write_text("\n".join(lines))
    print(f"\nwrote {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
