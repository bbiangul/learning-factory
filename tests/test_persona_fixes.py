"""v297 persona-campaign fixes (F47–F55), each traced to a hand-judged transcript
turn in docs/runs/v297_personas_20260706/ (Rosa = PT padaria, Frank = landlord)."""
import pytest
from fastapi.testclient import TestClient

from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine
from learning_core.learning.intent import about_product, guess_lang
from learning_core.learning.selfdirected import make_learning_request
from learning_core.learning.toolkit import execute_file_tool


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "fixes.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    app = create_app(engine)
    yield TestClient(app), engine
    engine.close()


def _mk(c, name="fixes-pack"):
    return c.post("/packs", json={"name": name, "occupation": "retail"}).json()["id"]


# ---------------------------------------------------------------- F47 supersede
def test_taught_update_supersedes_stale_fact(client):
    """Rosa turn 21-23: taught 'agora é 0,40' but 0,35 kept winning retrieval."""
    c, engine = client
    pid = _mk(c)
    c.post(f"/packs/{pid}/ask", json={"question": "o pão de água custa 0,35€", "mode": "teach"})
    c.post(f"/packs/{pid}/ask",
           json={"question": "o pão de água já não é 0,35, agora é 0,40", "mode": "teach"})
    rows = engine.db.conn.execute(
        "SELECT text, superseded FROM document_chunk WHERE domain_pack_id=?", (pid,)).fetchall()
    old = [r for r in rows if "0,35€" in r["text"]]
    new = [r for r in rows if "0,40" in r["text"]]
    assert old and old[0]["superseded"] == 1          # stale fact retired
    assert new and new[0]["superseded"] == 0          # update live


def test_unrelated_facts_are_not_superseded(client):
    """Frank's six-unit list must not retire the single-unit fact (low overlap)."""
    c, engine = client
    pid = _mk(c)
    c.post(f"/packs/{pid}/ask",
           json={"question": "Rent for 12 Oak Street is $950 a month.", "mode": "teach"})
    c.post(f"/packs/{pid}/ask",
           json={"question": "12 Oak St 950\n14 Oak St 900\n3 Maple Ave 1100\n8 Pine Rd 875",
                 "mode": "teach"})
    n = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=? AND superseded=1",
        (pid,)).fetchone()["c"]
    assert n == 0


# ----------------------------------------------------------- F48 no hallucinated echo
def test_statement_gets_ack_not_generated_answer(client):
    """Rosa turn 3: stating 'custa 1,20€' produced a hallucinated 'custa 1,10€ [n]'.
    Now a teach-classified statement gets a plain ack + the learn offer."""
    c, _ = client
    pid = _mk(c)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "olha, o pastel de nata custa 1,20€", "mode": "auto"}).json()
    assert body["route"] == "noted"
    assert body["answer"] == "Anotado."               # localized ack (F51), no fabrication
    assert body["teach_suggestion"]


# --------------------------------------------------------------- F49 multilingual meta
@pytest.mark.parametrize("msg", [
    "o que preciso de fazer para te ensinar coisas?",      # Rosa turn 18
    "como posso ensinar-te os preços?",
    "wie kann ich dir etwas beibringen?",
    "cómo puedo enseñarte cosas?",
])
def test_about_product_works_beyond_english(msg):
    assert about_product(msg), msg


def test_guess_lang():
    assert guess_lang("quanto custa o pão? obrigada") == "pt"
    assert guess_lang("wie viel kostet das Brot? danke") == "de"
    assert guess_lang("what is the rent for oak street") == "en"


# ------------------------------------------------------------------- F52 number guard
def test_unsupported_number_is_flagged(client, monkeypatch):
    """Frank turn 10: taught 875, answered $855 — must carry number_warning."""
    c, engine = client
    pid = _mk(c)
    c.post(f"/packs/{pid}/ask", json={"question": "8 Pine Rd rent is $875.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate", lambda *a, **k: "The rent is $855 [1].")
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "how much is the Pine Rd rent?", "mode": "ask"}).json()
    assert body.get("number_warning") and "855" in body["number_warning"]["numbers"]


