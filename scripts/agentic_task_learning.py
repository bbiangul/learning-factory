"""v278: agentic-task learning — try -> fail -> learn -> succeed, over a real environment.

Bruno's dream loop, operationalized. The ENVIRONMENT is the judge (no scorer
circularity): tasks act on a scratch dir; success = the filesystem state
matches mechanical truth. On failure the env's verdict (stderr / diff) feeds a
varied retry; on success the working trajectory is HARVESTED (deploy-matched
prompt -> working code, the v270 lesson) and later trained (v277x recipe).

Task families:
  A report : write report.csv with computed totals from given data+rules
  B find   : search a seeded dir tree, write found.txt with matching files
  C merge  : read the env's csv files, write summary.csv with per-file totals

Measures: (i) attempts-to-success across the practice run (in-run learning),
(ii) FIRST-ATTEMPT success on fresh instances, base vs bridged (did the
procedures reach the weights?).

Run: caffeinate -is .venv/bin/python scripts/agentic_task_learning.py
"""
from __future__ import annotations

import json
import random
import re
import shutil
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

OUT = Path("docs/runs/v278_agentic_learning_20260706")
STATE = OUT / "state.json"
PY = sys.executable
NAMES = ["alpha", "beta", "gamma", "delta", "epsi", "zeta", "eta", "theta"]


# ── task builders: each returns {prompt, setup(env), check(env)->(ok, feedback)} ──
def task_report(rng):
    rows = [[rng.choice(NAMES) + str(i), rng.randint(50, 200), rng.randint(70, 160)]
            for i in range(rng.randint(2, 4))]
    mk = rng.choice([10, 15, 20])
    truth = {r[0]: round(r[1] * r[2] * (1 + mk / 100), 2) for r in rows}
    csv = "name,units,unit_price\n" + "\n".join(",".join(map(str, r)) for r in rows)
    prompt = (f"TASK: create a file named report.csv in the current directory with the "
              f"header line 'name,total' and one row per item, where total = units * "
              f"unit_price * {1 + mk / 100:.2f} rounded to 2 decimals.\nDATA (already "
              f"parsed as the DATA variable, list of [name, units, unit_price] rows — "
              f"use DATA, do NOT retype numbers):\n{csv}")
    prelude = f"DATA = {[[r[0], r[1], r[2]] for r in rows]!r}\n"

    def check(env):
        f = env / "report.csv"
        if not f.exists():
            return False, "report.csv was not created"
        got = {}
        for ln in f.read_text().strip().splitlines()[1:]:
            parts = ln.split(",")
            if len(parts) >= 2:
                try:
                    got[parts[0].strip()] = round(float(parts[1]), 2)
                except ValueError:
                    pass
        if got == truth:
            return True, ""
        return False, f"wrong content: expected {truth}, file has {got}"
    return {"prompt": prompt, "prelude": prelude, "setup": lambda env: None, "check": check,
            "family": "report"}


def task_find(rng):
    kw = rng.choice(["ORDER", "INVOICE", "REFUND"])
    matching, others = [], []
    def setup(env):
        for i in range(rng.randint(6, 9)):
            sub = env / rng.choice(["in", "arch", "in/2026"])
            sub.mkdir(parents=True, exist_ok=True)
            name = f"doc_{i}.txt"
            has = rng.random() < 0.5
            (sub / name).write_text((kw + " #%d\n" % i) if has else ("note %d\n" % i))
            (matching if has else others).append(str((sub / name).relative_to(env)))
    prompt = (f"TASK: search the current directory recursively for .txt files whose "
              f"CONTENT contains the word {kw}. Write the relative paths of the matching "
              f"files, one per line, to a file named found.txt in the current directory.")

    def check(env):
        f = env / "found.txt"
        if not f.exists():
            return False, "found.txt was not created"
        got = {ln.strip().lstrip("./") for ln in f.read_text().splitlines() if ln.strip()
               and "found.txt" not in ln}
        want = set(matching)
        if got == want:
            return True, ""
        return False, f"wrong set: missing {sorted(want - got)}, extra {sorted(got - want)}"
    return {"prompt": prompt, "prelude": "", "setup": setup, "check": check, "family": "find"}


