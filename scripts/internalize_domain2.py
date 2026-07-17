"""v261-A: internalization REPLICATION on a second invented domain (plim/sarn).

Same recipe as v256 (chat-templated, tool-verified self-generated corpus),
different invented operations — tests whether the internalization result
generalizes beyond one domain:

    plim(a, b) = |a - b| * min(a, b)      (binary; symmetric; plim(a,a)=0)
    sarn(n)    = n + reverse_digits(n)     (unary)

Honesty: corpus seed 515151; eval seed 20260707; one-shot confirm 20260708;
L4 property answers (symmetry, plim(a,a)) excluded from training.

Run: .venv/bin/python scripts/internalize_domain2.py [--confirm]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402

OUT = Path("docs/runs/v261a_internalize_domain2_20260703")
EVAL_SEED = 20260707
CORPUS_SEED = 515151
ANSWER_FMT = " Show your work and finish with a line: ANSWER: <number>."
YESNO_FMT = " Finish with a line: ANSWER: YES or ANSWER: NO."


def plim(a: int, b: int) -> int:
    return abs(a - b) * min(a, b)


def sarn(n: int) -> int:
    return n + int(str(n)[::-1])


def parse_answer(text: str):
    ms = re.findall(r"ANSWER:\s*(YES|NO|-?[\d,]+)", text, re.I)
    if not ms:
        return None
    raw = ms[-1].upper().replace(",", "")
    if raw in ("YES", "NO"):
        return raw
    try:
        return int(raw)
    except ValueError:
        return None


def ladder(seed: int) -> list[dict]:
    rng = random.Random(seed)
    items = [
        {"id": "L0_plim_7_3", "level": "L0",
         "prompt": "Using my notes, compute plim(7, 3)." + ANSWER_FMT, "answer": plim(7, 3)},
        {"id": "L0_sarn_47", "level": "L0",
         "prompt": "Using my notes, compute sarn(47)." + ANSWER_FMT, "answer": sarn(47)},
    ]
    for _ in range(2):
        a, b = rng.randint(4, 40), rng.randint(4, 40)
        items.append({"id": f"L1_plim_{a}_{b}", "level": "L1",
                      "prompt": f"Compute plim({a}, {b})." + ANSWER_FMT, "answer": plim(a, b)})
    for _ in range(2):
        n = rng.randint(120, 987)
        items.append({"id": f"L1_sarn_{n}", "level": "L1",
                      "prompt": f"Compute sarn({n})." + ANSWER_FMT, "answer": sarn(n)})
    a, b = rng.randint(3, 12), rng.randint(3, 12)
    while a == b:
        b = rng.randint(3, 12)
    items.append({"id": f"L2_sarn_plim_{a}_{b}", "level": "L2",
                  "prompt": f"Compute sarn(plim({a}, {b}))." + ANSWER_FMT,
                  "answer": sarn(plim(a, b))})
    c = rng.randint(13, 60)
    items.append({"id": f"L2_plim_sarn_{c}", "level": "L2",
                  "prompt": f"Compute plim(sarn({c}), 5)." + ANSWER_FMT,
                  "answer": plim(sarn(c), 5)})
    a, b = rng.randint(3, 15), rng.randint(3, 15)
    items.append({"id": f"L3_words_{a}_{b}", "level": "L3",
                  "prompt": (f"Two tanks hold {a} and {b} liters. Combine them with my plim "
                             f"rule: what value results?" + ANSWER_FMT), "answer": plim(a, b)})
    items.append({"id": "L3_spelled", "level": "L3",
                  "prompt": "Apply the plim rule to the numbers eight and eleven." + ANSWER_FMT,
                  "answer": plim(8, 11)})
    items.append({"id": "L4_symmetric", "level": "L4",
                  "prompt": ("Is plim(a, b) always equal to plim(b, a)? Explain briefly."
                             + YESNO_FMT), "answer": "YES"})
    items.append({"id": "L4_self", "level": "L4",
                  "prompt": "What is plim(a, a) for any a?" + ANSWER_FMT, "answer": 0})
    return items


def build_corpus(n: int = 400) -> list[dict]:
    rng = random.Random(CORPUS_SEED)
    out = []
    while len(out) < n:
        k = rng.random()
        if k < 0.4:
            a, b = rng.randint(2, 60), rng.randint(2, 60)
            out.append({"input": f"Compute plim({a}, {b})." + ANSWER_FMT,
                        "ideal_output": (f"The plim rule: plim(a, b) = |a - b| * min(a, b).\n"
                                         f"|{a} - {b}| = {abs(a-b)}; min = {min(a,b)}.\n"
                                         f"plim({a}, {b}) = {abs(a-b)} * {min(a,b)} = {plim(a,b)}.\n"
                                         f"ANSWER: {plim(a, b)}")})
        elif k < 0.7:
            m_ = rng.randint(12, 999)
            out.append({"input": f"Compute sarn({m_})." + ANSWER_FMT,
                        "ideal_output": (f"The sarn transform: sarn(n) = n + reverse of n's digits.\n"
                                         f"reverse({m_}) = {int(str(m_)[::-1])}.\n"
                                         f"sarn({m_}) = {m_} + {int(str(m_)[::-1])} = {sarn(m_)}.\n"
                                         f"ANSWER: {sarn(m_)}")})
        elif k < 0.85:
            a, b = rng.randint(3, 12), rng.randint(3, 12)
            inner = plim(a, b)
            if inner == 0:
                continue
            out.append({"input": f"Compute sarn(plim({a}, {b}))." + ANSWER_FMT,
                        "ideal_output": (f"First plim({a}, {b}) = {abs(a-b)} * {min(a,b)} = {inner}.\n"
                                         f"Then sarn({inner}) = {inner} + {int(str(inner)[::-1])} "
                                         f"= {sarn(inner)}.\nANSWER: {sarn(inner)}")})
        else:
            a, b = rng.randint(3, 15), rng.randint(3, 15)
            out.append({"input": (f"Two tanks hold {a} and {b} liters. Combine them with my "
                                  f"plim rule: what value results?" + ANSWER_FMT),
                        "ideal_output": (f"plim({a}, {b}) = |{a} - {b}| * min({a}, {b}) = "
                                         f"{abs(a-b)} * {min(a,b)} = {plim(a,b)}.\n"
                                         f"ANSWER: {plim(a, b)}")})
    return out


def run_ladder(llm, adapter, seed, label):
    llm.set_adapter(adapter)
    per = {}
    for it in ladder(seed):
        text = llm.generate(f"QUESTION: {it['prompt']}", max_new_tokens=400)
        got = parse_answer(text)
        s = 1.0 if got == it["answer"] else 0.0
        per.setdefault(it["level"], []).append(s)
    res = {lvl: round(sum(v) / len(v), 3) for lvl, v in sorted(per.items())}
    res["mean"] = round(sum(sum(v) for v in per.values()) / sum(len(v) for v in per.values()), 3)
    print(f"{label}: {json.dumps(res)}", flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--confirm", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    corpus = build_corpus()
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))
    print(f"corpus: {len(corpus)}", flush=True)
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=400))
    results = {}
    results["bare_before"] = run_ladder(llm, None, EVAL_SEED, "bare_before")
    adapter_dir = OUT / "adapter"
    if not (adapter_dir / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16,
                    target_modules=language_lora_targets(llm) or None, max_length=512
                    ).train([{"input": chat(llm, "QUESTION: " + e["input"]),
                              "ideal_output": e["ideal_output"]} for e in corpus],
                            adapter_dir, llm.cfg.name,
                            reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
    results["adapter_dev"] = run_ladder(llm, str(adapter_dir), EVAL_SEED, "adapter_dev")
    if args.confirm:
        results["adapter_confirm"] = run_ladder(llm, str(adapter_dir), 20260708,
                                                "adapter_confirm (one shot)")
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