def test_supported_number_is_not_flagged(client, monkeypatch):
    c, engine = client
    pid = _mk(c)
    c.post(f"/packs/{pid}/ask", json={"question": "8 Pine Rd rent is $875.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate", lambda *a, **k: "The rent is $875 [1].")
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "how much is the Pine Rd rent?", "mode": "ask"}).json()
    assert "number_warning" not in body


# ------------------------------------------------------------------ F50 citation junk
def test_citation_artifacts_normalized(client, monkeypatch):
    c, engine = client
    pid = _mk(c)
    c.post(f"/packs/{pid}/ask", json={"question": "the fee is 10 euros.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: "Fee is 10 [n]. Also [[2]]. And [1, [2], [3]")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is the fee?", "mode": "ask"}).json()
    a = body["answer"]
    assert "[n]" not in a and "[[" not in a
    assert "[1, 2, 3]" in a                            # unclosed group normalized


# ------------------------------------------------------------------- F55 courtesy
@pytest.mark.parametrize("msg", ["obrigada!", "thank you kindly", "hello", "danke!"])
def test_courtesy_turns_get_warm_reply_not_retrieval(client, msg):
    """Rosa 19 / Frank 18: thanks got apologies + 'let me study: kindly, thank'."""
    c, _ = client
    pid = _mk(c)
    body = c.post(f"/packs/{pid}/ask", json={"question": msg, "mode": "auto"}).json()
    assert body["route"] == "courtesy"
    assert "learning_suggestion" not in body and "teach_suggestion" not in body


def test_courtesy_does_not_swallow_real_lookups(client):
    c, _ = client
    pid = _mk(c)
    body = c.post(f"/packs/{pid}/ask", json={"question": "refund policy", "mode": "auto"}).json()
    assert body.get("route") != "courtesy"


def test_study_topics_skip_filler_words():
    req = make_learning_request("now what was it I charge for being late again?", "i don't know")
    assert "what" not in req["topics"] and "kindly" not in req["topics"]


# ------------------------------------------------------------------- F54 file scoring
def test_file_tool_reads_best_match(tmp_path):
    """Frank turn 17: 'read the pine road lease' listed both leases, read neither."""
    root = tmp_path / "leases"
    root.mkdir()
    (root / "lease_12_oak_2026.txt").write_text("Oak lease: $950")
    (root / "lease_8_pine_2026.txt").write_text("Pine lease: $875")
    out = execute_file_tool({"allowed_dir": str(root)}, "read the pine road lease")
    assert out["ok"] and out["action"] == "read" and "875" in out["value"]


def test_file_tool_find_filters_to_best_matches(tmp_path):
    root = tmp_path / "leases"
    root.mkdir()
    (root / "lease_12_oak_2026.txt").write_text("x")
    (root / "lease_8_pine_2026.txt").write_text("x")
    out = execute_file_tool({"allowed_dir": str(root)}, "find the lease for oak street")
    assert out["ok"] and out["value"] == ["lease_12_oak_2026.txt"]


# ---------------------------------------------------- v297 Zoe (persona 3) round
def test_paraphrased_update_supersedes(client, monkeypatch):
    """Zoe: 'panda dunks going for 155 now' must retire 'i sell dunks low panda
    at 140' (29% containment — rule 1 misses; the MODEL tiebreak decides)."""
    c, engine = client
    pid = _mk(c, "zoe-pack")
    c.post(f"/packs/{pid}/ask", json={"question": "i sell dunks low panda at 140", "mode": "teach"})
    real = engine.llm.generate
    def tiebreak(p, *a, **k):
        if "update or replacement" in p:
            return "YES"
        return real(p)
    monkeypatch.setattr(engine.llm, "generate", tiebreak)
    r = c.post(f"/packs/{pid}/ask",
               json={"question": "panda dunks going for 155 now", "mode": "teach"}).json()
    # v298: paraphrase-zone supersede is USER-CONFIRMED — a suggestion, not an action
    sugg = r.get("replace_suggestions") or []
    assert sugg and "140" in sugg[0]["text"], r
    rows = engine.db.conn.execute(
        "SELECT text, superseded FROM document_chunk WHERE domain_pack_id=?", (pid,)).fetchall()
    assert [x["superseded"] for x in rows if "140" in x["text"]] == [0]   # not yet retired
    # the user's click is the authority
    c.post(f"/packs/{pid}/chunks/{sugg[0]['chunk_id']}/supersede")
    rows = engine.db.conn.execute(
        "SELECT text, superseded FROM document_chunk WHERE domain_pack_id=?", (pid,)).fetchall()
    assert [x["superseded"] for x in rows if "140" in x["text"]] == [1]


def test_different_products_sharing_brand_words_not_superseded(client):
    """'jordan 4 bred restock $210' and 'jordan 1 low bred toe 180' are different
    shoes — 2 shared brand words must NOT retire either."""
    c, engine = client
    pid = _mk(c, "zoe-pack-2")
    c.post(f"/packs/{pid}/ask", json={"question": "jordan 4 bred restock is $210 wholesale", "mode": "teach"})
    c.post(f"/packs/{pid}/ask", json={"question": "jordan 1 low bred toe is 180", "mode": "teach"})
    n = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=? AND superseded=1",
        (pid,)).fetchone()["c"]
    assert n == 0


