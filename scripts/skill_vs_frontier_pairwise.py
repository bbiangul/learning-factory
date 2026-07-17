"""Pairwise re-judge of skill_vs_frontier outputs — the right discriminator.

GDPval ABSOLUTE rubric scoring floors every text answer (rubrics demand the exact gold PDF
deliverable: file format, page limits, gold-specific names). So we judge head-to-head instead:
for each task, which deliverable better fulfills the TASK? Position-bias controlled (both orders;
a win counts only if it survives the swap; otherwise it's a tie). Neutral judge (gemini-2.5-pro).

Pairs: skill_12b vs base_12b (what the skill .md adds) and frontier vs skill_12b (the residual gap).

Run: LC_OR_KEY=sk-... PYTHONPATH=src .venv/bin/python scripts/skill_vs_frontier_pairwise.py
"""
import json
import os
import time
import urllib.request

OR_KEY = os.environ["LC_OR_KEY"]
JUDGE = os.environ.get("LC_JUDGE", "google/gemini-2.5-pro")
IN = os.environ.get("LC_IN", "/tmp/skill_vs_frontier.json")
OUT = os.environ.get("LC_OUT", "/tmp/skill_vs_frontier_pairwise.json")


def org(model, prompt, max_tokens=300):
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


def judge_once(task, A, B):
    """Return 'A', 'B', or 'tie' for which deliverable better fulfills the task."""
    p = (
        "You are a strict senior professional grading two deliverables for the SAME task. Judge which "
        "better fulfills the task: correct and complete substance, sound professional reasoning, real "
        "(non-fabricated) authority, appropriate structure, and actionable output. Ignore which is "
        "longer. Answer with EXACTLY one token: 'A', 'B', or 'TIE'.\n\n"
        f"TASK:\n{task[:1200]}\n\nDELIVERABLE A:\n{A[:3500]}\n\nDELIVERABLE B:\n{B[:3500]}\n\nVERDICT:")
    out = org(JUDGE, p).strip().upper()
    if out.startswith("A"):
        return "A"
    if out.startswith("B"):
        return "B"
    return "tie"


def compare(task, x_name, x_out, y_name, y_out):
    """Position-bias controlled: judge both orders; x wins only if it wins both (else tie)."""
    v1 = judge_once(task, x_out, y_out)          # x=A, y=B
    v2 = judge_once(task, y_out, x_out)          # y=A, x=B  (swapped)
    x_won = (v1 == "A") + (v2 == "B")            # times x was picked
    y_won = (v1 == "B") + (v2 == "A")
    if x_won == 2:
        return x_name
    if y_won == 2:
        return y_name
    return "tie"


def main():
    d = json.load(open(IN))
    recs = d["records"]
    # reload FULL task prompts (the JSON only stored a 200-char snippet)
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    full_by_id = {t["task_id"]: t["prompt"] for t in ds}
    print(f"pairwise-judging {len(recs)} tasks with {JUDGE}\n")
    pairs = [("skill_12b", "base_12b"), ("frontier", "skill_12b")]
    tally = {p: {"win": 0, "loss": 0, "tie": 0} for p in pairs}
    out_recs = []
    for r in recs:
        full = full_by_id.get(r["task_id"], r["prompt"])
        row = {"task_id": r["task_id"], "occupation": r["occupation"]}
        for hi, lo in pairs:
            w = compare(full, hi, r["outputs"][hi], lo, r["outputs"][lo])
            key = (hi, lo)
            if w == hi:
                tally[key]["win"] += 1; res = f"{hi} WINS"
            elif w == lo:
                tally[key]["loss"] += 1; res = f"{lo} wins"
            else:
                tally[key]["tie"] += 1; res = "tie"
            row[f"{hi}_vs_{lo}"] = w
            print(f"  {r['task_id'][:8]} {hi} vs {lo}: {res}", flush=True)
        out_recs.append(row)
        json.dump({"judge": JUDGE, "tally": {f"{a}_vs_{b}": v for (a, b), v in tally.items()},
                   "records": out_recs}, open(OUT, "w"), indent=1)

    n = len(recs)
    print(f"\n=== WIN-RATES (n={n} tasks, position-bias controlled) ===")
    for (hi, lo), v in tally.items():
        wr = v["win"] / n if n else 0
        print(f"  {hi} vs {lo}:  {hi} wins {v['win']}/{n} ({wr:.0%}), "
              f"{lo} wins {v['loss']}/{n}, tie {v['tie']}/{n}")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
