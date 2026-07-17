"""H2 (inference-time compute) + H3 (agentic decomposition) — built ON the learning system.

Uses the REAL system components, not a bespoke loop:
  * gateway.OpenRouterLLM        — the cloud 12B behind the system's LLM interface (no local GPU)
  * learning.web (RAG/web lane)  — grounding/tools (web_search → format_web → gather_grounding)
  * learning.reasoning           — best_of_n (H2) + agentic_solve (H3), the system strategies
  * docs/skills/*.md             — the skill lane

Conditions per GDPval task (all gemma-3-12b-it via OpenRouter), to ATTRIBUTE each lift:
  skill_12b   : reused (skill, NO retrieval, single-shot)          — prior baseline
  rag_skill   : skill + RAG/web grounding, single-shot             — isolates the RAG lane
  h2_bon      : best-of-5 over (skill+RAG), 12B self-selects       — isolates inference-compute
  h3_agentic  : decompose → ground each sub-q → draft → self-critique → revise  — full agentic
  frontier    : reused (anthropic/claude-opus-4.1)                 — the ceiling

Neutral judge (gemini-2.5-pro), pairwise, position-bias controlled. Selector/critic = the 12B itself.

Run: LC_OR_KEY=sk-... PYTHONPATH=src .venv/bin/python scripts/reasoning_levers.py
"""
import json
import os
import re
import time
import urllib.request
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.reasoning import agentic_solve, best_of_n  # noqa: E402
from learning_core.learning.web import format_web, gather_grounding, web_search  # noqa: E402
from learning_core.llm.gateway import get_llm  # noqa: E402

OR_KEY = os.environ["LC_OR_KEY"]
BASE = "google/gemma-3-12b-it"
JUDGE = os.environ.get("LC_JUDGE", "google/gemini-2.5-pro")
PRIOR = os.environ.get("LC_PRIOR", "/tmp/skill_vs_frontier.json")
OUT = os.environ.get("LC_OUT", "/tmp/reasoning_levers.json")
N_BON = int(os.environ.get("LC_N_BON", "5"))

ROOT = Path(__file__).resolve().parent.parent
SKILLS = {
    "Lawyers": (ROOT / "docs/skills/legal_deliverable.md").read_text(),
    "Nurse Practitioners": (ROOT / "docs/skills/clinical_deliverable.md").read_text(),
}

llm = get_llm(ModelConfig(runtime="openrouter", name=BASE, temperature=0.0, max_new_tokens=900))


def corpus_text(q, n=5):                       # the system's RAG/web lane (tools)
    try:
        s = web_search(q, n=n)
        if s:
            return format_web(s)
    except Exception:
        pass
    try:
        return gather_grounding(q, n=n)["text"]
    except Exception:
        return ""


# ── neutral pairwise judge (measurement, separate from the system-under-test) ─
def judge_raw(model, prompt, max_tokens=400):   # thinking judges need room — 8 returns empty content
    body = json.dumps({"model": model, "temperature": 0, "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {OR_KEY}", "Content-Type": "application/json"})
            r = json.loads(urllib.request.urlopen(req, timeout=120).read())
            return r["choices"][0]["message"]["content"] or ""
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def judge_once(task, A, B):
    # TERSE prompt: a 'reason-then-verdict' prompt makes thinking judges (gemini-2.5-pro) spend the
    # whole budget on hidden reasoning and never emit a verdict. "ONLY one token" suppresses that.
    p = ("Grade which deliverable better fulfills the task: correctness, completeness, sound "
         "reasoning, real (non-fabricated) authority, actionable output. Ignore length. "
         "Reply with ONLY one token, no explanation: A, B, or TIE.\n\n"
         f"TASK:\n{task[:1000]}\n\nA:\n{A[:3000]}\n\nB:\n{B[:3000]}\n\nANSWER:")
    t = (judge_raw(JUDGE, p) or "").strip().upper()
    return "A" if t.startswith("A") else "B" if t.startswith("B") else "tie"


def compare(task, xn, xo, yn, yo):             # position-bias controlled: win only if it survives swap
    v1, v2 = judge_once(task, xo, yo), judge_once(task, yo, xo)
    x = (v1 == "A") + (v2 == "B")
    y = (v1 == "B") + (v2 == "A")
    return xn if x == 2 else yn if y == 2 else "tie"


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    full = {t["task_id"]: t["prompt"] for t in ds}
    prior = {r["task_id"]: r for r in json.load(open(PRIOR))["records"]}

    recs = []
    for tid, pr in prior.items():
        occ = pr["occupation"]
        task = full[tid]
        skill = SKILLS[occ]
        print(f"[gen] {tid[:8]} {occ}", flush=True)
        g_task = corpus_text(task)             # one task-level web grounding, reused across samples

        def answer_fn(prompt, **kw):           # whole-system single-shot: skill + RAG + llm
            body = f"{skill}\n\n---\n\nTASK:\n{prompt}" + (f"\n\nGROUNDING:\n{g_task}" if g_task else "")
            return llm.generate(body, max_new_tokens=900, **kw)

        rag_skill = answer_fn(task, temperature=0.0)
        h2 = best_of_n(llm, answer_fn, task, n=N_BON, temperature=0.9)["answer"]
        h3 = agentic_solve(llm, task, skill=skill, ground_fn=lambda q: corpus_text(q, n=3))["answer"]
        outs = {"skill_12b": pr["outputs"]["skill_12b"], "frontier": pr["outputs"]["frontier"],
                "rag_skill": rag_skill, "h2_bon": h2, "h3_agentic": h3}
        recs.append({"task_id": tid, "occupation": occ, "task": task,
                     "grounding_chars": len(g_task), "outputs": outs})
        json.dump({"base": BASE, "judge": JUDGE, "records": recs}, open(OUT, "w"), indent=1)

    pairs = [("rag_skill", "skill_12b"),         # RAG lane lift
             ("h2_bon", "rag_skill"),            # inference-compute lift over RAG
             ("h3_agentic", "rag_skill"),        # agentic lift over RAG
             ("h2_bon", "frontier"),             # did H2 dent the ceiling?
             ("h3_agentic", "frontier"),         # did H3 dent the ceiling?
             ("h3_agentic", "h2_bon")]           # which lever wins
    tally = {p: {"win": 0, "loss": 0, "tie": 0} for p in pairs}
    print("\n[judge] pairwise, position-bias controlled\n", flush=True)
    for r in recs:
        for hi, lo in pairs:
            w = compare(r["task"], hi, r["outputs"][hi], lo, r["outputs"][lo])
            tally[(hi, lo)]["win" if w == hi else "loss" if w == lo else "tie"] += 1
            r.setdefault("verdicts", {})[f"{hi}_vs_{lo}"] = w
        json.dump({"base": BASE, "judge": JUDGE,
                   "tally": {f"{a}__{b}": v for (a, b), v in tally.items()}, "records": recs},
                  open(OUT, "w"), indent=1)
        print(f"  judged {r['task_id'][:8]}", flush=True)

    n = len(recs)
    print(f"\n=== WIN-RATES (n={n}, position-bias controlled, neutral {JUDGE}) ===")
    for (hi, lo), v in tally.items():
        print(f"  {hi:11s} vs {lo:10s}:  {hi} {v['win']}/{n} · {lo} {v['loss']}/{n} · tie {v['tie']}/{n}")
    print("\nReference (prior): frontier beat skill_12b 6/6.")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
