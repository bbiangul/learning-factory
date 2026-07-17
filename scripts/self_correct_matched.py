"""v270b: matched-condition self-correction (the v270 fix).

v270 harvested verified code produced WITH the rule table in the prompt, then
evaluated blind -> regressed (0.167->0.0): the training taught context-
dependence. Hypothesis (the design lesson): if we harvest under the DEPLOY
condition — a BLIND prompt (no rule table), self-corrected against the
verifier, target = the correct code — then training generalizes and blind
first-attempt improves.

Loop: blind prompt -> model writes code -> execute -> if wrong, verifier
feedback (correct answer + the right band) -> model rewrites -> harvest the
(blind-prompt, corrected-correct-code) pair. Train. Eval BLIND, fresh values.

Honesty: practice seed 616161, eval seed 707070 (disjoint, asserted); train
only on verified-correct code; metric = blind first-attempt on unseen values.

Run: .venv/bin/python scripts/self_correct_matched.py
"""
from __future__ import annotations

import json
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

OUT = Path("docs/runs/v270b_self_correct_matched_20260704")
V269_ADAPTER = "docs/runs/v269_real_tax_pt_internalization_20260704/adapter"

# BLIND prompt = deploy condition: NO rule table; the model must select the band from weights.
BLIND = ("Escreva um script python3 que calcula a resposta. Selecione a faixa correta do "
         "Anexo I do Simples Nacional comparando o RBT12 com os limites das faixas, e use a "
         "aliquota nominal e a parcela a deduzir corretas. Termine com "
         "print('ANSWER:', round(valor, 2)).\n\nPERGUNTA:\n{q}\n\nApenas o bloco de codigo python.")

FIX = ("Seu codigo executou mas deu a resposta ERRADA. A resposta correta e {correct}. "
       "Para RBT12 = {rbt}, a faixa correta tem aliquota nominal {nom}% e parcela a deduzir "
       "{ded}. Reescreva o script inteiro corrigindo a selecao da faixa e a formula "
       "(efetiva em PORCENTAGEM). Termine com print('ANSWER:', round(valor, 2)). "
       "Apenas o bloco de codigo.\n\nCODIGO ANTERIOR:\n{code}")


def blind_attempt(llm, inst, work, allow_fix=0):
    prompt = BLIND.format(q=inst["prompt"])
    text = llm.generate(f"QUESTION: {prompt}", max_new_tokens=500)
    code = sc.extract_code(text)
    if not code:
        return None, None
    out, _ = sc.run_code(code, work)
    got = sc.answer_of(out)
    correct = round(inst["answer"], 2)
    tries = 0
    while allow_fix and got != correct and tries < allow_fix:
        nom, ded, _ = tax.band(inst["rbt12"])
        fb = FIX.format(correct=correct, rbt=f"{inst['rbt12']:.2f}", nom=nom, ded=ded, code=code)
        text = llm.generate(f"QUESTION: {fb}", max_new_tokens=500)
        nc = sc.extract_code(text)
        tries += 1
        if not nc:
            break
        code = nc
        out, _ = sc.run_code(code, work)
        got = sc.answer_of(out)
    return got, code


def blind_first_rate(llm, insts, work):
    ok = 0
    for it in insts:
        got, _ = blind_attempt(llm, it, work)
        ok += (got == round(it["answer"], 2))
    return round(ok / len(insts), 3)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v270b_"))
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=500))
    llm.set_adapter(V269_ADAPTER)

    eval_insts = sc.compute_instances(707070, 12)
    practice = sc.compute_instances(616161, 40)
    assert not (set(i["rbt12"] for i in eval_insts) & set(i["rbt12"] for i in practice))

    results = {"blind_before": blind_first_rate(llm, eval_insts, work)}
    print(f"blind first-attempt BEFORE: {results['blind_before']}", flush=True)

    # harvest BLIND-prompt -> corrected-correct-code (matched to deploy)
    harvested, fixed = [], 0
    for it in practice:
        got, code = blind_attempt(llm, it, work, allow_fix=2)
        if got == round(it["answer"], 2) and code:
            fixed += 1
            harvested.append({"input": BLIND.format(q=it["prompt"]),
                              "ideal_output": f"```python\n{code}\n```"})
    (OUT / "harvested.jsonl").write_text("\n".join(json.dumps(h) for h in harvested))
    print(f"harvested {len(harvested)}/40 blind-correct programs", flush=True)

    if harvested and not (OUT / "adapter" / "adapter_config.json").exists():
        rule_corpus = [json.loads(l) for l in
                       Path("docs/runs/v269_real_tax_pt_internalization_20260704/corpus.jsonl").read_text().splitlines()]
        corpus = rule_corpus + harvested * 5  # upweight the blind-correct code
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                    max_length=640).train(
            [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]} for e in corpus],
            OUT / "adapter", llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("retrained on blind-correct code", flush=True)

    if (OUT / "adapter" / "adapter_config.json").exists():
        llm.set_adapter(str(OUT / "adapter"))
        results["blind_after"] = blind_first_rate(llm, eval_insts, work)
    else:
        results["blind_after"] = None  # 0/40 harvest -> no adapter trained (capability ceiling)
    results["harvested"] = len(harvested)
    results["note"] = ("blind (no rules in context) first-attempt code correctness on fresh "
                       "held-out values; v270 mismatched harvest regressed 0.167->0.0")
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print(f"blind first-attempt AFTER (matched harvest): {results['blind_after']}", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
