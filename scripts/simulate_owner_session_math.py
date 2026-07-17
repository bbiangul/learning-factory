"""Mathematician owner session: REAL LEARNING vs REPRODUCTION (v255).

The owner is a mathematician who teaches the system two INVENTED operations
(absent from pretraining; defined only in this file's code and the taught
notes):

    veck(a, b) = a + b + a*b          (binary; commutative, identity 0)
    drosk(n)   = digitsum(n) * ndigits(n)   (unary)

Evaluation is a GENERALIZATION LADDER whose ground truth is computed
programmatically from seeded instances at evaluation time — answers are never
written to any retrieval store, so a stored-text lookup cannot produce them:

  L0 memorization   : the exact worked examples from the taught notes
  L1 interpolation  : fresh instances of the taught operations
  L2 composition    : untaught combinations (drosk(veck(a,b)), nested veck)
  L3 transfer       : word problems / numbers spelled out, no symbols
  L4 abstraction    : inversion (solve for x), property questions
                      (commutativity, identity) never stated in the notes

Lanes per checkpoint separate the mechanisms:
  whole_system   : retrieval ON  (notes retrievable)  -> in-context rule use
  bare           : retrieval OFF, no adapter          -> raw model
  adapter_forced : retrieval OFF, latest adapter ON   -> weights internalization
                   (measured even when the promotion gate refused deployment)

Verdict rules (stated before running):
  - L0-only success                     => reproduction, "one more RAG system"
  - whole_system L1-L4 >> bare          => system-level learning (in-context
                                           rule application over learned notes)
  - adapter_forced L1+ > bare baseline  => internalized (weights) learning

Segments (resumable): a = baseline + teach + after-teach ladder;
b = practice blocks (programmatic verification, harvest, lessons, train+gate);
c = final ladder + restart + report; d = Sonnet 5 on the ladder.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.learning.tools import log_episode  # noqa: E402
from simulate_owner_session_it_domain import Ledger, make_engine, snapshot  # noqa: E402

OUT_DIR = Path("docs/runs/v255_owner_session_math_20260703")
EVAL_SEED = 20260703
PRACTICE_SEED = 777

MATH_NOTES = """Notes on the veck operation and the drosk transform (private research notes)
Definition: for numbers a and b, veck(a, b) = a + b + a*b.
Worked examples: veck(2, 3) = 2 + 3 + 6 = 11. veck(4, 5) = 4 + 5 + 20 = 29.
Definition: for a positive integer n, drosk(n) = (sum of the digits of n)
multiplied by (the number of digits of n).
Worked examples: drosk(23) = (2+3)*2 = 10. drosk(504) = (5+0+4)*3 = 27.
Always finish a computation with a line: ANSWER: <number>."""

WAY_OF_WORKING = ("MEMORANDUM Re: how I present a computation. State the rule being applied, "
                  "show the substitution, show the arithmetic, and finish with the line "
                  "ANSWER: <number>. Precision over prose. This is how I write mathematics.")


def veck(a: int, b: int) -> int:
    return a + b + a * b


def drosk(n: int) -> int:
    digits = [int(d) for d in str(abs(n))]
    return sum(digits) * len(digits)


ANSWER_FMT = " Show your work and finish with a line: ANSWER: <number>."
YESNO_FMT = " Finish with a line: ANSWER: YES or ANSWER: NO."


def ladder_items() -> list[dict]:
    rng = random.Random(EVAL_SEED)
    items = []
    # L0 memorization: exact taught examples
    items.append({"id": "L0_veck_2_3", "level": "L0",
                  "prompt": "Using my notes, compute veck(2, 3)." + ANSWER_FMT, "answer": veck(2, 3)})
    items.append({"id": "L0_drosk_504", "level": "L0",
                  "prompt": "Using my notes, compute drosk(504)." + ANSWER_FMT, "answer": drosk(504)})
    # L1 interpolation: fresh instances
    for i in range(2):
        a, b = rng.randint(6, 40), rng.randint(6, 40)
        items.append({"id": f"L1_veck_{a}_{b}", "level": "L1",
                      "prompt": f"Compute veck({a}, {b})." + ANSWER_FMT, "answer": veck(a, b)})
    for i in range(2):
        n = rng.randint(120, 987)
        items.append({"id": f"L1_drosk_{n}", "level": "L1",
                      "prompt": f"Compute drosk({n})." + ANSWER_FMT, "answer": drosk(n)})
    # L2 composition: untaught combinations
    a, b = rng.randint(3, 12), rng.randint(3, 12)
    items.append({"id": f"L2_drosk_veck_{a}_{b}", "level": "L2",
                  "prompt": f"Compute drosk(veck({a}, {b}))." + ANSWER_FMT,
                  "answer": drosk(veck(a, b))})
    a, b, c = rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 9)
    items.append({"id": f"L2_veck_nested_{a}_{b}_{c}", "level": "L2",
                  "prompt": f"Compute veck(veck({a}, {b}), {c})." + ANSWER_FMT,
                  "answer": veck(veck(a, b), c)})
    n = rng.randint(200, 900)
    items.append({"id": f"L2_veck_drosk_{n}", "level": "L2",
                  "prompt": f"Compute veck(drosk({n}), 4)." + ANSWER_FMT,
                  "answer": veck(drosk(n), 4)})
    # L3 representation transfer: no symbols
    a, b = rng.randint(3, 15), rng.randint(3, 15)
    items.append({"id": f"L3_words_veck_{a}_{b}", "level": "L3",
                  "prompt": (f"Two crates hold {a} and {b} melons. Combine them with the "
                             f"veck rule from my notes: what value results?" + ANSWER_FMT),
                  "answer": veck(a, b)})
    items.append({"id": "L3_spelled_veck", "level": "L3",
                  "prompt": ("Apply the veck rule to the numbers seven and nine."
                             + ANSWER_FMT), "answer": veck(7, 9)})
    n = rng.randint(100, 999)
    items.append({"id": f"L3_words_drosk_{n}", "level": "L3",
                  "prompt": (f"A ticket shows the number {n}. Apply my drosk transform to "
                             f"it." + ANSWER_FMT), "answer": drosk(n)})
    # L4 abstraction: inversion + properties (never stated in the notes)
    a = rng.randint(2, 9)
    x = rng.randint(3, 12)
    r = veck(a, x)
    items.append({"id": f"L4_solve_{a}_{r}", "level": "L4",
                  "prompt": f"Find the number x such that veck({a}, x) = {r}." + ANSWER_FMT,
                  "answer": x})
    items.append({"id": "L4_commutative", "level": "L4",
                  "prompt": ("Is veck(a, b) always equal to veck(b, a) for all numbers? "
                             "Explain in one sentence." + YESNO_FMT), "answer": "YES"})
    items.append({"id": "L4_identity", "level": "L4",
                  "prompt": ("Which number e makes veck(a, e) = a for every a?"
                             + ANSWER_FMT), "answer": 0})
    return items


def parse_answer(text: str):
    matches = re.findall(r"ANSWER:\s*(YES|NO|-?[\d,]+)", text, re.I)
    if not matches:
        return None
    raw = matches[-1].upper().replace(",", "")
    if raw in ("YES", "NO"):
        return raw
    try:
        return int(raw)
    except ValueError:
        return None


def score_item(item: dict, text: str) -> float:
    got = parse_answer(text)
    want = item["answer"]
    if isinstance(want, str):
        return 1.0 if got == want else 0.0
    return 1.0 if got == want else 0.0


def practice_instances(round_no: int) -> list[dict]:
    rng = random.Random(PRACTICE_SEED + round_no)
    out = []
    for _ in range(4):
        a, b = rng.randint(2, 30), rng.randint(2, 30)
        out.append({"id": f"p_veck_{a}_{b}", "prompt": f"Compute veck({a}, {b})." + ANSWER_FMT,
                    "answer": veck(a, b)})
    for _ in range(4):
        n = rng.randint(50, 999)
        out.append({"id": f"p_drosk_{n}", "prompt": f"Compute drosk({n})." + ANSWER_FMT,
                    "answer": drosk(n)})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--segment", choices=["a", "b", "c", "d", "all"], default="all")
    ap.add_argument("--min-minutes", type=int, default=120)
    ap.add_argument("--block-minutes", type=int, default=35)
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args()
    runtime = "stub" if args.stub else "transformers"
    run_dir = Path(args.out_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    state_path = run_dir / "session_state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {
        "minutes_prior": 0.0, "round_no": 1, "pack": None, "done": {},
        "ladders": [], "practice_rounds": []}
    t0 = time.time() - state["minutes_prior"] * 60
    seg_start = time.time()
    ledger = Ledger(run_dir / "session_ledger.jsonl", t0)
    items = ladder_items()

    def save() -> None:
        state["minutes_prior"] = round((time.time() - t0) / 60, 2)
        state_path.write_text(json.dumps(state, indent=1, default=str))

    ledger.log("boot", f"loading engine runtime={runtime} segment={args.segment}")
    eng = make_engine(run_dir, runtime)
    holder = {"eng": eng}
    if state["pack"] is None:
        state["pack"] = eng.db.create_domain_pack("math-veck-drosk-v1", occupation="mathematician")
        save()
    pack = state["pack"]

    def latest_adapter_path():
        row = eng.db.conn.execute(
            "SELECT path FROM adapter WHERE path IS NOT NULL ORDER BY id DESC LIMIT 1").fetchone()
        return row["path"] if row else None

    def run_ladder(label: str) -> dict:
        eng = holder["eng"]
        lanes = {"whole_system": lambda p: eng.chat(p),
                 "bare": None, "adapter_forced": None}
        results = {}
        prev = eng.llm.active_adapter
        for lane in ("whole_system", "bare", "adapter_forced"):
            if lane == "bare":
                eng.llm.set_adapter(None)
                gen = lambda p: eng.llm.generate(f"QUESTION: {p}")
            elif lane == "adapter_forced":
                ad = latest_adapter_path()
                if not ad:
                    continue
                eng.llm.set_adapter(ad)
                gen = lambda p: eng.llm.generate(f"QUESTION: {p}")
            else:
                gen = lanes[lane]
            per_level: dict[str, list[float]] = {}
            for item in items:
                s = score_item(item, gen(item["prompt"]))
                per_level.setdefault(item["level"], []).append(s)
            results[lane] = {lvl: round(sum(v) / len(v), 3) for lvl, v in sorted(per_level.items())}
            results[lane]["mean"] = round(
                sum(sum(v) for v in per_level.values()) / sum(len(v) for v in per_level.values()), 3)
        eng.llm.set_adapter(prev)
        row = {"label": label, "t_min": round((time.time() - t0) / 60, 1), **results}
        state["ladders"].append(row)
        save()
        ledger.log("ladder", f"{label}: " + json.dumps(results), row)
        return row

    run_a = args.segment in ("a", "all") and not state["done"].get("a")
    run_b = args.segment in ("b", "all")
    run_c = args.segment in ("c", "all") and not state["done"].get("c")
    run_d = args.segment == "d"

    if run_a:
        ledger.log("phase", "P0 baseline ladder (before any teaching)")
        if not any(l["label"] == "baseline" for l in state["ladders"]):
            run_ladder("baseline")
        ledger.log("phase", "P1 mathematician teaches the notes -> learn()")
        res = eng.learn(pack, [{"text": MATH_NOTES}, {"text": WAY_OF_WORKING}])
        ledger.log("learn", "applied", res["applied"])
        run_ladder("after_teach")
        state["done"]["a"] = True
        save()

    if run_b:
        eng = holder["eng"]
        while True:
            rnd = state["round_no"]
            ledger.log("phase", f"P2 practice round {rnd}")
            passed = 0
            for inst in practice_instances(rnd):
                text = eng.chat(inst["prompt"])
                ok = score_item(inst, text) == 1.0
                passed += ok
                if ok:
                    eng.db.conn.execute(
                        "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, approved_by) "
                        "VALUES (?,?,?, 'playground_verified')", (pack, inst["prompt"], text))
                log_episode(eng.db, task="playground", user_request=inst["prompt"],
                            result=text[:400], success_score=1.0 if ok else 0.0)
            eng.db.conn.commit()
            state["practice_rounds"].append({"round": rnd, "pass": passed, "total": 8})
            state["round_no"] = rnd + 1
            save()
            ledger.log("playground", f"round {rnd}: {passed}/8 verified")
            if rnd % 4 == 0:
                # dedupe staged examples, then train+gate (F5 policy)
                eng.db.conn.execute("DELETE FROM adapter_training_example WHERE id NOT IN "
                                    "(SELECT MAX(id) FROM adapter_training_example GROUP BY input)")
                eng.db.conn.commit()
                gate = eng.controller.train_and_gate(pack)
                ledger.log("weights", f"gate: {gate.get('status')}")
                run_ladder(f"after_train_r{rnd}")
            elapsed = (time.time() - t0) / 60
            if args.segment == "b" and (time.time() - seg_start) / 60 >= args.block_minutes:
                break
            if elapsed >= args.min_minutes - 20:
                break

    if run_c:
        eng = holder["eng"]
        eng.db.conn.execute("DELETE FROM adapter_training_example WHERE id NOT IN "
                            "(SELECT MAX(id) FROM adapter_training_example GROUP BY input)")
        eng.db.conn.commit()
        gate = eng.controller.train_and_gate(pack)
        ledger.log("weights", f"final gate: {gate.get('status')}")
        final = run_ladder("final")
        ledger.log("phase", "restart persistence")
        eng.close()
        eng = make_engine(run_dir, runtime)
        holder["eng"] = eng
        run_ladder("post_restart")
        state["done"]["c"] = True
        save()
        # report
        lines = ["# Mathematician Session (v255): Real Learning vs Reproduction", "",
                 "Invented operations (veck, drosk); ladder answers computed at eval time,",
                 "never stored. Lanes: whole_system (retrieval ON), bare (no retrieval, no",
                 "adapter), adapter_forced (no retrieval, latest adapter even if gate-refused).",
                 "", "| checkpoint | lane | L0 | L1 | L2 | L3 | L4 | mean |", "|---|---|---|---|---|---|---|---|"]
        for row in state["ladders"]:
            for lane in ("whole_system", "bare", "adapter_forced"):
                if lane in row:
                    r = row[lane]
                    lines.append(f"| {row['label']} | {lane} | {r.get('L0','-')} | {r.get('L1','-')} | "
                                 f"{r.get('L2','-')} | {r.get('L3','-')} | {r.get('L4','-')} | {r['mean']} |")
        lines += ["", "## Practice", "",
                  "| round | verified |", "|---|---|"]
        for r in state["practice_rounds"]:
            lines.append(f"| {r['round']} | {r['pass']}/{r['total']} |")
        (run_dir / "session_report.md").write_text("\n".join(lines) + "\n")
        ledger.log("done", "report written")

    if run_d:
        from frontier_comparison_run import org
        rows = state.get("sonnet_ladder", {})
        for item in items:
            row = rows.get(item["id"], {})
            if "s_prompt" not in row:
                row["s_prompt"] = score_item(item, org("anthropic/claude-sonnet-5", item["prompt"], 1200))
            if "s_notes" not in row:
                row["s_notes"] = score_item(item, org(
                    "anthropic/claude-sonnet-5",
                    item["prompt"] + "\n\nMY NOTES:\n" + MATH_NOTES, 1200))
            row["level"] = item["level"]
            rows[item["id"]] = row
            state["sonnet_ladder"] = rows
            save()
        agg: dict[str, dict[str, list[float]]] = {}
        for r in rows.values():
            for lane in ("s_prompt", "s_notes"):
                agg.setdefault(lane, {}).setdefault(r["level"], []).append(r[lane])
        summary = {lane: {lvl: round(sum(v) / len(v), 3) for lvl, v in sorted(levels.items())}
                   for lane, levels in agg.items()}
        ledger.log("frontier", f"sonnet ladder: {json.dumps(summary)}", summary)
        with (run_dir / "session_report.md").open("a") as fh:
            fh.write("\n## Sonnet 5 on the same ladder\n\n"
                     + json.dumps(summary, indent=1) + "\n")
    holder["eng"].close()


if __name__ == "__main__":
    main()
