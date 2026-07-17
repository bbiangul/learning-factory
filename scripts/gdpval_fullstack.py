"""WHOLE-SYSTEM effectiveness test (docs/experiments.md): run the ENTIRE learning system —
adapter (weights) + RAG over ingested domain docs (sqlite-vec+FTS5) + skill + memory + artifact
tools — through the real Engine on a HELD-OUT GDPval task, vs the base model. Measures the
integrated effect of every layer working together.

Ablation: (a) base / (b) +adapter / (c) +adapter+RAG / (d) FULL (adapter+RAG+skill+memory).
Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_fullstack.py \
       --occupation "Lawyers" --hold 1"""
import argparse
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import (AdapterConfig, EmbeddingConfig, ModelConfig,  # noqa: E402
                                  Settings)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.documents import markdown_to_docx  # noqa: E402
from learning_core.learning.ingest import ingest_text  # noqa: E402
from learning_core.learning.memory import store_memory  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import gather_grounding  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
SKILL = ("Produce the exact deliverable with clear bold section headings, concise point form, "
         "directive verbs, and ONLY real verifiable facts/sources.")


def chat(eng, prompt):
    return eng.llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                           tokenize=False, add_generation_prompt=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--occupation", required=True)
    ap.add_argument("--hold", type=int, default=1)
    ap.add_argument("--max-tokens", type=int, default=700)
    args = ap.parse_args()

    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    tasks = sorted([t for t in ds if t["occupation"] == args.occupation and not t["reference_files"]],
                   key=lambda t: t["task_id"])
    train, held = tasks[:-args.hold], tasks[-args.hold]
    tmp = Path(tempfile.mkdtemp())

    settings = Settings(db_path=str(tmp / "fs.db"),
                        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                                          temperature=0.0, max_new_tokens=args.max_tokens),
                        embedding=EmbeddingConfig(runtime="sentence-transformers",
                                                  name="nomic-ai/nomic-embed-text-v1.5", dim=768),
                        adapter=AdapterConfig(registry_dir=str(tmp / "ad")))
    eng = Engine(settings)
    print(f"whole-system test: {args.occupation} | held-out {held['task_id'][:8]} | {eng.llm.device}\n",
          flush=True)
    pack = eng.db.create_domain_pack(args.occupation.split()[0].lower())

    # ---- INJECT every layer (from TRAIN tasks + domain knowledge; never the held-out task) ----
    # 1. RAG: ingest real grounded domain knowledge into sqlite-vec+FTS5 (the system's memory of the domain)
    print("[inject] RAG: ingesting grounded domain documents ...", flush=True)
    for q in [f"{args.occupation} standards of practice", f"{args.occupation} core competencies"]:
        g = gather_grounding(q + " research", n=5)
        if g["text"]:
            ingest_text(eng.db, eng.embedder, domain_pack_id=pack, text=g["text"], source_file=q)

    # 2. MEMORY: a durable preference/correction the system should apply
    store_memory(eng.db, type="preference", content="Always ground legal/professional claims in "
                 "the specific authority (statute, case, regulation) and never invent citations.",
                 confidence=0.9, source="reviewer")

    # 3. ADAPTER (weights): self-distil grounded exemplars on TRAIN tasks
    print("[inject] adapter: self-distilling on train tasks ...", flush=True)
    exs = []
    for t in train:
        g = gather_grounding(t["prompt"], n=4)
        gp = t["prompt"] + ("\n\nSOURCES:\n" + g["text"] if g["text"] else "") + "\n\n" + SKILL
        exs.append({"input": t["prompt"], "ideal_output": eng.llm.generate(chat(eng, gp),
                                                                            max_new_tokens=args.max_tokens)})
    adapter = PeftTrainer(epochs=3, lr=1e-4, r=16).train(
        exs, tmp / "ad" / "a", MODEL, reuse_base=eng.llm.clean_base(), reuse_tok=eng.llm.tokenizer)

    rubric = json.loads(held["rubric_json"])
    mem = " ".join(r["content"] for r in eng.db.conn.execute(
        "SELECT content FROM memory WHERE status!='deprecated'").fetchall())

    def deliver(adapter_on, rag, skill_mem):
        eng.llm.set_adapter(adapter if adapter_on else None)
        ctx = ""
        if rag:
            chunks = eng._search_chunks(held["prompt"], k=4)
            ctx = "\n\nDOMAIN KNOWLEDGE (retrieved):\n" + "\n".join(f"- {c['text'][:300]}" for c in chunks)
        sm = ("\n\nGUIDANCE: " + mem + "\n" + SKILL) if skill_mem else ""
        return eng.llm.generate(chat(eng, held["prompt"] + ctx + sm), max_new_tokens=args.max_tokens)

    print("[measure] (a) base / (b) +adapter / (c) +adapter+RAG / (d) FULL ...", flush=True)
    out = {"occupation": args.occupation, "task_id": held["task_id"], "rubric": rubric,
           "a_base": deliver(False, False, False),
           "b_adapter": deliver(True, False, False),
           "c_adapter_rag": deliver(True, True, False),
           "d_full": deliver(True, True, True)}     # adapter + RAG + skill + memory + (tools below)
    markdown_to_docx(out["d_full"], tmp / "deliverable.docx")   # tool layer: real artifact

    Path(f"/tmp/fullstack_{args.occupation.split()[0].lower()}_{MODEL.split('/')[-1]}.json").write_text(
        json.dumps(out, indent=1))
    print(f"\nwrote fullstack result — judge the 4 conditions to read the whole-system effect.")
    eng.close()


if __name__ == "__main__":
    main()
