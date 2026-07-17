"""v272: prerequisite curriculum — does learning the BASIC skill unlock the failed one?

Bruno's insight: v270b failed (0/40 blind tax-branch code) not because the 4B
"can't code," but because it lacks the PREREQUISITE generic skill underneath —
"given a value and a table of (threshold, params), write correct
branch-selection code in Python." Knowledge is a chain; teaching the top when
a link below is weak fails. Test: step back, learn the basic, then come up.

Chain:
  PREREQUISITE (domain-free): given v and a table of bands
    [(upper_limit, rate, deduction)], write python that selects the correct
    band and computes rate*v - deduction. Verified by execution on RANDOM
    tables (so it must generalize the branch logic, not memorize one table).
  TARGET (the v270b failure): blind tax effective-rate code, no rule table.

Arms:
  direct     : the v269 tax adapter, blind target (baseline = v270b, ~0.0)
  prereq     : adapter trained on the generic prerequisite, then the target
  prereq+tax : prerequisite + tax rules, then the target
Also: does the prerequisite GENERALIZE to unseen tables (control)?

Honesty: prerequisite tables generated with random thresholds/params, verified
by execution; target eval values seed-disjoint from everything; blind target.

Run: .venv/bin/python scripts/prerequisite_curriculum.py
"""
from __future__ import annotations

import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402
import self_correct_compute as sc  # noqa: E402
import internalize_real_tax_pt as tax  # noqa: E402

OUT = Path("docs/runs/v272_prerequisite_curriculum_20260704")
PY = sys.executable
V269_ADAPTER = "docs/runs/v269_real_tax_pt_internalization_20260704/adapter"

# ---- the GENERIC prerequisite skill: threshold-based band selection + linear formula
PREREQ_PROMPT = (
    "You are given a value V and a table of bands, each band as "
    "[upper_limit, rate_percent, deduction]. Select the FIRST band whose "
    "upper_limit >= V, then compute result = (V * rate_percent/100 - deduction) / V * 100, "
    "rounded to 2 decimals. Write a complete python3 script that does this for the given "
    "V and TABLE and ends with print('ANSWER:', round(result, 2)).\n\n"
    "V = {v}\nTABLE = {table}\n\nReturn ONLY one fenced python code block.")


def prereq_answer(v, table):
    for upper, rate, ded in table:
        if v <= upper:
            return round((v * rate / 100 - ded) / v * 100, 2)
    return None


def rand_table(rng):
    limits = sorted(rng.sample(range(50_000, 2_000_000), 4))
    return [[limits[i], round(rng.uniform(2, 15), 2), rng.choice([0, 2000, 8000, 15000, 22000])]
            for i in range(4)]


def prereq_instances(seed, n):
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        table = rand_table(rng)
        v = rng.randint(20_000, table[-1][0])
        ans = prereq_answer(v, table)
        if ans is None:
            continue
        out.append({"v": v, "table": table,
                    "prompt": PREREQ_PROMPT.format(v=v, table=json.dumps(table)), "answer": ans})
    return out


def run_code(code, work):
    f = work / "c.py"
    f.write_text(code)
    try:
        p = subprocess.run([PY, str(f)], capture_output=True, text=True, timeout=10)
        return p.stdout if p.returncode == 0 else None
    except subprocess.TimeoutExpired:
        return None


def code_rate(llm, insts, work) -> float:
    ok = 0
    for it in insts:
        text = llm.generate(f"QUESTION: {it['prompt']}", max_new_tokens=500)
        code = sc.extract_code(text)
        got = sc.answer_of(run_code(code, work)) if code else None
        ok += (got == round(it["answer"], 2))
    return round(ok / len(insts), 3)


def worked_prereq(v, table):
    for upper, rate, ded in table:
        if v <= upper:
            eff = round((v * rate / 100 - ded) / v * 100, 2)
            return (f"```python\n"
                    f"V = {v}\nTABLE = {json.dumps(table)}\n"
                    f"for upper, rate, ded in TABLE:\n"
                    f"    if V <= upper:\n"
                    f"        result = (V * rate/100 - ded) / V * 100\n"
                    f"        break\n"
                    f"print('ANSWER:', round(result, 2))\n```")
    return ""


