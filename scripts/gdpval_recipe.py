"""Improved-recipe experiment (backlog #5/#6 follow-up): is LoRA-hurts our bug or a real limit?

Tests three recipes on the SAME Lawyers held-out tasks, isolating the two hypothesised flaws
(self-distilling the model's OWN outputs; attention-only LoRA) against the literature's fixes
(real external varied facts; target the MLP/FFN layers where knowledge lives — Ovadia et al. 2024,
and MLP-target knowledge-editing work):

  V0_selfdistil_attn  : current recipe — self-distil sibling-task outputs, attention-only LoRA
  V1_selfdistil_mlp   : same data, + MLP target modules (gate/up/down_proj)
  V2_realdata_mlp     : REAL external legal facts (paraphrased, many variations) + MLP targets

For each: measure held-out weights-only Δ(b−a) and whole-system Δ(c−a). One 4B load, trains all
three adapters sequentially (GPU is serial), saves /tmp/recipe.json for the parallel OpenRouter judge.

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_recipe.py"""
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

# General legal knowledge tied to the held-out tasks' DOMAINS (share agreements, wills, governance)
# but NOT the held-out tasks themselves (no NoxaPulse/Grace Parsons/Avalon) — no leakage.
TOPICS = [
    "Delaware General Corporation Law requirements for share issuance and subscription agreements",
    "accredited investor representations under Regulation D of the Securities Act of 1933",
    "Texas Estates Code requirements for a valid will and testamentary trust",
    "spendthrift clause and trustee designation provisions in a testamentary trust",
    "fiduciary duties of care and loyalty for corporate directors under Delaware law",
    "minority shareholder information rights and inspection rights in a stockholders agreement",
]
PARAPHRASES = ["What must a lawyer know about {t}?",
               "Summarize the key legal requirements regarding {t}.",
               "Explain the governing rules for {t}."]


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    tasks = sorted([t for t in ds if t["occupation"] == "Lawyers" and not t["reference_files"]],
                   key=lambda t: t["task_id"])
    train, held = tasks[:-3], tasks[-3:]   # 2 sibling-train, 3 held-out
    print(f"Lawyers: {len(train)} train, {len(held)} held-out", flush=True)

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=650))
    print(f"loaded {MODEL} on {llm.device}\n", flush=True)

    def ground(p):
        return gather_grounding(p, n=5)["text"]

    # ---- dataset A: self-distilled sibling outputs (the current, broken recipe) ----
    print("[data] self-distilled sibling outputs ...", flush=True)
    selfdistil = []
    for t in train:
        gp = t["prompt"] + ("\n\nGROUNDING:\n" + ground(t["prompt"])) + SKILL
        selfdistil.append({"input": t["prompt"], "ideal_output": llm.generate(chat(llm, gp), max_new_tokens=650)})

    # ---- dataset B: REAL external legal facts, many paraphrased variations (the fix) ----
    print("[data] real external legal facts (paraphrased) ...", flush=True)
    realdata = []
    for topic in TOPICS:
        txt = ground(topic + " legal requirements")
        if not txt:
            continue
        fact = txt[:900]                       # the REAL retrieved text is the training target
        for pat in PARAPHRASES:
            realdata.append({"input": pat.format(t=topic), "ideal_output": fact})
    print(f"    self-distil={len(selfdistil)} ex | real-facts={len(realdata)} ex", flush=True)

    base = {t["task_id"]: llm.generate(chat(llm, t["prompt"] + SKILL), max_new_tokens=650) for t in held}

    def run_variant(name, examples, targets):
        print(f"[train] {name}: {len(examples)} ex, targets={'+MLP' if 'gate_proj' in targets else 'attn'}", flush=True)
        adapter = PeftTrainer(epochs=3, lr=1e-4, r=16, seed=0, target_modules=targets).train(
            examples, Path(tempfile.mkdtemp()) / "ad", MODEL,
            reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        recs = []
        for t in held:
            llm.set_adapter(adapter)
            b = llm.generate(chat(llm, t["prompt"] + SKILL), max_new_tokens=650)            # weights-only
            c = llm.generate(chat(llm, t["prompt"] + "\n\nGROUNDING:\n" + ground(t["prompt"]) + SKILL),
                             max_new_tokens=650)                                              # +retrieval
            recs.append({"task_id": t["task_id"], "rubric": json.loads(t["rubric_json"]),
                         "a_base": base[t["task_id"]], "b_adapter_off": b, "c_adapter_on": c})
        llm.set_adapter(None)
        return recs

    variants = {
        "V0_selfdistil_attn": run_variant("V0_selfdistil_attn", selfdistil, ATTN),
        "V1_selfdistil_mlp": run_variant("V1_selfdistil_mlp", selfdistil, ATTN_MLP),
        "V2_realdata_mlp": run_variant("V2_realdata_mlp", realdata or selfdistil, ATTN_MLP),
    }
    Path("/tmp/recipe.json").write_text(json.dumps({"model": MODEL, "variants": variants}, indent=1))
    print("\nwrote /tmp/recipe.json — judge with scripts/gdpval_judge_recipe.py (OpenRouter, parallel)")


if __name__ == "__main__":
    main()
