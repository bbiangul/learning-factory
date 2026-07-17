"""Sample-review the local LLM-judge transcripts to catch judge mistakes (user request).

Prints a readable sample of judge interactions — defaults to the most error-prone cases (position
FLIPS, where the two orders disagreed) since those are where the judge is least reliable. Each entry
shows the task, both orders' raw judge replies, and the final verdict, so a human can confirm whether
the judge reasoned correctly.

Run: PYTHONPATH=src .venv/bin/python scripts/judge_review.py [path] [--n 8] [--flips|--all]
Default path: docs/judge_transcripts/winrate_*.jsonl (the pairwise judge)."""
import argparse
import glob
import json
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default="")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--all", action="store_true", help="sample all, not just flips")
    args = ap.parse_args()

    path = args.path or (sorted(glob.glob("docs/judge_transcripts/winrate_*.jsonl")) or [""])[0]
    if not path or not Path(path).exists():
        sys.exit("no transcript file — run scripts/gdpval_winrate.py first")
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    print(f"{len(rows)} judged items in {path}\n")

    pairwise = rows and "transcript" in rows[0] and isinstance(rows[0]["transcript"], list)
    if pairwise:
        flips = [r for r in rows if not r.get("agreed", True)]
        agree = [r for r in rows if r.get("agreed", True)]
        n_flip = sum(1 for r in rows if not r.get("agreed", True))
        print(f"position FLIPS (judge disagreed across order, least reliable): {n_flip}/{len(rows)} "
              f"= {n_flip/len(rows):.0%}\n" + "=" * 78)
        sample = (agree if args.all else flips)[: args.n] or rows[: args.n]
        for r in sample:
            print(f"\n[{r['occupation']}] task {r['task_id'][:8]} | final verdict: {r['verdict'].upper()} "
                  f"| agreed across orders: {r.get('agreed')}")
            for t in r["transcript"]:
                reply = (t["raw_response"] or "").strip().replace("\n", " ")[:120]
                print(f"   {t['order']:16} parsed={t['parsed']:4}  judge said: {reply!r}")
            print("-" * 78)
        print("\nReview tip: a FLIP means the judge changed its mind when A/B swapped — inspect those "
              "deliverables to see if the judge was fooled by position or by polished-but-wrong prose.")
    else:  # rubric-judge transcripts
        for r in rows[: args.n]:
            print(f"\n[{r['occupation']}] task {r['task_id'][:8]} | rubric score {r['score']}")
            print("   raw judge reply:", (r["transcript"]["raw_response"] or "")[:300].replace("\n", " "))
            print("-" * 78)


if __name__ == "__main__":
    main()
