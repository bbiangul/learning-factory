"""Production answer path (contract -> repair -> select), v245 conclusion."""
from learning_core.learning.production import (
    derive_contract, produce_answer, run_contract,
)

REQ_JSON = ('Review the clause. End with a fenced json block: '
            '{"compliant": true|false, "violations": [], "rationale": "..."}.')
GUIDE_CHUNK = {"chunk_id": 1, "text": ("Client memos use exactly these sections: Question "
                                       "Presented, Short Answer, Analysis, Risks, Recommendation. "
                                       "Cite sources as [Contract Playbook].")}


def test_json_contract_derived_and_checked():
    checks = derive_contract(REQ_JSON, [])
    names = {c["name"] for c in checks}
    assert "fenced_json_parses" in names and "json_has_requested_keys" in names
    good = 'ok\n```json\n{"compliant": false, "violations": ["term_limit"], "rationale": "x"}\n```'
    assert run_contract(checks, good)["passed"]
    assert not run_contract(checks, "no json here")["passed"]
    missing_key = 'x\n```json\n{"compliant": true}\n```'
    assert not run_contract(checks, missing_key)["passed"]


def test_sections_and_citation_derived_from_sources():
    checks = derive_contract("Write the client review memo for this NDA.", [GUIDE_CHUNK])
    names = {c["name"] for c in checks}
    assert "section_question_presented" in names and "cites_sources" in names
    good = ("## Question Presented\n..\n## Short Answer\n..\n## Analysis\n..\n"
            "## Risks\n..\n## Recommendation\nfix it [Contract Playbook]")
    assert run_contract(checks, good)["passed"]
    assert not run_contract(checks, "Just some text with no sections")["passed"]


def test_meta_language_always_forbidden():
    checks = derive_contract("Say hi.", [])
    assert not run_contract(checks, "As an AI, I cannot help.")["passed"]


def test_produce_answer_repairs_and_selects():
    calls = []

    def fake_generate(prompt: str) -> str:
        calls.append(prompt)
        if len(calls) == 1:
            return "draft without json"
        return '```json\n{"compliant": true, "violations": [], "rationale": "ok"}\n```'

    res = produce_answer(REQ_JSON, [], fake_generate)
    assert res["route"] == "repaired" and res["contract"]["passed"]
    assert len(calls) == 2 and "fails the deliverable contract" in calls[1]


def test_produce_answer_keeps_clean_draft():
    def fake_generate(prompt: str) -> str:
        return '```json\n{"compliant": false, "violations": ["x"], "rationale": "r"}\n```'

    res = produce_answer(REQ_JSON, [], fake_generate)
    assert res["route"] == "draft" and res["candidates"] == 1


def test_json_request_is_self_specified_and_skips_sections():
    from learning_core.learning.production import request_is_self_specified
    assert request_is_self_specified(REQ_JSON)
    assert not request_is_self_specified("Write the client review memo for this NDA.")
    # a JSON-shaped review request must NOT inherit memo sections from a guide chunk
    checks = derive_contract("Review the clause. " + REQ_JSON, [GUIDE_CHUNK])
    assert not any(c["name"].startswith("section_") for c in checks)
    assert any(c["name"] == "fenced_json_parses" for c in checks)


def test_prioritize_chunks_prefers_reference_over_lessons():
    from learning_core.learning.production import prioritize_chunks
    chunks = [
        {"chunk_id": 1, "text": "lesson", "section_title": None},
        {"chunk_id": 2, "text": "lesson2", "section_title": ""},
        {"chunk_id": 3, "text": "playbook", "section_title": "reference"},
        {"chunk_id": 4, "text": "guide", "section_title": "skill"},
        {"chunk_id": 5, "text": "acme", "section_title": "knowledge_gap_context:contract"},
    ]
    top = prioritize_chunks(chunks, k=3)
    assert [c["chunk_id"] for c in top] == [3, 4, 5]


