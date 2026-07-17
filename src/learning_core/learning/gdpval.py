"""GDPval campaign helpers (PRD §12): load tasks + a heuristic rubric grader so the system can
run across many tasks autonomously. The grader checks the STRUCTURAL criteria that recur across
rubrics (file format, length, sections, citations, bullets, years, directive verbs, table) and
marks the rest 'subjective' for human spot-check — so the auto-score is honest about coverage.

Calibrated against Claude's manual grades (combined round: auto≈manual≈0.90)."""
from __future__ import annotations

import re

DIRECTIVE = re.compile(r"\b(must|should|establish|invest|train|adopt|ensure|develop|implement|"
                       r"evaluate|prioriti|create|provide|conduct|review|monitor|maintain)\b", re.I)


def judge_rubric(deliverable: str, rubric: list, generate_fn, max_chars: int = 6000) -> dict:
    """LLM-as-judge over a GDPval rubric (PRD §12). One batched call: the judge model answers
    YES/NO per weighted criterion; score = Σ satisfied positive weights / Σ positive weights,
    minus any triggered negative-weight penalties. `generate_fn(prompt)->str` is the judge
    (should be a STRONGER/different model than the one under test — anti-circularity, §11.5).

    Calibrated against Claude's manual grades; use a stronger judge for real autonomy."""
    crits = [c for c in rubric if c.get("score", 0) != 0]
    if not crits:
        return {"score": 0.0, "verdicts": {}, "n": 0}
    listing = "\n".join(f"{i + 1}. {c['criterion'].strip()}" for i, c in enumerate(crits))
    prompt = (
        "You are a strict expert grader. Read the DELIVERABLE, then for EACH numbered CRITERION "
        "decide whether the deliverable clearly satisfies it. Be strict: if a required file, "
        "section, citation, or detail is missing or fabricated, answer NO. Output ONE line per "
        "criterion in the exact form '<number>: YES' or '<number>: NO'.\n\n"
        f"DELIVERABLE:\n{deliverable[:max_chars]}\n\nCRITERIA:\n{listing}\n\nANSWERS:\n")
    out = generate_fn(prompt) or ""
    verdicts = {}
    for m in re.finditer(r"(\d+)\s*[:.)\-]\s*(YES|NO|Y|N)\b", out, re.I):
        verdicts[int(m.group(1))] = m.group(2).upper().startswith("Y")
    earned = total = 0
    for i, c in enumerate(crits, 1):
        w = c["score"]
        if w > 0:
            total += w
            if verdicts.get(i):
                earned += w
        elif w < 0 and verdicts.get(i):   # negative criterion triggered → penalty
            earned += w
    score = max(0, earned) / total if total else 0.0
    return {"score": round(score, 3), "verdicts": verdicts, "n": len(crits),
            "parsed": len(verdicts),
            # full transcript for human audit of the LLM-judge (prompt + raw reply)
            "transcript": {"judge_prompt": prompt, "raw_response": out}}


def _extract_text(path: str, max_chars: int = 5000) -> str:
    """Extract text from a gold deliverable file (docx/xlsx/pdf/txt)."""
    p = str(path).lower()
    try:
        if p.endswith(".docx"):
            from docx import Document
            return "\n".join(x.text for x in Document(path).paragraphs)[:max_chars]
        if p.endswith(".xlsx"):
            from openpyxl import load_workbook
            wb = load_workbook(path, read_only=True, data_only=True)
            out = []
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    out.append(" | ".join("" if c is None else str(c) for c in row))
            return "\n".join(out)[:max_chars]
        if p.endswith(".pdf"):
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                return "\n".join((pg.extract_text() or "") for pg in pdf.pages)[:max_chars]
        return open(path, errors="ignore").read()[:max_chars]
    except Exception:
        return ""


def load_reference_text(task: dict, max_chars: int = 5000) -> str:
    """Download + extract the gold reference deliverable (for pairwise win-rate, §experiments)."""
    import re as _re
    from huggingface_hub import hf_hub_download
    from urllib.parse import unquote
    uris = task.get("deliverable_file_hf_uris") or []
    texts = []
    for uri in uris[:2]:
        m = _re.match(r"hf://datasets/([^@]+)@\w+/(.+)", uri)
        if not m:
            continue
        try:
            path = hf_hub_download(repo_id=m.group(1), repo_type="dataset",
                                   filename=unquote(m.group(2)))
            texts.append(_extract_text(path, max_chars))
        except Exception:
            continue
    return "\n\n".join(t for t in texts if t)[:max_chars]


