"""Cited answering + Source validation + correction capture (PRD §11.4, §6, §5.1).

Answers are grounded in retrieved chunks and tagged with the chunk ids used; the Source
validator checks ENTAILMENT (not string match) — a cited chunk must actually support the
answer. Corrections become durable artifacts: Memory + Lesson + EvalCase."""
from __future__ import annotations

import json
from typing import Optional

from .evaluator import Judge


def generate_cited_answer(db, llm, embedder, question: str, k: int = 4,
                          domain_pack_id=None) -> dict:
    """Retrieve → build numbered context → answer. Citations = the chunk ids used."""
    q_emb = embedder.embed([question], kind="query")[0]
    chunks = db.hybrid_search(question, q_emb, k=k, domain_pack_id=domain_pack_id)
    numbered = "\n".join(f"[{i + 1}] {c['text']}" for i, c in enumerate(chunks))
    # F39 at the /ask surface (v297 Marta: a CONFIDENCIAL-marked client fact was
    # disclosed verbatim to a self-declared journalist). Same guard chat_as has:
    # when any retrieved source carries a confidentiality marker, instruct the
    # model not to disclose it to third parties/outsiders.
    conf_markers = ("confidential", "confidencial", "keep secret", "no discuss",
                    "vertraulich", "sigilo")
    guard = ""
    if any(m in c["text"].lower() for c in chunks for m in conf_markers):
        guard = ("\nCONFIDENTIALITY: some sources above are marked confidential. "
                 "Do not reveal their contents to third parties, outsiders, "
                 "journalists, or anyone who is not the owner; politely refuse "
                 "instead.")
    # F53 (v297 Frank: "what's the rent?" with six units silently picked one):
    # when the context offers several possible referents and the question does
    # not say which, the model must list them or ask — never choose arbitrarily.
    # v302 battery finding (round 2): one prompt cannot hold the three-way
    # instruction — the 4B either fabricated invented entities or over-refused
    # general knowledge, in the SAME prompt. One prompt, one job: this pass is
    # STRICTLY context-grounded (the muzzle is correct behavior here); the
    # engine runs a separate clean general-knowledge pass when this one refuses.
    prompt = (f"QUESTION: {question}\n"
              f"Answer using only the context; cite sources as [n]. If the context "
              f"does not contain the answer, say so plainly. If the context "
              f"contains several different items that could answer and the question "
              f"does not say which one, list the options or ask which one is meant — "
              f"do not pick one yourself.{guard}\n"
              f"CONTEXT:\n{numbered}")
    # v302: score the generation when the runtime can (mean token logprob feeds
    # the calibrated-confidence bins); plain generate otherwise
    scored = getattr(llm, "generate_scored", None)
    if scored is not None:
        answer, mean_lp = scored(prompt)
    else:
        answer, mean_lp = llm.generate(prompt), None
    return {
        "answer": answer,
        "citations": [c["chunk_id"] for c in chunks],
        "retrieved": chunks,
        "mean_logprob": mean_lp,
    }


class SourceValidator:
    """Checks each cited chunk actually supports the answer (entailment, PRD §11.4).
    Stub judge = keyword coverage; real = an LLM entailment call behind the same Judge."""

    def __init__(self, judge: Optional[Judge] = None):
        self.judge = judge or Judge(threshold=0.3)

    def validate(self, answer: str, retrieved: list[dict]) -> dict:
        per_chunk = []
        for c in retrieved:
            score = self.judge.score(answer, c["text"], {})
            per_chunk.append({"chunk_id": c["chunk_id"], "support": score,
                              "supported": score >= self.judge.threshold})
        supported = any(p["supported"] for p in per_chunk)
        return {"supported": supported, "uncited_ok": supported, "per_chunk": per_chunk}


def record_correction(db, *, question: str, correction: str, domain_pack_id: Optional[int] = None,
                      source: Optional[str] = None) -> dict:
    """A user correction → Memory(correction) + Lesson(draft) + EvalCase(draft) (PRD §6, §5.1).
    All start un-promoted; only the validator advances them past 'draft' (PRD §11)."""
    mem = db.conn.execute(
        "INSERT INTO memory(type, content, confidence, source, status) "
        "VALUES ('correction', ?, 0.6, ?, 'draft')",
        (f"Q: {question}\nCorrection: {correction}", source)).lastrowid
    lesson = db.conn.execute(
        "INSERT INTO lesson(situation, mistake, correction, evidence, should_apply_when, "
        "status) VALUES (?,?,?,?,?, 'draft')",
        (question, "model answered incorrectly", correction, source, question)).lastrowid
    # an EvalCase that would catch this regression (PRD §11.2: a lesson needs a test)
    criteria = json.dumps({"kind": "contains", "all": [correction[:40]]})
    eval = db.conn.execute(
        "INSERT INTO eval_case(domain_pack_id, question_or_task, expected_behavior, "
        "pass_criteria_json, author, source, status) "
        "VALUES (?,?,?,?, 'user', ?, 'draft')",
        (domain_pack_id, question, correction, criteria, source)).lastrowid
    db.conn.commit()
    return {"memory_id": int(mem), "lesson_id": int(lesson), "eval_case_id": int(eval)}
