"""Data-axis follow-up to gdpval_recipe.py (user: 'consider data as well, not only technique').

Completes the DATA × TECHNIQUE decomposition and probes the data axis the literature says matters
most (Ovadia et al. 2024: many variations of each fact). Variants on the SAME Lawyers held-out:

  D1_real18_attn   : real facts (18 ex) + attention-only  -> completes the 2x2 vs V0/V1/V2:
                       DATA effect  = D1 - V0 (both attention; self-distil -> real)
                       TECH effect  = V2 - D1 (both real;  attention -> +MLP)
  D2_real50_mlp    : real facts SCALED (10 topics x 5 paraphrases = 50 ex) + MLP  -> data scale
  D3_real18_x5_mlp : real facts, SAME 18 facts but each repeated x5 epochs of variations + MLP
                       -> isolates 'many variations / more exposure' at fixed fact set

One 4B load; held-out a/b/c per variant; saves /tmp/recipe_data.json for the parallel OpenRouter judge.
Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_recipe_data.py"""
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

TOPICS6 = [
    "Delaware General Corporation Law requirements for share issuance and subscription agreements",
    "accredited investor representations under Regulation D of the Securities Act of 1933",
    "Texas Estates Code requirements for a valid will and testamentary trust",
    "spendthrift clause and trustee designation provisions in a testamentary trust",
    "fiduciary duties of care and loyalty for corporate directors under Delaware law",
    "minority shareholder information rights and inspection rights in a stockholders agreement",
]
TOPICS_EXTRA = [
    "anti-dilution and pre-emptive rights provisions in venture financing agreements",
    "Delaware appraisal rights and dissenting shareholder remedies in a merger",
    "requirements for a valid power of attorney and its revocation",
    "exempt securities offerings and resale restrictions under Rule 144",
]
P3 = ["What must a lawyer know about {t}?", "Summarize the key legal requirements regarding {t}.",
      "Explain the governing rules for {t}."]
P5 = P3 + ["List the essential provisions a contract must contain for {t}.",
           "As an expert attorney, state the controlling law on {t}."]


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def build(topics, paraphrases, repeat=1):
    """Real-fact dataset: paraphrased questions -> the REAL retrieved text (not model output)."""
    exs = []
    for topic in topics:
        txt = gather_grounding(topic + " legal requirements", n=5)["text"]
        if not txt:
            continue
        fact = txt[:900]
        for pat in paraphrases:
            for _ in range(repeat):
                exs.append({"input": pat.format(t=topic), "ideal_output": fact})
    return exs


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    tasks = sorted([t for t in ds if t["occupation"] == "Lawyers" and not t["reference_files"]],
                   key=lambda t: t["task_id"])
    held = tasks[-3:]
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=650))
    print(f"loaded {MODEL} on {llm.device}", flush=True)

    print("[data] building real-fact datasets at multiple scales ...", flush=True)
    real18 = build(TOPICS6, P3)                       # 6 x 3  = 18
    real50 = build(TOPICS6 + TOPICS_EXTRA, P5)        # 10 x 5 = 50
    real18x5 = build(TOPICS6, P3, repeat=5)           # 18 facts, 5x exposure = 90 rows
    print(f"    real18={len(real18)} real50={len(real50)} real18x5={len(real18x5)}", flush=True)

    base = {t["task_id"]: llm.generate(chat(llm, t["prompt"] + SKILL), max_new_tokens=650) for t in held}

    def run(name, examples, targets, epochs=3):
        print(f"[train] {name}: {len(examples)} ex, {'+MLP' if 'gate_proj' in targets else 'attn'}, {epochs}ep", flush=True)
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
        "D1_real18_attn": run("D1_real18_attn", real18, ATTN),
        "D2_real50_mlp": run("D2_real50_mlp", real50, ATTN_MLP),
        "D3_real18x5_mlp": run("D3_real18x5_mlp", real18x5, ATTN_MLP),
    }
    Path("/tmp/recipe_data.json").write_text(json.dumps({"model": MODEL, "variants": variants}, indent=1))
    print("\nwrote /tmp/recipe_data.json — judge with gdpval_judge_recipe.py")


if __name__ == "__main__":
    main()
