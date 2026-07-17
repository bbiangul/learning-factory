"""GDPval campaign — run the learned system across many tasks/occupations for breadth, and
record structured data for the paper. Produces baseline + learned deliverables, a structural
pre-screen, and a grading sheet; Claude then manually grades and appends to the campaign log.

Usage: PYTHONPATH=src .venv/bin/python scripts/gdpval_campaign.py --occ-start 1 --k 4
Writes /tmp/gdpval_campaign_<i>.md (for grading) + appends rows to docs/gdpval_data.jsonl."""
import argparse
import json
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.documents import (extract_steps, flowchart_png,  # noqa: E402
                                              markdown_to_docx, markdown_to_pdf,
                                              markdown_to_pptx, markdown_table_to_xlsx,
                                              table_image_png)
from learning_core.learning.data import gather_market_data  # noqa: E402
from learning_core.learning.gdpval import grade_deliverable  # noqa: E402
from learning_core.learning.web import (gather_grounding, verify_citations,  # noqa: E402
                                        verify_claims, verify_products)


def _or_judge(prompt):
    """Optional OpenRouter entailment judge for claim-level checking (set LC_OR_KEY). GPU-free."""
    import json as _json
    import urllib.request
    key = os.environ["LC_OR_KEY"]
    body = _json.dumps({"model": os.environ.get("LC_OR_MODEL", "google/gemma-3-12b-it"),
                        "temperature": 0, "max_tokens": 5,
                        "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    return _json.loads(urllib.request.urlopen(req, timeout=90).read())["choices"][0]["message"]["content"]
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
DATA = Path("docs/gdpval_data.jsonl")

SKILL = ("\n\nFORMAT (strict): produce the FULL deliverable content directly — never refuse, "
         "hedge, or say you cannot create a file/PDF/image; write the actual content. Use clear "
         "bold section headings for EVERY requested section. Use concise point form (max 3 bullets "
         "per item, <16 words each). Be concise enough to fit one page. Use directive verbs in any "
         "recommendation. If a tabular summary is requested, output a markdown table. Use ONLY "
         "real, verifiable facts/sources — never invent a citation.")

RESEARCHY = ("article", "research", "studies", "study", "literature", "sources", "academic", "scan")


def chat(llm, prompt):
    return llm.tok.apply_chat_template([{"role": "user", "content": prompt}],
                                       tokenize=False, add_generation_prompt=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--occ-start", type=int, default=1)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--skip-baseline", action="store_true", help="only generate learned (faster, for win-rate)")
    args = ap.parse_args()

    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    occs = sorted({t["occupation"] for t in ds})[args.occ_start: args.occ_start + args.k]
    tasks = []
    for o in occs:
        for t in ds:
            if t["occupation"] == o and not t["reference_files"]:
                tasks.append(t)
                break
    print(f"campaign over {len(tasks)} occupations: {[t['occupation'][:20] for t in tasks]}", flush=True)

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=850))
    print(f"loaded on {llm.device}\n", flush=True)

    for t in tasks:
        g = gather_grounding(t["prompt"], n=5)               # ROUTED: academic vs web vs none
        pl = t["prompt"].lower()
        print(f"[{t['occupation'][:30]}] grounding={g['kind']} ({len(g['sources'])} src) ...", flush=True)
        baseline = "" if args.skip_baseline else llm.generate(chat(llm, t["prompt"]), max_new_tokens=850)

        md = gather_market_data(t["prompt"])              # live financial data when relevant
        extra = SKILL
        ground_text = ((g["text"] + "\n") if g["text"] else "") + (md["text"] if md["text"] else "")
        if ground_text.strip():
            extra = f"\n\nGROUNDING (use these real facts, do not invent):\n" + ground_text + SKILL
        learned = llm.generate(chat(llm, t["prompt"] + extra), max_new_tokens=850)

        # produce the artifacts the task asks for (PDF / spreadsheet / table-image)
        tmp = Path(tempfile.mkdtemp())
        artifacts = ["docx"]
        markdown_to_docx(learned, tmp / "deliverable.docx")
        if "pdf" in pl:
            markdown_to_pdf(learned, tmp / "deliverable.pdf"); artifacts.append("pdf")
        if any(w in pl for w in ("spreadsheet", "excel", "cost breakdown", ".xlsx")):
            try:
                markdown_table_to_xlsx(learned, tmp / "analysis.xlsx"); artifacts.append("xlsx")
                table_image_png(learned, tmp / "analysis.png"); artifacts.append("table.png")
            except Exception:
                pass
        if any(w in pl for w in ("powerpoint", "slide", "presentation", "deck", ".pptx")):
            try:
                markdown_to_pptx(learned, tmp / "deck.pptx"); artifacts.append("pptx")
            except Exception:
                pass
        if any(w in pl for w in ("process map", "workflow", "flow chart", "flowchart",
                                 "diagram", "signal flow", "wiring", "swimlane")):
            steps = extract_steps(learned)
            if steps:
                flowchart_png(steps, tmp / "diagram.png"); artifacts.append("diagram.png")

        rubric = json.loads(t["rubric_json"]) if t["rubric_json"] else []
        pre = grade_deliverable(learned, has_docx=True, rubric=rubric)
        # fact-check the deliverable (closes the judge's blind spot for fabricated content):
        # cited academic titles vs Crossref, and named product SKUs vs the live web.
        try:
            cite = verify_citations(learned)
        except Exception:
            cite = {"checked": 0, "fraction_real": None}
        try:
            prod = verify_products(learned)
        except Exception:
            prod = {"checked": 0, "fraction_real": None}
        # claim-level entailment (#13): does each cited source actually SUPPORT the claim? Needs a
        # judge — uses OpenRouter if LC_OR_KEY is set (GPU-free), else skipped.
        claims = {"checked": 0, "fraction_supported": None}
        if os.environ.get("LC_OR_KEY"):
            try:
                claims = verify_claims(learned, _or_judge)
            except Exception:
                pass
        rec = {"task_id": t["task_id"], "occupation": t["occupation"], "model": MODEL,
               "grounding": g["kind"], "n_sources": len(g["sources"]), "artifacts": artifacts,
               "prescreen_structural": pre["structural_score"], "prescreen_coverage": pre["coverage"],
               "words": pre["words"], "cite_checked": cite["checked"], "cite_real": cite["fraction_real"],
               "prod_checked": prod["checked"], "prod_real": prod["fraction_real"],
               "claims_checked": claims["checked"], "claims_supported": claims["fraction_supported"],
               "manual_learned": None}
        with DATA.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        if prod["checked"]:
            flagged = [r["product"] for r in prod["results"] if not r["verified"]]
            if flagged:
                print(f"  [fact-check] FABRICATED SKUs flagged: {flagged}", flush=True)

        gm = [f"# Campaign — {t['occupation']} ({t['task_id']})",
              f"grounding={g['kind']} sources={len(g['sources'])} artifacts={artifacts} "
              f"prescreen={pre['structural_score']} words={pre['words']}",
              f"fact-check: citations {cite['cite_real'] if 'cite_real' in cite else cite['fraction_real']} "
              f"({cite['checked']} checked) | products {prod['fraction_real']} ({prod['checked']} checked)",
              f"\n## Prompt\n{t['prompt']}",
              (f"\n## Grounding ({g['kind']})\n{g['text'][:1500]}" if g["text"] else ""),
              "\n---\n## BASELINE\n" + baseline,
              f"\n---\n## LEARNED (skill+{g['kind'] or 'no'}-ground+{'+'.join(artifacts)})\n" + learned,
              f"\n---\n## Rubric ({len(rubric)} criteria)\n" +
              "\n".join(f"- (w={c.get('score')}) {c.get('criterion','').strip()}" for c in rubric)]
        Path(f"/tmp/campaign_{t['task_id'][:8]}.md").write_text("\n".join(gm))
        print(f"  done → campaign_{t['task_id'][:8]}.md (artifacts {artifacts})", flush=True)

    print("\ncampaign batch done — deliverables ready for manual grading.")


if __name__ == "__main__":
    main()
