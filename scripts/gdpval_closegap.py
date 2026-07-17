"""CLOSE-THE-GAP experiment (docs/experiments.md): take a task the system LOST on independent
adjudication, inject the SPECIFIC domain knowledge the gap diagnosis identified — via RAG
(in-context real grounding) and/or the adapter (weights) — re-deliver, and save for independent
re-judgement. NO benchmark-gaming: the grounding queries are built ONLY from the occupation +
prompt domain words, never from the held-out gold reference.

Compliance loss diagnosis: deliverable omitted regulatory citations. Inject real federal
grants-management regulation (2 C.F.R. Part 200 uniform guidance) — core domain knowledge the
prompt itself demands ("grants management ... apply laws, regulations, policies").

Run: LC_MODEL=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_closegap.py \
       --task 36d567ba --queries "federal grants management uniform guidance 2 CFR 200 financial management standards|pre-award risk assessment federal grant recipients internal controls"
"""
import argparse
import json
import os
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.web import gather_grounding  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-12b-it")
SKILL = ("\n\nProduce the FULL deliverable content directly and completely — never refuse, "
         "disclaim, hedge, or say you cannot create a file/PDF/image; output the actual content "
         "(for a PDF/doc, write the complete text; for a table, write the table). Use clear bold "
         "section headings, concise point form, directive verbs, and ONLY real verifiable "
         "facts/sources (never invented). Where a professional would cite the governing authority "
         "(statute, regulation, standard) or a specific product/spec, cite it concretely.")


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, help="task_id prefix")
    ap.add_argument("--queries", required=True, help="pipe-separated grounding queries (domain words only)")
    ap.add_argument("--max-tokens", type=int, default=800)
    args = ap.parse_args()

    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    t = next(x for x in ds if x["task_id"].startswith(args.task))
    print(f"close-gap: {t['occupation']} | task {t['task_id'][:8]}", flush=True)

    # gather REAL domain grounding (queries derived from occupation+prompt words, NOT the gold)
    queries = [q.strip() for q in args.queries.split("|") if q.strip()]
    chunks = []
    for q in queries:
        g = gather_grounding(q, n=5)
        print(f"  grounding '{q[:50]}' -> {g['kind']} ({len(g['sources'])} src)", flush=True)
        if g["text"]:
            chunks.append(g["text"][:1600])
    ground = "\n\n".join(chunks)

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_tokens))
    print(f"loaded {MODEL} on {llm.device}\n", flush=True)

    # BEFORE: the system as it lost — skill only, no domain grounding
    before = llm.generate(chat(llm, t["prompt"] + SKILL), max_new_tokens=args.max_tokens)
    # AFTER (RAG): inject the real regulatory grounding in-context
    after = llm.generate(chat(llm, t["prompt"] +
                              "\n\nGROUNDING (real domain sources — use and cite specifically):\n" +
                              ground + SKILL), max_new_tokens=args.max_tokens)

    out = {"task_id": t["task_id"], "occupation": t["occupation"], "prompt": t["prompt"],
           "queries": queries, "n_ground_chunks": len(chunks),
           "before": before, "after_rag": after}
    Path(f"/tmp/closegap_{t['task_id'][:8]}.json").write_text(json.dumps(out, indent=1))
    print(f"\nwrote /tmp/closegap_{t['task_id'][:8]}.json — independently re-judge before vs after vs gold.")


if __name__ == "__main__":
    main()
