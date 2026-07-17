"""Run a real model on REAL GDPval tasks and lay out deliverables + rubrics for MANUAL
grading (PRD §12: human grading is the North-Star ground-truth checkpoint).

Picks text-only GDPval tasks (no file attachments the small model can't read), generates a
deliverable per task using the model's chat template, and writes a markdown report. A human
(or Claude) then scores each deliverable against its weighted rubric.

Run:  LC_MODEL=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_run.py \
        --occupation "Administrative Services Managers" --n 2 --out /tmp/gdpval_eval.md"""
import argparse
import json
import os
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402


def load_textonly_tasks(occupation, n):
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    tasks = [t for t in ds if not t["reference_files"]
             and (not occupation or t["occupation"] == occupation)]
    return tasks[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--occupation", default="")
    ap.add_argument("--n", type=int, default=2)
    ap.add_argument("--max-tokens", type=int, default=900)
    ap.add_argument("--adapter", default=None, help="optional adapter path to apply")
    ap.add_argument("--out", default="/tmp/gdpval_eval.md")
    args = ap.parse_args()

    model_name = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
    tasks = load_textonly_tasks(args.occupation, args.n)
    print(f"{len(tasks)} GDPval tasks | model {model_name}", flush=True)

    llm = TransformersLLM(ModelConfig(name=model_name, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_tokens))
    if args.adapter:
        llm.set_adapter(args.adapter)
    print(f"loaded on {llm.device}\n", flush=True)

    records = []
    out = ["# GDPval manual eval", f"model: `{model_name}`  adapter: `{args.adapter}`\n"]
    for i, t in enumerate(tasks, 1):
        msgs = [{"role": "user", "content": t["prompt"]}]
        text = llm.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        print(f"[{i}/{len(tasks)}] generating: {t['task_id']} ...", flush=True)
        deliverable = llm.generate(text, max_new_tokens=args.max_tokens)
        rubric = json.loads(t["rubric_json"]) if t["rubric_json"] else []
        records.append({"task_id": t["task_id"], "occupation": t["occupation"],
                        "prompt": t["prompt"], "deliverable": deliverable, "rubric": rubric})
        out += [f"\n---\n\n## Task {i}: {t['task_id']}  ({t['occupation']})",
                f"\n### Prompt\n{t['prompt']}",
                f"\n### Model deliverable\n{deliverable}",
                f"\n### Rubric ({len(rubric)} weighted criteria) — grade each",
                "\n".join(f"- [ ] (w={c.get('score')}) {c.get('criterion','').strip()}"
                          for c in rubric)]

    Path(args.out).write_text("\n".join(out))
    Path(args.out.replace(".md", ".json")).write_text(json.dumps(records, indent=1))
    print(f"\nwrote {args.out} — ready for manual grading.")
    llm.close() if hasattr(llm, "close") else None


if __name__ == "__main__":
    main()
