"""Focused proof of the learning factory on a held-out GDPval task.

The proof artifact contains:
  - the held-out GDPval prompt/rubric,
  - BASE output from the raw model,
  - sibling-only learning inputs,
  - a real LoRA adapter trained from those sibling outputs,
  - a FACTORY output using the learned adapter + grounded retrieval + docx tool,
  - automatic structural/rubric proxy scores and citation verification.

Default run:
  PYTHONPATH=src .venv/bin/python scripts/gdpval_factory_proof.py

This is a proof runner, not a benchmark leaderboard. It is intentionally small and auditable.
"""
from __future__ import annotations

import argparse
import json
import tempfile
import time
import warnings
from pathlib import Path
from typing import Any

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.documents import markdown_to_docx  # noqa: E402
from learning_core.learning.gdpval import grade_deliverable  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.learning.web import (academic_search, format_sources, format_web, route_query,  # noqa: E402
                                        verify_citations, web_search)
from learning_core.llm.gateway import TransformersLLM  # noqa: E402


DEFAULT_MODEL = "google/gemma-4-E4B-it"
DEFAULT_OCC = "Administrative Services Managers"
DEFAULT_OUT = "docs/runs/gdpval_factory_proof_gemma4_admin"

RESEARCH_TABLE_SKILL = (
    "\n\nFORMAT (strict): a tabular summary, ONE page. For EACH study, the Study "
    "Information cell MUST list on separate lines: Title; Author(s); Year; Setting "
    "(country/agency); Goals. Key Findings: max 3 bullets, each <14 words. Implications "
    "for Government: max 3 bullets, each <14 words, starting with a directive verb "
    "(Establish/Invest/Train/Adopt/Implement). Use ONLY provided real sources when sources "
    "are present; never invent citations."
)

GENERIC_DOC_SKILL = (
    "\n\nDELIVERABLE REQUIREMENTS (strict): produce the exact deliverable requested. "
    "If the task asks for a Word document, PDF, spreadsheet, or slide deck, produce clean "
    "artifact-ready Markdown that the file tools can convert after you write the content. "
    "Do not say you cannot create files; the tool will create the requested file after you "
    "write the content. Include every requested section, title, heading, table, checklist, "
    "or note. Use only provided real sources when sources are present; "
    "cite them plainly with their URLs inline and never invent references. Do not include "
    "meta-commentary, apologies, copy/paste instructions, designer instructions, code fences, "
    "JSON/YAML wrappers, simulations, or placeholders unless the task explicitly asks for "
    "placeholders. Write the final artifact body only. For spreadsheets, write concrete "
    "Markdown tables. For slide decks, write slide titles, bullets, and speaker notes directly. "
    "Keep the requested length and style."
)


def skill_text(name: str) -> str:
    if name == "research_table":
        return RESEARCH_TABLE_SKILL
    if name == "generic_doc":
        return GENERIC_DOC_SKILL
    raise ValueError(f"unknown skill profile: {name}")


def chat(llm: TransformersLLM, prompt: str) -> str:
    """Render a chat prompt. Gemma 4 accepts enable_thinking; older tokenizers ignore it."""
    try:
        return llm.tok.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    except TypeError:
        return llm.tok.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False,
            add_generation_prompt=True,
        )


def language_lora_targets(llm: TransformersLLM, include_mlp: bool = False) -> list[str] | None:
    """Gemma 4 is multimodal; target only text decoder Linear modules for PEFT.

    Returning None for other model families preserves the existing trainer default.
    """
    if "Gemma4" not in type(llm.model).__name__:
        return None
    suffixes = ["q_proj", "k_proj", "v_proj", "o_proj"]
    if include_mlp:
        suffixes += ["gate_proj", "up_proj", "down_proj"]
    targets = []
    for name, mod in llm.model.named_modules():
        if not name.startswith("model.language_model.layers.") or type(mod).__name__ != "Linear":
            continue
        if any(name.endswith(s) or name.endswith(f"{s}.linear") for s in suffixes):
            targets.append(name)
    return targets


