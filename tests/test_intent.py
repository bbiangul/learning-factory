"""Unified-chat intent classifier (suggest-only) + end-to-end routing.

v296 stress-tested the auto-routing classifier by hand (48-case battery +
19-case hold-out) and found the word-list fixes it needed were overfit patches.
v296.1 (Bruno's design call) inverts the UX instead: the chat ALWAYS answers,
the classifier only powers a "learn it?" suggestion chip, and ONLY an explicit
mode:"teach" click writes to the workspace. That deletes the word lists — what
remains is structural (punctuation/shape), which needs no vocabulary and works
in any language. Classifier mistakes now cost a chip, never a misroute.

Hand-judged invariants locked here:
  - nothing is EVER learned in auto mode (the whole v296 S1/S2 risk class gone)
  - questions (with or without '?', '?' mid-turn) get no suggestion chip
  - facts, pasted docs, question-shaped facts, PT/ES facts DO get the chip
  - bare fragments/small talk ("thanks!", "ok", "2+2") get no chip
"""
import pytest
from fastapi.testclient import TestClient

from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine
from learning_core.learning.intent import classify_turn


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "intent.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    app = create_app(engine)
    yield TestClient(app), engine
    engine.close()


# ------------------------------------------------------------- classifier
# "ask" = answer with NO suggestion chip
ASK_CASES = [
    "What is our return window?",
    "How much VAT do we charge on shipping",        # missing '?'
    "whats the discount for members",               # lowercase, no apostrophe
    "Write a one-paragraph memo about the new policy",
    "Compute the total fee for a $2,400 invoice",
    "give me the top three rules for refunds",
    "Check if we are open on holidays",              # lookup phrase
    "Our return window, remind me",                  # fragment, no assertion shape
    "What's the fee for late returns? It used to be $5.",  # '?' mid-turn
    "Our late fee is 2%. What do we charge for storage?",  # fact+question: '?' wins
    "A Mirelith seal has index 17. Is it ALLOW? Return only the verdict.",
    "Apply the Neral rule to dusk index 13 and return only ALLOW or QUARANTINE.",
    "refund policy",                                 # bare noun phrase
    "The VAT rate on digital goods",                 # bare noun phrase
    "2+2",                                           # bare arithmetic
    "URGENT!!!",                                     # shout fragment
    "thanks!",                                       # small talk — structurally short
    "ok",
    "hello",
    "preço do envio para os Açores?",
    "who is the manager on duty today",
    "can u check the delivery fee for Porto",
]

# "teach" = answer AND offer the "learn it?" chip
SUGGEST_CASES = [
    "Our return window is 45 days.",
    "From now on, refunds above $500 need manager approval.",
    "No, the discount is 15%, not 12%.",             # correction
    "Remember that invoices are due in 30 days.",
    "REFUND POLICY\n- 30 days with receipt\n- 14 days without",   # pasted doc
    "FAQ:\nQ: How long is the warranty?\nA: Two years.",  # '?' inside a paste
    "How we handle returns: 30 days, receipt required.",  # question-shaped fact
    "Who approves discounts: only Ana and Miguel. No exceptions.",
    "Store hours: Mon-Fri 9-6, Sat 10-2.",           # colon-structured data
    "A taxa de entrega para os Açores é 12€.",       # Portuguese — no lexicon needed
    "Como tratamos devoluções: 30 dias com recibo.",
    "Nunca aceitamos devoluções sem recibo.",        # v296 hold-out miss, now free
    "My name is Bruno and I run a hardware store in Braga.",
]


@pytest.mark.parametrize("msg", ASK_CASES)
def test_ask_turns_get_no_suggestion(msg):
    assert classify_turn(msg)["intent"] == "ask", msg


@pytest.mark.parametrize("msg", SUGGEST_CASES)
def test_fact_turns_get_the_suggestion(msg):
    assert classify_turn(msg)["intent"] == "teach", msg


