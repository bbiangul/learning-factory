"""Content router — the linchpin of the automatic learning system (docs/automation_design.md).

Given a piece of domain content, decide WHICH LANE it belongs to (this is our science automated:
right content → right place):

  rag          : factual / look-up-able info (facts, definitions, data, citations, reference docs)
  agentic_rag  : live / time-sensitive info (prices, current events, "latest", dated figures)
  skill        : procedure / policy / how-to (numbered steps, checklists, rules to follow)
  weights      : the domain's WAY-OF-WORKING — exemplar deliverables, structure/format conventions,
                 reasoning patterns, register/terminology ("how an expert produces this deliverable").
                 This is the tacit, non-retrievable content that belongs in the model's weights.

Heuristics first (cheap, transparent); an optional LLM classifier (`generate_fn`) breaks ties or
handles ambiguous content. Returns {lane, confidence, reason, scores}.
"""
import re

LANES = ("rag", "agentic_rag", "skill", "weights")

_LIVE = re.compile(r"\b(today|currently|latest|as of|year[- ]to[- ]date|q[1-4]\s?20\d\d|"
                   r"\$\d[\d,]*\.?\d*|\d+(\.\d+)?\s?%|stock price|exchange rate|breaking)\b", re.I)
_PROC = re.compile(r"(^|\n)\s*(step\s*\d|[1-9]\.|[-*]\s|first,|then,|next,|finally,)", re.I)
_PROC_WORDS = re.compile(r"\b(procedure|policy|checklist|how to|step[- ]by[- ]step|workflow|"
                         r"guideline|protocol|must|shall|required to)\b", re.I)
# domain way-of-working: a full deliverable, or guidance about FORM rather than fact
_WEIGHTS = re.compile(r"\b(memorandum|agreement|whereas|hereby|soap note|executive summary|"
                      r"dear |sincerely|deliverable|in the matter of|re:|to:\s*\w|"
                      r"tone|register|style|structure|format|how (we|to) (write|draft|present)|"
                      r"conventions?|template|exemplar)\b", re.I)
_FACT = re.compile(r"\b(is defined as|refers to|means that|according to|et al\.|doi|"
                   r"\(20\d\d\)|section \d|§\s?\d|c\.f\.r|statute|regulation|table \d|figure \d)\b", re.I)


def _heuristic_scores(text: str) -> dict:
    t = text.strip()
    long = len(t.split()) > 120                      # a long structured doc looks like a deliverable
    return {
        "agentic_rag": 2.0 * len(_LIVE.findall(t)),
        "skill": 1.5 * len(_PROC.findall(t)) + 2.0 * len(_PROC_WORDS.findall(t)),
        "weights": 2.0 * len(_WEIGHTS.findall(t)) + (1.5 if long else 0),
        "rag": 1.5 * len(_FACT.findall(t)) + (1.0 if not long else 0),
    }


_LLM_PROMPT = (
    "Classify the CONTENT into exactly one lane for a learning system:\n"
    "- FACTS: look-up-able facts/definitions/data/citations (belongs in a retrieval store)\n"
    "- LIVE: time-sensitive/current info like prices or recent events (belongs in live retrieval)\n"
    "- PROCEDURE: how-to steps, policies, checklists to follow (belongs in a skill file)\n"
    "- STYLE: the domain's way-of-working — an exemplar deliverable, or its structure/reasoning/"
    "register/format conventions (belongs in the model's weights)\n"
    "Answer with ONE word: FACTS, LIVE, PROCEDURE, or STYLE.\n\nCONTENT:\n{content}\n\nLANE:")
_LLM_MAP = {"FACTS": "rag", "LIVE": "agentic_rag", "PROCEDURE": "skill", "STYLE": "weights"}


def route_content(text: str, generate_fn=None, llm_threshold: float = 1.5) -> dict:
    """Route one piece of content to its lane. Uses heuristics; consults `generate_fn` (an LLM) when
    the heuristic signal is weak/ambiguous or when no clear winner emerges."""
    scores = _heuristic_scores(text)
    top = max(scores, key=scores.get)
    top_score = scores[top]
    runner = sorted(scores.values(), reverse=True)[1] if len(scores) > 1 else 0
    decisive = top_score >= llm_threshold and (top_score - runner) >= 1.0

    if decisive or generate_fn is None:
        lane = top if top_score > 0 else "rag"       # default unknown → rag (safe: retrievable)
        return {"lane": lane, "confidence": "high" if decisive else "low",
                "reason": f"heuristic (scores={ {k: round(v,1) for k,v in scores.items()} })",
                "scores": scores}

    # ambiguous → ask the LLM classifier
    out = (generate_fn(_LLM_PROMPT.format(content=text[:1500])) or "").strip().upper()
    m = re.search(r"\b(FACTS|LIVE|PROCEDURE|STYLE)\b", out)
    lane = _LLM_MAP.get(m.group(1), top if top_score > 0 else "rag") if m else (top if top_score > 0 else "rag")
    # v297 Weber: never echo raw model output in a user-visible reason — the 4B
    # once emitted "FARTS" for FACTS and it surfaced in the teach response.
    label = m.group(1) if m else "unrecognized"
    return {"lane": lane, "confidence": "llm", "reason": f"llm-classified ({label}); "
            f"heuristic top={top}", "scores": scores}
