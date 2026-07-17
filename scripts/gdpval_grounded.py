"""Grounded self-learning round on the REAL GDPval research task (PRD §17b): use real
Crossref sources so the model cites REAL papers instead of fabricating — then deliver as a
real .docx. Produces the grounded deliverable + the real sources for manual grading vs the
0.39 baseline / 0.61 self-distilled run.

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_grounded.py"""
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.documents import markdown_to_docx  # noqa: E402
from learning_core.learning.web import academic_search, format_sources  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
OCC = "Administrative Services Managers"

SKILL = ("\n\nREQUIREMENTS: produce a one-page tabular Word-style summary. For EACH study give "
         "Study Information (title, author(s), year, setting, goals), Key Findings (bullets), "
         "and Implications for Government (bullets with directive verbs). Use ONLY the provided "
         "real sources — do NOT invent any citation.")


def main():
    from datasets import load_dataset
    task = next(t for t in load_dataset("openai/gdpval", split="train")
                if t["occupation"] == OCC and not t["reference_files"])

    print("searching real academic sources (Crossref) ...", flush=True)
    sources = academic_search(
        "artificial intelligence automation government administration administrative jobs",
        n=5, since_year=2020)
    for s in sources:
        print(f"  - {s['title'][:65]} | {', '.join(s['authors'][:1])} | {s['year']}")

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=900))
    print(f"\nloaded on {llm.device}; generating grounded deliverable ...", flush=True)

    grounded_prompt = (task["prompt"] + "\n\nREAL SOURCES (use these, cite by author/year):\n"
                       + format_sources(sources) + SKILL)
    msgs = [{"role": "user", "content": grounded_prompt}]
    text = llm.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    deliverable = llm.generate(text, max_new_tokens=900)

    tmp = Path(tempfile.mkdtemp())
    docx = markdown_to_docx(deliverable, tmp / "grounded.docx")

    rubric = json.loads(task["rubric_json"])
    out = ["# GDPval grounded round (real web sources + docx)",
           f"model: `{MODEL}` | task {task['task_id']}",
           "\n## Real sources retrieved (Crossref)\n" + format_sources(sources),
           f"\n---\n## GROUNDED deliverable (real citations) + .docx ({docx})\n", deliverable,
           f"\n---\n## Rubric ({len(rubric)} criteria) — grade",
           "\n".join(f"- (w={c.get('score')}) {c.get('criterion','').strip()}" for c in rubric)]
    Path("/tmp/gdpval_grounded.md").write_text("\n".join(out))
    print("\nwrote /tmp/gdpval_grounded.md — ready for manual grading.")


if __name__ == "__main__":
    main()
