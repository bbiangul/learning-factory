"""v271: does a correction GENERALIZE to the class? (rule domain, where the model is capable)

The self-improvement thesis, tested where it has a real chance: a RULE the
model can learn, not the code-writing ceiling (v270/v270b). We invent a rule,
UNDER-teach it so the adapter is wrong on part of a held-out pool (headroom),
then a "user" corrects a disjoint CORRECTION set, and we measure improvement
on a GENERALIZATION set the corrections never touched. Three arms isolate
patching from learning:

  A baseline        : under-taught adapter, no corrections
  B retrieval patch : corrections ingested as retrievable chunks (F16) — fixes
                      the corrected instances, should NOT generalize
  C weights learning: corrections retrained into the adapter — should
                      generalize to the class if it is real learning

Invented rule (absent from pretraining): zmorp(a, b) = (a + b) if (a+b) is even
else (a * b).  Ground truth computed at eval time; instances seed-disjoint.

Run: .venv/bin/python scripts/correction_generalization.py
"""
from __future__ import annotations

import json
import random
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402

OUT = Path("docs/runs/v271_correction_generalization_20260704")
FMT = " Show your work and finish with a line: ANSWER: <number>."


def zorp(a: int, b: int) -> int:
    s = a + b
    return s if s % 2 == 0 else a * b


def parse(text: str):
    m = re.findall(r"ANSWER:\s*(-?\d+)", text, re.I)
    return int(m[-1]) if m else None


def instances(seed: int, n: int):
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        a, b = rng.randint(2, 40), rng.randint(2, 40)
        out.append({"a": a, "b": b, "prompt": f"Compute zorp({a}, {b})." + FMT,
                    "answer": zorp(a, b)})
    return out


def worked(a: int, b: int) -> str:
    s = a + b
    if s % 2 == 0:
        return f"zorp: a+b={s} is even, so zorp = a+b = {s}.\nANSWER: {s}"
    return f"zorp: a+b={s} is odd, so zorp = a*b = {a*b}.\nANSWER: {a*b}"


def score(llm, insts) -> float:
    ok = 0
    for it in insts:
        ok += (parse(llm.generate(f"QUESTION: {it['prompt']}", max_new_tokens=200)) == it["answer"])
    return round(ok / len(insts), 3)


def train_adapter(llm, examples, out_dir):
    llm.set_adapter(None)
    PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                max_length=384).train(
        [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]} for e in examples],
        out_dir, llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=200))

    # UNDER-teach: only the EVEN branch (a+b even -> a+b). The odd branch is left untaught,
    # so the adapter will be wrong on odd-sum cases -> that is our headroom / the "class"
    # the corrections must generalize to.
    rng = random.Random(4040)
    under = []
    while len(under) < 200:
        a, b = rng.randint(2, 40), rng.randint(2, 40)
        if (a + b) % 2 == 0:
            under.append({"input": f"Compute zorp({a}, {b})." + FMT, "ideal_output": worked(a, b)})
    if not (OUT / "under" / "adapter_config.json").exists():
        train_adapter(llm, under, OUT / "under")

    # ONE odd-sum pool of unique (a,b), then PARTITION -> disjoint by construction.
    prng = random.Random(5150)
    seen, pool = set(), []
    while len(pool) < 32:
        a, b = prng.randint(2, 40), prng.randint(2, 40)
        if (a + b) % 2 == 1 and (a, b) not in seen:
            seen.add((a, b))
            pool.append({"a": a, "b": b, "prompt": f"Compute zorp({a}, {b})." + FMT,
                         "answer": zorp(a, b)})
    prng.shuffle(pool)
    corr_set = pool[:20]   # the user corrects these
    gen_set = pool[20:32]  # NEVER corrected — measures class generalization
    assert not ({(i['a'], i['b']) for i in corr_set} & {(i['a'], i['b']) for i in gen_set})

    llm.set_adapter(str(OUT / "under"))
    results = {"A_baseline_gen": score(llm, gen_set),
               "baseline_corr": score(llm, corr_set)}
    print(f"A baseline: gen-set {results['A_baseline_gen']}, corr-set {results['baseline_corr']}", flush=True)

    # ---- Arm B: retrieval patch (F16). Corrections ingested as retrievable chunks via Engine.
    tmp = Path(tempfile.mkdtemp(prefix="v271b_"))
    s = Settings(db_path=str(tmp / "e.db"),
                 model=ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                                   device="auto", temperature=0.0, max_new_tokens=200),
                 embedding=EmbeddingConfig(runtime="stub", dim=16),
                 grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp / "a")))
    eng = Engine(s)
    eng.llm.set_adapter(str(OUT / "under"))
    pack = eng.db.create_domain_pack("zorp")
    for it in corr_set:
        eng.correct(it["prompt"], f"zorp({it['a']}, {it['b']}) = {it['answer']}", pack_id=pack)
    b_corr = sum(1 for it in corr_set if parse(eng.chat_as(pack, it["prompt"])) == it["answer"]) / len(corr_set)
    b_gen = sum(1 for it in gen_set if parse(eng.chat_as(pack, it["prompt"])) == it["answer"]) / len(gen_set)
    results["B_retrieval_corr"] = round(b_corr, 3)
    results["B_retrieval_gen"] = round(b_gen, 3)
    print(f"B retrieval patch: corr-set {results['B_retrieval_corr']}, gen-set {results['B_retrieval_gen']}", flush=True)
    eng.close()

    # ---- Arm C: weights learning. Retrain adapter on under-taught + the corrections.
    corr_examples = [{"input": it["prompt"], "ideal_output": worked(it["a"], it["b"])} for it in corr_set]
    if not (OUT / "corrected" / "adapter_config.json").exists():
        train_adapter(llm, under + corr_examples * 4, OUT / "corrected")
    llm.set_adapter(str(OUT / "corrected"))
    results["C_weights_corr"] = score(llm, corr_set)
    results["C_weights_gen"] = score(llm, gen_set)
    print(f"C weights learning: corr-set {results['C_weights_corr']}, gen-set {results['C_weights_gen']}", flush=True)

    results["verdict"] = (
        "generalization (gen-set, never corrected): "
        f"baseline {results['A_baseline_gen']} | retrieval-patch {results['B_retrieval_gen']} | "
        f"weights-learning {results['C_weights_gen']}. "
        "If C_gen >> A_gen and > B_gen, user corrections generalized to the CLASS via weights "
        "(real learning); if only corr-set improved, it was patching.")
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print(results["verdict"], flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
