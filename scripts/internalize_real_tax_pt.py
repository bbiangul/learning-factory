"""v269: real-knowledge internalization in PORTUGUESE — Brazilian tax rules.

Generalization test for the v256/v265 recipe on a NEW domain (accounting) and a
NEW language (Portuguese): the factory self-generates a scorer-verified
curriculum from real Simples Nacional rules (Anexo I, Comercio) and internalizes
them into weights. Evaluated BARE (no notes/retrieval; amnesia-proof) vs base on
a held-out ladder whose answers are computed mechanically at eval time.

Rules (Anexo I): faixas de RBT12 -> aliquota nominal / parcela a deduzir:
  <=180000: 4.00% (0);  180000.01-360000: 7.30% (5940);
  360000.01-720000: 9.50% (13860);  720000.01-1800000: 10.70% (22500)
  aliquota efetiva = (RBT12*nominal - deducao)/RBT12 ; DAS vence dia 20.

Run: .venv/bin/python scripts/internalize_real_tax_pt.py
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402

OUT = Path("docs/runs/v269_real_tax_pt_internalization_20260704")
CORPUS_SEED = 838383
EVAL_SEED = 20260709
CONFIRM_SEED = 20260710
FMT = " Termine com uma linha: RESPOSTA: <numero>."

BANDS = [(180000, 4.00, 0), (360000, 7.30, 5940),
         (720000, 9.50, 13860), (1800000, 10.70, 22500)]


def band(rbt12: float):
    for cap, nom, ded in BANDS:
        if rbt12 <= cap:
            return nom, ded, cap
    return None


def effective(rbt12: float) -> float:
    nom, ded, _ = band(rbt12)
    return round((rbt12 * nom / 100 - ded) / rbt12 * 100, 2)


def parse(text: str):
    ms = re.findall(r"RESPOSTA:\s*R?\$?\s*([\d.,]+)", text, re.I)
    if not ms:
        return None
    raw = ms[-1].strip().rstrip(".")
    # normalize BR number: 9,50 -> 9.50 ; 13.860,00 -> 13860.00
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    try:
        return round(float(raw), 2)
    except ValueError:
        return None


def ladder(seed: int) -> list[dict]:
    rng = random.Random(seed)
    items = [
        {"id": "L0_nominal_3a", "level": "L0",
         "prompt": "Pelas minhas notas, qual a aliquota nominal da 3a faixa do Anexo I?" + FMT,
         "answer": 9.50},
    ]
    for _ in range(3):  # L1: fresh RBT12 -> nominal rate
        v = rng.choice([120000, 250000, 300000, 450000, 600000, 800000, 1200000, 1500000])
        nom, _, _ = band(v)
        items.append({"id": f"L1_nominal_{v}", "level": "L1",
                      "prompt": f"Uma empresa comercial tem RBT12 de R$ {v:,.2f}. Qual a "
                                f"aliquota nominal aplicavel?".replace(",", "X").replace(".", ",").replace("X", ".") + FMT,
                      "answer": nom})
    for _ in range(3):  # L2: effective rate computation
        v = rng.choice([200000, 400000, 500000, 700000, 900000, 1100000])
        items.append({"id": f"L2_efetiva_{v}", "level": "L2",
                      "prompt": f"Calcule a aliquota efetiva do Simples Nacional (Anexo I) "
                                f"para RBT12 de R$ {v}." + FMT,
                      "answer": effective(v)})
    v = rng.choice([260000, 480000, 850000])
    items.append({"id": f"L3_word_{v}", "level": "L3",
                  "prompt": f"Meu cliente faturou {v} reais nos ultimos doze meses e vende "
                            f"mercadorias. Pela nossa regra, qual a parcela a deduzir da faixa "
                            f"dele?" + FMT, "answer": band(v)[1]})
    items.append({"id": "L4_vencimento", "level": "L4",
                  "prompt": "Em que dia do mes vence o DAS do Simples Nacional?" + FMT,
                  "answer": 20})
    items.append({"id": "L4_boundary", "level": "L4",
                  "prompt": "Uma empresa com RBT12 de exatamente R$ 360.000,00 esta em qual "
                            "faixa (1, 2, 3 ou 4)?" + FMT, "answer": 2})
    return items


def score(item, text) -> float:
    return 1.0 if parse(text) == round(float(item["answer"]), 2) else 0.0


def worked(v: float) -> str:
    nom, ded, cap = band(v)
    eff = effective(v)
    return (f"RBT12 = R$ {v:.2f}. Faixa com teto R$ {cap:.2f}: aliquota nominal {nom}% , "
            f"parcela a deduzir R$ {ded:.2f}.\n"
            f"Aliquota efetiva = (RBT12 * {nom}% - {ded}) / RBT12 = {eff}%.\n"
            f"RESPOSTA: {eff}")


def build_corpus(n: int = 380) -> list[dict]:
    rng = random.Random(CORPUS_SEED)
    out = []
    while len(out) < n:
        k = rng.random()
        v = rng.uniform(20000, 1750000)
        v = round(v, 2)
        nom, ded, cap = band(v)
        if k < 0.4:  # nominal rate lookup
            out.append({"input": f"Qual a aliquota nominal do Anexo I para RBT12 de R$ {v:.2f}?" + FMT,
                        "ideal_output": (f"RBT12 R$ {v:.2f} fica na faixa de teto R$ {cap:.2f}. "
                                         f"Aliquota nominal {nom}%.\nRESPOSTA: {nom}")})
        elif k < 0.75:  # effective computation
            out.append({"input": f"Calcule a aliquota efetiva do Anexo I para RBT12 de R$ {v:.2f}." + FMT,
                        "ideal_output": worked(v)})
        elif k < 0.9:  # parcela a deduzir
            out.append({"input": f"Qual a parcela a deduzir para RBT12 de R$ {v:.2f}?" + FMT,
                        "ideal_output": (f"RBT12 R$ {v:.2f}, faixa teto R$ {cap:.2f}. "
                                         f"Parcela a deduzir R$ {ded:.2f}.\nRESPOSTA: {ded}")})
        else:  # DAS deadline
            out.append({"input": "Em que dia vence o DAS do Simples Nacional?" + FMT,
                        "ideal_output": "O DAS vence no dia 20 do mes subsequente.\nRESPOSTA: 20"})
    return out


def run(llm, adapter, seed, label):
    llm.set_adapter(adapter)
    per = {}
    for it in ladder(seed):
        per.setdefault(it["level"], []).append(score(it, llm.generate(f"QUESTION: {it['prompt']}", max_new_tokens=400)))
    res = {l: round(sum(v) / len(v), 3) for l, v in sorted(per.items())}
    res["mean"] = round(sum(sum(v) for v in per.values()) / sum(len(v) for v in per.values()), 3)
    print(f"{label}: {json.dumps(res)}", flush=True)
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    corpus = build_corpus()
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))
    # verify a sample of the worked effective-rate outputs against the parser
    bad = sum(1 for e in corpus if "efetiva" in e["input"].lower() and parse(e["ideal_output"]) is None)
    print(f"corpus: {len(corpus)} PT examples, unparseable worked outputs: {bad}", flush=True)
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=400))
    results = {"bare_base": run(llm, None, EVAL_SEED, "bare_base")}
    adapter = OUT / "adapter"
    if not (adapter / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                    max_length=512).train(
            [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]} for e in corpus],
            adapter, llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("trained", flush=True)
    results["bare_adapter_dev"] = run(llm, str(adapter), EVAL_SEED, "bare_adapter_dev")
    results["bare_adapter_confirm"] = run(llm, str(adapter), CONFIRM_SEED, "bare_adapter_confirm (one shot)")
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
