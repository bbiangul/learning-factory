"""Continued-pretraining experiment (batch 3, inspired by DeepSeek V4 mid-training; docs/
related_work_deepseek.md). Batch-1 V2 showed real facts as (question -> raw text) Q&A HURT by
teaching fact-dumping. DeepSeek injects knowledge as PLAIN DOCUMENT TEXT at mid-training, not Q&A.

Hypothesis: completion-style injection (input="", target = the document) internalises facts WITHOUT
the question->dump association, so it shouldn't corrupt the deliverable format like V2 did.

Variants on the same Lawyers held-out (one 4B load):
  CPT_doc_attn : continued-pretrain on raw legal docs (input=""), attention-only
  CPT_doc_mlp  : same, + MLP target modules
  CPT_then_skill_mlp : doc-CPT + a few skill-guided deliverable exemplars (CPT for facts, exemplars
                       for format) — tests whether separating "facts via CPT" from "format via
                       exemplars" beats mixing them.

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_recipe_cpt.py
Writes /tmp/recipe_cpt.json for the parallel OpenRouter judge."""
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import gather_grounding  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
SKILL = ("\n\nProduce the exact deliverable requested with clear bold section headings and ONLY "
         "real verifiable facts/sources (never invented).")
ATTN = ["q_proj", "k_proj", "v_proj", "o_proj"]
ATTN_MLP = ATTN + ["gate_proj", "up_proj", "down_proj"]

TOPICS = [
    "Delaware General Corporation Law requirements for share issuance and subscription agreements",
    "accredited investor representations under Regulation D of the Securities Act of 1933",
    "Texas Estates Code requirements for a valid will and testamentary trust",
    "spendthrift clause and trustee designation provisions in a testamentary trust",
    "fiduciary duties of care and loyalty for corporate directors under Delaware law",
    "minority shareholder information rights and inspection rights in a stockholders agreement",
    "anti-dilution and pre-emptive rights provisions in venture financing agreements",
    "Delaware appraisal rights and dissenting shareholder remedies in a merger",
]


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    tasks = sorted([t for t in ds if t["occupation"] == "Lawyers" and not t["reference_files"]],
                   key=lambda t: t["task_id"])
    train, held = tasks[:-3], tasks[-3:]
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=650))
    print(f"loaded {MODEL} on {llm.device}", flush=True)

    # COMPLETION-style data: the real legal text as a plain document (no question framing)
    print("[data] real legal docs as plain completion text ...", flush=True)
    docs = []
    for topic in TOPICS:
        txt = gather_grounding(topic + " legal requirements", n=5)["text"]
        if txt:
            docs.append({"input": "", "ideal_output": txt[:1000]})   # input="" -> pure document LM
    print(f"    {len(docs)} document-completion examples", flush=True)

    # skill-guided deliverable exemplars on the sibling train tasks (format, not facts)
    skill_exs = []
    for t in train:
        g = gather_grounding(t["prompt"], n=4)["text"]
        skill_exs.append({"input": t["prompt"],
                          "ideal_output": llm.generate(chat(llm, t["prompt"] +
                                          ("\n\nGROUNDING:\n" + g if g else "") + SKILL), max_new_tokens=650)})

    base = {t["task_id"]: llm.generate(chat(llm, t["prompt"] + SKILL), max_new_tokens=650) for t in held}

    def run(name, examples, targets, epochs=3):
        print(f"[train] {name}: {len(examples)} ex, {'+MLP' if 'gate_proj' in targets else 'attn'}", flush=True)
        adapter = PeftTrainer(epochs=epochs, lr=1e-4, r=16, seed=0, target_modules=targets).train(
            examples, Path(tempfile.mkdtemp()) / "ad", MODEL, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        recs = []
        for t in held:
            llm.set_adapter(adapter)
            b = llm.generate(chat(llm, t["prompt"] + SKILL), max_new_tokens=650)
            g = gather_grounding(t["prompt"], n=5)["text"]
            c = llm.generate(chat(llm, t["prompt"] + ("\n\nGROUNDING:\n" + g if g else "") + SKILL), max_new_tokens=650)
            recs.append({"task_id": t["task_id"], "rubric": json.loads(t["rubric_json"]),
                         "a_base": base[t["task_id"]], "b_adapter_off": b, "c_adapter_on": c})
        llm.set_adapter(None)
        return recs

    variants = {
        "CPT_doc_attn": run("CPT_doc_attn", docs, ATTN),
        "CPT_doc_mlp": run("CPT_doc_mlp", docs, ATTN_MLP),
        "CPT_then_skill_mlp": run("CPT_then_skill_mlp", docs + skill_exs, ATTN_MLP),
    }
    Path("/tmp/recipe_cpt.json").write_text(json.dumps({"model": MODEL, "variants": variants}, indent=1))
    print("\nwrote /tmp/recipe_cpt.json — judge with gdpval_judge_recipe.py")


if __name__ == "__main__":
    main()
