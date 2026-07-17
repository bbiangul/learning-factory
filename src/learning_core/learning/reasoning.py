"""Reasoning strategies — system-level capabilities that compose the existing lanes.

Two ways to spend more *inference* (no training) to close the gap to a stronger model:
  * best_of_n  (H2, inference-time compute): sample N whole-system answers, the model SELF-SELECTS
    the best. More samples + a verifier = higher quality, bounded by the model's own judgement.
  * agentic_solve (H3, decomposition + reflexion): decompose → ground each sub-question via the
    system's RAG/web lane (the tools) → draft (skill lane) → self-critique (skill checklist +
    optional verifier) → revise.

These take the system's own primitives (answer_fn = whole-system RAG+skill answer; ground_fn =
RAG/web lane; verify_fn = the verifier/fact-checker; llm = the model). CRITICAL: the selector and
critic are ALWAYS the system's OWN model — never a stronger one — so any measured gain is the
system's, not a borrowed capability. Pure composition → unit-testable with StubLLM.
"""
from __future__ import annotations

import re
from typing import Callable, Optional

AnswerFn = Callable[..., str]       # (prompt, **kw) -> str  (whole-system answer: RAG + skill + llm)
GroundFn = Callable[[str], str]     # (query) -> grounding text  (the RAG/web lane / tools)
VerifyFn = Callable[[str], str]     # (answer) -> verifier signal  (SourceValidator / fact-checker)


def _strip_bullet(line: str) -> str:
    return re.sub(r"^[\-\*•\d\.\)\s]+", "", line).strip()


def best_of_n(llm, answer_fn: AnswerFn, task: str, *, n: int = 5, temperature: float = 0.9) -> dict:
    """H2. Sample n whole-system answers, then the model picks the single best (self-verify)."""
    cands = [answer_fn(task, temperature=temperature) for _ in range(n)]
    cands = [c for c in cands if c and c.strip()] or cands
    if len(cands) == 1:
        return {"answer": cands[0], "candidates": cands, "selected": 0}
    listing = "\n\n".join(f"=== CANDIDATE {i + 1} ===\n{c[:2500]}" for i, c in enumerate(cands))
    sel = llm.generate(
        "You are a strict senior reviewer. Below are candidate deliverables for the SAME task. "
        "Pick the SINGLE best: most correct and complete, soundest reasoning, no fabricated "
        "authority. Reply with ONLY the candidate number.\n\n"
        f"TASK:\n{task[:1000]}\n\n{listing}\n\nBEST CANDIDATE NUMBER:", max_new_tokens=8)
    m = re.search(r"\d+", sel or "")
    idx = (int(m.group()) - 1) if m else 0
    idx = idx if 0 <= idx < len(cands) else 0
    return {"answer": cands[idx], "candidates": cands, "selected": idx}


def agentic_solve(llm, task: str, *, skill: str = "", ground_fn: Optional[GroundFn] = None,
                  verify_fn: Optional[VerifyFn] = None, max_subqs: int = 6,
                  gen_tokens: int = 900, temperature: float = 0.3) -> dict:
    """H3. Decompose → ground (RAG/web lane) → draft (skill) → self-critique → revise."""
    # 1) decompose into the issues an expert must cover
    plan = llm.generate(
        f"Break this professional task into the key sub-questions / issues an expert MUST address "
        f"(at most {max_subqs}). List them tersely, one per line.\n\nTASK:\n{task}",
        max_new_tokens=300, temperature=temperature)
    subqs = [_strip_bullet(ln) for ln in plan.splitlines() if ln.strip()]
    subqs = [s for s in subqs if len(s) > 3][:max_subqs] or [task[:200]]

    # 2) ground each sub-question via the system's RAG/web lane (the tools)
    grounding = ""
    if ground_fn:
        pieces = []
        for sq in subqs:
            try:
                g = ground_fn(sq)
            except Exception:
                g = ""
            if g:
                pieces.append(f"[{sq}]\n{g[:600]}")
        grounding = "\n\n".join(pieces)
    gtxt = f"\n\nGROUNDING (retrieved):\n{grounding}" if grounding else ""

    # 3) draft with the skill lane + plan + grounding
    draft = llm.generate(
        f"{skill}\n\n---\n\nTASK:\n{task}\n\nKEY ISSUES TO COVER:\n"
        + "\n".join(f"- {s}" for s in subqs) + gtxt + "\n\nProduce the deliverable.",
        max_new_tokens=gen_tokens, temperature=temperature)

    # 4) self-critique against the skill checklist (+ optional verifier signal)
    vsig = ""
    if verify_fn:
        try:
            vsig = f"\n\nVERIFIER SIGNAL:\n{verify_fn(draft)}"
        except Exception:
            vsig = ""
    critique = llm.generate(
        "You are a strict senior reviewer. Against the CHECKLIST and the TASK, list the draft's "
        "specific deficiencies: missed issues, weak or unsupported reasoning, fabricated or vague "
        f"authority, missing required elements. Be concrete.{vsig}\n\nCHECKLIST:\n{skill}\n\n"
        f"TASK:\n{task[:1000]}\n\nDRAFT:\n{draft[:3500]}\n\nDEFICIENCIES:",
        max_new_tokens=400, temperature=temperature)

    # 5) revise into the final deliverable
    final = llm.generate(
        f"{skill}\n\n---\n\nTASK:\n{task}{gtxt}\n\nYour earlier draft had these deficiencies:\n"
        f"{critique}\n\nProduce the REVISED final deliverable that fixes them.",
        max_new_tokens=gen_tokens, temperature=temperature)

    return {"answer": final, "plan": subqs, "draft": draft, "critique": critique,
            "grounding_used": bool(grounding)}
