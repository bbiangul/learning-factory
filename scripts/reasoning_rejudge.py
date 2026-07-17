"""Re-judge saved reasoning_levers outputs (the prior run defaulted to all-ties due to an
8-token judge budget that returned empty content from the thinking judge). No regeneration."""
import json
import os
import re
import time
import urllib.request

OR_KEY = os.environ["LC_OR_KEY"]
JUDGE = os.environ.get("LC_JUDGE", "google/gemini-2.5-pro")
IN = os.environ.get("LC_IN", "/tmp/reasoning_levers.json")
OUT = os.environ.get("LC_OUT", "/tmp/reasoning_levers_rejudged.json")


def judge_raw(prompt, max_tokens=400):
    body = json.dumps({"model": JUDGE, "temperature": 0, "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {OR_KEY}", "Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=120).read())["choices"][0]["message"]["content"] or ""
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def judge_once(task, A, B):
    # TERSE prompt: a 'reason-then-verdict' prompt makes thinking judges spend the whole token
    # budget on hidden reasoning and never emit the verdict. "ONLY one token" suppresses that.
    p = ("Grade which deliverable better fulfills the task: correctness, completeness, sound "
         "reasoning, real (non-fabricated) authority, actionable output. Ignore length. "
         "Reply with ONLY one token, no explanation: A, B, or TIE.\n\n"
         f"TASK:\n{task[:1000]}\n\nA:\n{A[:3000]}\n\nB:\n{B[:3000]}\n\nANSWER:")
    t = (judge_raw(p) or "").strip().upper()
    return "A" if t.startswith("A") else "B" if t.startswith("B") else "tie"


def compare(task, xn, xo, yn, yo):
    v1, v2 = judge_once(task, xo, yo), judge_once(task, yo, xo)
    x = (v1 == "A") + (v2 == "B")
    y = (v1 == "B") + (v2 == "A")
    return xn if x == 2 else yn if y == 2 else "tie"


def main():
    recs = json.load(open(IN))["records"]
    pairs = [("rag_skill", "skill_12b"), ("h2_bon", "rag_skill"), ("h3_agentic", "rag_skill"),
             ("h2_bon", "frontier"), ("h3_agentic", "frontier"), ("h3_agentic", "h2_bon")]
    tally = {p: {"win": 0, "loss": 0, "tie": 0} for p in pairs}
    out_recs = []
    for r in recs:
        row = {"task_id": r["task_id"], "occupation": r["occupation"]}
        for hi, lo in pairs:
            w = compare(r["task"], hi, r["outputs"][hi], lo, r["outputs"][lo])
            tally[(hi, lo)]["win" if w == hi else "loss" if w == lo else "tie"] += 1
            row[f"{hi}_vs_{lo}"] = w
        out_recs.append(row)
        json.dump({"judge": JUDGE, "tally": {f"{a}__{b}": v for (a, b), v in tally.items()},
                   "records": out_recs}, open(OUT, "w"), indent=1)
        print(f"  judged {r['task_id'][:8]}: "
              + ", ".join(f"{hi[:9]}>{lo[:9]}:{row[f'{hi}_vs_{lo}']}" for hi, lo in pairs), flush=True)

    n = len(recs)
    print(f"\n=== WIN-RATES (n={n}, position-bias controlled, {JUDGE}) ===")
    for (hi, lo), v in tally.items():
        print(f"  {hi:11s} vs {lo:10s}:  {hi} {v['win']}/{n} · {lo} {v['loss']}/{n} · tie {v['tie']}/{n}")
    print("\nReference (prior, same judge): frontier beat skill_12b 6/6.")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
