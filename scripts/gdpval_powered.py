"""POWERED knowledge-injection study (user direction). Tests the real hypothesis (it's a DATA-SCALE
problem, per Stanford EntiGraph / Synthetic Continued Pretraining, arXiv:2409.07431): does massively
augmenting the data make the adapter HELP instead of hurt?

DATA-SCALE axis (the key test):
  small   : ~18 un-augmented examples (what failed before)
  aug     : ~120 EntiGraph-lite synthetic examples (extract entities -> generate diverse text
            connecting entity pairs -> many representations of each fact)

Conditions per held-out task: base / adapter-small / adapter-aug / rag.
Noise controls: FIXED base (generated once, reused), pooled held-out tasks across occupations,
completion-style training. Judged with MULTI-SAMPLE OpenRouter (see gdpval_judge_powered.py).

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_powered.py"""
import itertools
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import format_web, gather_grounding, web_search  # noqa: E402


def corpus_text(query: str, n: int = 5) -> str:
    """Force web retrieval for corpus-building (the router declines many knowledge phrasings -> empty
    corpus). Falls back to gather_grounding's routed result if web search returns nothing."""
    try:
        src = web_search(query, n=n)
        if src:
            return format_web(src)
    except Exception:
        pass
    return gather_grounding(query, n=n)["text"]
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
SKILL = ("\n\nProduce the exact deliverable requested with clear bold section headings and ONLY "
         "real verifiable facts/sources (never invented).")
ATTN_MLP = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]

