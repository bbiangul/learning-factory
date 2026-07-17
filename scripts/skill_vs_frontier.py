"""What does a SKILL .md add to a base 12B — and can it close the gap to a frontier model?

Three conditions per GDPval task, all on OpenRouter (cloud — no local GPU contention):
  base_12b   : google/gemma-3-12b-it, plain prompt          (the locomotive, naked)
  skill_12b  : gemma-3-12b-it + the domain skill .md prepended (skill lane = way-of-working)
  frontier   : anthropic/claude-opus-4.1, plain prompt        (the ceiling)

Judged on each task's own GDPval rubric by a NEUTRAL third model (google/gemini-2.5-pro — neither
contestant, to avoid self-preference). Reports: skill−base (what the .md adds) and frontier−skill
(the remaining gap), per task and on average.

Run: LC_OR_KEY=sk-... PYTHONPATH=src .venv/bin/python scripts/skill_vs_frontier.py
"""
import json
import os
import time
import urllib.request
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.learning.gdpval import judge_rubric  # noqa: E402

OR_KEY = os.environ["LC_OR_KEY"]
BASE = "google/gemma-3-12b-it"
FRONTIER = os.environ.get("LC_FRONTIER", "anthropic/claude-opus-4.1")
JUDGE = os.environ.get("LC_JUDGE", "google/gemini-2.5-pro")
OUT = os.environ.get("LC_OUT", "/tmp/skill_vs_frontier.json")
N_PER_OCC = int(os.environ.get("LC_N", "3"))

ROOT = Path(__file__).resolve().parent.parent
SKILLS = {
    "Lawyers": (ROOT / "docs/skills/legal_deliverable.md").read_text(),
    "Nurse Practitioners": (ROOT / "docs/skills/clinical_deliverable.md").read_text(),
}


def org(model, prompt, max_tokens=900):
    body = json.dumps({"model": model, "temperature": 0, "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {OR_KEY}", "Content-Type": "application/json"})
            r = json.loads(urllib.request.urlopen(req, timeout=180).read())
            return r["choices"][0]["message"]["content"] or ""
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    judge_fn = lambda p: org(JUDGE, p, max_tokens=500)  # noqa: E731

    records = []
    for occ, skill in SKILLS.items():
        tasks = sorted([t for t in ds if t["occupation"] == occ and not t["reference_files"]
                        and t.get("rubric_json")], key=lambda t: t["task_id"])[:N_PER_OCC]
        print(f"\n=== {occ}: {len(tasks)} tasks ===", flush=True)
        for t in tasks:
            p = t["prompt"]
            rubric = json.loads(t["rubric_json"])
            outs = {
                "base_12b": org(BASE, p),
                "skill_12b": org(BASE, f"{skill}\n\n---\n\nTASK:\n{p}"),
                "frontier": org(FRONTIER, p),
            }
            scores = {k: judge_rubric(v, rubric, judge_fn)["score"] for k, v in outs.items()}
            rec = {"occupation": occ, "task_id": t["task_id"], "prompt": p[:200],
                   "scores": scores, "outputs": outs}
            records.append(rec)
            print(f"  {t['task_id'][:8]}  base={scores['base_12b']:.2f}  "
                  f"skill={scores['skill_12b']:.2f}  frontier={scores['frontier']:.2f}  "
                  f"(skill-base={scores['skill_12b']-scores['base_12b']:+.2f}, "
                  f"front-skill={scores['frontier']-scores['skill_12b']:+.2f})", flush=True)
            Path(OUT).write_text(json.dumps(
                {"base": BASE, "frontier": FRONTIER, "judge": JUDGE, "records": records}, indent=1))

    # aggregate
    def mean(key):
        xs = [r["scores"][key] for r in records]
        return sum(xs) / len(xs) if xs else 0.0
    b, s, f = mean("base_12b"), mean("skill_12b"), mean("frontier")
    print(f"\n=== MEANS (n={len(records)}) ===")
    print(f"  base_12b  = {b:.3f}")
    print(f"  skill_12b = {s:.3f}   (skill adds {s-b:+.3f})")
    print(f"  frontier  = {f:.3f}   (gap skill→frontier {f-s:+.3f})")
    closed = (s - b) / (f - b) * 100 if f > b else 0.0
    print(f"  → the skill .md closes {closed:.0f}% of the base→frontier gap")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