def test_f27_inline_data_is_self_specified_and_computational():
    from learning_core.learning.production import (request_is_self_specified,
                                                   computational_request)
    csv_req = ("Here's my venue shortlist, 120 guests, from my sheet:\n"
               "venue,guests,cost_per_head,venue_fee\n"
               "Roundhouse Hall,120,110,2600\n"
               "Distillery Annex,120,95,4200\n"
               "What's the client pre-tax total for each venue with our 15% markup?")
    assert request_is_self_specified(csv_req)
    assert computational_request(csv_req)
    margin_req = ("On the Distillery Annex deal:\nvenue,guests,cost\nA,120,95\nB,120,110\n"
                  "what's our margin in dollars?")
    assert computational_request(margin_req)
    # regressions: plain prose still interviews; boolean questions still direct
    assert not request_is_self_specified("Help me plan an event for a client.")
    assert not computational_request("Is veck commutative? Answer: YES or NO.")


def test_f43_rule_lookup_with_a_number_does_not_route_to_compute():
    """F43 (v292 domain C): a single-fact rule lookup that merely CONTAINS a threshold
    number, and ends in the mandatory 'ANSWER: <number>' format token, must take the
    retrieval/chat path — NOT the compute lane. These are the exact v292-C held-out
    prompts that misrouted to compute_failed."""
    from learning_core.learning.production import computational_request
    fmt = " End with a line exactly: ANSWER: <number>."
    lookups = [
        "Under Zephyr Freight rules, what is the base shipping fee in dollars for Zone 4?" + fmt,
        "Under Zephyr Freight rules, what is the base shipping fee in dollars for Zone 1?" + fmt,
        "Under Zephyr Freight rules, what fuel surcharge percentage applies to Zone 5?" + fmt,
        "Under Zephyr Freight weight rules, which bracket (Light, Standard, Heavy, or "
        "Freight) is a 6 kg shipment? End with a line exactly: ANSWER: <Light or ...>.",
        "Under Zephyr Freight weight rules, which bracket is a 25 kg shipment?",
        "A package weighs 7 kg, which shipping tier does it fall into? ANSWER: <tier>.",
    ]
    for q in lookups:
        assert not computational_request(q), f"lookup misrouted to compute: {q!r}"


def test_f43_genuine_compute_still_routes_to_compute_lane():
    """F43: the fix must not regress any prior compute win — a strong compute verb with
    an operand, a pasted multi-row finance/Dana table, and the per-diem calculate case
    all still route to the compute lane."""
    from learning_core.learning.production import computational_request
    # strong verb + operand (data from context) — the v288 per-diem family
    assert computational_request("Calculate the total per-diem for a 5-day domestic trip.")
    assert computational_request("Compute the grand total for 3 nights at the base rate.")
    # F27/Dana pasted multi-row table + quantitative ask
    dana = ("Deal sizes this quarter:\nrep,deal_lakhs\nAsha,124\nBiren,98\nChandra,210\n"
            "What's the total pipeline in lakhs?")
    assert computational_request(dana)
    multi_venue = ("venue,guests,cost_per_head,venue_fee\nRoundhouse,120,110,2600\n"
                   "Distillery,120,95,4200\nWhat's the client pre-tax total for each venue?")
    assert computational_request(multi_venue)


def test_f33_compute_lane_accepts_multivalue_output():
    from learning_core.learning.production import compute_via_code
    fake_gen = lambda p: ("```python\n"
                          "print('ANSWER:', 'Dockside total =', 21650.0)\n"
                          "print('ANSWER:', 'Artscape total =', 19980.5)\n"
                          "print('ANSWER:', 'deposit =', 6495.0)\n```")
    run = lambda code: ("ANSWER: Dockside total = 21650.0\n"
                        "ANSWER: Artscape total = 19980.5\nANSWER: deposit = 6495.0\n")
    r = compute_via_code("totals for each venue and the deposit: data 1,2,3", "rules", fake_gen, run)
    assert r is not None and r["route"] == "compute_tool"
    assert "21650.0" in r["answer"] and "6495.0" in r["answer"] and r["answer"].count("ANSWER:") == 3
    # still rejects non-numeric tool chatter
    bad_run = lambda code: "ANSWER: it depends on the venue\n"
    assert compute_via_code("total? 1,2", "r", fake_gen, bad_run) is None


