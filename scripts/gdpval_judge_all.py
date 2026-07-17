"""Autonomous grading pass: judge EVERY saved campaign deliverable with the 12B LLM-judge
(PRD §12). Removes the human bottleneck → lets the campaign exhaust occupations unattended.

Reads /tmp/campaign_*.md (learned deliverables), pulls each rubric from the GDPval dataset,
runs judge_rubric, writes auto-scores to /tmp/gdpval_autoscores.jsonl + a summary table.

Run: LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_judge_all.py"""
import glob
import json
import os
import re
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import judge_rubric  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")
TID = re.compile(r"\(([0-9a-f]{8}-[0-9a-f-]{27})\)")


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    rubrics = {t["task_id"]: (json.loads(t["rubric_json"]) if t["rubric_json"] else []) for t in ds}
    occ = {t["task_id"]: t["occupation"] for t in ds}

    items = []
    for f in sorted(glob.glob("/tmp/campaign_*.md")):
        text = Path(f).read_text()
        m = TID.search(text)
        if not m or "## LEARNED" not in text:
            continue
        tid = m.group(1)
        deliv = text.split("## LEARNED", 1)[1].split("## Rubric")[0].strip()
        if tid in rubrics and rubrics[tid]:
            items.append((tid, deliv, rubrics[tid]))
    print(f"{len(items)} deliverables to auto-grade with {JUDGE}\n", flush=True)

    llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0, max_new_tokens=700))

    def gen(prompt):
        msgs = [{"role": "user", "content": prompt}]
        return llm.generate(llm.tok.apply_chat_template(msgs, tokenize=False,
                                                        add_generation_prompt=True), max_new_tokens=700)

    out = Path("/tmp/gdpval_autoscores.jsonl")
    out.write_text("")
    # persistent, reviewable rubric-judge transcripts (prompt + raw YES/NO reply) for human audit
    tdir = Path("docs/judge_transcripts"); tdir.mkdir(parents=True, exist_ok=True)
    tlog = tdir / "rubric_judge.jsonl"; tlog.write_text("")
    scores = []
    print(f"{'occupation':<40}{'judge':>8}{'parsed':>10}")
    print("-" * 58)
    for tid, deliv, rubric in items:
        res = judge_rubric(deliv, rubric, gen)
        scores.append(res["score"])
        with out.open("a") as fh:
            fh.write(json.dumps({"task_id": tid, "occupation": occ.get(tid, ""),
                                 "judge_score": res["score"], "parsed": res["parsed"],
                                 "n": res["n"]}) + "\n")
        with tlog.open("a") as fh:
            fh.write(json.dumps({"task_id": tid, "occupation": occ.get(tid, ""),
                                 "score": res["score"], "verdicts": res["verdicts"],
                                 "transcript": res["transcript"]}) + "\n")
        print(f"{occ.get(tid,'')[:38]:<40}{res['score']:>8.2f}{res['parsed']:>6}/{res['n']:<3}", flush=True)
    print("-" * 58)
    print(f"full rubric-judge transcripts (reviewable) → {tlog}")
    if scores:
        print(f"auto-graded n={len(scores)}  mean={sum(scores)/len(scores):.3f}  "
              f"min={min(scores):.2f}  max={max(scores):.2f}")


if __name__ == "__main__":
    main()