def structural_score(text: str, has_docx: bool, rubric: list[dict[str, Any]], *,
                     has_pdf: bool = False, has_xlsx: bool = False,
                     has_pptx: bool = False, has_png: bool = False) -> dict[str, Any]:
    score = grade_deliverable(
        text,
        has_docx=has_docx,
        has_pdf=has_pdf,
        has_xlsx=has_xlsx,
        has_pptx=has_pptx,
        has_png=has_png,
        rubric=rubric,
    )
    cites = verify_citations(text)
    return {
        "structural_score": score["structural_score"],
        "earned": score["earned"],
        "auto_covered": score["auto_covered"],
        "positive_total": score["positive_total"],
        "coverage": score["coverage"],
        "words": score["words"],
        "citation_verification": cites,
        "needs_human_count": len(score["needs_human"]),
    }


def retrieve_sources(kind: str, query: str, prompt: str, n: int, since_year: int) -> tuple[list[dict], str, str]:
    """Return (sources, formatted_text, actual_kind) for answer-time grounding."""
    actual = kind
    q = query.strip()
    if kind == "auto":
        routed, routed_q = route_query(prompt)
        actual = routed or "web"
        q = q or routed_q
    else:
        q = q or prompt[:240]
    if actual == "none":
        return [], "", actual
    if actual == "academic":
        try:
            sources = academic_search(q, n=n, since_year=since_year)
            return sources, format_sources(sources), actual
        except Exception:
            try:
                sources = web_search(q, n=n)
                return sources, format_web(sources), "web_fallback"
            except Exception:
                return [], "", "academic_unavailable"
    if actual == "web":
        try:
            sources = web_search(q, n=n)
            return sources, format_web(sources), actual
        except Exception:
            return [], "", "web_unavailable"
    raise ValueError(f"unknown source kind: {kind}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--occupation", default=DEFAULT_OCC)
    ap.add_argument("--task-index", type=int, default=0)
    ap.add_argument("--siblings", type=int, default=2)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--max-length", type=int, default=768)
    ap.add_argument("--max-new-tokens", type=int, default=900)
    ap.add_argument("--skill", choices=["research_table", "generic_doc"], default="research_table")
    ap.add_argument("--source-kind", choices=["auto", "academic", "web", "none"], default="academic")
    ap.add_argument("--source-query", default=(
        "artificial intelligence automation government public administration administrative jobs"))
    ap.add_argument("--source-count", type=int, default=5)
    ap.add_argument("--since-year", type=int, default=2020)
    ap.add_argument("--out-prefix", default=DEFAULT_OUT)
    args = ap.parse_args()

    from datasets import load_dataset

    tasks = [
        t for t in load_dataset("openai/gdpval", split="train")
        if t["occupation"] == args.occupation and not t["reference_files"]
    ]
    if len(tasks) < 2:
        raise RuntimeError(f"Need at least 2 text-only tasks for {args.occupation!r}; found {len(tasks)}")
    test = tasks[args.task_index]
    siblings = [t for i, t in enumerate(tasks) if i != args.task_index][:args.siblings]
    rubric = json.loads(test["rubric_json"]) if test["rubric_json"] else []

    out_prefix = Path(args.out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="gdpval_factory_proof_"))
    adapter_dir = out_prefix.with_name(out_prefix.name + "_adapter")
    docx_path = out_prefix.with_suffix(".docx")

    print(f"model: {args.model}", flush=True)
    print(f"occupation: {args.occupation}", flush=True)
    skill = skill_text(args.skill)
    print(f"held-out: {test['task_id']} | sibling train ids: {[s['task_id'] for s in siblings]}", flush=True)
    print(f"skill: {args.skill} | source kind: {args.source_kind}", flush=True)

    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=args.model, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_new_tokens))
    print(f"loaded on {llm.device} in {time.time() - t0:.1f}s", flush=True)

    print("[1/5] BASE: raw model on held-out GDPval task ...", flush=True)
    base = llm.generate(chat(llm, test["prompt"]), max_new_tokens=args.max_new_tokens)

    print("[2/5] LEARN: self-distill structure exemplars from sibling tasks only ...", flush=True)
    examples = []
    for s in siblings:
        ideal = llm.generate(chat(llm, s["prompt"] + skill),
                             max_new_tokens=args.max_new_tokens)
        examples.append({"input": s["prompt"], "ideal_output": ideal})

    print("[3/5] TRAIN: LoRA adapter ...", flush=True)
    targets = language_lora_targets(llm)
    if targets:
        print(f"  text-only LoRA targets: {len(targets)}", flush=True)
    adapter = PeftTrainer(
        epochs=args.epochs,
        lr=args.lr,
        r=args.rank,
        seed=0,
        max_length=args.max_length,
        target_modules=targets,
    ).train(examples, adapter_dir, args.model,
            reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)

    print("[4/5] RETRIEVE: real sources for answer-time grounding ...", flush=True)
    sources, src_text, actual_source_kind = retrieve_sources(
        args.source_kind, args.source_query, test["prompt"], args.source_count, args.since_year)
    for src in sources:
        label = src.get("title") or src.get("url") or str(src)[:70]
        year = f" ({src.get('year')})" if src.get("year") else ""
        print(f"  - {label[:70]}{year}", flush=True)

    print("[5/5] FACTORY: adapter + grounded sources + docx tool on held-out task ...", flush=True)
    llm.set_adapter(adapter)
    factory_prompt = test["prompt"]
    if src_text:
        factory_prompt += "\n\nREAL SOURCES (use and cite these; do not invent sources):\n" + src_text
    factory_prompt += skill
    factory = llm.generate(chat(llm, factory_prompt), max_new_tokens=args.max_new_tokens)
    docx = markdown_to_docx(factory, docx_path)

    base_score = structural_score(base, has_docx=False, rubric=rubric)
    factory_score = structural_score(factory, has_docx=True, rubric=rubric)
    delta = round(factory_score["structural_score"] - base_score["structural_score"], 3)

    record = {
        "model": args.model,
        "occupation": args.occupation,
        "held_out_task_id": test["task_id"],
        "sibling_train_ids": [s["task_id"] for s in siblings],
        "skill_profile": args.skill,
        "source_kind": actual_source_kind,
        "source_query": args.source_query,
        "leakage_policy": {
            "adapter_training_uses_held_out_prompt": False,
            "adapter_training_uses_held_out_rubric": False,
            "adapter_training_source": "sibling GDPval task prompts and model-generated skill-guided outputs",
            "held_out_prompt_used_for": ["baseline generation", "answer-time retrieval", "factory generation", "grading"],
        },
        "adapter_path": adapter,
        "docx_path": docx,
        "sources": sources,
        "prompt": test["prompt"],
        "rubric": rubric,
        "base": {"deliverable": base, "score": base_score},
        "factory": {"deliverable": factory, "score": factory_score},
        "delta_structural": delta,
        "verdict": "factory_stronger" if delta > 0.05 else "not_proven",
    }
    out_json = out_prefix.with_suffix(".json")
    out_md = out_prefix.with_suffix(".md")
    out_json.write_text(json.dumps(record, indent=2))
    out_md.write_text("\n".join([
        "# GDPval Learning Factory Proof",
        "",
        f"Model: `{args.model}`",
        f"Occupation: `{args.occupation}`",
        f"Held-out task: `{test['task_id']}`",
        f"Sibling training tasks: `{', '.join(record['sibling_train_ids'])}`",
        f"Skill profile: `{args.skill}`",
        f"Source kind: `{actual_source_kind}`",
        f"Source query: `{args.source_query}`",
        "",
        "## Result",
        "",
        f"- Base structural score: `{base_score['structural_score']}`",
        f"- Factory structural score: `{factory_score['structural_score']}`",
        f"- Delta: `{delta:+.3f}`",
        f"- Verdict: `{record['verdict']}`",
        f"- Factory docx: `{docx}`",
        "",
        "## Leakage Policy",
        "",
        "- Adapter training did not use the held-out prompt.",
        "- Adapter training did not use the held-out rubric.",
        "- Adapter training used sibling GDPval tasks only.",
        "- Held-out prompt was used only for baseline generation, answer-time retrieval, factory generation, and grading.",
        "",
        "## Prompt",
        "",
        test["prompt"],
        "",
        "## Base Deliverable",
        "",
        base,
        "",
        "## Factory Deliverable",
        "",
        factory,
        "",
        "## Real Sources",
        "",
        src_text,
        "",
        "## Rubric",
        "",
        "\n".join(f"- (w={c.get('score')}) {c.get('criterion', '').strip()}" for c in rubric),
    ]))

    print("\nRESULT", flush=True)
    print(f"  base structural score:    {base_score['structural_score']}", flush=True)
    print(f"  factory structural score: {factory_score['structural_score']}", flush=True)
    print(f"  delta:                    {delta:+.3f}", flush=True)
    print(f"  verdict:                  {record['verdict']}", flush=True)
    print(f"  wrote:                    {out_json}", flush=True)
    print(f"  report:                   {out_md}", flush=True)
    print(f"  docx:                     {docx}", flush=True)


if __name__ == "__main__":
    main()
