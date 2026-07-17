"""Powered judge: scores every (held-out task x condition) deliverable MULTI-SAMPLE (3x averaged) via
OpenRouter 12B, all calls in parallel, then reports per-condition mean Δ vs base with bootstrap 95%
CIs. The key test: does adapter_aug (EntiGraph-augmented) clear 0 and beat adapter_small?

Run: LC_OR_KEY=sk-... PYTHONPATH=src .venv/bin/python scripts/gdpval_judge_powered.py"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from learning_core.learning.gdpval import judge_rubric  # noqa: E402

OR_KEY = os.environ["LC_OR_KEY"]
OR_MODEL = os.environ.get("LC_OR_MODEL", "google/gemma-3-12b-it")
SAMPLES = int(os.environ.get("LC_JUDGE_SAMPLES", "3"))


def org(prompt: str) -> str:
    import time
    import urllib.request
    body = json.dumps({"model": OR_MODEL, "temperature": 0, "max_tokens": 500,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                         headers={"Authorization": f"Bearer {OR_KEY}", "Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=120).read())["choices"][0]["message"]["content"]
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def _mean(xs):
    return sum(xs) / len(xs)


_T = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}


def _bootstrap_ci(deltas):
    """95% CI of the mean via the t-distribution (correct for the small n we actually have; the old
    'deterministic bootstrap' was degenerate and produced false zero-width CIs)."""
    k = len(deltas)
    if k < 2:
        return (float("nan"), float("nan"))
    m = sum(deltas) / k
    sd = (sum((x - m) ** 2 for x in deltas) / (k - 1)) ** 0.5
    se = sd / k ** 0.5
    t = _T.get(k, 1.96)
    return (m - t * se, m + t * se)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/powered.json"
    d = json.load(open(path))
    conds = d["conditions"]
    recs = d["records"]
    tlog = Path("docs/judge_transcripts/powered.jsonl"); tlog.parent.mkdir(parents=True, exist_ok=True)
    tlog.write_text("")

    jobs = [(i, c, s) for i in range(len(recs)) for c in conds for s in range(SAMPLES)]

    def score(job):
        i, c, s = job
        res = judge_rubric(recs[i][c], recs[i]["rubric"], org)
        return (i, c, s, res["score"], res)

    print(f"scoring {len(recs)} tasks x {len(conds)} conds x {SAMPLES} samples = {len(jobs)} calls "
          f"(parallel, {OR_MODEL}) ...", flush=True)
    cell = {(i, c): [] for i in range(len(recs)) for c in conds}
    with ThreadPoolExecutor(max_workers=10) as ex:
        for i, c, s, sc, res in ex.map(score, jobs):
            cell[(i, c)].append(sc)
            with tlog.open("a") as fh:
                fh.write(json.dumps({"task_id": recs[i]["task_id"], "occupation": recs[i]["occupation"],
                                     "cond": c, "sample": s, "score": sc, "verdicts": res["verdicts"]}) + "\n")

    # per-task averaged score, then per-condition mean + Δ vs base with bootstrap CI
    task_score = {(i, c): _mean(cell[(i, c)]) for i in range(len(recs)) for c in conds}
    lines = ["# POWERED knowledge-injection study (data-scale axis: small vs EntiGraph-augmented)\n",
             f"{d['model']} | judge {OR_MODEL} x{SAMPLES} samples | {len(recs)} pooled held-out tasks "
             f"(fixed base, multi-sample)\n",
             "| condition | mean score | Δ vs base | 95% CI of Δ |", "|---|---:|---:|---|"]
    base_scores = [task_score[(i, "base")] for i in range(len(recs))]
    for c in conds:
        cs = [task_score[(i, c)] for i in range(len(recs))]
        deltas = [cs[i] - base_scores[i] for i in range(len(recs))]
        lo, hi = _bootstrap_ci(deltas)
        verdict = "" if c == "base" else (" REAL (CI>0)" if lo > 0 else (" HARMS (CI<0)" if hi < 0 else " ~noise (CI spans 0)"))
        lines.append(f"| {c} | {_mean(cs):.3f} | {_mean(deltas):+.3f} | [{lo:+.3f}, {hi:+.3f}]{verdict} |")
        print(f"{c:16} mean={_mean(cs):.3f} Δ={_mean(deltas):+.3f} CI=[{lo:+.3f},{hi:+.3f}]{verdict}", flush=True)
    lines += ["\n**Key test (user's hypothesis):** if `adapter_aug` Δ > 0 with CI excluding 0, then the",
              "adapter failure WAS a data-scale problem (fixable by EntiGraph augmentation), not adapters",
              "themselves. If `adapter_aug` ≈ `adapter_small` ≈ noise while `rag` > 0, retrieval stays the",
              "lever at this (still-modest) augmentation scale."]
    Path("docs/powered.md").write_text("\n".join(lines) + "\n")
    print("\nwrote docs/powered.md")


if __name__ == "__main__":
    main()
