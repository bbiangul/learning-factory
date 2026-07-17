"""v277x: bridge curriculum for the DATA-iteration pattern (the v276 boundary)
+ the graduated-harness cell (same asks on a stronger base, untrained).

Dana saga residual: the 4B retypes data literals (corrupting digits) instead of
iterating the injected DATA variable. v272b recipe: worked examples that
DEMONSTRATE the pattern, execution-verified, deploy-condition-matched (the
training input is the exact prompt compute_via_code builds).

Eval (12 fresh asks, unseen tables/params): compute-lane fire-rate and
exactness, three lanes: 4B base | 4B + bridge adapter | 26B via OpenRouter
(no training — Bruno's graduated-harness question).

Run: caffeinate -is .venv/bin/python scripts/bridge_data_iteration.py
"""
from __future__ import annotations

import json
import random
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning import production as prod  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402

OUT = Path("docs/runs/v277x_bridge_data_iteration_20260706")
PY = sys.executable

VENUES = ["Dockside", "Artscape", "Hockley", "Roundhouse", "Lakeview", "Grandhall",
          "Marina", "Summit", "Atrium", "Pavilion", "Harbour", "Vista"]


def rand_case(rng):
    n = rng.randint(2, 4)
    names = rng.sample(VENUES, n)
    rows = [[nm, rng.choice([60, 80, 100, 120, 150, 200]),
             rng.randint(70, 160), rng.randrange(1500, 5200, 100)] for nm in names]
    markup = rng.choice([10, 12, 15, 18, 20])
    ask_kind = rng.choice(["totals", "cheapest", "deposit"])
    dep = rng.choice([20, 25, 30])
    csv = "venue,guests,cost_per_head,venue_fee\n" + "\n".join(
        ",".join(str(v) for v in r) for r in rows)
    ctx = (f"Pricing rules: venue cost = guests * cost_per_head + venue_fee. "
           f"Client pre-tax total = venue cost * {1 + markup / 100:.2f} "
           f"({markup} percent markup). Deposit = {dep} percent of the pre-tax total.")
    if ask_kind == "totals":
        q = f"Compute the client pre-tax total for each venue:\n{csv}\nWhat is the pre-tax total for each?"
    elif ask_kind == "cheapest":
        q = f"Which venue is cheapest for the client, and at what pre-tax total?\n{csv}"
    else:
        q = f"Compute the deposit due at signing for each venue:\n{csv}"
    truth = {}
    for r in rows:
        total = round((r[1] * r[2] + r[3]) * (1 + markup / 100), 2)
        truth[r[0]] = total if ask_kind != "deposit" else round(total * dep / 100, 2)
    if ask_kind == "cheapest":
        best = min(truth, key=truth.get)
        truth = {best: truth[best]}
    return {"ctx": ctx, "q": q, "rows": rows, "kind": ask_kind, "truth": truth}


def worked_code(case) -> str:
    mk = case["ctx"].split("* ")[2].split(" (")[0]  # the 1.xx factor
    dep = case["ctx"].split("Deposit = ")[1].split(" percent")[0]
    body = [f"results = {{}}",
            "for row in DATA:",
            "    name, guests, cph, fee = row[0], row[1], row[2], row[3]",
            f"    total = round((guests * cph + fee) * {mk}, 2)"]
    if case["kind"] == "deposit":
        body.append(f"    results[name] = round(total * {dep} / 100, 2)")
    else:
        body.append("    results[name] = total")
    if case["kind"] == "cheapest":
        body += ["best = min(results, key=results.get)",
                 "print('ANSWER:', best, '=', results[best])"]
    else:
        body += ["for name, v in results.items():",
                 "    print('ANSWER:', name, '=', v)"]
    return "```python\n" + "\n".join(body) + "\n```"


