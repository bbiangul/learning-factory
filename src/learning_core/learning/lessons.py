"""Lesson extractor (PRD §6.3): mine episodes into candidate Lessons. Triggered on failed
episodes (and optionally a batch pass over recent ones). Output is always 'draft' — only the
validator promotes it (PRD §11). Stub heuristic; the real extractor uses the LLM."""
from __future__ import annotations

from typing import Optional


def extract_lessons_from_episodes(db, *, since_id: int = 0, llm=None,
                                  max_episodes: int = 50) -> list[int]:
    """Turn failed/low-score episodes into draft Lessons (each with an applicability hint)."""
    rows = db.conn.execute(
        "SELECT id, task, user_request, result, success_score FROM episode "
        "WHERE id > ? AND (success_score IS NULL OR success_score < 1.0) "
        "ORDER BY id LIMIT ?",
        (since_id, max_episodes)).fetchall()
    created: list[int] = []
    for r in rows:
        situation = r["user_request"] or r["task"] or ""
        if not situation:
            continue
        correction = _propose_correction(situation, r["result"], llm)
        cur = db.conn.execute(
            "INSERT INTO lesson(situation, mistake, correction, evidence, should_apply_when, "
            "confidence, status) VALUES (?,?,?,?,?, 0.4, 'draft')",
            (situation, "answer was unsupported / low-confidence", correction,
             f"episode:{r['id']}", situation))
        created.append(int(cur.lastrowid))
    db.conn.commit()
    return created


def _propose_correction(situation: str, result: Optional[str], llm) -> str:
    if llm is not None:
        prompt = (f"A prior answer to '{situation}' was weak. In one sentence, state the "
                  f"corrective rule to apply next time.\nWeak answer: {result}\nRule:")
        try:
            return llm.generate(prompt).strip()[:300]
        except Exception:
            pass
    return f"For tasks like '{situation[:80]}', ground the answer in retrieved sources before answering."