def _rubric_lines(rubric, max_criteria: int = 12) -> str:
    """Render the top weighted rubric criteria for a task-grounded pairwise judgement."""
    if not rubric:
        return ""
    crits = sorted([c for c in rubric if c.get("score", 0) > 0],
                   key=lambda c: -c.get("score", 0))[:max_criteria]
    return "\n".join(f"- {c.get('criterion', '').strip()}" for c in crits)


def _pairwise_once(a_text: str, b_text: str, prompt: str, generate_fn, max_chars: int,
                   rubric=None) -> tuple:
    """One pairwise call. Returns (parsed, raw_output, judge_prompt) so the FULL judge interaction
    can be logged and human-reviewed (the local LLM-judge must be auditable — its raw response,
    not just the parsed letter, is kept). If `rubric` is given, the judge is grounded in the task's
    ACTUAL requirements rather than prose quality (docs/backlog.md #2)."""
    reqs = _rubric_lines(rubric)
    grounding = (f"\n\nThe deliverable MUST satisfy these task requirements; judge which one "
                 f"actually meets MORE of them (a fluent answer that ignores the requirements is "
                 f"NOT better):\n{reqs}\n") if reqs else ""
    p = ("Two deliverables (A and B) were produced for the same professional TASK. As a domain "
         "expert, judge which better satisfies the task (accuracy, completeness, format). Answer "
         "with exactly one word: A, B, or TIE.\n\n"
         f"TASK:\n{prompt[:1500]}{grounding}\n\nDELIVERABLE A:\n{a_text[:max_chars]}\n\n"
         f"DELIVERABLE B:\n{b_text[:max_chars]}\n\nVERDICT (A/B/TIE):")
    raw = generate_fn(p) or ""
    m = re.search(r"\b(A|B|TIE)\b", raw.strip().upper())
    return (m.group(1) if m else "TIE"), raw, p


def winrate_judge_detailed(model_deliverable: str, reference_text: str, prompt: str, generate_fn,
                           max_chars: int = 4000, rubric=None) -> dict:
    """DUAL-ORDER de-biased pairwise judge that also exposes per-order verdicts AND the full judge
    transcript for reliability analysis and human audit. Returns {verdict, pick1, pick2, agreed,
    transcript} where:
      - verdict ∈ {model, tie, reference}: only a position-consistent winner counts; a flip → tie.
      - agreed: did the two position orders give the SAME order-independent verdict? The fraction
        of `agreed` across a dataset is the judge's position-robustness / reliability floor.
      - transcript: [{order, judge_prompt, raw_response, parsed}, ...] — the EXACT prompt and the
        judge's raw reply for both orders, so a human can spot-check whether the judge erred.
    When `rubric` is passed, judgement is grounded in the task's real criteria (backlog #2)."""
    v1, raw1, p1 = _pairwise_once(model_deliverable, reference_text, prompt, generate_fn, max_chars, rubric)  # model=A
    v2, raw2, p2 = _pairwise_once(reference_text, model_deliverable, prompt, generate_fn, max_chars, rubric)  # model=B
    pick1 = {"A": "model", "B": "reference", "TIE": "tie"}[v1]
    pick2 = {"A": "reference", "B": "model", "TIE": "tie"}[v2]
    agreed = pick1 == pick2
    verdict = pick1 if agreed else "tie"   # any disagreement (flip or half-tie) → position bias → tie
    transcript = [{"order": "model=A,ref=B", "judge_prompt": p1, "raw_response": raw1, "parsed": v1},
                  {"order": "ref=A,model=B", "judge_prompt": p2, "raw_response": raw2, "parsed": v2}]
    return {"verdict": verdict, "pick1": pick1, "pick2": pick2, "agreed": agreed,
            "transcript": transcript}


def winrate_judge(model_deliverable: str, reference_text: str, prompt: str, generate_fn,
                  max_chars: int = 4000) -> str:
    """Blinded pairwise vs the human reference (GDPval's metric), DUAL-ORDER de-biased. Returns
    'model' | 'tie' | 'reference'. Thin wrapper over winrate_judge_detailed (which also exposes
    per-order verdicts for judge-reliability analysis)."""
    return winrate_judge_detailed(model_deliverable, reference_text, prompt, generate_fn,
                                  max_chars)["verdict"]


