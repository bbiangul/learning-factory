"""COMBINED self-learning round on the real GDPval research task (PRD §6.5, §17b): stack every
lever that individually moved the score —
  * grounded web retrieval (real Crossref sources → no fabrication),
  * self-distilled structure adapter (sibling exemplars → internalized Study-Info fields),
  * length control (concise cells → one page),
  * docx tool (real Word file).
Produces the combined deliverable + sources for manual grading vs 0.39 → 0.61 → 0.73.

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_combined.py"""
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.documents import markdown_to_docx  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import academic_search, format_sources  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
OCC = "Administrative Services Managers"

# Enhanced skill: full Study-Info structure (incl. Setting & Goals) + strict conciseness so the
# 5-row table fits ONE page (the last big criterion), directive verbs, real sources only.
SKILL = ("\n\nFORMAT (strict): a tabular summary, ONE page. For EACH study, the Study "
         "Information cell MUST list on separate lines: Title; Author(s); Year; Setting "
         "(country/agency); Goals. Key Findings: max 3 bullets, each <14 words. Implications "
         "for Government: max 3 bullets, each <14 words, starting with a directive verb "
         "(Establish/Invest/Train/Adopt). Use ONLY the provided real sources; never invent one.")


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def main():
    from datasets import load_dataset
    tasks = [t for t in load_dataset("openai/gdpval", split="train")
             if t["occupation"] == OCC and not t["reference_files"]]
    test, siblings = tasks[0], tasks[1:4]

    print("grounding: real Crossref sources ...", flush=True)
    sources = academic_search(
        "artificial intelligence automation government public administration administrative jobs",
        n=5, since_year=2020)
    src_text = format_sources(sources)
    for s in sources:
        print(f"  - {s['title'][:60]} | {', '.join(s['authors'][:1])} | {s['year']}")

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=900))
    print(f"loaded on {llm.device}", flush=True)

    # self-distill a structure adapter from skill-guided sibling exemplars (no test leakage)
    print("self-distilling structure adapter on sibling tasks ...", flush=True)
    examples = [{"input": s["prompt"],
                 "ideal_output": llm.generate(chat(llm, s["prompt"] + SKILL), max_new_tokens=700)}
                for s in siblings]
    tmp = Path(tempfile.mkdtemp())
    adapter = PeftTrainer(epochs=4, lr=2e-4, r=16).train(
        examples, tmp / "adapter", MODEL, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
    llm.set_adapter(adapter)

    # COMBINED generation: grounded sources + structure adapter + concise skill
    print("generating combined deliverable ...", flush=True)
    prompt = (test["prompt"] + "\n\nREAL SOURCES (cite by author/year):\n" + src_text + SKILL)
    deliverable = llm.generate(chat(llm, prompt), max_new_tokens=900)
    docx = markdown_to_docx(deliverable, tmp / "combined.docx")
    words = len(deliverable.split())

    rubric = json.loads(test["rubric_json"])
    out = ["# GDPval combined round (grounding + structure adapter + length control + docx)",
           f"model: `{MODEL}` | task {test['task_id']} | deliverable words: {words} (~{words//500+1} pp)",
           "\n## Real sources\n" + src_text,
           f"\n---\n## COMBINED deliverable + .docx ({docx})\n", deliverable,
           f"\n---\n## Rubric ({len(rubric)} criteria) — grade",
           "\n".join(f"- (w={c.get('score')}) {c.get('criterion','').strip()}" for c in rubric)]
    Path("/tmp/gdpval_combined.md").write_text("\n".join(out))
    print(f"\ndeliverable words: {words}; wrote /tmp/gdpval_combined.md — ready for grading.")


if __name__ == "__main__":
    main()