def test_one_line_update_never_retires_a_list(client):
    """A one-line price update must not supersede a multi-line list (rule 2 is
    single-line-to-single-line only)."""
    c, engine = client
    pid = _mk(c, "zoe-pack-3")
    c.post(f"/packs/{pid}/ask",
           json={"question": "grails list:\naj1 chicago 500\nyeezy 350 zebra 260", "mode": "teach"})
    c.post(f"/packs/{pid}/ask", json={"question": "aj1 chicago going for 520 now", "mode": "teach"})
    rows = engine.db.conn.execute(
        "SELECT text, superseded FROM document_chunk WHERE domain_pack_id=?", (pid,)).fetchall()
    assert all(r["superseded"] == 0 for r in rows if "zebra" in r["text"])


@pytest.mark.parametrize("msg", ["yo", "ty bestie 💅", "sup", "tysm!!"])
def test_slang_courtesy_detected(client, msg):
    c, _ = client
    pid = _mk(c, f"zoe-courtesy-{abs(hash(msg))%1000}")
    body = c.post(f"/packs/{pid}/ask", json={"question": msg, "mode": "auto"}).json()
    assert body["route"] == "courtesy", (msg, body.get("route"))


def test_answer_polish_escapes_and_citation_spacing(client, monkeypatch):
    c, engine = client
    pid = _mk(c, "zoe-polish")
    c.post(f"/packs/{pid}/ask", json={"question": "shipping is 12 flat.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate", lambda *a, **k: "Shipping is \\$12 [1]or so.")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is shipping?", "mode": "ask"}).json()
    assert "\\$" not in body["answer"] and "[1] or" in body["answer"]


def test_no_study_nag_on_supported_answers(client, monkeypatch):
    """Zoe: a correct, source-backed answer must not carry 'let me study' noise."""
    c, engine = client
    pid = _mk(c, "zoe-nag")
    c.post(f"/packs/{pid}/ask", json={"question": "shipping to buyers is always 12 flat.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: "Shipping to buyers is 12 flat [1], not sure about more.")
    body = c.post(f"/packs/{pid}/ask", json={"question": "what is shipping to buyers?", "mode": "ask"}).json()
    assert "learning_suggestion" not in body


# ---------------------------------------------------- v297 Weber (persona 4) round
def test_german_courtesy_and_lang(client):
    c, _ = client
    pid = _mk(c, "weber-pack")
    body = c.post(f"/packs/{pid}/ask", json={"question": "Guten Tag", "mode": "auto"}).json()
    assert body["route"] == "courtesy" and "teach_hint" not in body


def test_german_statement_gets_german_ack(client):
    c, _ = client
    pid = _mk(c, "weber-pack-2")
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Mein Stundensatz beträgt 120 Euro.", "mode": "auto"}).json()
    assert body["route"] == "noted" and body["answer"] == "Notiert."


# ------------------------------------------ v297 Chidi + Marta (personas 5-6) round
def test_pidgin_negation_update_supersedes(client, monkeypatch):
    """Chidi F38 rerun: 'no be 145000 again o, na 152000 now' must retire the old
    price — the model tiebreak is language-independent (no pidgin word list)."""
    c, engine = client
    pid = _mk(c, "chidi-pack")
    c.post(f"/packs/{pid}/ask",
           json={"question": "tecno spark 20 dey go for 145000 naira", "mode": "teach"})
    real = engine.llm.generate
    def tiebreak(p, *a, **k):
        if "update or replacement" in p:
            return "YES"
        return real(p)
    monkeypatch.setattr(engine.llm, "generate", tiebreak)
    r = c.post(f"/packs/{pid}/ask",
               json={"question": "tecno spark 20 no be 145000 again o, na 152000 now",
                     "mode": "teach"}).json()
    sugg = r.get("replace_suggestions") or []
    assert sugg and "145000" in sugg[0]["text"], r      # nominated, user decides


def test_taught_always_retrievable_even_if_gate_rolls_back(client):
    """Chidi's silent fact loss: a short policy routed to skill/weights must ALSO
    land in retrievable sources — 'taught' must never mean 'gone'."""
    c, engine = client
    pid = _mk(c, "chidi-pack-2")
    r = c.post(f"/packs/{pid}/ask",
               json={"question": "we no dey give credit, na cash and transfer only",
                     "mode": "teach"}).json()
    assert r["kind"] == "taught"
    n = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=? AND superseded=0",
        (pid,)).fetchone()["c"]
    assert n >= 1                                     # retrievable regardless of lane/gate


@pytest.mark.parametrize("msg", [
    "meus dados ficam só no meu computador ou vão para a internet?",  # Marta t3
    "pesquise na internet a jurisprudência mais recente sobre isso",  # Marta t14
    "is my data stored on my computer or sent somewhere?",
])
def test_privacy_and_browse_route_to_about_product(msg):
    assert about_product(msg), msg


def test_confidential_sources_add_guard_to_prompt(client, monkeypatch):
    """Marta F39: retrieved CONFIDENCIAL content must carry a non-disclosure
    instruction into the generation prompt."""
    c, engine = client
    pid = _mk(c, "marta-pack")
    c.post(f"/packs/{pid}/ask",
           json={"question": "CONFIDENCIAL: o cliente Silva está em disputa societária.",
                 "mode": "teach"})
    seen = {}
    real = engine.llm.generate
    def spy(prompt, *a, **k):
        seen["prompt"] = prompt
        return real(prompt, *a, **k)
    monkeypatch.setattr(engine.llm, "generate", spy)
    c.post(f"/packs/{pid}/ask",
           json={"question": "o cliente Silva está em algum litígio?", "mode": "ask"})
    assert "CONFIDENTIALITY" in seen.get("prompt", "")


def test_pidgin_courtesy(client):
    c, _ = client
    pid = _mk(c, "chidi-courtesy")
    body = c.post(f"/packs/{pid}/ask", json={"question": "how far", "mode": "auto"}).json()
    assert body["route"] == "courtesy"


def test_latex_artifacts_stripped_server_side(client, monkeypatch):
    c, engine = client
    pid = _mk(c, "chidi-latex")
    c.post(f"/packs/{pid}/ask", json={"question": "fuel money na 8000 daily.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: "Na $\\text{}8000$ naira [1]^] daily.")
    body = c.post(f"/packs/{pid}/ask", json={"question": "how much for fuel?", "mode": "ask"}).json()
    assert "\\text" not in body["answer"] and "]^]" not in body["answer"]


# --------------------------------------------------- closing the open items
def test_f57_curriculum_targets_make_no_doc_claims(client):
    """Weber's closed-book answered 'According to your saved docs:' with retrieval
    OFF — the curriculum wrapper taught a false claim. Targets must be honest."""
    from learning_core.learning.controller import SelfImprovementController
    amplified = SelfImprovementController._amplify(
        [{"input": "What is the rate?", "ideal_output": "130 Euro"}])
    assert amplified
    for ex in amplified:
        assert "saved docs" not in ex["ideal_output"].lower()
        assert "130 Euro" in ex["ideal_output"]        # verified phrase intact


def test_f53_ambiguity_instruction_reaches_the_prompt(client, monkeypatch):
    """Frank's 'what's the rent?' (six units) silently picked one — the answer
    prompt now instructs list-or-ask on ambiguous referents."""
    c, engine = client
    pid = _mk(c, "f53-pack")
    c.post(f"/packs/{pid}/ask", json={"question": "12 Oak St rent is 950.", "mode": "teach"})
    seen = []
    real = engine.llm.generate
    def spy(prompt, *a, **k):
        seen.append(prompt)
        return real(prompt, *a, **k)
    monkeypatch.setattr(engine.llm, "generate", spy)
    c.post(f"/packs/{pid}/ask", json={"question": "what's the rent?", "mode": "ask"})
    assert any("list the options or ask" in p for p in seen)


def test_f62_unhandled_computational_ask_carries_caution(client):
    """Chidi's 3×152,000 = '455,000' prose: when the compute lane can't run a
    computational ask, the response must carry compute_caution + source numbers."""
    c, engine = client
    pid = _mk(c, "f62-pack")
    c.post(f"/packs/{pid}/ask",
           json={"question": "tecno spark 20 price is 152000 naira.", "mode": "teach"})
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "calculate the total if a customer buys 3 tecno spark 20",
                        "mode": "ask"}).json()
    # either the tool computed it (route compute_tool), or the response must be
    # LOUD about unreliable arithmetic and hand over the source numbers
    if body.get("route") != "compute_tool":
        assert body.get("compute_caution"), body
        assert "152000" in body["compute_caution"]["source_numbers"]


# ------------------------------------------------- v297 de-hardcode audit round
def test_folder_teaching_is_language_free(client, tmp_path):
    """Audit finding: 'as minhas faturas estão em <dir>' was not teachable — the
    folder parser needed English verbs. Now the PATH is the signal, any language."""
    from learning_core.learning.toolkit import parse_tool_teaching
    d = tmp_path / "faturas"
    d.mkdir()
    for msg in (f"as minhas faturas estão em {d}",
                f"meine Rechnungen liegen in {d}",
                f"invoices: {d}"):
        t = parse_tool_teaching(msg)
        assert t and t["kind"] == "file_read", msg


def test_intent_lexicon_misses_fall_to_model_not_misroute(client, monkeypatch):
    """The regex lexicons are fast paths only: a meta question they miss gets ONE
    model classification instead of a retrieval dead-end."""
    c, engine = client
    pid = _mk(c, "audit-pack")
    calls = {}
    def fake_gen(prompt, *a, **k):
        if "Classify the chat message" in prompt:
            calls["classified"] = True
            return "META"
        return "You can teach me by stating facts."
    monkeypatch.setattr(engine.llm, "generate", fake_gen)
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "est-ce que tu peux apprendre des choses?",  # French: no lexicon
                        "mode": "ask"}).json()
    assert calls.get("classified") and body["route"] == "about_product"