# ---- the TARGET: blind tax effective-rate code (the v270b failure)
BLIND_TAX = ("Escreva um script python3 que calcula a aliquota efetiva. Selecione a faixa "
             "correta do Anexo I do Simples Nacional comparando o RBT12 com os limites, e use "
             "a aliquota nominal e a parcela a deduzir corretas. Termine com "
             "print('ANSWER:', round(valor, 2)).\n\nPERGUNTA:\n{q}\n\nApenas o bloco de codigo python.")


def tax_blind_rate(llm, insts, work) -> float:
    ok = 0
    for it in insts:
        text = llm.generate(f"QUESTION: {BLIND_TAX.format(q=it['prompt'])}", max_new_tokens=500)
        code = sc.extract_code(text)
        got = sc.answer_of(run_code(code, work)) if code else None
        ok += (got == round(it["answer"], 2))
    return round(ok / len(insts), 3)


def train(llm, examples, out_dir):
    if (out_dir / "adapter_config.json").exists():
        return
    llm.set_adapter(None)
    PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                max_length=640).train(
        [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]} for e in examples],
        out_dir, llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v272_"))
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=500))

    prereq_train = prereq_instances(3131, 250)
    prereq_test = prereq_instances(9292, 15)   # UNSEEN tables -> generalization control
    tax_eval = sc.compute_instances(707070, 12)
    results = {}

    # baseline (v269 tax adapter): both the prerequisite skill and the blind target
    llm.set_adapter(V269_ADAPTER)
    results["direct_prereq_generalize"] = code_rate(llm, prereq_test, work)
    results["direct_tax_blind"] = tax_blind_rate(llm, tax_eval, work)
    print(f"DIRECT: prereq-skill {results['direct_prereq_generalize']}, "
          f"tax-blind {results['direct_tax_blind']}", flush=True)

    # arm PREREQ: learn the generic branch-selection skill first
    prereq_examples = [{"input": e["prompt"], "ideal_output": worked_prereq(e["v"], e["table"])}
                       for e in prereq_train]
    train(llm, prereq_examples, OUT / "prereq")
    llm.set_adapter(str(OUT / "prereq"))
    results["prereq_generalize"] = code_rate(llm, prereq_test, work)   # did the basic skill stick + generalize?
    results["prereq_then_tax_blind"] = tax_blind_rate(llm, tax_eval, work)  # did it unlock the target?
    print(f"PREREQ: prereq-skill {results['prereq_generalize']} (unseen tables), "
          f"tax-blind {results['prereq_then_tax_blind']}", flush=True)

    # arm PREREQ+TAX: prerequisite + the tax rules together (full chain)
    tax_corpus = [json.loads(l) for l in
                  Path("docs/runs/v269_real_tax_pt_internalization_20260704/corpus.jsonl").read_text().splitlines()]
    train(llm, prereq_examples + tax_corpus, OUT / "prereq_tax")
    llm.set_adapter(str(OUT / "prereq_tax"))
    results["prereq_tax_then_blind"] = tax_blind_rate(llm, tax_eval, work)
    print(f"PREREQ+TAX: tax-blind {results['prereq_tax_then_blind']}", flush=True)

    results["verdict"] = (
        f"tax-blind (the v270b failure, ~0.0): direct {results['direct_tax_blind']} | "
        f"prereq-first {results['prereq_then_tax_blind']} | "
        f"prereq+tax {results['prereq_tax_then_blind']}. "
        f"prerequisite skill generalized to unseen tables: direct "
        f"{results['direct_prereq_generalize']} -> after learning {results['prereq_generalize']}. "
        "If prereq-first/prereq+tax >> direct on tax-blind, learning the basic UNLOCKED the "
        "skill that failed direct training — curriculum overcomes the prerequisite gap.")
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print(results["verdict"], flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