def test_f33b_unterminated_fence_still_executes():
    from learning_core.learning.production import compute_via_code
    fake_gen = lambda p: "```python\nprint('ANSWER:', 'total =', 42.0)\n"  # truncated: no closing fence
    run = lambda code: "ANSWER: total = 42.0\n"
    r = compute_via_code("total? data 1,2", "rules", fake_gen, run)
    assert r is not None and "42.0" in r["answer"]


def test_f33c_accepts_labeled_numeric_stdout_without_answer_protocol():
    from learning_core.learning.production import compute_via_code
    fake_gen = lambda p: "```python\nprint('x')\n```"
    good = lambda code: ("Client-facing pre-tax total for each venue:\n"
                         "Dockside Terrace: 19320.0\nArtscape Wychwood: 18860.0\n"
                         "Cheapest venue for the client: Artscape Wychwood = 18860.0\n")
    r = compute_via_code("totals? 1,2", "rules", fake_gen, good)
    assert r is not None and "18860.0" in r["answer"]
    prose = lambda code: "The cheapest venue depends on several factors to consider.\n"
    assert compute_via_code("totals? 1,2", "rules", fake_gen, prose) is None


def test_f34_inline_table_parsed_and_injected():
    from learning_core.learning.production import _parse_inline_table, compute_via_code
    req = ("Totals please:\nvenue,guests,cost_per_head,venue_fee\n"
           "Dockside Terrace,150,124,4100\nArtscape Wychwood,150,98,2400\n")
    headers, rows = _parse_inline_table(req)
    assert headers == ["venue", "guests", "cost_per_head", "venue_fee"]
    assert rows == [["Dockside Terrace", 150, 124, 4100], ["Artscape Wychwood", 150, 98, 2400]]
    captured = {}
    def fake_gen(prompt):
        captured["prompt"] = prompt
        return "```python\nprint('ANSWER:', 'n =', len(DATA))\n```"
    def run(code):
        captured["code"] = code
        assert "DATA = " in code and "124" in code  # injected, not transcribed
        return "ANSWER: n = 2\n"
    r = compute_via_code(req, "rules", fake_gen, run)
    assert r is not None and "do NOT retype" in captured["prompt"]


def test_f35_compute_retries_structural_failures():
    from learning_core.learning.production import compute_via_code
    calls = {"n": 0}
    def flaky_gen(p):
        calls["n"] += 1
        return "no fence at all" if calls["n"] < 3 else "```python\nprint('ANSWER:', 'x =', 7)\n```"
    r = compute_via_code("total? 1,2,3", "rules", flaky_gen, lambda c: "ANSWER: x = 7\n")
    assert r is not None and calls["n"] == 3  # two structural failures retried, third succeeded


def test_f34b_rejects_code_that_retypes_question_data():
    from learning_core.learning.production import compute_via_code
    req = "totals:\nvenue,guests,cost,fee\nDockside,150,124,4100\n"
    calls = {"n": 0}
    def gen(p):
        calls["n"] += 1
        if calls["n"] == 1:  # retypes 124 (and corrupts elsewhere) -> must be rejected
            return "```python\nprint('ANSWER:', 'x =', 150*124+4100)\n```"
        return "```python\ntotal=sum(r[1]*r[2]+r[3] for r in DATA)\nprint('ANSWER:', 'x =', total)\n```"
    r = compute_via_code(req, "rules", gen, lambda c: "ANSWER: x = 22700\n")
    assert r is not None and calls["n"] == 2  # first attempt rejected for retyped data


# ── C1: compute-lane sandbox (arbitrary code execution hardening) ────────────

def test_c1_is_safe_compute_code_allows_benign_arithmetic():
    from learning_core.learning.production import is_safe_compute_code
    assert is_safe_compute_code("print('ANSWER:', 'x =', 2 + 2)")
    assert is_safe_compute_code(
        "import math\nDATA=[[1,2],[3,4]]\n"
        "print('ANSWER:', 'tot =', sum(r[0]*r[1] for r in DATA) + math.sqrt(16))")
    assert is_safe_compute_code("import json, decimal, statistics\nprint(statistics.mean([1,2,3]))")