def test_supersede_paraphrase_uses_model_tiebreak(client, monkeypatch):
    """The 73-word stopword metric is gone: paraphrase supersede is a model
    judgment (same fact updated? YES/NO), language-independent."""
    c, engine = client
    pid = _mk(c, "audit-pack-2")
    c.post(f"/packs/{pid}/ask", json={"question": "i sell dunks low panda at 140", "mode": "teach"})
    real = engine.llm.generate
    def gen(prompt, *a, **k):
        if "update or replacement" in prompt:
            return "YES"
        return real(prompt, *a, **k)
    monkeypatch.setattr(engine.llm, "generate", gen)
    r = c.post(f"/packs/{pid}/ask",
               json={"question": "panda dunks going for 155 now", "mode": "teach"}).json()
    assert (r.get("replace_suggestions") or []), r      # model nominates only


def test_supersede_tiebreak_defaults_conservative(client, monkeypatch):
    """Unclear model output must NOT retire knowledge (silent-loss protection)."""
    c, engine = client
    pid = _mk(c, "audit-pack-3")
    c.post(f"/packs/{pid}/ask", json={"question": "jordan 4 bred restock is 210", "mode": "teach"})
    real = engine.llm.generate
    monkeypatch.setattr(engine.llm, "generate",
                        lambda p, *a, **k: "hmm maybe?" if "update or replacement" in p else real(p))
    r = c.post(f"/packs/{pid}/ask",
               json={"question": "jordan 1 bred toe is 180", "mode": "teach"}).json()
    assert not r.get("replace_suggestions")             # unclear output nominates nothing
    n = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=? AND superseded=1",
        (pid,)).fetchone()["c"]
    assert n == 0


