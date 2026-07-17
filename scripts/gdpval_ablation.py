"""Ablation matrix (backlog #6): separate the gains the external review said are conflated —
skill (prompt) vs RAG (retrieval) vs LoRA (weights) — on the SAME held-out tasks, same 4B model.

Conditions (text levers the rubric judge can score):
  base            : raw prompt
  skill           : + SKILL prompt
  rag             : + grounding (no skill)
  lora            : + adapter trained on sibling tasks (no skill, no grounding)
  skill_rag       : + SKILL + grounding (no adapter)
  full            : + SKILL + grounding + adapter

The TOOLS lever (real docx/xlsx files) is NOT in this matrix — a text judge can't see a file; it is
measured separately and noted in the writeup, not faked here.

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_ablation.py \
       --occupation "Lawyers" --hold 3
Writes /tmp/ablation_<occ>.json for scripts/gdpval_judge_ablation.py."""
import argparse
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.controller import GENERAL_ANCHORS  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import gather_grounding  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
SKILL = ("\n\nProduce the exact deliverable requested with clear bold section headings, concise "
         "point form, directive verbs, and ONLY real verifiable facts/sources (never invented).")


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--occupation", default="Lawyers")
    ap.add_argument("--hold", type=int, default=3)
    ap.add_argument("--max-tokens", type=int, default=700)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    tasks = sorted([t for t in ds if t["occupation"] == args.occupation and not t["reference_files"]],
                   key=lambda t: t["task_id"])
    train, held = tasks[:-args.hold], tasks[-args.hold:]
    assert train and held, "need enough text-only tasks"
    print(f"{args.occupation}: {len(train)} train, {len(held)} held-out (ablation)", flush=True)

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_tokens))
    print(f"loaded {MODEL} on {llm.device}\n", flush=True)

    def g(prompt):  # cached grounding per prompt
        return gather_grounding(prompt, n=5)["text"]

    # train the sibling-task adapter once (self-distilled, grounded — same recipe as generalize)
    print("[train] self-distilling LoRA on sibling tasks ...", flush=True)
    exs = []
    for t in train:
        gp = t["prompt"] + ("\n\nGROUNDING (use these real facts):\n" + g(t["prompt"])) + SKILL
        exs.append({"input": t["prompt"], "ideal_output": llm.generate(chat(llm, gp),
                                                                        max_new_tokens=args.max_tokens)})
    exs = GENERAL_ANCHORS[:4] + exs
    adapter = PeftTrainer(epochs=3, lr=1e-4, r=16, seed=args.seed).train(
        exs, Path(tempfile.mkdtemp()) / "ad", MODEL, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)

    def deliver(task, skill, rag, lora):
        llm.set_adapter(adapter if lora else None)
        p = task["prompt"]
        if rag:
            gt = g(task["prompt"])
            p += ("\n\nGROUNDING (use these real facts):\n" + gt) if gt else ""
        if skill:
            p += SKILL
        return llm.generate(chat(llm, p), max_new_tokens=args.max_tokens)

    CONDS = {"base": (0, 0, 0), "skill": (1, 0, 0), "rag": (0, 1, 0), "lora": (0, 0, 1),
             "skill_rag": (1, 1, 0), "full": (1, 1, 1)}
    records = []
    for i, t in enumerate(held):
        print(f"[gen] held-out {i+1}/{len(held)} {t['task_id'][:8]} ...", flush=True)
        rec = {"task_id": t["task_id"], "prompt": t["prompt"], "rubric": json.loads(t["rubric_json"])}
        for name, (s, r, l) in CONDS.items():
            rec[name] = deliver(t, s, r, l)
        records.append(rec)

    out = f"/tmp/ablation_{args.occupation.split()[0].lower()}.json"
    Path(out).write_text(json.dumps({"occupation": args.occupation, "model": MODEL,
                                     "conditions": list(CONDS), "records": records}, indent=1))
    print(f"\nwrote {out} — judge with scripts/gdpval_judge_ablation.py")


if __name__ == "__main__":
    main()