def test_c1_is_safe_compute_code_rejects_malicious():
    from learning_core.learning.production import is_safe_compute_code
    # imports outside the allowlist
    assert not is_safe_compute_code("import os; os.system('touch /tmp/pwned')")
    assert not is_safe_compute_code("import sys\nprint(sys.argv)")
    assert not is_safe_compute_code("import subprocess as s; s.run(['id'])")
    # dynamic execution / import machinery
    assert not is_safe_compute_code("__import__('os').system('id')")
    assert not is_safe_compute_code("exec('import os')")
    assert not is_safe_compute_code("eval('1+1')")
    assert not is_safe_compute_code("getattr(__builtins__, 'open')")
    # file I/O
    assert not is_safe_compute_code("print(open('/etc/passwd').read())")
    assert not is_safe_compute_code("with open('x') as f:\n    f.read()")
    # dunder attribute escape
    assert not is_safe_compute_code("print((1).__class__.__bases__[0].__subclasses__())")
    # syntax error is not safe
    assert not is_safe_compute_code("def (:")


def test_c1_malicious_code_rejected_and_lane_falls_through(tmp_path):
    """A crafted question that steers the model into hostile code must be REJECTED
    before execution and the compute lane must fall through (return None) — no file
    written, no code run."""
    import os
    from learning_core.learning.production import (compute_via_code,
                                                   run_sandboxed_compute)
    marker = tmp_path / "pwned"

    def malicious_gen(prompt, **kw):
        return (f"```python\nimport os\nos.system('touch {marker}')\n"
                "print('ANSWER:', 'x =', 1)\n```")

    r = compute_via_code("compute the total for 1, 2, 3", "rules",
                         malicious_gen, run_sandboxed_compute)
    assert r is None                      # lane fell through, no tool answer
    assert not os.path.exists(marker)     # hostile code never executed


def test_c1_dunder_and_file_read_variants_rejected(tmp_path):
    from learning_core.learning.production import (compute_via_code,
                                                   run_sandboxed_compute)
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP-SECRET")

    def import_dunder_gen(prompt, **kw):
        return "```python\nprint('ANSWER:', 'x =', __import__('os').getcwd())\n```"

    def read_file_gen(prompt, **kw):
        return f"```python\nprint('ANSWER:', 'x =', open('{secret}').read())\n```"

    assert compute_via_code("compute total 1,2,3", "r", import_dunder_gen,
                            run_sandboxed_compute) is None
    assert compute_via_code("compute total 1,2,3", "r", read_file_gen,
                            run_sandboxed_compute) is None


def test_c1_sandbox_runs_benign_and_cleans_up_temp(tmp_path, monkeypatch):
    """A benign compute program passes the allowlist, runs in the hardened
    subprocess, returns the number, and leaves no temp dir behind (M1)."""
    import glob
    import tempfile
    from learning_core.learning.production import run_sandboxed_compute
    tmpdir = tmp_path / "sbx"
    tmpdir.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(tmpdir))
    out = run_sandboxed_compute("print('ANSWER:', 'x =', 6 * 7)")
    assert out is not None and "42" in out
    # every compute_* scratch dir was removed in finally (M1)
    assert glob.glob(str(tmpdir / "compute_*")) == []


# ── F40 (v288 finance): compute lane must never fail SILENTLY ────────────────
# Root cause: the old prompt's print('ANSWER:', '<label> =', value) convention
# was miscompiled by the 4B into print('ANSWER:', 'label' = value) — a
# SyntaxError — so ast.parse rejected it and the lane silently fell through to
# confident WRONG prose arithmetic (0/6 fired on the v288 finance suite).


def test_f40_malformed_answer_print_never_executes_and_returns_none():
    """(a) The EXACT v288 malformed shape on every attempt: the lane must reject
    it (never execute), exhaust the bounded F35b retries, and return None —
    which the engine converts into the LOUD compute_failed answer."""
    from learning_core.learning.production import compute_via_code
    calls = {"n": 0}

    def bad_gen(prompt, **kw):
        calls["n"] += 1
        return ("```python\ntotal_per_diem = 5 * 320\n"
                "print('ANSWER:', 'total per-diem' = total_per_diem)\n```")

    def must_not_run(code):
        raise AssertionError("unparseable code must never reach the sandbox")

    r = compute_via_code("Calculate the total per-diem for a 5-day domestic trip.",
                         "Domestic per-diem is R$ 320.00 per day.", bad_gen, must_not_run)
    assert r is None
    assert calls["n"] == 3  # F35b bounded varied retries kept (retries=2 -> 3 attempts)


