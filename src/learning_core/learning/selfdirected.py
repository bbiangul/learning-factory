"""P3 — self-directed learning, the "study these" flow (PRD §10.3, §6).

When the model answers poorly it can initiate learning instead of just apologizing: emit a
LEARNING REQUEST (topics + suggested sources), get user approval, then run acquire→distill→
train→re-measure in the BACKGROUND (chat stays live). It never silently self-trains."""
from __future__ import annotations

import re

# phrases the base models use to signal they haven't internalized something.
# F45c extended these with the real (non-stub) model's refusal phrasings — the
# live product was refusing with "unable to ... does not contain" and no
# learning offer ever fired.
_IGNORANCE = ("i don't know", "haven't studied", "not sure", "cannot answer",
              "i am unable to", "i'm unable to", "does not contain any information",
              "do not have access", "don't have access", "no information about",
              "context does not", "cannot provide",
              # v302 live validation: refusal stems in the product's main user
              # languages — the pass-2 OUTPUT check and study-suggestion flow
              # must recognize a refusal in the user's language (i18n markers,
              # same tier as the hint tables; the pass-2 TRIGGER itself is
              # structural and does not depend on these)
              "não contém", "não sei", "não está no contexto", "não tenho",
              "no contiene", "no sé", "no está en el contexto",
              "ne contient pas", "ne sais pas",
              "enthält nicht", "weiß nicht", "keine informationen")


def detect_learning_need(answer: str) -> bool:
    a = answer.lower()
    return any(p in a for p in _IGNORANCE)


# F55b (v297 Frank): "let me study: kindly, thank, these, what" — topic words
# must be content words, not filler
_TOPIC_STOP = {"what", "when", "where", "which", "whose", "this", "that", "these",
               "those", "with", "from", "does", "have", "about", "know", "need",
               "want", "much", "many", "some", "then", "than", "they", "your",
               "yours", "mine", "kindly", "please", "thank", "thanks", "could",
               "would", "should", "going", "doing", "just", "really", "very",
               "there", "here", "days", "these", "abeg", "wetin", "make"}
# v297 audit: "customer"/"brother" were removed from this list — they are
# DOMAIN words (a shop owner's study topics legitimately include customers);
# banning them was overfit to one persona turn.


def make_learning_request(question: str, answer: str) -> dict:
    """The model's "let me study these" proposal. Topics from the question; sources are
    suggested types the user can satisfy with real links/PDFs."""
    topics = sorted({w.lower() for w in re.findall(r"[A-Za-z]{4,}", question)
                     if w.lower() not in _TOPIC_STOP})[:6]
    return {
        "needed": detect_learning_need(answer),
        "topics": topics,
        "suggested_sources": ["textbook", "tutorial", "reference docs"],
        "message": f"I'm weak on this — let me study: {', '.join(topics)}.",
    }


def request_learning(engine, *, domain_pack_id: int, topics: list[str],
                     documents: list[dict] | None = None, approved: bool = False) -> dict:
    """Queue background acquire+train, but ONLY after approval (PRD §9, §10.3).

    `documents` = [{source_file, text}] the user supplied (real flow fetches links/PDFs
    behind this). Returns either an approval request or the enqueued job ids."""
    if not approved:
        return {"status": "awaiting_approval", "topics": topics,
                "message": "Approve to let me study these in the background."}
    documents = documents or []
    # distill=True so studied material becomes training examples → the model INTERNALIZES it
    ingest_job = engine.runner.enqueue(
        "ingest", domain_pack_id=domain_pack_id,
        payload_json=_dump({"documents": documents, "distill": True}))
    train_job = engine.runner.enqueue("train", domain_pack_id=domain_pack_id)
    return {"status": "learning", "topics": topics,
            "ingest_job": ingest_job, "train_job": train_job}


def _dump(obj) -> str:
    import json
    return json.dumps(obj)
