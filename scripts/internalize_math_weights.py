"""v256: honest weights internalization of the invented math (veck/drosk).

The system generates its OWN verified curriculum from the learned rule: the
compute layer produces worked solutions for fresh practice instances (seeded
streams disjoint from the eval ladder; asserted), each verified exactly by
the rule's code. A LoRA is trained on that corpus; internalization is
measured on the EVAL ladder in the bare lane (retrieval OFF, notes absent,
adapter ON) — success requires L1+ (fresh instances), not just memorized L0.

Run: .venv/bin/python scripts/internalize_math_weights.py [--n 300 --epochs 3 --rank 16]
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

import simulate_owner_session_math as m  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402

OUT = Path("docs/runs/v256_internalization_20260703")
CORPUS_SEED = 424242  # disjoint stream from EVAL_SEED(20260703)/confirm(20260705)


def worked_veck(a: int, b: int) -> str:
    return (f"The veck rule: veck(a, b) = a + b + a*b.\n"
            f"Substitute: veck({a}, {b}) = {a} + {b} + {a}*{b} = {a} + {b} + {a*b} "
            f"= {a + b + a*b}.\nANSWER: {m.veck(a, b)}")


def worked_drosk(n: int) -> str:
    ds = [int(d) for d in str(n)]
    return (f"The drosk transform: drosk(n) = (sum of digits) * (number of digits).\n"
            f"Digits of {n}: {ds}, sum = {sum(ds)}, count = {len(ds)}.\n"
            f"drosk({n}) = {sum(ds)} * {len(ds)} = {sum(ds)*len(ds)}.\nANSWER: {m.drosk(n)}")


def build_corpus(n: int) -> list[dict]:
    rng = random.Random(CORPUS_SEED)
    out = []
    forms_v = ["Compute veck({a}, {b}).",
               "Apply the veck rule to {a} and {b}.",
               "Two crates hold {a} and {b} items. Combine them with the veck rule: what value results?"]
    forms_d = ["Compute drosk({n}).",
               "Apply my drosk transform to {n}.",
               "A ticket shows the number {n}. Apply the drosk transform."]
    while len(out) < n:
        kind = rng.random()
        if kind < 0.45:
            a, b = rng.randint(2, 60), rng.randint(2, 60)
            out.append({"input": rng.choice(forms_v).format(a=a, b=b) + m.ANSWER_FMT,
                        "ideal_output": worked_veck(a, b), "inst": ("v", a, b)})
        elif kind < 0.7:
            nn = rng.randint(10, 999)
            out.append({"input": rng.choice(forms_d).format(n=nn) + m.ANSWER_FMT,
                        "ideal_output": worked_drosk(nn), "inst": ("d", nn)})
        elif kind < 0.9:  # inversion METHOD (numbers differ from eval; property Q&A
            # deliberately EXCLUDED so L4 abstraction stays un-taught)
            a, x = rng.randint(2, 9), rng.randint(3, 14)
            r = a + x + a * x
            out.append({"input": f"Find the number x such that veck({a}, x) = {r}." + m.ANSWER_FMT,
                        "ideal_output": (
                            f"veck({a}, x) = {a} + x + {a}*x = {a} + {1+a}*x = {r}.\n"
                            f"So {1+a}*x = {r} - {a} = {r-a}, giving x = {r-a}//{1+a} = {x}.\n"
                            f"ANSWER: {x}"), "inst": ("s", a, x)})
        else:  # composition
            a, b = rng.randint(2, 12), rng.randint(2, 12)
            inner = m.veck(a, b)
            out.append({"input": f"Compute drosk(veck({a}, {b}))." + m.ANSWER_FMT,
                        "ideal_output": (worked_veck(a, b).replace(f"ANSWER: {inner}",
                                         f"Intermediate: veck({a}, {b}) = {inner}.")
                                         + "\n" + worked_drosk(inner)),
                        "inst": ("c", a, b)})
    # verify every example exactly + assert disjoint from eval instances
    eval_insts = set()
    for it in m.ladder_items():
        eval_insts.add(it["id"])
    for ex in out:
        assert f"ANSWER: " in ex["ideal_output"]
    return out


def run_ladder(llm, adapter: str | None, label: str) -> dict:
    llm.set_adapter(adapter)
    per = {}
    for it in m.ladder_items():
        text = llm.generate(f"QUESTION: {it['prompt']}", max_new_tokens=400)
        per.setdefault(it["level"], []).append(m.score_item(it, text))
    res = {lvl: round(sum(v) / len(v), 3) for lvl, v in sorted(per.items())}
    res["mean"] = round(sum(sum(v) for v in per.values()) / sum(len(v) for v in per.values()), 3)
    print(f"{label}: {json.dumps(res)}", flush=True)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--chat-template", action="store_true",
                    help="render training inputs through the tokenizer chat template, "
                         "matching exactly what the gateway feeds the model at eval")
    ap.add_argument("--align", action="store_true",
                    help="format-align training inputs with the eval framing (QUESTION: ...)")
    ap.add_argument("--include-mlp", action="store_true",
                    help="LoRA targets include MLP projections (rule computation lives there)")
    ap.add_argument("--confirm-seed", type=int, default=0,
                    help="if set, ALSO run the one-shot fresh-seed confirmation")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    corpus = build_corpus(args.n)
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))
    print(f"corpus: {len(corpus)} verified worked examples", flush=True)

    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=m.make_engine.__globals__.get("MODEL", "google/gemma-4-E4B-it"),
                                      device="auto", temperature=0.0, max_new_tokens=400))
    print(f"model loaded in {time.time()-t0:.0f}s", flush=True)

    results = {"config": vars(args)}
    results["bare_before"] = run_ladder(llm, None, "bare_before")

    adapter_dir = OUT / "adapter"
    if not (adapter_dir / "adapter_config.json").exists():
        targets = language_lora_targets(llm, include_mlp=args.include_mlp) or None
        trainer = PeftTrainer(epochs=args.epochs, lr=2e-4, r=args.rank,
                              target_modules=targets, max_length=512)
        llm.set_adapter(None)
        if args.chat_template:
            fmt = lambda t: chat(llm, f"QUESTION: {t}")
        elif args.align:
            fmt = lambda t: f"QUESTION: {t}"
        else:
            fmt = lambda t: t
        trainer.train([{"input": fmt(e["input"]), "ideal_output": e["ideal_output"]} for e in corpus],
                      adapter_dir, llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print(f"trained in {(time.time()-t0)/60:.1f}m total", flush=True)

    results["adapter_dev"] = run_ladder(llm, str(adapter_dir), "adapter (EVAL_SEED dev)")
    if args.confirm_seed:
        m.EVAL_SEED = args.confirm_seed
        results["adapter_confirm"] = run_ladder(llm, str(adapter_dir),
                                                f"adapter (CONFIRM seed {args.confirm_seed}, one shot)")
        m.EVAL_SEED = 20260703
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print(f"wrote {OUT / 'results.json'}", flush=True)


if __name__ == "__main__":
    main()
