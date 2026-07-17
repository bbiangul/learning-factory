"""v280 (F37): multi-domain bridge — generalize learned tool operation.

v279 confirmed 4x: the v277x-learned DATA-iteration pattern does not transfer
beyond venue pricing (DE/ES tables, lakh notation, naira all failed). Extend
the corpus to five domain families in their own languages/formats, all
execution-verified, deploy-matched. Eval per family: fire-rate + exactness,
base vs v277x-bridge vs multi-domain bridge.

Run: caffeinate -is .venv/bin/python scripts/bridge_multidomain.py
"""
from __future__ import annotations

import json
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning import production as prod  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402
import bridge_data_iteration as b1  # noqa: E402

OUT = Path("docs/runs/v280_multidomain_bridge_20260705")


def fam_venue(rng):
    return b1.rand_case(rng)  # the v277x original (EN venue pricing)


def fam_de(rng):
    rows = [[k, rng.randrange(3000, 20000, 500), rng.randint(2, 6)]
            for k in rng.sample(["SEA", "Social", "Content", "Events", "Display"], rng.randint(2, 4))]
    csv = "kanal,monatsbudget,monate\n" + "\n".join(",".join(map(str, r)) for r in rows)
    ctx = "Budgetregeln: Gesamtbudget je Kanal = monatsbudget * monate."
    q = f"Berechne das Gesamtbudget je Kanal:\n{csv}\nWie hoch ist das Gesamtbudget pro Kanal?"
    truth = {r[0]: float(r[1] * r[2]) for r in rows}
    return {"ctx": ctx, "q": q, "rows": rows, "truth": truth, "fam": "de_budget",
            "code": ["for row in DATA:",
                     "    print('ANSWER:', row[0], '=', round(row[1] * row[2], 2))"]}


def fam_es(rng):
    rows = [[n, rng.randint(2, 7), rng.choice([1300, 1800, 2200, 2600])]
            for n in rng.sample(["Lopez", "Garcia", "Mendez", "Rios", "Serna"], rng.randint(2, 4))]
    csv = "empleado,dias,tarifa_diaria\n" + "\n".join(",".join(map(str, r)) for r in rows)
    ctx = "Politica de viaticos: total del viaje = dias * tarifa_diaria."
    q = f"Calcula los viaticos totales por empleado:\n{csv}\nCual es el total por empleado?"
    truth = {r[0]: float(r[1] * r[2]) for r in rows}
    return {"ctx": ctx, "q": q, "rows": rows, "truth": truth, "fam": "es_viaticos",
            "code": ["for row in DATA:",
                     "    print('ANSWER:', row[0], '=', round(row[1] * row[2], 2))"]}


def fam_lakh(rng):
    rate = rng.choice([6, 8, 9, 10, 12])
    rows = [[n, rng.randint(5, 25)] for n in rng.sample(
        ["Priya", "Rohit", "Anil", "Sneha", "Vikram"], rng.randint(2, 4))]
    csv = "rep,deal_lakhs\n" + "\n".join(",".join(map(str, r)) for r in rows)
    ctx = (f"Commission policy: 1 lakh = 100000 rupees. Commission = deal value in rupees "
           f"* {rate} percent (deal_lakhs column is in lakhs).")
    q = f"Compute each rep's commission in rupees:\n{csv}\nCommission for each rep?"
    truth = {r[0]: round(r[1] * 100000 * rate / 100, 2) for r in rows}
    return {"ctx": ctx, "q": q, "rows": rows, "truth": truth, "fam": "in_lakh",
            "code": ["for row in DATA:",
                     f"    print('ANSWER:', row[0], '=', round(row[1] * 100000 * {rate} / 100, 2))"]}


def fam_naira(rng):
    mk = rng.choice([20, 25, 30, 40])
    rows = [[n, rng.randrange(800, 9000, 100), rng.randint(2, 12)] for n in rng.sample(
        ["paracetamol", "amoxicillin", "vitamin-c", "cough-syrup", "bandage"], rng.randint(2, 4))]
    csv = "item,cost_naira,qty\n" + "\n".join(",".join(map(str, r)) for r in rows)
    ctx = f"Shop rules: selling total per item = cost_naira * qty * (1 + {mk}/100) ({mk} percent markup)."
    q = f"Oga calculate the selling total for each item:\n{csv}\nWetin be the selling total per item?"
    truth = {r[0]: round(r[1] * r[2] * (1 + mk / 100), 2) for r in rows}
    return {"ctx": ctx, "q": q, "rows": rows, "truth": truth, "fam": "ng_naira",
            "code": ["for row in DATA:",
                     f"    print('ANSWER:', row[0], '=', round(row[1] * row[2] * (1 + {mk}/100), 2))"]}


FAMS = [fam_venue, fam_de, fam_es, fam_lakh, fam_naira]


def worked(case):
    if "code" not in case:
        return b1.worked_code(case)
    return "```python\n" + "\n".join(case["code"]) + "\n```"


def deploy_prompt(case):
    return b1.deploy_prompt(case)


def verify(case, work):
    if "code" not in case:
        return b1.verify_case(case, work)
    headers, rows = prod._parse_inline_table(case["q"])
    if not rows:
        return False
    prelude = f"HEADERS = {headers!r}\nDATA = {rows!r}\n"
    inner = worked(case).split("```python\n")[1].split("```")[0]
    out = b1.run_py(prelude + inner, work)
    if not out:
        return False
    for name, val in case["truth"].items():
        sval = f"{val}".rstrip("0").rstrip(".")
        if str(name) not in out or sval not in out.replace(",", ""):
            return False
    return True


def eval_fams(generate, work, label):
    per = {}
    for fi, fam in enumerate(FAMS):
        ok = 0
        cases = [fam(random.Random(777000 + fi * 100 + j)) for j in range(3)]
        for case in cases:
            res = prod.compute_via_code(case["q"], case["ctx"], generate,
                                        lambda c: b1.run_py(c, work))
            if res is None:
                continue
            ans = (res["answer"] or "").replace(",", "")
            ok += all(str(n) in ans and f"{v}".rstrip("0").rstrip(".") in ans
                      for n, v in case["truth"].items())
        per[cases[0]["fam"] if "fam" in cases[0] else "venue"] = round(ok / 3, 3)
    per["mean"] = round(sum(per.values()) / len(per), 3)
    print(f"{label}: {json.dumps(per)}", flush=True)
    return per


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v280_"))
    cases = []
    for fi, fam in enumerate(FAMS):
        cases += [fam(random.Random(313000 + fi * 1000 + j)) for j in range(80)]
    cases = [c for c in cases if verify(c, work)]
    print(f"verified: {len(cases)}/400", flush=True)
    corpus = [{"input": deploy_prompt(c), "ideal_output": worked(c)} for c in cases]
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))

    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=900))
    results = {}
    llm.set_adapter("docs/runs/v277x_bridge_data_iteration_20260706/adapter")
    results["v277x_single_domain"] = eval_fams(llm.generate, work, "v277x single-domain bridge")

    if not (OUT / "adapter" / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                    max_length=1024).train(
            [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]}
             for e in corpus],
            OUT / "adapter", llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("multi-domain bridge trained", flush=True)
    llm.set_adapter(str(OUT / "adapter"))
    results["multidomain"] = eval_fams(llm.generate, work, "multi-domain bridge")
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
