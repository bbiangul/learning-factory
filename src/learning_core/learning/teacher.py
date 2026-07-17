"""v304: the internal teacher — escalate a gap to a frontier model, ONCE, then own
the knowledge locally (mode 2 of escalate-and-teach).

Design constraints (non-negotiable):
- CONSENT-GATED: escalation costs the owner's money and sends their question to
  a third party — it never fires silently. The engine only *suggests* it
  (teacher_suggestion on a no-grounds answer); the user's click calls it.
- HONESTLY LABELED: a teacher answer carries grounding level "teacher" and, if
  learned, provenance "frontier_teacher" — which the retrieval ranking already
  keeps below the owner's own documents and corrections (F10).
- CONFIG BY ENV, OFF BY DEFAULT:
    LEARNING_TEACHER_API_KEY   — OpenRouter key (absent => feature invisible)
    LEARNING_TEACHER_MODEL     — default "deepseek/deepseek-v4-pro"
"""
from __future__ import annotations

import json
import os
import urllib.request

DEFAULT_MODEL = "deepseek/deepseek-v4-pro"


def teacher_config() -> dict | None:
    """None when unconfigured (the feature stays invisible)."""
    key = (os.environ.get("LEARNING_TEACHER_API_KEY") or "").strip()
    if not key:
        return None
    return {"key": key,
            "model": (os.environ.get("LEARNING_TEACHER_MODEL") or DEFAULT_MODEL).strip()}


def generate_teacher(prompt: str, cfg: dict, *, max_tokens: int = 1800,
                     timeout: int = 180) -> dict:
    """Consent-call primitive for structured teacher jobs such as compilation.

    The caller owns the explicit consent boundary. This function never persists or
    deploys the response; formula compilation still requires local deterministic
    verification before installation.
    """
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps({"model": cfg["model"], "temperature": 0,
                         "max_tokens": max_tokens, "usage": {"include": True},
                         "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Authorization": f"Bearer {cfg['key']}",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = json.loads(response.read())
        text = (body["choices"][0]["message"]["content"] or "").strip()
        if not text:
            raise ValueError("empty teacher response")
    except Exception as exc:  # noqa: BLE001 — loud, structured failure
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    cost = ((body.get("usage") or {}).get("cost")
            or (body.get("usage") or {}).get("total_cost"))
    return {"ok": True, "text": text, "model": body.get("model") or cfg["model"],
            "cost_usd": round(float(cost), 6) if cost is not None else None}


def ask_teacher(question: str, cfg: dict, *, context: str = "",
                timeout: int = 120) -> dict:
    """One escalation call. Returns {ok, answer, model, cost_usd?} or {ok: False,
    error}. The prompt asks the teacher to answer AND to phrase the answer as a
    self-contained teachable fact — so the Learn-it click files something that
    stands on its own in the local store."""
    prompt = (
        "You are the occasional teacher of a small local assistant. Answer the "
        "user's question accurately and concisely. Then, on a new line starting "
        "with 'TEACH:', restate the answer as one self-contained fact or short "
        "procedure that a small model could learn and reuse verbatim.\n"
        + (f"\nOwner context (may be empty):\n{context[:1500]}\n" if context else "")
        + f"\nQUESTION: {question}")
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps({"model": cfg["model"], "temperature": 0,
                         "usage": {"include": True},
                         "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Authorization": f"Bearer {cfg['key']}",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = json.loads(r.read())
    except Exception as exc:  # noqa: BLE001 — loud, structured failure
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        text = (body["choices"][0]["message"]["content"] or "").strip()
    except (KeyError, IndexError):
        return {"ok": False, "error": f"unexpected teacher response: {str(body)[:200]}"}
    answer, teach = text, None
    if "\nTEACH:" in text:
        answer, teach = text.split("\nTEACH:", 1)
        answer, teach = answer.strip(), teach.strip()
    cost = ((body.get("usage") or {}).get("cost")
            or (body.get("usage") or {}).get("total_cost"))
    return {"ok": True, "answer": answer, "teachable": teach or answer,
            "model": cfg["model"],
            "cost_usd": round(float(cost), 6) if cost is not None else None}
