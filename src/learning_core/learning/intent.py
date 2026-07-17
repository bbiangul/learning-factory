"""Turn intent classifier for the UNIFIED CHAT — suggestion engine, not gatekeeper.

v296.1 (Bruno's design call): the chat ALWAYS answers. This classifier no longer
decides what gets learned — it only powers a "Looks like a fact — learn it?"
suggestion chip next to the answer, and the user's one click (mode:"teach") is
what actually teaches. That inversion removes the whole risk class of silently
training on the wrong turn, so the v296 word lists (a 3-language verb lexicon, a
small-talk vocabulary, a model tiebreak) are GONE: they were overfit patches for
stakes that no longer exist. What remains is purely structural — punctuation and
shape — which generalizes across languages with no vocabulary at all.

Returns {"intent": "ask"|"teach", "confidence": "high"|"medium"|"low",
"reason": <human-explainable>} where "teach" now means "worth suggesting".
"""
from __future__ import annotations

import re

# interrogatives that OPEN a question ("What discount…", "Do contractors…")
_INTERROGATIVES = {
    "what", "whats", "which", "how", "when", "where", "why", "who", "whom",
    "whose", "is", "are", "was", "were", "do", "does", "did", "can", "could",
    "should", "would", "will", "may", "might", "has", "have", "am",
}
# output-imperatives ("Write a memo", "give me…") — requests, never material.
# Under suggest-only these only suppress a suggestion chip, so a miss is cheap.
_IMPERATIVES = {
    "write", "draft", "compute", "calculate", "summarize", "summarise", "list",
    "explain", "describe", "recommend", "suggest", "generate", "create",
    "compose", "outline", "find", "translate", "rewrite", "compare", "define",
    "quote", "estimate", "apply",
}
_IMPERATIVE_PHRASES = ("give me", "show me", "tell me", "walk me", "help me",
                       "check if", "check whether", "look up", "find out")


# F45 (live session 2026-07-06): "what do u need so i can teach u?" was routed
# through document retrieval and answered "the provided context does not state
# what is needed for you to teach me" — the product has no route for questions
# about ITSELF. Detection is deliberately tight: a second-person pronoun AND a
# product-mechanics term. A miss falls through to the normal path (harmless);
# a false positive would answer a domain question from the capabilities card
# with a visible "About this assistant" label, so the user can tell.
_SECOND_PERSON = re.compile(
    r"\b(you|u|your|ur|yourself"
    r"|te|ti|tu|você|voce|contigo"          # pt (F49: Rosa asked in Portuguese)
    r"|usted|contigo|tú"                     # es
    r"|du|dir|dich|dein|deine)\b"            # de
    r"|\w+(?:ar|er|ir)-?(?:te|me|lhe)\b", re.I)   # clitic: ensinar-te / enseñarte
_PRODUCT_MECHANICS = re.compile(
    r"\b(teach|taught|teaching|learn|learns|learning|learned|train|trained|"
    r"training|remember|forget|memory|memorize|internali[sz]e|upload|ingest|"
    r"closed[- ]?book|capabilit\w*|how (do|does) (you|u) work|"
    r"what can (you|u) do|what do (you|u) need|correct you|corrections"
    r"|ensinar\w*|ensino|aprender\w*|aprendes|aprendizagem|treinar\w*|"
    r"memorizar\w*|lembrar\w*|esquecer\w*|corrigir\w*|carregar|capacidades"
    r"|enseñar\w*|entrenar\w*|recordar\w*|olvidar\w*|subir archivos"
    r"|beibringen|lernen|lernst|trainieren|merken|vergessen|hochladen)\b", re.I)


# F51 (v297 Rosa): product hint strings shown to non-English users must be in
# THEIR language — Rosa cannot read "I don't have anything about this yet".
# Naive stopword-vote detection over pt/es/de/fr; default en. Presentation only.
_LANG_MARKERS = {
    "pt": {"não", "nao", "é", "preço", "preco", "custa", "obrigada", "obrigado",
           "quanto", "já", "para", "uma", "como", "meu", "minha", "meus", "os",
           "das", "ficam", "vão", "vao", "reais", "hora", "dias", "úteis"},
    "es": {"cuánto", "cuanto", "precio", "gracias", "cómo", "como", "está", "esta",
           "una", "por", "qué", "los", "las", "según"},
    "de": {"wie", "viel", "kostet", "danke", "der", "die", "das", "und", "ist",
           "nicht", "für", "mit", "eine", "haben", "mein", "meine", "beträgt",
           "euro", "uhr", "jetzt", "unsere", "immer", "wir", "geöffnet"},
    "fr": {"combien", "coûte", "merci", "le", "la", "les", "est", "une", "pour",
           "avec", "quel", "quelle"},
}


def guess_lang(text: str) -> str:
    words = set(re.findall(r"[\wà-ÿÀ-ÿ]+", (text or "").lower()))
    best, best_n = "en", 0
    for lang, markers in _LANG_MARKERS.items():
        n = len(words & markers)
        if n > best_n:
            best, best_n = lang, n
    return best if best_n >= 1 else "en"


