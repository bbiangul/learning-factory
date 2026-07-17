"""GENERALIZATION experiment (docs/experiments.md): does injected learning become a durable,
transferable capability in the WEIGHTS, or just retrieval?

For an occupation: self-distil grounded exemplars on TRAIN tasks, train a LoRA, then measure
HELD-OUT tasks (never trained on) under (a) base / (b) adapter+retrieval-OFF [generalization] /
(c) adapter+retrieval-ON [whole-system], plus a CONTROL task from another occupation
(no-regression). Saves all deliverables for manual grading + a structured result file.

Run: LC_MODEL=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_generalize.py \
       --occupation "Nurse Practitioners" --control "Lawyers" --hold 2"""
import argparse
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.controller import GENERAL_ANCHORS  # noqa: E402
from learning_core.learning.data import gather_market_data  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import gather_grounding  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
SKILL = ("\n\nProduce the exact deliverable requested with clear bold section headings, concise "
         "point form, directive verbs, and ONLY real verifiable facts/sources (never invented).")


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def grounding_for(prompt):
    g = gather_grounding(prompt, n=5)
    m = gather_market_data(prompt)
    txt = ((g["text"] + "\n") if g["text"] else "") + (m["text"] if m["text"] else "")
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--occupation", required=True)
    ap.add_argument("--control", default="Lawyers")
    ap.add_argument("--hold", type=int, default=2)
    ap.add_argument("--max-tokens", type=int, default=700)
    ap.add_argument("--knowledge", type=int, default=0, help="N grounded domain-knowledge Q&A to inject")
    ap.add_argument("--anchors", type=int, default=0, help="replay anchors (anti-overfit)")
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--tag", default="")
    ap.add_argument("--seed", type=int, default=None, help="reproducible LoRA training (seed study)")
    args = ap.parse_args()

    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    tasks = sorted([t for t in ds if t["occupation"] == args.occupation and not t["reference_files"]],
                   key=lambda t: t["task_id"])
    control = sorted([t for t in ds if t["occupation"] == args.control and not t["reference_files"]],
                     key=lambda t: t["task_id"])[0]
    train, heldout = tasks[:-args.hold], tasks[-args.hold:]
    print(f"{args.occupation}: {len(train)} train, {len(heldout)} held-out | control: {args.control}",
          flush=True)
    assert train and heldout, "need >=3 text-only tasks"

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_tokens))
    print(f"loaded {MODEL} on {llm.device}\n", flush=True)
    tmp = Path(tempfile.mkdtemp())

    def gen(task, grounded):
        p = task["prompt"] + ("\n\nGROUNDING (use these real facts):\n" + grounding_for(task["prompt"])
                              if grounded else "") + SKILL
        return llm.generate(chat(llm, p), max_new_tokens=args.max_tokens)

    # control + held-out BEFORE (base, retrieval off) — the no-regression + generalization baselines
    print("[1] baselines (adapter OFF, retrieval OFF) ...", flush=True)
    base = {t["task_id"]: llm.generate(chat(llm, t["prompt"] + SKILL), max_new_tokens=args.max_tokens)
            for t in heldout + [control]}

    # INJECT LEARNING. (1) grounded skill-guided exemplars on TRAIN tasks (not held-out)
    print("[2] injecting learning: train exemplars"
          + (f" + {args.knowledge} domain-knowledge Q&A" if args.knowledge else "")
          + (f" + {args.anchors} replay anchors" if args.anchors else "") + " ...", flush=True)
    examples = [{"input": t["prompt"], "ideal_output": gen(t, grounded=True)} for t in train]

    # (2) REAL general domain knowledge — occupation-level competencies, grounded, NO held-out
    # content (no benchmark-gaming). Topics come from the occupation + TRAIN-task keywords only.
    if args.knowledge:
        import re as _re
        kw, stop = [], {"please", "create", "provide", "include", "following", "presentation",
                        "document", "patient", "prepare", "based"}
        for t in train:
            for w in _re.findall(r"\b[a-z]{6,}\b", t["prompt"].lower()):
                if w not in stop and w not in kw:
                    kw.append(w)
        queries = [f"{args.occupation} clinical practice guidelines standards of care",
                   f"{args.occupation} core competencies best practices"] + \
                  [f"{args.occupation} {w}" for w in kw[:6]]
        for q in queries[:args.knowledge]:
            g = gather_grounding(q + " research evidence", n=4)
            src = ("\nUse these real sources:\n" + g["text"][:1200]) if g["text"] else ""
            ans = llm.generate(chat(llm, f"As an expert {args.occupation}, give a concise, factual "
                               f"knowledge summary a professional must know about: {q}.{src}"),
                               max_new_tokens=300)
            examples.append({"input": f"What must a {args.occupation} know about {q}?",
                             "ideal_output": ans})

    # (3) replay anchors (general instruction-following) to prevent overfit-degradation
    examples = GENERAL_ANCHORS[:args.anchors] + examples
    print(f"    total training examples: {len(examples)}", flush=True)
    adapter = PeftTrainer(epochs=args.epochs, lr=args.lr, r=16, seed=args.seed).train(
        examples, tmp / "adapter", MODEL, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
    llm.set_adapter(adapter)

    # held-out: (b) adapter + retrieval OFF [generalization], (c) adapter + retrieval ON
    print("[3] held-out under adapter (weights-only + whole-system) + control ...", flush=True)
    records = []
    for t in heldout:
        records.append({"task_id": t["task_id"], "kind": "heldout", "prompt": t["prompt"],
                        "rubric": json.loads(t["rubric_json"]),
                        "a_base": base[t["task_id"]],
                        "b_adapter_off": gen(t, grounded=False),     # GENERALIZATION
                        "c_adapter_on": gen(t, grounded=True)})
    # control: base vs adapter (retrieval off) — must not regress
    records.append({"task_id": control["task_id"], "kind": "control", "prompt": control["prompt"],
                    "rubric": json.loads(control["rubric_json"]),
                    "a_base": base[control["task_id"]],
                    "b_adapter_off": llm.generate(chat(llm, control["prompt"] + SKILL),
                                                  max_new_tokens=args.max_tokens)})

    slug = args.occupation.split()[0].lower() + "_" + MODEL.split("/")[-1] + (("_" + args.tag) if args.tag else "")
    Path(f"/tmp/generalize_{slug}.json").write_text(json.dumps(
        {"occupation": args.occupation, "model": MODEL, "control": args.control,
         "train_ids": [t["task_id"] for t in train], "records": records}, indent=1))
    print(f"\nwrote /tmp/generalize_{slug}.json — {len(records)} records for grading "
          f"(held-out: base vs adapter-off vs adapter-on; control: base vs adapter-off).")


if __name__ == "__main__":
    main()