def deploy_prompt(case) -> str:
    """The EXACT prompt compute_via_code builds (deploy-condition match, v270 lesson)."""
    headers, rows = prod._parse_inline_table(case["q"])
    data_note = ("\nThe question's table is ALREADY PARSED for you as the variables "
                 "HEADERS and DATA (a list of rows). Use DATA — do NOT retype any "
                 "numbers from the question.\n")
    return ("Using ONLY the definitions and rules in the CONTEXT below, write a complete "
            "python3 script that computes the answer to the QUESTION. Print each result "
            "on its own line in the form: print('ANSWER:', '<label> =', value) — one "
            "ANSWER line per requested quantity (a single line if only one number is "
            "asked)." + data_note + "\n"
            f"CONTEXT:\n{case['ctx']}\n\nQUESTION:\n{case['q']}\n\n"
            "Return ONLY one fenced python code block. No comments, no docstrings — "
            "compact code only.")


def run_py(code, work):
    f = work / "c.py"
    f.write_text(code)
    try:
        p = subprocess.run([PY, str(f)], capture_output=True, text=True, timeout=10)
        return p.stdout if p.returncode == 0 else None
    except subprocess.TimeoutExpired:
        return None


def verify_case(case, work) -> bool:
    headers, rows = prod._parse_inline_table(case["q"])
    prelude = f"HEADERS = {headers!r}\nDATA = {rows!r}\n"
    inner = worked_code(case).split("```python\n")[1].split("```")[0]
    out = run_py(prelude + inner, work)
    if not out:
        return False
    for name, val in case["truth"].items():
        sval = f"{val}".rstrip("0").rstrip(".")
        if name not in out or sval not in out.replace(",", ""):
            return False
    return True


def eval_lane(generate, cases, work, label) -> dict:
    fired, exact = 0, 0
    for case in cases:
        res = prod.compute_via_code(case["q"], case["ctx"], generate, lambda c: run_py(c, work))
        if res is None:
            continue
        fired += 1
        ans = (res["answer"] or "").replace(",", "")
        ok = all(name in ans and f"{val}".rstrip("0").rstrip(".") in ans
                 for name, val in case["truth"].items())
        exact += ok
    r = {"fire_rate": round(fired / len(cases), 3), "exact_when_fired": (round(exact / fired, 3) if fired else None),
         "exact_overall": round(exact / len(cases), 3)}
    print(f"{label}: {json.dumps(r)}", flush=True)
    return r


def openrouter_generate(model_id, key):
    def gen(prompt, max_new_tokens=None):
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps({"model": model_id, "temperature": 0,
                             "messages": [{"role": "user", "content": prompt}]}).encode(),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())["choices"][0]["message"]["content"]
    return gen


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v277x_"))
    rng = random.Random(515151)
    train_cases = [rand_case(rng) for _ in range(250)]
    eval_cases = [rand_case(random.Random(626262 + i)) for i in range(12)]
    # verify every worked example executes to mechanical truth; drop failures
    train_cases = [c for c in train_cases if verify_case(c, work)]
    print(f"verified worked examples: {len(train_cases)}/250", flush=True)
    corpus = [{"input": deploy_prompt(c), "ideal_output": worked_code(c)} for c in train_cases]
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))

    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=900))
    results = {}
    llm.set_adapter(None)
    results["base_4b"] = eval_lane(llm.generate, eval_cases, work, "4B base")

    if not (OUT / "adapter" / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                    max_length=1024).train(
            [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]}
             for e in corpus],
            OUT / "adapter", llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("bridge adapter trained", flush=True)
    llm.set_adapter(str(OUT / "adapter"))
    results["bridged_4b"] = eval_lane(llm.generate, eval_cases, work, "4B + DATA-iteration bridge")

    # graduated-harness cell: stronger base, no training
    import os
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        results["strong_26b_untrained"] = "skipped: set OPENROUTER_API_KEY to run the frontier cell"
        (OUT / "results.json").write_text(json.dumps(results, indent=1))
        print("done (frontier cell skipped: no OPENROUTER_API_KEY)", flush=True)
        return
    try:
        results["strong_26b_untrained"] = eval_lane(
            openrouter_generate("google/gemma-4-26b-a4b-it", key), eval_cases, work,
            "26B via OpenRouter (no training)")
    except Exception as exc:  # noqa: BLE001
        results["strong_26b_untrained"] = f"unavailable: {exc}"
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