# v297 Marta: privacy/data-location and browse-the-web questions are about the
# PRODUCT even with no second-person pronoun ("meus dados ficam só no meu
# computador?", "pesquise na internet") — they must answer from the card, which
# states data stays local and that the assistant cannot browse.
_PRIVACY_TOPIC = re.compile(
    r"\b(meus dados|minhas informações|my data|mis datos|meine daten|"
    r"privacidade|privacy|privacidad|datenschutz|confidencial\w*)\b.{0,60}"
    r"\b(ficam?|vão|vao|computador|internet|nuvem|cloud|servidor|server|"
    r"stay|go|sent|stored|enviad\w*|guardad\w*|armazenad\w*)\b"
    r"|\b(ficam?|stay|stored)\b.{0,40}\b(no meu computador|on my (computer|machine)|"
    r"local\w*)\b", re.I)
_BROWSE_REQUEST = re.compile(
    r"\b(pesquis\w*|procur\w*|busca\w*|search|browse|look up|googl\w*|"
    r"suche?n?)\b.{0,40}\b(internet|web|online|jurisprudência|news|notícias)\b", re.I)


def about_product(message: str) -> bool:
    """True when the turn asks about the ASSISTANT itself (how to teach it,
    what it can do, how it learns, where the data lives) rather than about
    the user's domain."""
    text = (message or "").strip()
    if not text:
        return False
    if _PRIVACY_TOPIC.search(text) or _BROWSE_REQUEST.search(text):
        return True
    return bool(_SECOND_PERSON.search(text)) and bool(_PRODUCT_MECHANICS.search(text))


def _first_word(text: str) -> str:
    m = re.match(r"[\s\"'`(\-–—>*#]*([A-Za-z']+)", text)
    return m.group(1).lower() if m else ""


def _sentence_count(text: str) -> int:
    return len([s for s in re.split(r"[.!?]+", text) if s.strip()])


def classify_turn(message: str) -> dict:
    """Classify one chat turn: "ask" (just answer) or "teach" (answer AND show
    the learn-suggestion chip). Purely structural, explainable rules:

      1. trailing '?' / question in the first sentence → ask
      2. opens with an output-imperative             → ask
      3. opens with an interrogative word            → ask, unless it's a
         declarative heading (colon / multi-sentence) → teach suggestion
      4. pasted multi-line block                     → teach suggestion
      5. multiple declarative sentences              → teach suggestion
      6. one declarative sentence with substance     → teach suggestion
         (≥3 words, or it carries data: a digit or a colon)
      7. anything else (fragments, small talk)       → ask — nothing worth
         suggesting; a bare "thanks!"/"ok" never earns a chip
    """
    text = (message or "").strip()
    if not text:
        return {"intent": "ask", "confidence": "low", "reason": "empty message"}

    low = text.lower()
    first = _first_word(text)
    lines = [ln for ln in text.splitlines() if ln.strip()]
    multiline = len(lines) >= 2
    sentences = _sentence_count(text)
    words = re.findall(r"[^\W\d_]+", low, re.UNICODE)

    # 1) an explicit question — whole turn, or a short turn OPENING with one
    #    ("What's the fee? It used to be $5.")
    if text.endswith("?"):
        return {"intent": "ask", "confidence": "high",
                "reason": "ends with a question mark"}
    if not multiline and "?" in text and sentences <= 3 and len(text) <= 400:
        return {"intent": "ask", "confidence": "high",
                "reason": "short turn contains an explicit question ('?' mid-turn)"}

    # 2) output-imperative opener → a request for output
    if first in _IMPERATIVES or any(low.startswith(p) for p in _IMPERATIVE_PHRASES):
        return {"intent": "ask", "confidence": "high",
                "reason": f"opens with output request ({first!r})"}

    # 3) interrogative opener → a question missing its '?', unless it's a
    #    declarative heading ("How we price jobs: cost plus 15%.")
    if first in _INTERROGATIVES:
        if ":" in text or sentences >= 2:
            return {"intent": "teach", "confidence": "medium",
                    "reason": "interrogative-word heading, but declarative block "
                              "(colon / multiple statements)"}
        return {"intent": "ask", "confidence": "high",
                "reason": f"opens with an interrogative ({first!r})"}

    # 4) pasted multi-line document → material worth suggesting
    if multiline:
        return {"intent": "teach", "confidence": "high",
                "reason": "multi-line pasted block, no question"}

    # 5) several declarative sentences → material worth suggesting
    if sentences >= 2:
        return {"intent": "teach", "confidence": "high",
                "reason": "multiple declarative sentences, no question"}

    # 6) one declarative sentence with SUBSTANCE — enough words to assert
    #    something, or carrying data (a digit / a "Label: value" colon).
    #    Works in any language: no vocabulary, just shape.
    has_data = bool(re.search(r"\d", text)) or ":" in text
    if text.endswith((".", "!")) and (len(words) >= 3 or has_data):
        return {"intent": "teach", "confidence": "medium",
                "reason": "single declarative statement"}
    if len(words) >= 4 and has_data:
        return {"intent": "teach", "confidence": "low",
                "reason": "declarative fragment carrying data"}

    # 7) fragments and small talk — nothing worth suggesting
    return {"intent": "ask", "confidence": "low",
            "reason": "fragment / small talk — nothing to suggest learning"}