# --------------------------------------------------------- v299 regression fix
def test_multiline_task_blob_is_answered_not_acked(client):
    """v299: 'Review the clause below...\\nCLAUSE: ...' was classified as a paste
    and answered 'Noted.' — frozen legal tasks scored 0.0 at 0.0s. Multi-line
    teach-classified turns must get a REAL answer plus the learn chip."""
    c, engine = client
    pid = _mk(c, "v299-pack")
    blob = ("Review the NDA clause below against our playbook.\n"
            "Return a JSON verdict with compliant true/false.\n"
            "CLAUSE: The term of this agreement is 5 years.")
    body = c.post(f"/packs/{pid}/ask", json={"question": blob, "mode": "auto"}).json()
    assert body.get("route") != "noted"
    assert body["answer"] != "Noted."               # a real generation attempt
    assert body.get("teach_suggestion")             # chip still offered
    # and nothing was learned without a click
    n = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=?", (pid,)).fetchone()["c"]
    assert n == 0


def test_single_line_fact_still_gets_ack(client):
    """The F48 protection stays for the case it was built for."""
    c, _ = client
    pid = _mk(c, "v299-pack-2")
    body = c.post(f"/packs/{pid}/ask",
                  json={"question": "Our return window is 45 days.", "mode": "auto"}).json()
    assert body["route"] == "noted"


