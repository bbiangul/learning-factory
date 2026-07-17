"""REAL self-learning on REAL GDPval — produce baseline vs learned deliverables for a held-out
task, so Claude can grade the improvement.

Loop (PRD §6.5 on the real benchmark):
  1. BASELINE — raw model on the held-out task (plain text).
  2. The manual eval revealed weaknesses → a SKILL (deliver a file, all sections, point form,
     one page, directive verbs, no invented sources) — general occupation best-practice.
  3. SELF-DISTILL — generate skill-guided deliverables on SIBLING tasks (not the test), then
     train a LoRA on (task → good deliverable). The model INTERNALIZES the deliverable style.
  4. LEARNED — held-out deliverable from the adapter (skill prompt OFF → weights-only) + the
     docx tool → a real .docx.
Output: baseline vs learned deliverables + the rubric, for manual grading.

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_selflearn.py"""
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.documents import markdown_to_docx  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

OCC = os.environ.get("LC_OCC", "Administrative Services Managers")
MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")

# The skill the system learned from the manual eval (general best-practice for this occupation)
SKILL = ("\n\nDELIVERABLE REQUIREMENTS (follow strictly):\n"
         "1. Produce the exact file/format requested.\n"
         "2. Include EVERY requested section as a clear bold heading.\n"
         "3. Use concise point form (bullets), not long paragraphs.\n"
         "4. Be concise enough to fit ONE page.\n"
         "5. Use directive verbs (must, should, establish, notify) in recommendations.\n"
         "6. Only cite real, verifiable sources — never invent citations.\n")


def chat(llm, prompt, extra=""):
    msgs = [{"role": "user", "content": prompt + extra}]
    return llm.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def main():
    from datasets import load_dataset
    tasks = [t for t in load_dataset("openai/gdpval", split="train")
             if t["occupation"] == OCC and not t["reference_files"]]
    test = tasks[0]
    siblings = tasks[1:4]                              # study material (NOT the test task)
    print(f"occupation: {OCC} | test={test['task_id']} | {len(siblings)} sibling study tasks", flush=True)

    tmp = Path(tempfile.mkdtemp())
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=700))
    print(f"loaded on {llm.device}\n", flush=True)

    # 1. BASELINE — raw model, plain
    print("[1/4] baseline ...", flush=True)
    baseline = llm.generate(chat(llm, test["prompt"]), max_new_tokens=700)

    # 3. SELF-DISTILL — skill-guided deliverables on sibling tasks → training data
    print("[2/4] generating skill-guided exemplars on sibling tasks ...", flush=True)
    examples = []
    for s in siblings:
        good = llm.generate(chat(llm, s["prompt"], SKILL), max_new_tokens=700)
        examples.append({"input": s["prompt"], "ideal_output": good})

    print("[3/4] training a LoRA on the exemplars (self-distillation) ...", flush=True)
    shared = llm.clean_base()
    adapter = PeftTrainer(epochs=4, lr=2e-4, r=16).train(
        examples, tmp / "adapter", MODEL, reuse_base=shared, reuse_tok=llm.tokenizer)

    # 4. LEARNED — adapter on, skill prompt OFF (weights-only) → real .docx
    print("[4/4] learned deliverable (adapter, no skill prompt) + docx ...", flush=True)
    llm.set_adapter(adapter)
    learned = llm.generate(chat(llm, test["prompt"]), max_new_tokens=700)
    docx = markdown_to_docx(learned, tmp / "deliverable.docx")

    rubric = json.loads(test["rubric_json"]) if test["rubric_json"] else []
    out = ["# GDPval self-learning — baseline vs learned",
           f"model: `{MODEL}` | task: {test['task_id']} ({OCC})",
           f"\n## Prompt\n{test['prompt']}",
           "\n---\n## BASELINE (raw model, plain text)\n", baseline,
           "\n---\n## LEARNED (self-distilled adapter, skill prompt OFF) + real .docx\n",
           f"(.docx written to {docx})\n", learned,
           f"\n---\n## Rubric ({len(rubric)} criteria) — grade BOTH",
           "\n".join(f"- (w={c.get('score')}) {c.get('criterion','').strip()}" for c in rubric)]
    Path("/tmp/gdpval_selflearn.md").write_text("\n".join(out))
    print("\nwrote /tmp/gdpval_selflearn.md + deliverable.docx — ready for manual grading.")


if __name__ == "__main__":
    main()
