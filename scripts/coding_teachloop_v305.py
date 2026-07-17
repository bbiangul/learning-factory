"""v305: the coding teach-loop — can a frontier teacher make the weak local
model measurably better at CODE, with generalization proven on a held-out pool?

Anti-overfit design, pinned before any teaching:
  - TEACH pool: 20 HumanEval tasks (seed 305). The teacher may see these
    failures and derive GENERALIZABLE guidance (never per-task solutions).
  - HELD-OUT pool: 20 disjoint tasks. Never shown to the teacher; measured
    before and after. The held-out delta is the only generalization claim.

Lanes: bare (prompt-only, greedy) -> guided (taught skills retrieved into the
prompt) -> optional weights (execution-verified practice -> gate).
Execution: model completions are UNTRUSTED — run in a resource-limited
subprocess with timeout; a task passes iff the official checks all pass.

  .venv/bin/python scripts/coding_teachloop_v305.py --phase baseline
  .venv/bin/python scripts/coding_teachloop_v305.py --phase guided
  .venv/bin/python scripts/coding_teachloop_v305.py --phase list-failures
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

OUT = ROOT / "docs/runs/v305_coding_teachloop_20260707"
DATA = Path("/tmp/HumanEval.jsonl")
SEED = 305
N_TEACH, N_HELD = 20, 20
GUIDE_FILE = OUT / "teaching.md"          # the teacher's guidance (artifact)


def load_pools() -> tuple[list[dict], list[dict]]:
    tasks = [json.loads(l) for l in DATA.read_text().splitlines()]
    rng = random.Random(SEED)
    rng.shuffle(tasks)
    return tasks[:N_TEACH], tasks[N_TEACH:N_TEACH + N_HELD]


def extract_code(text: str, prompt: str) -> str:
    """Model output -> candidate function body/program. Take a ```python block
    if present; else treat output as a continuation of the prompt."""
    m = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
    if m:
        code = m.group(1)
        # if the block redefines the function fully, use it standalone
        if re.search(r"^\s*def\s", code, re.M) or "import" in code.split("\n")[0]:
            return code
        return prompt + code
    return prompt + text


def run_tests(task: dict, code: str) -> bool:
    """Execute candidate + official tests in a limited subprocess (untrusted)."""
    program = (code + "\n\n" + task["test"] + "\n\n"
               + f"check({task['entry_point']})\n")
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        # RLIMIT_AS breaks CPython on macOS (huge VA mappings) — the harness's
        # first baseline scored 0/40 on PERFECT completions because of it.
        # CPU limit + the 15 s wall timeout are the effective guards.
        f.write("import resource\n"
                "try:\n"
                "    resource.setrlimit(resource.RLIMIT_CPU, (8, 8))\n"
                "except Exception:\n"
                "    pass\n"
                + program)
        path = f.name
    try:
        r = subprocess.run([sys.executable, path], capture_output=True,
                           timeout=15, text=True)
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        return False
    finally:
        Path(path).unlink(missing_ok=True)


def make_llm():
    from learning_core.config import ModelConfig
    from learning_core.llm.gateway import get_llm
    return get_llm(ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                               device="auto", temperature=0.0, max_new_tokens=512))


BARE_PROMPT = ("Complete the following Python function. Output ONLY a single "
               "```python code block containing the complete function "
               "(including the signature), nothing else.\n\n{prompt}")
GUIDED_PROMPT = ("You are completing a Python function. Follow this guidance "
                 "you have learned:\n{guide}\n\nComplete the following function. "
                 "Output ONLY a single ```python code block containing the "
                 "complete function (including the signature), nothing else."
                 "\n\n{prompt}")