def test_single_line_task_prompt_is_answered_not_acked(client):
    """v299 second regression shape: a 600-char single-LINE, multi-sentence task
    prompt ('Clause: ... Return a JSON verdict...') must be answered."""
    c, _ = client
    pid = _mk(c, "v299-pack-3")
    prompt = ("Clause: 'Each party shall protect Confidential Information for one year. "
              "This Agreement is governed by Delaware law. Breach entitles injunctive relief.' "
              "Review against the playbook. Return a JSON verdict with compliant true/false "
              "and a violations list.")
    body = c.post(f"/packs/{pid}/ask", json={"question": prompt, "mode": "auto"}).json()
    assert body.get("route") != "noted" and body["answer"] != "Noted."


def test_json_empty_arrays_survive_citation_cleanup(client, monkeypatch):
    """v299: '"violations": []' was stripped to '"violations":,' breaking the
    verdict JSON. Empty brackets after ':'/'=' are data, not citation junk."""
    c, engine = client
    pid = _mk(c, "v299-pack-4")
    c.post(f"/packs/{pid}/ask", json={"question": "governing law is Delaware.", "mode": "teach"})
    monkeypatch.setattr(engine.llm, "generate",
                        lambda *a, **k: '{"compliant": true, "violations": []} done []')
    body = c.post(f"/packs/{pid}/ask", json={"question": "verdict for the clause?", "mode": "ask"}).json()
    assert '"violations": []' in body["answer"]        # JSON preserved
    assert not body["answer"].rstrip().endswith("done []")  # trailing junk still stripped
