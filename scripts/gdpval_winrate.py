"""Pairwise WIN-RATE vs human experts (GDPval's official metric) over the campaign deliverables.

For each saved learned deliverable, download the gold reference, and have the 12B judge pick the
better one (order randomized per task by task-id parity to limit position bias). Reports
win / tie / loss and win-rate (+win+tie), directly comparable to the GDPval leaderboard.

Run: LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_winrate.py"""
import glob
import json
import os
import re
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import (load_reference_text,  # noqa: E402
                                           winrate_judge_detailed)
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")
TID = re.compile(r"\(([0-9a-f]{8}-[0-9a-f-]{27})\)")


def main():
    from datasets import load_dataset
    ds = {t["task_id"]: t for t in load_dataset("openai/gdpval", split="train")}

    # optional filter: LC_TASKS = comma-separated task-id prefixes (e.g. for a clean 12B subset)
    only = os.environ.get("LC_TASKS", "")
    prefixes = [p.strip() for p in only.split(",") if p.strip()]

    items = []
    for f in sorted(glob.glob("/tmp/campaign_*.md")):
        text = Path(f).read_text()
        m = TID.search(text)
        if not m or "## LEARNED" not in text:
            continue
        tid = m.group(1)
        if prefixes and not any(tid.startswith(p) for p in prefixes):
            continue
        if tid in ds and ds[tid].get("deliverable_file_hf_uris"):
            deliv = text.split("## LEARNED", 1)[1].split("## Rubric")[0].strip()
            items.append((tid, deliv))
    print(f"{len(items)} deliverables with gold references | judge {JUDGE}\n", flush=True)

    llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0, max_new_tokens=20))

    def gen(p):
        return llm.generate(llm.tok.apply_chat_template([{"role": "user", "content": p}],
                            tokenize=False, add_generation_prompt=True), max_new_tokens=20)

    out = Path("/tmp/gdpval_winrate.jsonl"); out.write_text("")
    # PERSISTENT, reviewable judge transcripts (every prompt + raw response) so the local LLM-judge
    # is auditable — sample these to catch judge mistakes (user request; backlog #2/#3).
    tdir = Path("docs/judge_transcripts"); tdir.mkdir(parents=True, exist_ok=True)
    tlog = tdir / f"winrate_{JUDGE.split('/')[-1]}.jsonl"; tlog.write_text("")
    tally = {"model": 0, "tie": 0, "reference": 0}
    n_agreed = 0   # inter-order agreement = judge position-robustness / reliability floor
    print(f"{'occupation':<42}{'verdict':>10}  order-agree")
    print("-" * 66)
    for tid, deliv in items:
        ref = load_reference_text(ds[tid])
        if not ref:
            continue
        rubric = json.loads(ds[tid]["rubric_json"]) if ds[tid].get("rubric_json") else None
        d = winrate_judge_detailed(deliv, ref, ds[tid]["prompt"], gen, rubric=rubric)  # task-grounded
        v = d["verdict"]
        tally[v] += 1
        n_agreed += int(d["agreed"])
        occ = ds[tid]["occupation"]
        with out.open("a") as fh:
            fh.write(json.dumps({"task_id": tid, "occupation": occ, "verdict": v,
                                 "pick1": d["pick1"], "pick2": d["pick2"], "agreed": d["agreed"]}) + "\n")
        # full transcript for human audit: both orders' exact prompt + raw judge reply + parse
        with tlog.open("a") as fh:
            fh.write(json.dumps({"task_id": tid, "occupation": occ, "judge": JUDGE, "verdict": v,
                                 "agreed": d["agreed"], "transcript": d["transcript"]}) + "\n")
        print(f"{occ[:40]:<42}{v:>10}  {'yes' if d['agreed'] else 'FLIP':>10}", flush=True)
    print(f"\nfull judge transcripts (prompt+raw reply, reviewable) → {tlog}", flush=True)
    n = sum(tally.values())
    print("-" * 66)
    if n:
        win = tally["model"] / n
        wintie = (tally["model"] + tally["tie"]) / n
        agree = n_agreed / n
        print(f"n={n}  WIN={win:.1%}  WIN+TIE={wintie:.1%}  "
              f"(model {tally['model']} / tie {tally['tie']} / ref {tally['reference']})")
        # reliability floor: with 3 verdicts {model,tie,ref}, chance agreement ≈ 1/3. Far above that
        # => the judge discriminates and ties are real; near 1/3 => win-rate is noise (see docs/review.md).
        print(f"JUDGE RELIABILITY: inter-order agreement = {agree:.1%} "
              f"(chance≈33%; <~50% means the win-rate is largely judge noise)")
        print("[GDPval-AA frontier (Artificial Analysis, Jun 2026, Elo): Claude Fable 5 1932, "
              "Opus 4.8 1890, GPT-5.5 1769 — NOT directly comparable: full 220-task agentic, Elo scale]")


if __name__ == "__main__":
    main()
