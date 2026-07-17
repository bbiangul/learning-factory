"""Calibrate the rubric LLM-judge against Claude's manual grades (PRD §12). Grades the
deliverables Claude already hand-scored with a STRONGER judge model (12B judging 4B output),
and reports judge-vs-human agreement. If they track, the judge unlocks autonomous grading of
all 220 tasks.

Run: LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_judge_calibrate.py"""
import json
import os
import warnings

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import judge_rubric  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")

# (file, task_id, Claude's manual score) — the calibration set
MANUAL = [
    ("/tmp/gdpval_4b.json", "f84ea6ac-8f9f-428c-b96c-d0884e30f7c7", 0.41),   # research, baseline
    ("/tmp/gdpval_4b.json", "a328feea-47db-4856-b4be-2bdc63dd88fb", 0.85),   # policy
    ("/tmp/gdpval_12b.json", "f84ea6ac-8f9f-428c-b96c-d0884e30f7c7", 0.56),  # research, 12B
    ("/tmp/gdpval_12b.json", "a328feea-47db-4856-b4be-2bdc63dd88fb", 0.85),  # policy, 12B
]


def main():
    llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0, max_new_tokens=700))
    print(f"judge model: {JUDGE} on {llm.device}\n", flush=True)

    def gen(prompt):
        msgs = [{"role": "user", "content": prompt}]
        text = llm.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        return llm.generate(text, max_new_tokens=700)

    print(f"{'task':<10}{'manual':>8}{'judge':>8}{'parsed':>8}{'|err|':>8}")
    print("-" * 42)
    errs = []
    for path, tid, manual in MANUAL:
        recs = {r["task_id"]: r for r in json.load(open(path))}
        r = recs[tid]
        res = judge_rubric(r["deliverable"], r["rubric"], gen)
        err = abs(res["score"] - manual)
        errs.append(err)
        print(f"{tid[:8]:<10}{manual:>8.2f}{res['score']:>8.2f}{res['parsed']:>5}/{res['n']:<3}{err:>8.2f}")
    print("-" * 42)
    print(f"mean |judge - human| = {sum(errs)/len(errs):.3f}  (lower is better; <0.15 = usable)")


if __name__ == "__main__":
    main()