# occupation -> domain topics for the knowledge corpus (general, NOT the held-out tasks)
OCC_TOPICS = {
    "Lawyers": [
        "Delaware General Corporation Law share issuance and subscription agreements",
        "accredited investor representations under Regulation D Securities Act",
        "Texas Estates Code valid will and testamentary trust requirements",
        "spendthrift clause and trustee provisions in a testamentary trust",
        "fiduciary duties of care and loyalty for corporate directors Delaware",
        "minority shareholder information and inspection rights stockholders agreement",
    ],
    "Nurse Practitioners": [
        "clinical guidelines for hypertension diagnosis and management",
        "SOAP note documentation standards for primary care",
        "evidence-based management of type 2 diabetes in adults",
        "scope of practice and prescriptive authority for nurse practitioners",
        "patient education and chronic disease self-management best practices",
        "screening and preventive care guidelines USPSTF",
    ],
    "Personal Financial Advisors": [
        "retirement planning and tax-advantaged account strategies",
        "portfolio diversification and asset allocation principles",
        "risk tolerance assessment and investment policy statements",
        "Social Security claiming strategies and optimization",
        "estate planning basics trusts and beneficiary designations",
        "required minimum distributions and withdrawal sequencing",
    ],
    "Financial and Investment Analysts": [
        "discounted cash flow valuation methodology",
        "financial ratio analysis liquidity solvency profitability",
        "equity research report structure and standards",
        "industry and competitive analysis frameworks",
        "risk metrics beta Sharpe ratio and volatility",
        "earnings model assumptions and sensitivity analysis",
    ],
    "General and Operations Managers": [
        "key performance indicators and operational metrics",
        "lean and six sigma process improvement methods",
        "supply chain and inventory management best practices",
        "budgeting forecasting and variance analysis",
        "organizational change management frameworks",
        "performance management and team productivity",
    ],
}


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def entigraph_augment(llm, topics, n_target=120):
    """EntiGraph-lite: real source texts + synthetic text connecting extracted entity pairs ->
    many diverse representations of the domain facts (completion-style, input='')."""
    sources = []
    for t in topics:
        txt = corpus_text(t + " professional standards and key facts", n=5)
        if txt:
            sources.append(txt[:1400])
    examples = [{"input": "", "ideal_output": s} for s in sources]      # raw sources
    entities = []
    for s in sources:
        out = llm.generate(chat(llm, "List 6 key entities/concepts/standards mentioned below, "
                                f"comma-separated, no explanation:\n{s[:1200]}"), max_new_tokens=70)
        entities += [e.strip(" .-") for e in out.split(",") if 3 < len(e.strip()) < 48]
    entities = list(dict.fromkeys(entities))[:22]
    for a, b in itertools.combinations(entities, 2):
        if len(examples) >= n_target:
            break
        txt = llm.generate(chat(llm, f"Write one concise, factual paragraph explaining how "
                            f"'{a}' and '{b}' relate in professional practice."), max_new_tokens=150)
        examples.append({"input": "", "ideal_output": txt})
    return examples


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=650))
    print(f"loaded {MODEL} on {llm.device}", flush=True)

    # LC_OCCS (comma-separated occupation prefixes) limits the set — e.g. a focused 12B run.
    only = [o.strip().lower() for o in os.environ.get("LC_OCCS", "").split(",") if o.strip()]
    occs = {o: t for o, t in OCC_TOPICS.items() if not only or any(o.lower().startswith(p) for p in only)}
    out_path = os.environ.get("LC_OUT", "/tmp/powered.json")
    records = []   # pooled held-out across occupations
    for occ, topics in occs.items():
        tasks = sorted([t for t in ds if t["occupation"] == occ and not t["reference_files"]],
                       key=lambda t: t["task_id"])
        train, held = tasks[:-2], tasks[-2:]
        print(f"\n=== {occ}: {len(train)} train, {len(held)} held-out ===", flush=True)

        small = [{"input": "", "ideal_output": corpus_text(t + " requirements", n=5)[:1000]}
                 for t in topics]
        small = [e for e in small if e["ideal_output"]]
        print(f"[data] small={len(small)} | building EntiGraph-lite augmentation ...", flush=True)
        aug = entigraph_augment(llm, topics, n_target=120)
        print(f"[data] aug={len(aug)} examples", flush=True)

        def train_adapter(name, examples):
            print(f"[train] {occ}/{name}: {len(examples)} ex", flush=True)
            return PeftTrainer(epochs=3, lr=1e-4, r=16, seed=0, target_modules=ATTN_MLP).train(
                examples, Path(tempfile.mkdtemp()) / "ad", MODEL,
                reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)

        ad_small = train_adapter("small", small)
        ad_aug = train_adapter("aug", aug)

        for t in held:
            p = t["prompt"]
            llm.set_adapter(None)
            base = llm.generate(chat(llm, p + SKILL), max_new_tokens=650)          # FIXED base
            g = gather_grounding(p, n=5)["text"]
            rag = llm.generate(chat(llm, p + ("\n\nGROUNDING:\n" + g if g else "") + SKILL), max_new_tokens=650)
            llm.set_adapter(ad_small)
            b_small = llm.generate(chat(llm, p + SKILL), max_new_tokens=650)
            llm.set_adapter(ad_aug)
            b_aug = llm.generate(chat(llm, p + SKILL), max_new_tokens=650)
            llm.set_adapter(None)
            records.append({"occupation": occ, "task_id": t["task_id"],
                            "rubric": json.loads(t["rubric_json"]),
                            "base": base, "adapter_small": b_small, "adapter_aug": b_aug, "rag": rag})
            # incremental save (crash-safe — don't lose completed occupations if MPS degrades)
            Path(out_path).write_text(json.dumps(
                {"model": MODEL, "conditions": ["base", "adapter_small", "adapter_aug", "rag"],
                 "records": records}, indent=1))
            print(f"  generated held-out {t['task_id'][:8]} ({len(records)} saved)", flush=True)

    Path(out_path).write_text(json.dumps(
        {"model": MODEL, "conditions": ["base", "adapter_small", "adapter_aug", "rag"],
         "records": records}, indent=1))
    print(f"\nwrote {out_path} — {len(records)} held-out tasks; judge with gdpval_judge_powered.py")


if __name__ == "__main__":
    main()