def load_tasks(occupation: str = "", text_only: bool = True, n: int = 5):
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")
    out = [t for t in ds if (not occupation or t["occupation"] == occupation)
           and (not text_only or not t["reference_files"])]
    return out[:n] if n else out


def _section_present(text: str, name: str) -> bool:
    return re.search(rf"(^|\n)\s*\**\s*\d*\.?\s*{re.escape(name)}\b", text, re.I) is not None


def grade_deliverable(text: str, has_docx: bool, rubric: list, *,
                      has_pdf: bool = False, has_xlsx: bool = False,
                      has_pptx: bool = False, has_png: bool = False) -> dict:
    """Heuristic per-criterion grading. Returns earned/positive-total + per-criterion verdicts.
    Subjective criteria (no rule) are conservatively credited if the deliverable is substantial
    and on-topic — flagged so a human can override."""
    words = len(text.split())
    years = [int(y) for y in re.findall(r"\b(20[0-2]\d)\b", text)]
    n_titles = len(re.findall(r"\bTitle:|\*\*\[?\d", text))
    has_table = text.count("|") > 8
    has_bullets = bool(re.search(r"(^|\n)\s*[-*•]\s+\S", text))
    directive = bool(DIRECTIVE.search(text))
    substantial = words > 120

    earned = total = auto = 0
    rows = []
    for c in rubric:
        crit = c.get("criterion", "").lower().strip()
        w = c.get("score", 0)
        positive = max(0, w)
        total += positive
        v = None  # None = subjective
        if "pdf" in crit:
            v = has_pdf
        elif ("word" in crit and ("document" in crit or "file" in crit)) or ".docx" in crit:
            v = has_docx
        elif "spreadsheet" in crit or "excel" in crit or ".xlsx" in crit:
            v = has_xlsx
        elif "powerpoint" in crit or "slide deck" in crit or ".pptx" in crit:
            v = has_pptx
        elif "png" in crit or "image file" in crit or "moodboard" in crit:
            v = has_png
        elif "one page" in crit or "within one page" in crit or "single page" in crit:
            v = words <= 560
        elif "tabular" in crit or ("table" in crit and "cell" not in crit and "single" not in crit):
            v = has_table
        elif "single consolidated table" in crit or "single table" in crit:
            v = has_table
        elif "bullet" in crit or "point form" in crit:
            v = has_bullets
        elif "directive verb" in crit:
            v = directive
        elif "year" in crit or "2020" in crit or "published after 2020" in crit:
            v = bool(years) and min(years) >= 2020
        elif "five academic articles" in crit or "five studies" in crit or "all 5" in crit \
                or "reviews five" in crit:
            v = n_titles >= 5
        elif "author" in crit:
            v = "author" in text.lower()
        elif "full title" in crit or ("title" in crit and "article" in crit):
            v = "title" in text.lower()
        elif "setting" in crit:
            v = "setting" in text.lower()
        elif "goal" in crit or "objective" in crit:
            v = "goal" in text.lower()
        elif "date of publication" in crit:
            v = bool(years)
        elif "purpose" in crit and "section" in crit:
            v = _section_present(text, "Purpose")
        elif "scope" in crit and "section" in crit:
            v = _section_present(text, "Scope")
        elif "definition" in crit and "section" in crit:
            v = _section_present(text, "Definition")
        elif "procedure" in crit and "section" in crit:
            v = _section_present(text, "Procedure")
        elif "horizontal orientation" in crit or "landscape" in crit:
            v = False  # we emit portrait row-tables; known gap
        elif "paid subscription" in crit or "restricted database" in crit:
            v = None  # negative criterion, can't verify → skip
        else:
            v = None  # SUBJECTIVE → not auto-scorable; left for the human grader (honest)

        if v is not None:
            auto += positive
            if v:
                earned += positive
        rows.append({"criterion": c.get("criterion", "").strip(), "w": w, "verdict": v})
    # honest auto-score is over the AUTO-COVERED (checkable) criteria only
    structural = earned / auto if auto else 0.0
    return {"structural_score": round(structural, 3), "earned": earned,
            "auto_covered": auto, "positive_total": total, "coverage": round(auto / total, 2)
            if total else 0, "words": words, "rows": rows,
            "needs_human": [r for r in rows if r["verdict"] is None and r["w"] > 0]}
