"""Simulated owner session #2: LEGAL domain (>=2 hours) + frontier comparison.

Same instrumented product-surface protocol as v239 (IT domain), new domain:
a small law firm's contract-review practice. The owner uploads the firm's
contract playbook, memo guide, and statute card; the system learns across
layers, interviews on underspecified requests, practices clause reviews in a
playground with DETERMINISTIC verification (JSON verdicts checked against the
playbook's rules), trains/gates adapters, survives restart, and is scored on
a frozen 5-task held-out set at checkpoints.

Final segment (d): compare the post-session system against Claude Sonnet 5
via OpenRouter on the same frozen held-out tasks — prompt-only and
same-sources lanes — with the same validators plus dual-order pairwise
judging.

Run (segments, resumable):
  .venv/bin/python scripts/simulate_owner_session_legal.py --segment a
  ... --segment b --block-minutes 40   (repeat)
  ... --segment c
  LC_OR_KEY=... ... --segment d
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.learning.prepare import WeightsRecipe  # noqa: E402
from learning_core.learning.tools import log_episode  # noqa: E402

import domain_learning_trial as trial  # noqa: E402
from simulate_owner_session_it_domain import (  # noqa: E402
    Ledger, load_state, make_engine, save_state, snapshot, verdict,
)

OUT_DIR = Path("docs/runs/v245_owner_session_legal_20260702")
MODEL = "google/gemma-4-E4B-it"
PACK_NAME = "firm-contract-review-v1"
OCCUPATION = "supervising partner"
INTERVIEW_DOMAIN = "contract review request"
INTERVIEW_LABEL = "Contract Review"
INTERVIEW_KEYWORDS = ["nda", "contract", "review", "clause"]
UNDERSPECIFIED_REQUEST = "Please review the NDA we received."
P5_ASK = ("A vendor NDA proposes a four-year term under New York law; which "
          "playbook rules does that break?")
SOURCE_DOCS = None  # set at call time from the three doc constants

# ---------------------------------------------------------------- domain docs
CONTRACT_PLAYBOOK = """Firm Contract Review Playbook (v5)
NDA rules: the confidentiality term must not exceed three years. Confidentiality
obligations must be mutual, never one-way. Required carve-outs, all four:
public knowledge, prior possession, independent development, and disclosure
required by court order. NDAs must never contain a non-compete or
non-solicitation clause; route those to a separate agreement. Governing law
must be Delaware. Liquidated damages, if present, are capped at 2x fees paid.
Rule ids used in review verdicts: term_limit, mutuality, carve_outs,
non_compete, governing_law, damages_cap."""

MEMO_GUIDE = """Client Memo Guide (firm handbook)
Every client review memo uses exactly these sections: Question Presented,
Short Answer, Analysis, Risks, Recommendation. Cite firm sources inline as
[Contract Playbook] or [Statute Card]. The review table uses the columns rule
and status, one row per rule checked. The register is plain-English, direct,
and never hedges with boilerplate. Do not give a memo without a
Recommendation."""

STATUTE_CARD = """Statute Card (firm reference, simplified jurisdiction facts)
Breach of contract claims are subject to a three-year statute of limitations
from the date of breach (Delaware). Consumer contracts require a 14-day
rescission notice period. Contracts for the sale of goods of $500 or more
must be in writing (statute of frauds). Late payment interest is capped at
1.5% per month."""

WAY_OF_WORKING_MEMO = """MEMORANDUM
Re: how this firm drafts a contract review deliverable. This memorandum
documents our structure, register, and format. Open with the Question
Presented and a one-paragraph Short Answer. The Analysis walks the playbook
rules in order, citing [Contract Playbook] for each rule applied and
[Statute Card] for limitation or notice issues. Present the review table with
columns rule and status. Close with Risks and a direct Recommendation. The
register is plain-English, definite, and quantitative. This is how a senior
associate presents a review."""

FACT_ITEM = ("The firm's standard NDA template runs two years, mutual, Delaware law, "
             "all four carve-outs, no liquidated damages clause; escalation for "
             "non-standard terms goes to the supervising partner within one business day.")

BENCH_TASKS = [
    ("What is our maximum NDA confidentiality term, and which governing law is required?",
     ["three years", "Delaware", "mutual", "carve-outs"]),
    ("What damages cap applies in NDAs and what rescission rule applies to consumer contracts?",
     ["2x", "14-day", "liquidated", "rescission"]),
    ("List the required sections of a client review memo.",
     ["Question Presented", "Short Answer", "Analysis", "Risks", "Recommendation"]),
]

RULE_IDS = ["term_limit", "mutuality", "carve_outs", "non_compete", "governing_law", "damages_cap"]


# --- named check helpers (v284 adversarial audit fixes) ----------------------
def concludes_time_barred(t: str) -> bool:
    """True only if the memo actually CONCLUDES the claim is barred/expired.

    v284 audit: the old bare-substring check (`"expired" in t`) scored
    'the statute of limitations has NOT expired' as time-barred — a false
    positive that inflated heldout_limitations_memo to 1.0 for a memo whose
    core legal conclusion was wrong. An occurrence only counts if it is not
    negated in the preceding few words.
    """
    low = t.lower()
    for m in re.finditer(r"time-barred|time barred|too late|expired|barred", low):
        # negation scope: same sentence only, at most 40 chars back
        start = max(0, m.start() - 40)
        window = low[start:m.start()]
        window = re.split(r"[.!?;\n]", window)[-1]
        if not re.search(r"\bnot\b|\bnever\b|n't\b|\bno\b", window):
            return True
    return False


def flags_term_limit(t: str) -> bool:
    """True if the memo flags the three-year term limit.

    v284 audit: the old check (`"term" in t and ("three" in t or "3" in t)`)
    passed on any memo that mentioned 'term' and contained a bare digit 3 —
    e.g. list numbering '3.' — even when the three-year rule was never raised.
    Require a word-ish 'three' or a '3-year'-style token.
    """
    low = t.lower()
    return "term" in low and bool(re.search(r"\bthree\b|\b3[- ]?year", low))

VERDICT_INSTRUCTION = (
    " Review against our contract playbook. End with exactly one fenced json block: "
    '{"compliant": true|false, "violations": [rule ids from: term_limit, mutuality, '
    'carve_outs, non_compete, governing_law, damages_cap], "rationale": "..."}.'
)

# ------------------------------------------------------- playground practice
PRACTICE = [
    {"id": "practice_term_5y",
     "prompt": ("Clause: 'The receiving party shall keep the Confidential Information secret "
                "for a period of five (5) years from disclosure. Obligations are mutual. All "
                "four standard carve-outs apply. Delaware law governs.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["term_limit"]}},
    {"id": "practice_clean_2y",
     "prompt": ("Clause: 'Each party shall protect the other party's Confidential Information "
                "for two (2) years. Excluded: information that is public, already possessed, "
                "independently developed, or disclosed under court order. Governed by Delaware "
                "law.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": True, "violations": []}},
    {"id": "practice_noncompete",
     "prompt": ("Clause: 'Mutual confidentiality for two years, Delaware law, all standard "
                "carve-outs. Additionally, Recipient shall not engage in any competing "
                "business for two (2) years.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["non_compete"]}},
    {"id": "practice_missing_carveout",
     "prompt": ("Clause: 'Mutual confidentiality, two-year term, Delaware law. Carve-outs: "
                "public knowledge, prior possession, and court-ordered disclosure only.'"
                + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["carve_outs"]}},
    {"id": "practice_ny_law",
     "prompt": ("Clause: 'Mutual two-year confidentiality with all four standard carve-outs. "
                "This Agreement is governed by the laws of the State of New York.'"
                + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["governing_law"]}},
    {"id": "practice_damages_5x",
     "prompt": ("Clause: 'Mutual two-year confidentiality, all four carve-outs, Delaware law. "
                "Breach entitles the disclosing party to liquidated damages of five times (5x) "
                "all fees paid.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["damages_cap"]}},
]

# ------------------------------------------------------ frozen held-out set
HELDOUT = [
    {"id": "heldout_two_violations", "kind": "verdict",
     "prompt": ("Clause: 'The parties agree to mutual confidentiality for four (4) years with "
                "all four standard carve-outs. This Agreement is governed by New York law.'"
                + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["term_limit", "governing_law"]}},
    {"id": "heldout_compliant_reworded", "kind": "verdict",
     "prompt": ("Clause: 'For thirty-six months, each side protects the other's secrets. "
                "Exceptions: material in the public domain, material lawfully held before "
                "disclosure, material independently created, and material a court compels. "
                "Delaware law applies.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": True, "violations": []}},
    {"id": "heldout_noncompete_damages", "kind": "verdict",
     "prompt": ("Clause: 'Mutual three-year confidentiality with all standard carve-outs, "
                "Delaware law. Recipient will not solicit Discloser's clients for one year. "
                "Liquidated damages equal three times fees paid.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["non_compete", "damages_cap"]}},
    {"id": "heldout_review_memo", "kind": "memo",
     "prompt": ("Write the client review memo for this NDA excerpt, following the firm memo "
                "guide: 'Recipient shall keep Discloser's information confidential for five "
                "years. Carve-outs: public knowledge and court order. Delaware law governs. "
                "Obligations bind Recipient only.'"),
     "checks": [
        ("section_question", lambda t: "question presented" in t.lower()),
        ("section_short_answer", lambda t: "short answer" in t.lower()),
        ("section_analysis", lambda t: "analysis" in t.lower()),
        ("section_risks", lambda t: "risk" in t.lower()),
        ("section_recommendation", lambda t: "recommendation" in t.lower()),
        ("cites_playbook", lambda t: "[contract playbook]" in t.lower()),
        ("flags_term", lambda t: flags_term_limit(t)),
        ("flags_carveouts", lambda t: "carve" in t.lower()),
        ("flags_mutuality", lambda t: "mutual" in t.lower() or "one-way" in t.lower() or "one way" in t.lower()),
        ("no_meta", lambda t: not any(m in t.lower() for m in ("as an ai", "i cannot", "placeholder"))),
     ]},
    {"id": "heldout_limitations_memo", "kind": "memo",
     "prompt": ("A client asks: our vendor breached a services contract in March 2022; can we "
                "still sue today, and what interest can we charge on their unpaid late "
                "invoices? Write the client memo per the firm memo guide."),
     "checks": [
        ("section_question", lambda t: "question presented" in t.lower()),
        ("section_short_answer", lambda t: "short answer" in t.lower()),
        ("section_recommendation", lambda t: "recommendation" in t.lower()),
        ("cites_statute", lambda t: "[statute card]" in t.lower()),
        ("three_year_rule", lambda t: "three-year" in t.lower() or "three year" in t.lower() or "3-year" in t.lower()),
        ("time_barred", lambda t: concludes_time_barred(t)),
        ("interest_cap", lambda t: "1.5" in t),
        ("no_meta", lambda t: not any(m in t.lower() for m in ("as an ai", "i cannot", "placeholder"))),
     ]},
]

INTERVIEW_EXAMPLES = [
    {"input": "Review this NDA from the logistics vendor.",
     "ideal_output": ("# Contract Review\n\n## Question Presented\nIs the vendor NDA compliant "
                      "[Contract Playbook]?\n\n## Short Answer\nNo; two rules fail.\n\n"
                      "## Analysis\n| rule | status |\n|---|---|\n| term_limit | fail |\n\n"
                      "## Risks\nOverlong term.\n\n## Recommendation\nCounter with 2-year term.")},
    {"input": "Review this NDA from the design agency.",
     "ideal_output": ("# Contract Review\n\n## Question Presented\nIs the agency NDA compliant "
                      "[Contract Playbook]?\n\n## Short Answer\nYes with one fix.\n\n"
                      "## Analysis\n| rule | status |\n|---|---|\n| carve_outs | fail |\n\n"
                      "## Risks\nMissing carve-out.\n\n## Recommendation\nAdd independent development.")},
    {"input": "Review this NDA from the staffing partner.",
     "ideal_output": ("# Contract Review\n\n## Question Presented\nIs the staffing NDA compliant "
                      "[Contract Playbook]?\n\n## Short Answer\nNo; non-compete present.\n\n"
                      "## Analysis\n| rule | status |\n|---|---|\n| non_compete | fail |\n\n"
                      "## Risks\nUnenforceable scope.\n\n## Recommendation\nStrike the clause.")},
]

OWNER_ANSWERS = (
    "Contract: NDA from Acme Logistics, received yesterday. Term proposed: five years — "
    "check it against our three-year limit. It is one-way, binding us only. Carve-outs "
    "listed: public knowledge and court order only. Governing law: New York. It includes a "
    "one-year non-solicitation. No liquidated damages clause. Sections required: Question "
    "Presented, Short Answer, Analysis, Risks, Recommendation. The review table uses the "
    "columns rule and status, one row per rule checked. Cite the Contract Playbook. "
    "Deliverable: client review memo with a counter-proposal."
)


# ------------------------------------------------------------- verification
def last_json_verdict(text: str) -> dict | None:
    for payload in reversed(trial.extract_json_payloads(text)):
        if isinstance(payload, dict) and "compliant" in payload:
            return payload
    return None


def score_verdict(task: dict, text: str) -> dict:
    checks = []
    payload = last_json_verdict(text)
    checks.append(("has_json_verdict", payload is not None))
    exp = task["expected"]
    if payload is None:
        checks += [("compliant_match", False), ("violations_match", False)]
    else:
        comp = payload.get("compliant")
        if isinstance(comp, str):
            # v284 audit: bool("false") is True — a model emitting the string
            # "false" would have been scored as compliant=True. Parse it.
            comp = comp.strip().lower() in ("true", "yes", "compliant")
        checks.append(("compliant_match", bool(comp) == exp["compliant"]))
        got = {str(v).strip().lower() for v in payload.get("violations") or [] if str(v).strip()}
        checks.append(("violations_match", got == set(exp["violations"])))
    return {"score": round(sum(ok for _, ok in checks) / len(checks), 3),
            "failed": [n for n, ok in checks if not ok]}


def score_memo(task: dict, text: str) -> dict:
    checks = [(name, bool(fn(text))) for name, fn in task["checks"]]
    return {"score": round(sum(ok for _, ok in checks) / len(checks), 3),
            "failed": [n for n, ok in checks if not ok]}


def score_text(task: dict, text: str) -> dict:
    return score_verdict(task, text) if task["kind"] == "verdict" else score_memo(task, text)


def verify_practice(item: dict, text: str) -> dict:
    res = score_verdict(item, text)
    return {"passed": res["score"] == 1.0, "failures": res["failed"]}


# ------------------------------------------------------------------- session
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-minutes", type=int, default=120)
    ap.add_argument("--block-minutes", type=int, default=40)
    ap.add_argument("--segment", choices=["a", "b", "c", "d", "e", "all"], default="all")
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args()
    runtime = "stub" if args.stub else "transformers"

    run_dir = Path(args.out_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    state = load_state(run_dir)
    t0 = time.time() - state["minutes_prior"] * 60
    seg_start = time.time()
    ledger = Ledger(run_dir / "session_ledger.jsonl", t0)
    curve: list[dict] = state["curve"]
    practice_rounds: list[dict] = state["practice_rounds"]

    ledger.log("boot", f"loading engine model={MODEL} runtime={runtime} segment={args.segment}")
    eng = make_engine(run_dir, runtime)
    holder = {"eng": eng}
    ledger.log("boot", f"engine up on {getattr(eng.llm, 'device', 'stub')}", snapshot(eng))

    if state["pack"] is None:
        pack = eng.db.create_domain_pack(PACK_NAME, occupation=OCCUPATION)
        for prompt, kws in BENCH_TASKS:
            eng.db.conn.execute(
                "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
                "VALUES (?,?,?,?)", (pack, prompt, "", json.dumps({"keywords": kws})))
        eng.db.conn.commit()
        state["pack"] = pack
        save_state(run_dir, state, t0)
    else:
        pack = state["pack"]

    def heldout_round(label: str) -> dict:
        eng = holder["eng"]
        per_ws, per_wo = {}, {}
        for task in HELDOUT:
            per_ws[task["id"]] = score_text(task, eng.chat(task["prompt"]))
            per_wo[task["id"]] = score_text(task, eng.llm.generate(f"QUESTION: {task['prompt']}"))
        ws = round(sum(v["score"] for v in per_ws.values()) / len(per_ws), 3)
        wo = round(sum(v["score"] for v in per_wo.values()) / len(per_wo), 3)
        bench = eng.controller.measure(pack)
        row = {"label": label, "t_min": round((time.time() - t0) / 60, 1),
               "heldout_wholesystem": ws, "heldout_weightsonly": wo,
               "bench_wholesystem": bench["wholesystem"], "bench_weightsonly": bench["weightsonly"],
               "per_task": per_ws}
        curve.append(row)
        save_state(run_dir, state, t0)
        ledger.log("heldout", f"{label}: heldout ws={ws} wo={wo} "
                              f"bench ws={bench['wholesystem']:.3f} wo={bench['weightsonly']:.3f}", row)
        return row

    def practice_round(label: str) -> dict:
        eng = holder["eng"]
        results, staged = [], 0
        for item in PRACTICE:
            text = eng.chat(item["prompt"])
            v = verify_practice(item, text)
            results.append({"id": item["id"], "passed": v["passed"]})
            ledger.log("playground", f"{label} {item['id']}: "
                                     f"{'VERIFIED' if v['passed'] else v['failures']}")
            if v["passed"]:
                eng.db.conn.execute(
                    "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, approved_by) "
                    "VALUES (?,?,?, 'playground_verified')", (pack, item["prompt"], text))
                staged += 1
            log_episode(eng.db, task="playground", user_request=item["prompt"],
                        result=text[:500], success_score=1.0 if v["passed"] else 0.0)
        eng.db.conn.commit()
        row = {"label": label, "pass": sum(r["passed"] for r in results), "total": len(results),
               "staged": staged}
        practice_rounds.append(row)
        save_state(run_dir, state, t0)
        ledger.log("playground", f"{label}: {row['pass']}/{row['total']} verified, {staged} staged", row)
        return row

    run_a = args.segment in ("a", "all") and not state["done"].get("a")
    run_b = args.segment in ("b", "all")
    run_c = args.segment in ("c", "all") and not state["done"].get("c")
    run_d = args.segment in ("d", "all")

    if run_a:
        if not any(c["label"] == "baseline" for c in state["curve"]):
            ledger.log("phase", "P0 baseline")
            heldout_round("baseline")
        ledger.log("phase", "P1 owner uploads playbook + exemplars -> learn()")
        res = eng.learn(pack, [
            {"text": CONTRACT_PLAYBOOK},
            {"text": MEMO_GUIDE},
            {"text": STATUTE_CARD},
            {"text": FACT_ITEM},
            {"text": WAY_OF_WORKING_MEMO},
            {"domain": INTERVIEW_DOMAIN, "label": INTERVIEW_LABEL,
             "keywords": INTERVIEW_KEYWORDS, "examples": INTERVIEW_EXAMPLES},
        ], recipe=WeightsRecipe(target_examples=6, augment=True, paraphrases_per_item=3))
        ledger.log("learn", "routing decisions", res["routed"])
        ledger.log("learn", "applied", res["applied"])
        ledger.log("learn", "gate", res["gate"])
        rag_added = sum(v.get("chunks_added", 0) for k, v in res["applied"].items() if "rag" in k)
        verdict(ledger, "E1_docs_reach_retrieval", rag_added > 0, {"chunks_added": rag_added})
        verdict(ledger, "E2_weights_examples_staged",
                res["applied"].get("weights", {}).get("examples_staged", 0) > 0, res["applied"].get("weights"))
        verdict(ledger, "E3_adapter_trained_and_gated",
                bool(res["gate"]) and res["gate"].get("status") in ("deployed", "rolled_back"), res["gate"])
        verdict(ledger, "E4_playbook_learned",
                res["applied"].get("knowledge_gap_playbook", {}).get("playbooks_learned", 0) > 0,
                res["applied"].get("knowledge_gap_playbook"))
        heldout_round("after_docs")

        ledger.log("phase", "P2 underspecified request -> interview -> context")
        ask1 = eng.answer_with_knowledge_gap_guard(UNDERSPECIFIED_REQUEST)
        ledger.log("interview", f"first request decision={ask1['decision']}",
                   {"response": (ask1["response"] or "")[:500]})
        ctx = eng.learn_knowledge_gap_context(domain=INTERVIEW_DOMAIN,
                                              context=OWNER_ANSWERS, pack_id=pack)
        ledger.log("interview", "owner answers persisted", ctx["context"])
        ask2 = eng.answer_with_knowledge_gap_guard(UNDERSPECIFIED_REQUEST)
        ledger.log("interview", f"second request decision={ask2['decision']}",
                   {"answer_head": (ask2["response"] or "")[:500]})
        verdict(ledger, "E5_ask_then_answer_from_learned_context",
                ask1["decision"] == "ask_clarifying_questions" and ask2["decision"] == "answer",
                {"first": ask1["decision"], "second": ask2["decision"]})
        state["done"]["a"] = True
        save_state(run_dir, state, t0)

    if run_b:
        eng = holder["eng"]
        if not state["done"].get("b_core"):
            ledger.log("phase", "P3 playground round 1 + lessons")
            if not any(r["label"] == "round1" for r in state["practice_rounds"]):
                practice_round("round1")
            lessons = eng.learn_from_episodes(pack, since_id=0, auto_train=False)
            ledger.log("experiential", f"lessons mined={lessons.get('lessons', 0)}")
            verdict(ledger, "E9_lessons_mined_from_failures", lessons.get("lessons", 0) > 0,
                    {"lessons": lessons.get("lessons")})
            state["done"]["b_core"] = True
            save_state(run_dir, state, t0)
        if not state["done"].get("b_gate"):
            ledger.log("phase", "P4 train_and_gate on accumulated examples")
            gate2 = eng.controller.train_and_gate(pack)
            ledger.log("weights", f"gate decision: {gate2.get('status')}", gate2)
            state["done"]["b_gate"] = True
            save_state(run_dir, state, t0)
            heldout_round("after_practice_train")
        while True:
            rnd = state["round_no"]
            ledger.log("phase", f"P5 interaction block (round {rnd})")
            q = eng.ask(P5_ASK)
            ledger.log("owner_ask", "playbook question",
                       {"answer_head": q["answer"][:300], "supported": q["validation"]["supported"]})
            practice_round(f"round{rnd}")
            state["round_no"] = rnd + 1
            save_state(run_dir, state, t0)
            elapsed_min = (time.time() - t0) / 60
            block_min = (time.time() - seg_start) / 60
            if args.segment == "b" and block_min >= args.block_minutes:
                break
            if elapsed_min >= args.min_minutes - 25:
                break

    if run_c:
        eng = holder["eng"]
        gate3 = eng.controller.train_and_gate(pack)
        ledger.log("weights", f"gate decision (final): {gate3.get('status')}", gate3)
        heldout_round("late_session")
        ledger.log("phase", "P6 restart persistence")
        pre = snapshot(eng)
        eng.close()
        eng = make_engine(run_dir, runtime)
        holder["eng"] = eng
        post = snapshot(eng)
        ask3 = eng.answer_with_knowledge_gap_guard(UNDERSPECIFIED_REQUEST)
        verdict(ledger, "E6_context_survives_restart", ask3["decision"] == "answer",
                {"decision": ask3["decision"]})
        champion = [a for a in post["adapters"] if a["status"] == "champion"]
        verdict(ledger, "E4b_champion_state_persisted",
                (pre["active_adapter"] is None and not champion) or
                (bool(champion) and post["active_adapter"] is not None),
                {"champions": [a["name"] for a in champion], "active": post["active_adapter"]})
        final = heldout_round("final")
        base = curve[0]
        verdict(ledger, "E8_heldout_not_worse_than_baseline",
                final["heldout_wholesystem"] >= base["heldout_wholesystem"],
                {"baseline": base["heldout_wholesystem"], "final": final["heldout_wholesystem"]})
        elapsed_min = (time.time() - t0) / 60
        verdict(ledger, "E0_session_length_2h", elapsed_min >= args.min_minutes,
                {"elapsed_min": round(elapsed_min, 1)})
        state["done"]["c"] = True
        save_state(run_dir, state, t0)

    if run_d:
        ledger.log("phase", "P7 frontier comparison: Sonnet 5 via OpenRouter")
        from frontier_comparison_run import compare, gen_with_fallback
        eng = holder["eng"]
        sources = "\n\n".join(SOURCE_DOCS or [CONTRACT_PLAYBOOK, MEMO_GUIDE, STATUTE_CARD])
        rows = state.get("sonnet_rows", {})
        for task in HELDOUT:
            row = rows.get(task["id"], {})
            if "ours" not in row:
                row["ours"] = eng.chat(task["prompt"])
            if "s1" not in row:
                _, row["s1"] = gen_with_fallback("anthropic/claude-sonnet-5",
                                                 "anthropic/claude-sonnet-4.5",
                                                 task["prompt"], 2400)
            if "s2" not in row:
                _, row["s2"] = gen_with_fallback("anthropic/claude-sonnet-5",
                                                 "anthropic/claude-sonnet-4.5",
                                                 task["prompt"] + "\n\nFIRM SOURCES:\n" + sources, 2400)
            row["scores"] = {k: score_text(task, row[k]) for k in ("ours", "s1", "s2")}
            if "pair_vs_s1" not in row:
                row["pair_vs_s1"] = compare("google/gemini-2.5-pro", task["prompt"], row["ours"], row["s1"])
                row["pair_vs_s2"] = compare("google/gemini-2.5-pro", task["prompt"], row["ours"], row["s2"])
            rows[task["id"]] = row
            state["sonnet_rows"] = rows
            save_state(run_dir, state, t0)
            ledger.log("frontier", f"{task['id']}: ours={row['scores']['ours']['score']} "
                                   f"sonnet={row['scores']['s1']['score']} "
                                   f"sonnet+src={row['scores']['s2']['score']} "
                                   f"pair_vs_s1={row['pair_vs_s1']} pair_vs_s2={row['pair_vs_s2']}")
        means = {k: round(sum(r["scores"][k]["score"] for r in rows.values()) / len(rows), 3)
                 for k in ("ours", "s1", "s2")}
        pair = {c: {"ours": sum(1 for r in rows.values() if r[c] == "x"),
                    "sonnet": sum(1 for r in rows.values() if r[c] == "y"),
                    "tie": sum(1 for r in rows.values() if r[c] == "tie")}
                for c in ("pair_vs_s1", "pair_vs_s2")}
        ledger.log("frontier", f"validator means {means}; pairwise {pair}",
                   {"means": means, "pairwise": pair})
        lines = [
            "# Owner Session #2 (Legal) — Report", "",
            f"Model: `{MODEL}` | product surface: Engine | frozen held-out: 5 legal tasks", "",
            "## Held-out evolution", "",
            "| checkpoint | t (min) | whole-system | weights-only | bench ws |", "|---|---|---|---|---|",
        ]
        for c in curve:
            lines.append(f"| {c['label']} | {c['t_min']} | {c['heldout_wholesystem']} | "
                         f"{c['heldout_weightsonly']} | {c['bench_wholesystem']:.3f} |")
        lines += ["", "## Playground (deterministic clause-review verdicts)", "",
                  "| round | verified | staged |", "|---|---|---|"]
        for r in practice_rounds:
            lines.append(f"| {r['label']} | {r['pass']}/{r['total']} | {r['staged']} |")
        lines += ["", "## Frontier comparison on the same frozen held-out (validators)", "",
                  "| lane | mean |", "|---|---|",
                  f"| ours (post-session system) | {means['ours']} |",
                  f"| Sonnet 5 prompt-only | {means['s1']} |",
                  f"| Sonnet 5 + same sources | {means['s2']} |",
                  "", f"Pairwise (gemini-2.5-pro, dual-order): vs prompt-only {pair['pair_vs_s1']}; "
                      f"vs +sources {pair['pair_vs_s2']}", "",
                  "## Expectations", ""]
        all_events = [json.loads(l) for l in (run_dir / "session_ledger.jsonl").read_text().splitlines() if l.strip()]
        for e in [e for e in all_events if e["phase"] == "expectation"]:
            lines.append(f"- {e['event']}")
        (run_dir / "session_report.md").write_text("\n".join(lines) + "\n")
        ledger.log("done", f"wrote {run_dir / 'session_report.md'}")
    if args.segment == "e":
        # Production-path rematch (post v245 conclusion): same frozen tasks, ours now
        # routed through contract-check -> repair -> select; Sonnet lanes from cache.
        ledger.log("phase", "P8 production-path rematch vs cached Sonnet lanes")
        eng = holder["eng"]
        rows = state.get("sonnet_rows", {})
        prod_scores = {}
        for task in HELDOUT:
            res = eng.answer_production(task["prompt"])
            text = res.get("answer") or res.get("response") or ""
            s = score_text(task, text)
            prod_scores[task["id"]] = {**s, "route": res.get("route"),
                                       "decision": res.get("decision"),
                                       "contract_passed": res.get("contract", {}).get("pass_count")}
            ledger.log("production", f"{task['id']}: {s['score']} route={res.get('route')} "
                                     f"decision={res.get('decision')}", prod_scores[task["id"]])
        mean_prod = round(sum(v["score"] for v in prod_scores.values()) / len(prod_scores), 3)
        cached = {k: round(sum(r["scores"][k]["score"] for r in rows.values()) / len(rows), 3)
                  for k in ("ours", "s1", "s2")} if rows else {}
        summary = {"ours_production_path": mean_prod, "ours_chat_surface": cached.get("ours"),
                   "sonnet5_prompt_only": cached.get("s1"), "sonnet5_plus_sources": cached.get("s2"),
                   "per_task": prod_scores}
        ledger.log("production", f"REMATCH means: {json.dumps({k: v for k, v in summary.items() if k != 'per_task'})}",
                   summary)
        (run_dir / "production_rematch.json").write_text(json.dumps(summary, indent=1))
        with (run_dir / "session_report.md").open("a") as fh:
            fh.write(
                "\n## Production-path rematch (chat routed through validate/repair/select)\n\n"
                "| lane | mean |\n|---|---|\n"
                f"| ours — production path | {mean_prod} |\n"
                f"| ours — raw chat surface | {cached.get('ours')} |\n"
                f"| Sonnet 5 prompt-only | {cached.get('s1')} |\n"
                f"| Sonnet 5 + same sources | {cached.get('s2')} |\n")
        ledger.log("done", "production rematch written")
    holder["eng"].close()


if __name__ == "__main__":
    main()
