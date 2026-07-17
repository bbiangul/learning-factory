"""v270: self-correcting compute loop — learn to write correct code from verified fixes.

The v269b finding: the 4B writes plausible-but-buggy branch code (wrong tax
bracket) even with the rule table available. Idea (Bruno): let the factory
teach itself to write correct code — practice, self-correct against a verifier
(ground truth available at PRACTICE time only), harvest the verified-correct
code trajectories, retrain. Then measure FIRST-attempt code correctness (no
verifier — deploy conditions) on FRESH held-out values.

Honesty:
- rules table is provided in context on both practice and eval (realistic:
  the owner uploaded them);
- PRACTICE instances (seed 606060) are disjoint from EVAL instances
  (seed 707070); we train ONLY on verified-correct code from practice;
- the metric is first-attempt correctness on UNSEEN RBT12 values — so a win
  means the model learned to write correct branch code, not memorize answers.

Run: .venv/bin/python scripts/self_correct_compute.py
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
import internalize_real_tax_pt as tax  # noqa: E402

OUT = Path("docs/runs/v270_self_correct_compute_20260704")
PY = sys.executable
RULES = ("Regras do Anexo I do Simples Nacional. Faixas por RBT12 (receita bruta 12 meses) "
         "-> (aliquota nominal, parcela a deduzir): "
         "ate 180000,00: 4,00% e 0; "
         "de 180000,01 a 360000,00: 7,30% e 5940; "
         "de 360000,01 a 720000,00: 9,50% e 13860; "
         "de 720000,01 a 1800000,00: 10,70% e 22500. "
         "Aliquota efetiva (em porcentagem) = (RBT12 * nominal/100 - deducao) / RBT12 * 100.")


def run_code(code: str, work: Path):
    f = work / "c.py"
    f.write_text(code)
    try:
        p = subprocess.run([PY, str(f)], capture_output=True, text=True, timeout=10)
        return (p.stdout, None) if p.returncode == 0 else (None, p.stderr[-300:])
    except subprocess.TimeoutExpired:
        return None, "timeout"


def extract_code(text: str):
    m = re.findall(r"```(?:python)?\s*\n(.*?)```", text, re.S)
    return m[-1].strip() if m else None


def answer_of(out: str):
    if not out:
        return None
    m = re.findall(r"ANSWER:\s*([\-\d.,]+)", out, re.I)
    if not m:
        return None
    raw = m[-1].strip().rstrip(".")
    if "," in raw and "." in raw:
        raw = raw.replace(".", "").replace(",", ".")
    elif "," in raw:
        raw = raw.replace(",", ".")
    try:
        return round(float(raw), 2)
    except ValueError:
        return None


CODE_PROMPT = (
    "Usando as REGRAS abaixo, escreva um script python3 completo que calcula a resposta da "
    "PERGUNTA. Selecione a faixa correta comparando o RBT12 com os limites. Termine com uma "
    "unica linha: print('ANSWER:', round(valor, 2))\n\nREGRAS:\n{rules}\n\nPERGUNTA:\n{q}\n\n"
    "Responda APENAS com um bloco de codigo python.")

FIX_PROMPT = (
    "Seu codigo executou mas deu a resposta ERRADA. Resposta correta = {correct}. "
    "Voce obteve {got}. Provavelmente escolheu a faixa errada ou a unidade errada "
    "(a efetiva e em PORCENTAGEM). Reescreva o script inteiro corrigindo. Termine com "
    "print('ANSWER:', round(valor, 2)). Apenas o bloco de codigo.\n\nCODIGO ANTERIOR:\n{code}")


def compute_instances(seed: int, n: int):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        v = round(rng.uniform(60000, 1750000), 2)
        out.append({"rbt12": v,
                    "prompt": f"Calcule a aliquota efetiva do Anexo I para RBT12 de R$ {v:.2f}.",
                    "answer": tax.effective(v)})
    return out


def attempt(llm, prompt, work, correct=None, allow_fix=0):
    """One code attempt (+ optional verified self-corrections). Returns (got, code, n_tries)."""
    text = llm.generate(f"QUESTION: {CODE_PROMPT.format(rules=RULES, q=prompt)}", max_new_tokens=500)
    code = extract_code(text)
    tries = 1
    if not code:
        return None, None, tries
    out, err = run_code(code, work)
    got = answer_of(out)
    while allow_fix and got != correct and tries <= allow_fix:
        # verified self-correction: only possible at PRACTICE time (correct known)
        fb = FIX_PROMPT.format(correct=correct, got=got, code=code)
        text = llm.generate(f"QUESTION: {fb}", max_new_tokens=500)
        nc = extract_code(text)
        tries += 1
        if not nc:
            break
        code = nc
        out, err = run_code(code, work)
        got = answer_of(out)
    return got, code, tries


def first_attempt_rate(llm, insts, work) -> float:
    ok = 0
    for it in insts:
        got, _, _ = attempt(llm, it["prompt"], work)
        ok += (got == round(it["answer"], 2))
    return round(ok / len(insts), 3)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v270_"))
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=500))
    # start from the v269 internalized tax adapter (rules already in weights)
    base_adapter = "docs/runs/v269_real_tax_pt_internalization_20260704/adapter"
    llm.set_adapter(base_adapter)

    eval_insts = compute_instances(707070, 12)
    results = {}
    results["first_attempt_before"] = first_attempt_rate(llm, eval_insts, work)
    print(f"first-attempt correct BEFORE self-learning: {results['first_attempt_before']}", flush=True)

    # PRACTICE with verified self-correction; harvest correct code trajectories
    practice = compute_instances(606060, 40)
    harvested, sc_lift = [], {"attempt1": 0, "after_fix": 0}
    for it in practice:
        g1, _, _ = attempt(llm, it["prompt"], work)  # attempt 1 only (measure raw)
        sc_lift["attempt1"] += (g1 == round(it["answer"], 2))
        gF, code, tries = attempt(llm, it["prompt"], work, correct=round(it["answer"], 2), allow_fix=2)
        sc_lift["after_fix"] += (gF == round(it["answer"], 2))
        if gF == round(it["answer"], 2) and code:
            harvested.append({
                "input": CODE_PROMPT.format(rules=RULES, q=it["prompt"]),
                "ideal_output": f"```python\n{code}\n```"})
    print(f"practice self-correction: attempt1 {sc_lift['attempt1']}/40 -> after-fix "
          f"{sc_lift['after_fix']}/40 | harvested {len(harvested)} verified-correct programs", flush=True)
    (OUT / "harvested.jsonl").write_text("\n".join(json.dumps(h) for h in harvested))

    # train a NEW adapter on internalized-rules corpus + harvested correct code
    if harvested and not (OUT / "adapter" / "adapter_config.json").exists():
        rule_corpus = [json.loads(l) for l in
                       Path("docs/runs/v269_real_tax_pt_internalization_20260704/corpus.jsonl").read_text().splitlines()]
        corpus = rule_corpus + harvested * 4  # upweight the verified code fixes
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                    max_length=640).train(
            [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]} for e in corpus],
            OUT / "adapter", llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("retrained on verified code fixes", flush=True)

    llm.set_adapter(str(OUT / "adapter"))
    results["first_attempt_after"] = first_attempt_rate(llm, eval_insts, work)
    results["practice_self_correction"] = {"attempt1": sc_lift["attempt1"],
                                           "after_fix": sc_lift["after_fix"], "n": 40,
                                           "harvested": len(harvested)}
    print(f"first-attempt correct AFTER self-learning: {results['first_attempt_after']} "
          f"(fresh held-out values, no verifier)", flush=True)
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