def evaluate(llm, pool: list[dict], label: str, guide: str | None) -> dict:
    rows = []
    for t in pool:
        p = (GUIDED_PROMPT.format(guide=guide, prompt=t["prompt"]) if guide
             else BARE_PROMPT.format(prompt=t["prompt"]))
        t0 = time.time()
        out = llm.generate(p)
        code = extract_code(out, t["prompt"])
        ok = run_tests(t, code)
        rows.append({"task_id": t["task_id"], "pass": ok,
                     "latency_s": round(time.time() - t0, 1),
                     "completion": out[:4000]})
        print(f"[{label}] {t['task_id']}: {'PASS' if ok else 'FAIL'} "
              f"({rows[-1]['latency_s']}s)", flush=True)
    k = sum(r["pass"] for r in rows)
    print(f"== {label}: {k}/{len(rows)} = {k/len(rows):.3f}", flush=True)
    return {"label": label, "pass_at_1": round(k / len(rows), 3),
            "passed": k, "n": len(rows), "rows": rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["baseline", "guided", "list-failures", "repair"],
                    required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    teach, held = load_pools()
    (OUT / "pools.json").write_text(json.dumps(
        {"seed": SEED, "teach": [t["task_id"] for t in teach],
         "held": [t["task_id"] for t in held]}, indent=1))

    if args.phase == "list-failures":
        # print teach-pool failures (prompt + failing completion) for the TEACHER.
        # HELD-OUT is deliberately not printable here.
        base = json.loads((OUT / "baseline.json").read_text())
        fails = [r for r in base["teach"]["rows"] if not r["pass"]]
        by_id = {t["task_id"]: t for t in teach}
        for r in fails:
            t = by_id[r["task_id"]]
            print("=" * 70)
            print("TASK:", r["task_id"])
            print(t["prompt"][:1200])
            print("--- model completion (FAILED):")
            print(r["completion"][:1500])
        print(f"\n{len(fails)} teach-pool failures listed. HELD-OUT stays sealed.")
        return

    if args.phase == "repair":
        # verification-gated teaching (the factory's repair pattern): keep every
        # bare PASS untouched; only bare FAILURES get one retry with the taught
        # guidance + the failure signal. Regressions are structurally impossible.
        llm = make_llm()
        guide = GUIDE_FILE.read_text()
        base = json.loads((OUT / "baseline.json").read_text())
        pools = {"teach": teach, "held": held}
        res = {}
        for pool_name, pool in pools.items():
            by_id = {t["task_id"]: t for t in pool}
            rows = []
            for r in base[pool_name]["rows"]:
                if r["pass"]:
                    rows.append({**r, "repaired": False})
                    continue
                t = by_id[r["task_id"]]
                rp = ("Your previous attempt at this function FAILED its tests. "
                      "Follow this guidance you have learned:\n" + guide +
                      "\n\nComplete the following function correctly. Output ONLY "
                      "a single ```python code block containing the complete "
                      "function (including the signature), nothing else.\n\n"
                      + t["prompt"])
                out = llm.generate(rp)
                ok = run_tests(t, extract_code(out, t["prompt"]))
                rows.append({"task_id": t["task_id"], "pass": ok, "repaired": True,
                             "completion": out[:4000]})
                print(f"[{pool_name}/repair] {t['task_id']}: "
                      f"{'FIXED' if ok else 'still FAIL'}", flush=True)
            k = sum(x["pass"] for x in rows)
            print(f"== {pool_name}/repair: {k}/{len(rows)} = {k/len(rows):.3f}", flush=True)
            res[pool_name] = {"pass_at_1_with_gated_repair": round(k / len(rows), 3),
                              "passed": k, "n": len(rows), "rows": rows}
        (OUT / "repair.json").write_text(json.dumps(res, indent=1))
        return

    llm = make_llm()
    if args.phase == "baseline":
        res = {"teach": evaluate(llm, teach, "teach/bare", None),
               "held": evaluate(llm, held, "held/bare", None)}
        (OUT / "baseline.json").write_text(json.dumps(res, indent=1))
    else:
        guide = GUIDE_FILE.read_text()
        assert len(guide) < 4000, "guidance too long — keep it a compact skill"
        res = {"teach": evaluate(llm, teach, "teach/guided", guide),
               "held": evaluate(llm, held, "held/guided", guide)}
        (OUT / "guided.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