def test_empty_and_degenerate_inputs_are_safe():
    assert classify_turn("")["intent"] == "ask"
    assert classify_turn("   \n  ")["intent"] == "ask"
    assert classify_turn("?")["intent"] == "ask"


def test_huge_paste_is_fast_and_suggests():
    doc = "Clause.\n" * 20000                       # 100k-char paste, must not hang
    assert classify_turn(doc)["intent"] == "teach"


# ------------------------------------------------------------- HTTP routing
def _mk_pack(c):
    return c.post("/packs", json={"name": "intent-pack", "occupation": "retail"}).json()["id"]


def _chunks(engine, pid):
    return engine.db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=?", (pid,)).fetchone()["c"]


def test_auto_mode_never_learns_only_suggests(client):
    """The core v296.1 guarantee: a stated fact gets an ANSWER + a suggestion —
    zero writes until the user clicks."""
    c, engine = client
    pid = _mk_pack(c)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Our return window is 45 days.", "mode": "auto"}).json()
    assert body["kind"] == "answer" and "answer" in body
    assert body.get("teach_suggestion"), body       # the chip
    assert _chunks(engine, pid) == 0                # nothing written


def test_auto_mode_question_has_no_suggestion(client):
    c, _ = client
    pid = _mk_pack(c)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "What is our return window?", "mode": "auto"}).json()
    assert body["kind"] == "answer" and "teach_suggestion" not in body


def test_explicit_teach_click_learns_and_is_filed(client):
    c, engine = client
    pid = _mk_pack(c)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Our return window is 45 days.", "mode": "teach"}).json()
    assert body["kind"] == "taught" and body["filed_under"]
    assert _chunks(engine, pid) >= 1                # actually in the workspace


def test_forced_ask_answers_with_no_suggestion(client):
    c, _ = client
    pid = _mk_pack(c)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Our return window is 45 days.", "mode": "ask"}).json()
    assert body["kind"] == "answer" and "teach_suggestion" not in body


def test_small_talk_over_http_no_suggestion_no_writes(client):
    c, engine = client
    pid = _mk_pack(c)
    body = c.post(f"/packs/{pid}/ask", json={"question": "thanks!", "mode": "auto"}).json()
    assert body["kind"] == "answer" and "teach_suggestion" not in body
    assert _chunks(engine, pid) == 0


# ---------------------------------------------------------- F45: about-product
# "what do u need so i can teach u?" was answered from document retrieval:
# "the provided context does not state what is needed for you to teach me".
# Questions about the ASSISTANT answer from the capabilities card instead.
from learning_core.learning.intent import about_product


@pytest.mark.parametrize("msg", [
    "what do u need so i can teach u?",
    "What can you do?",
    "how do you learn things",
    "can I upload documents to you?",
    "do you remember corrections?",
    "how does the closed-book mode work for you",
])
def test_product_questions_detected(msg):
    assert about_product(msg), msg


@pytest.mark.parametrize("msg", [
    "are u able to generate a csv of all of our returns?",   # domain task, not meta
    "What is our return window?",
    "Our return window is 45 days.",
    "can you summarize our refund policy?",
    "teach the new hires about safety",                       # no second person
    "thanks!",
])
def test_domain_turns_not_detected_as_product(msg):
    assert not about_product(msg), msg


def test_about_product_route_over_http(client):
    c, _ = client
    pid = _mk_pack(c)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "what do u need so i can teach u?", "mode": "auto"}).json()
    assert body["route"] == "about_product"
    assert body["retrieved"] == [] and body["answer"]
    # never the absurd retrieval-speak
    assert "provided context" not in body["answer"].lower()


def test_empty_retrieval_strips_citation_artifacts_and_hints(client):
    c, _ = client
    pid = _mk_pack(c)   # empty pack: nothing to retrieve
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "What is our return policy?", "mode": "auto"}).json()
    assert "[]" not in (body.get("answer") or "")
    assert body.get("teach_hint")           # actionable next step, not a dead end