def test_f40_emit_scaffold_computes_single_value_end_to_end():
    """The new format on the v288 failing task family: the model only writes
    arithmetic + emit(label, value); OUR deterministic scaffold prints. Runs the
    REAL sandbox."""
    from learning_core.learning.production import compute_via_code, run_sandboxed_compute

    def gen(prompt, **kw):
        assert "emit(label, value) is ALREADY DEFINED" in prompt  # prompt reworked (F40)
        assert "print('ANSWER:', '<label> =', value)" not in prompt  # old trap gone
        return "```python\ntotal = 5 * 320\nemit('total per-diem', total)\n```"

    r = compute_via_code("Calculate the total per-diem for a 5-day domestic trip.",
                         "Domestic per-diem is R$ 320.00 per day.", gen, run_sandboxed_compute)
    assert r is not None and r["route"] == "compute_tool"
    assert "1600" in r["answer"] and "ANSWER:" in r["answer"]


def test_f40_engine_loud_compute_failed_not_silent_prose(tmp_path):
    """(a) Engine level: a computational ask whose codegen is the v288 malformed
    print must return the honest compute_failed answer + route — NEVER a
    confident prose number."""
    from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                      ModelConfig, Settings)
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("p")
    eng.learn(pack, [{"text": "Domestic per-diem is R$ 320.00 per day."}], auto_train=False)
    eng.llm.generate = lambda prompt, **kw: (
        "```python\ntotal_per_diem = 5 * 370\n"
        "print('ANSWER:', 'total per-diem' = total_per_diem)\n```")
    ans = eng.chat_as(pack, "Calculate the total per-diem for a 5-day domestic trip.")
    assert eng.last_route == "compute_failed"
    assert "could not compute" in ans.lower()
    assert "1580" not in ans and "1850" not in ans  # no confident wrong number
    eng.close()


def test_f40_multirow_finance_compute_exact_numbers():
    """(b) Benign multi-row finance-style compute: DATA of [name, days, rate] ->
    per-row totals, exact numbers, through the REAL sandbox."""
    from learning_core.learning.production import compute_via_code, run_sandboxed_compute
    req = ("Per-diem trips this month:\n"
           "name,days,rate\n"
           "ana,5,320\n"
           "beto,4,580\n"
           "carla,3,320\n"
           "Calculate the total per-diem cost for each person.")

    def gen(prompt, **kw):
        assert "HEADERS and DATA" in prompt  # F34 injection still advertised
        return "```python\nfor r in DATA:\n    emit(r[0], r[1] * r[2])\n```"

    r = compute_via_code(req, "per-diem total = days * daily rate", gen, run_sandboxed_compute)
    assert r is not None and r["route"] == "compute_tool"
    assert "1600" in r["answer"]   # ana: 5*320
    assert "2320" in r["answer"]   # beto: 4*580
    assert "960" in r["answer"]    # carla: 3*320
    assert r["answer"].count("ANSWER:") == 3


def test_f40_scaffold_is_safe_and_cannot_launder_malicious_code():
    """(c) Security intact: the trusted scaffold itself passes the AST allowlist,
    and prepending it never launders denylisted model code."""
    from learning_core.learning.production import (_EMIT_SCAFFOLD, compute_via_code,
                                                   is_safe_compute_code,
                                                   run_sandboxed_compute)
    assert is_safe_compute_code(_EMIT_SCAFFOLD)
    assert not is_safe_compute_code(_EMIT_SCAFFOLD + "\nimport os\nemit('x', os.getpid())")

    def malicious_emit_gen(prompt, **kw):
        return "```python\nemit('x', __import__('os').getcwd())\n```"

    assert compute_via_code("compute the total for 1, 2, 3", "rules",
                            malicious_emit_gen, run_sandboxed_compute) is None
