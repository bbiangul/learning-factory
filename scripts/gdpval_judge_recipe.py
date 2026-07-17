"""Parallel OpenRouter judge for the improved-recipe experiment. Scores every variant's held-out
deliverable (a_base / b_adapter_off / c_adapter_on) with the reliable 12B via OpenRouter, firing
calls CONCURRENTLY (cloud has no single-GPU bottleneck), logs transcripts, and reports each recipe's
weights-only Δ(b−a) and whole-system Δ(c−a).

Run: LC_OR_KEY=sk-... PYTHONPATH=src .venv/bin/python scripts/gdpval_judge_recipe.py"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from learning_core.learning.gdpval import judge_rubric  # noqa: E402

OR_KEY = os.environ["LC_OR_KEY"]
OR_MODEL = os.environ.get("LC_OR_MODEL", "google/gemma-3-12b-it")


def org(prompt: str) -> str:
    import time
    import urllib.request
    body = json.dumps({"model": OR_MODEL, "temperature": 0, "max_tokens": 500,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                         headers={"Authorization": f"Bearer {OR_KEY}",
                                                  "Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=120).read())["choices"][0]["message"]["content"]
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/recipe.json"
    d = json.load(open(path))
    tlog = Path("docs/judge_transcripts/recipe.jsonl"); tlog.parent.mkdir(parents=True, exist_ok=True)
    tlog.write_text("")

    # build the full work list across variants × tasks × conditions
    jobs = []
    for vname, recs in d["variants"].items():
        for i, r in enumerate(recs):
            for cond in ("a_base", "b_adapter_off", "c_adapter_on"):
                jobs.append((vname, i, r["task_id"], cond, r[cond], r["rubric"]))

    def score(job):
        vname, i, tid, cond, deliv, rubric = job
        res = judge_rubric(deliv, rubric, org)
        return (vname, i, tid, cond, res["score"], res)

    print(f"scoring {len(jobs)} deliverables in parallel via {OR_MODEL} ...", flush=True)
    results = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for vname, i, tid, cond, sc, res in ex.map(score, jobs):
            results[(vname, i, cond)] = sc
            with tlog.open("a") as fh:
                fh.write(json.dumps({"variant": vname, "task_id": tid, "cond": cond,
                                     "score": sc, "verdicts": res["verdicts"],
                                     "transcript": res["transcript"]}) + "\n")

    lines = ["# Improved-recipe experiment (does fixing the LoRA recipe stop it hurting?)\n",
             f"{d['model']} | judge {OR_MODEL} (parallel) | held-out weights-only Δ(b−a) and whole-system Δ(c−a)\n",
             "| variant | base(a) | weights-only(b) | +retrieval(c) | gen Δ(b−a) | sys Δ(c−a) |",
             "|---|---:|---:|---:|---:|---:|"]
    summary = {}
    for vname, recs in d["variants"].items():
        n = len(recs)
        a = sum(results[(vname, i, "a_base")] for i in range(n)) / n
        b = sum(results[(vname, i, "b_adapter_off")] for i in range(n)) / n
        c = sum(results[(vname, i, "c_adapter_on")] for i in range(n)) / n
        summary[vname] = (a, b, c)
        lines.append(f"| {vname} | {a:.3f} | {b:.3f} | {c:.3f} | {b-a:+.3f} | {c-a:+.3f} |")
        print(f"{vname:22} a={a:.3f} b={b:.3f} c={c:.3f}  genΔ={b-a:+.3f} sysΔ={c-a:+.3f}", flush=True)
    lines += ["\n**Reading:** genΔ(b−a) > 0 means the recipe internalised knowledge into the weights.",
              "V0 = current (broken) recipe; V1 adds MLP targets; V2 adds real external varied facts.",
              "If V2 genΔ > V0 genΔ → our recipe was the problem; if all ≤ 0 → confirms RAG > fine-tuning",
              "for facts (Ovadia et al. 2024) and retrieval is the knowledge lever."]
    Path("docs/recipe.md").write_text("\n".join(lines) + "\n")
    print("\nwrote docs/recipe.md")


if __name__ == "__main__":
    main()