def task_merge(rng):
    files, truth = {}, {}
    def setup(env):
        for i in range(rng.randint(2, 3)):
            name = f"sales_{i}.csv"
            rows = [[rng.choice(NAMES), rng.randint(1, 9), rng.randint(10, 99)]
                    for _ in range(rng.randint(2, 4))]
            (env / name).write_text("item,qty,price\n" +
                                    "\n".join(",".join(map(str, r)) for r in rows))
            truth[name] = sum(r[1] * r[2] for r in rows)
    prompt = ("TASK: for every sales_*.csv file in the current directory (columns "
              "item,qty,price with a header line), compute the file's revenue = sum of "
              "qty*price over its rows. Write summary.csv with header 'file,revenue' and "
              "one row per file.")

    def check(env):
        f = env / "summary.csv"
        if not f.exists():
            return False, "summary.csv was not created"
        got = {}
        for ln in f.read_text().strip().splitlines()[1:]:
            p = ln.split(",")
            if len(p) >= 2:
                try:
                    got[p[0].strip()] = int(float(p[1]))
                except ValueError:
                    pass
        if got == truth:
            return True, ""
        return False, f"wrong: expected {truth}, got {got}"
    return {"prompt": prompt, "prelude": "", "setup": setup, "check": check, "family": "merge"}


FAMILIES = [task_report, task_find, task_merge]


def build_prompt(task, feedback=""):
    fb = ("" if not feedback else
          f"\n\nYOUR PREVIOUS ATTEMPT FAILED. Environment verdict: {feedback}\n"
          "Write a corrected, complete script.")
    return (f"You are operating in a working directory. {task['prompt']}\n"
            "Write ONE complete python3 script that performs the task. The script runs "
            "with the working directory as cwd. No comments — compact code only."
            f"{fb}\nReturn ONLY one fenced python code block.")


def attempt_task(llm, task, max_tries=3):
    env = Path(tempfile.mkdtemp(prefix="v278env_"))
    task["setup"](env)
    feedback, code_used = "", None
    for t in range(max_tries):
        text = llm.generate(f"QUESTION: {build_prompt(task, feedback)}", max_new_tokens=900)
        m = (re.findall(r"```(?:python)?\s*\n(.*?)```", text, re.S)
             or re.findall(r"```(?:python)?\s*\n(.*)$", text, re.S))
        if not m:
            feedback = "no code block was returned"
            continue
        code = (task["prelude"] + "\n" + m[-1].strip()) if task["prelude"] else m[-1].strip()
        f = env / "_run.py"
        f.write_text(code)
        try:
            p = subprocess.run([PY, "_run.py"], cwd=env, capture_output=True, text=True,
                               timeout=15)
            if p.returncode != 0:
                feedback = "script crashed: " + (p.stderr or "")[-200:]
                continue
        except subprocess.TimeoutExpired:
            feedback = "script timed out"
            continue
        ok, fb = task["check"](env)
        if ok:
            shutil.rmtree(env, ignore_errors=True)
            return t + 1, m[-1].strip()
        feedback = fb
    shutil.rmtree(env, ignore_errors=True)
    return None, None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    st = json.loads(STATE.read_text()) if STATE.exists() else {"practice": [], "harvest": []}
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=900))

    # fresh eval instances (fixed seeds, never practiced)
    eval_tasks = [FAMILIES[i % 3](random.Random(900000 + i)) for i in range(12)]

    def first_attempt_rate(label):
        ok = 0
        for tk in eval_tasks:
            tries, _ = attempt_task(llm, tk, max_tries=1)
            ok += tries is not None
        r = round(ok / len(eval_tasks), 3)
        print(f"{label}: first-attempt success {r}", flush=True)
        return r

    results = {}
    llm.set_adapter(None)
    if "base_first" not in st:
        st["base_first"] = first_attempt_rate("BASE")
        STATE.write_text(json.dumps(st))
    results["base_first_attempt"] = st["base_first"]

    # practice run: 36 tasks, retries allowed, harvest successes (checkpointed)
    done = len(st["practice"])
    for i in range(done, 36):
        tk = FAMILIES[i % 3](random.Random(100000 + i))
        tries, code = attempt_task(llm, tk, max_tries=3)
        st["practice"].append({"i": i, "family": tk["family"], "attempts": tries})
        if code:
            st["harvest"].append({"input": build_prompt(tk), "ideal_output": f"```python\n{code}\n```"})
        STATE.write_text(json.dumps(st))
        print(f"practice {i}: {tk['family']} attempts={tries}", flush=True)

    seq = [p["attempts"] for p in st["practice"]]
    results["practice_curve"] = {"first12_solved": sum(1 for a in seq[:12] if a),
                                 "last12_solved": sum(1 for a in seq[-12:] if a),
                                 "harvested": len(st["harvest"])}
    print("practice summary:", json.dumps(results["practice_curve"]), flush=True)

    if st["harvest"] and not (OUT / "adapter" / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                    max_length=1024).train(
            [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]}
             for e in st["harvest"] * 3],
            OUT / "adapter", llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("trained on harvested trajectories", flush=True)

    if (OUT / "adapter" / "adapter_config.json").exists():
        llm.set_adapter(str(OUT / "adapter"))
        results["bridged_first_attempt"] = first_attempt_rate("EXPERIENTIALLY TRAINED")
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
