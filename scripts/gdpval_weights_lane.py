"""Weights-lane Phase 1 — content-routing proof (docs/weights_lane_study.md).

Does the RIGHT content internalise into the weights and improve a domain (weights-only), while the
WRONG content (facts) needs RAG? Conditions per held-out task:
  base            : no adapter
  skill_weights   : adapter on self-distilled SKILL exemplars (good domain deliverables on sibling
                    tasks — internalises the domain's way-of-working: structure/reasoning/register)
  facts_weights   : adapter on domain FACTS (control — the wrong lane for weights)
  rag             : facts via retrieval (no adapter)
  skill_plus_rag  : skill in weights + facts in RAG (the routed system)

Hypothesis: skill_weights − base > 0 weights-only (domain internalised); facts_weights ≤ 0 (overfits);
skill_plus_rag is best. Fixed base, multi-sample judge, CIs (gdpval_judge_powered.py-compatible JSON).

Run: LC_MODEL=unsloth/gemma-3-4b-it LC_OCCS=Lawyers,Nurse PYTHONPATH=src .venv/bin/python scripts/gdpval_weights_lane.py
"""
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import format_web, gather_grounding, web_search  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
SKILL = ("\n\nProduce the exact deliverable requested with clear bold section headings, concise "
         "point form, directive verbs, and ONLY real verifiable facts/sources (never invented).")
ATTN_MLP = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
BIG = "12b" in MODEL.lower()
GEN_TOK = 450 if BIG else 650          # 12B: shorter gen to fit 48GB MPS
MAXLEN = 512 if BIG else 1024          # 12B: shorter train seq (full-vocab logits OOM)

OCC_TOPICS = {
    "Lawyers": ["Delaware corporation law share subscription", "Regulation D accredited investor",
                "Texas wills and testamentary trusts", "fiduciary duties corporate directors"],
    "Nurse Practitioners": ["hypertension management guidelines", "SOAP note documentation standards",
                            "type 2 diabetes management", "preventive care USPSTF guidelines"],
}


def chat(llm, p):
    return llm.tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False, add_generation_prompt=True)


def corpus_text(q, n=5):
    try:
        s = web_search(q, n=n)
        if s:
            return format_web(s)
    except Exception:
        pass
    return gather_grounding(q, n=n)["text"]


def main():
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    only = [o.strip().lower() for o in os.environ.get("LC_OCCS", "Lawyers,Nurse").split(",") if o.strip()]
    occs = {o: t for o, t in OCC_TOPICS.items() if any(o.lower().startswith(p) for p in only)}
    out_path = os.environ.get("LC_OUT", "/tmp/weights_lane.json")
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=GEN_TOK))
    print(f"loaded {MODEL} on {llm.device}", flush=True)

    records = []
    for occ, topics in occs.items():
        tasks = sorted([t for t in ds if t["occupation"] == occ and not t["reference_files"]],
                       key=lambda t: t["task_id"])
        train, held = tasks[:-2], tasks[-2:]
        print(f"\n=== {occ}: {len(train)} train, {len(held)} held-out ===", flush=True)

        # SKILL data = self-distilled good deliverables on sibling tasks (the domain's way-of-working)
        print("[data] self-distilling SKILL exemplars on sibling tasks ...", flush=True)
        skill_ex = []
        for t in train:
            g = gather_grounding(t["prompt"], n=4)["text"]
            gp = t["prompt"] + ("\n\nGROUNDING:\n" + g if g else "") + SKILL
            skill_ex.append({"input": t["prompt"], "ideal_output": llm.generate(chat(llm, gp), max_new_tokens=GEN_TOK)})
        # FACTS data = domain facts as plain completion (the wrong lane — control)
        facts_ex = [{"input": "", "ideal_output": corpus_text(t + " key facts requirements", n=5)[:1000]}
                    for t in topics]
        facts_ex = [e for e in facts_ex if e["ideal_output"]]
        print(f"    skill={len(skill_ex)} facts={len(facts_ex)}", flush=True)

        def tr(name, ex):
            print(f"[train] {occ}/{name}: {len(ex)} ex", flush=True)
            return PeftTrainer(epochs=3, lr=1e-4, r=16, seed=0, target_modules=ATTN_MLP, max_length=MAXLEN).train(
                ex, Path(tempfile.mkdtemp()) / "ad", MODEL, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)

        ad_skill = tr("skill", skill_ex)
        ad_facts = tr("facts", facts_ex)

        for t in held:
            p = t["prompt"]
            llm.set_adapter(None)
            base = llm.generate(chat(llm, p + SKILL), max_new_tokens=GEN_TOK)
            g = gather_grounding(p, n=5)["text"]
            rag = llm.generate(chat(llm, p + ("\n\nGROUNDING:\n" + g if g else "") + SKILL), max_new_tokens=GEN_TOK)
            llm.set_adapter(ad_skill)
            skill_w = llm.generate(chat(llm, p + SKILL), max_new_tokens=GEN_TOK)                       # weights-only
            skill_rag = llm.generate(chat(llm, p + ("\n\nGROUNDING:\n" + g if g else "") + SKILL), max_new_tokens=GEN_TOK)
            llm.set_adapter(ad_facts)
            facts_w = llm.generate(chat(llm, p + SKILL), max_new_tokens=GEN_TOK)
            llm.set_adapter(None)
            records.append({"occupation": occ, "task_id": t["task_id"], "rubric": json.loads(t["rubric_json"]),
                            "base": base, "skill_weights": skill_w, "facts_weights": facts_w,
                            "rag": rag, "skill_plus_rag": skill_rag})
            Path(out_path).write_text(json.dumps(
                {"model": MODEL, "conditions": ["base", "skill_weights", "facts_weights", "rag", "skill_plus_rag"],
                 "records": records}, indent=1))
            print(f"  generated held-out {t['task_id'][:8]} ({len(records)} saved)", flush=True)

    print(f"\nwrote {out_path} — judge with gdpval_judge_powered.py (multi-sample, CIs)")


if __name__ == "__main__":
    main()
