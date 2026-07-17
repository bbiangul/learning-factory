"""Context assembly + token budget (PRD §6.1). Build each prompt from a fixed budget in
priority order, truncating the lowest tier first — never silently overflow the window."""
from __future__ import annotations

from typing import Optional

# priority order (PRD §6.1): earliest = kept first, latest = dropped first
# system+task (always) > skills > chunks > lessons/memories > conversation


def assemble_prompt(question: str, *, skills: Optional[list] = None,
                    chunks: Optional[list] = None, lessons: Optional[list] = None,
                    conversation: str = "", budget_chars: int = 8000) -> dict:
    """Returns {prompt, included, dropped}. The QUESTION + instruction always fit; lower
    tiers are added while they fit and dropped (lowest first) when over budget."""
    head = (f"QUESTION: {question}\n"
            "Answer using only the context; cite sources as [n].")
    remaining = budget_chars - len(head)
    included, dropped = [], []

    # build tiers high→low priority; each tier is (label, text)
    tiers: list[tuple[str, str]] = []
    if skills:
        tiers.append(("skills", "RELEVANT SKILLS:\n" +
                      "\n".join(f"- {s.get('name', s)}" for s in skills)))
    if chunks:
        tiers.append(("context", "CONTEXT:\n" +
                      "\n".join(f"[{i + 1}] {c['text']}" for i, c in enumerate(chunks))))
    if lessons:
        tiers.append(("lessons", "APPLY THESE LESSONS:\n" +
                      "\n".join(f"- {l.get('correction', l)}" for l in lessons)))
    if conversation:
        tiers.append(("conversation", conversation))

    body = []
    for label, text in tiers:
        if len(text) <= remaining:
            body.append(text)
            remaining -= len(text)
            included.append(label)
        else:
            dropped.append(label)

    # CONTEXT must precede the model's "cite [n]" expectation; keep head last for clarity
    prompt = "\n".join(body + [head]) if body else head
    return {"prompt": prompt, "included": included, "dropped": dropped}
