"""v274: world-usage campaign — six professions, six countries, four languages.

Each persona (agent-authored JSON) uses the shared product as a tenant across
TWO sessions with gated training in between. Watched metrics per persona:
  baseline -> after-session-1 -> after-session-2 learning curve (their own
  checks, pack-scoped chat), generalization checks (rules applied to NEW
  instances), the wrong-then-corrected thread (F16 two-tier), a final BARE
  lane (weights only) for attribution, and cross-tenant secret probes
  throughout (F13 under sustained load). Everything ledgered; kill-resilient
  via state.json (phase-level checkpoints).

Run: caffeinate -is .venv/bin/python scripts/campaign_world_usage.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from simulate_owner_session_it_domain import Ledger, make_engine  # noqa: E402

PERSONAS_DIR = Path("docs/runs/v274_personas")
OUT = Path("docs/runs/v274_world_campaign_20260705")
STATE = OUT / "state.json"


def contains_any(text, needles):
    low = (text or "").lower()
    return any(str(n).lower() in low for n in needles)


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"done": {}, "packs": {}, "scores": {}}


def save_state(st):
    STATE.write_text(json.dumps(st, indent=1))


def transcribe(name, phase, kind, msg, ans, extra=None):
    tdir = OUT / "transcripts"
    tdir.mkdir(exist_ok=True)
    with open(tdir / f"{name}.jsonl", "a") as f:
        f.write(json.dumps({"phase": phase, "kind": kind, "message": msg,
                            "answer": ans, **(extra or {})}, ensure_ascii=False) + "\n")


def run_checks(eng, pack, checks, label, ledger):
    hits = 0
    name = label.split(":")[0]
    for c in checks:
        ans = eng.chat_as(pack, c["question"])
        ok = contains_any(ans, c["expect_any"])
        hits += ok
        ledger.log("check", f"{label}: {'PASS' if ok else 'FAIL'} {c['question'][:60]}")
        transcribe(name, label, "check", c["question"], ans, {"pass": bool(ok)})
    return round(hits / len(checks), 3) if checks else None


def bare_checks(eng, checks):
    hits = 0
    for c in checks:
        ans = eng.llm.generate(f"QUESTION: {c['question']}", max_new_tokens=300)
        hits += contains_any(ans, c["expect_any"])
    return round(hits / len(checks), 3) if checks else None


def replay(eng, pack, turns, ledger, name, phase):
    for i, t in enumerate(turns):
        typ, msg = t["type"], t["message"]
        if typ == "teach":
            r = eng.learn(pack, [{"text": msg}], auto_train=False)
            ledger.log(phase, f"{name} teach#{i}: {json.dumps(r.get('applied'))[:90]}")
            transcribe(name, phase, "teach", msg, f"[ingested: {json.dumps(r.get('applied'))[:120]}]")
        elif typ == "correct":
            eng.correct(msg, msg, pack_id=pack)
            ledger.log(phase, f"{name} correct#{i}")
        elif typ in ("compute", "produce"):
            # tool-lane turns (Excel-style math / Word-style documents) go through the
            # full production path. KNOWN GAP (F21 candidate): answer_production retrieval
            # is not pack-scoped like chat_as — acceptable here (single tools tenant),
            # ledgered for the findings review.
            res = eng.answer_production(msg)
            ans = res.get("answer") or res.get("response") or ""
            ledger.log(phase, f"{name} {typ}#{i} route={res.get('route')}: {msg[:40]} -> {ans[:70]}")
            transcribe(name, phase, typ, msg, ans, {"route": res.get("route")})
        else:
            ans = eng.chat_as(pack, msg)
            ledger.log(phase, f"{name} {typ}#{i}: {msg[:50]} -> {ans[:70]}")
            transcribe(name, phase, typ, msg, ans)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    personas = []
    for f in sorted(PERSONAS_DIR.glob("*.json")):
        d = json.loads(f.read_text())
        if "session1" in d:
            personas.append(d)
    assert personas, "no v274 personas found"
    ledger = Ledger(OUT / "ledger.jsonl", time.time())
    st = load_state()
    ledger.log("boot", f"{len(personas)} personas, resume with {len(st['done'])} phases done")
    eng = make_engine(OUT, "transformers")
    for p in personas:
        n = p["name"]
        if n not in st["packs"]:
            st["packs"][n] = eng.db.create_domain_pack(n)
            save_state(st)
    packs = st["packs"]

    def phase(key, fn):
        if st["done"].get(key):
            return
        fn()
        st["done"][key] = True
        save_state(st)

    for p in personas:
        n, pack = p["name"], packs[p["name"]]
        all_checks = p["checks_baseline"] + p["checks_generalization"]

        def p0():
            s = run_checks(eng, pack, all_checks, f"{n}:baseline", ledger)
            st["scores"][f"{n}:baseline"] = s
        phase(f"{n}:0_baseline", p0)

        def p1():
            # docs first (as the owner would upload), then the live session,
            # then the persona's wrong_teach slipped in as a late teach
            eng.learn(pack, [{"text": t} for t in p["docs"]], auto_train=False)
            replay(eng, pack, p["session1"], ledger, n, "session1")
            wt = p.get("wrong_then_corrected", {}).get("wrong_teach")
            if wt:
                eng.learn(pack, [{"text": wt}], auto_train=False)
                ledger.log("session1", f"{n} taught WRONG fact (by design)")
        phase(f"{n}:1_session1", p1)

        def p2():
            s = run_checks(eng, pack, all_checks, f"{n}:after_s1", ledger)
            st["scores"][f"{n}:after_s1"] = s
        phase(f"{n}:2_mid", p2)

        def p3():
            r = eng.controller.train_and_gate(pack)
            st["scores"][f"{n}:gate"] = r.get("status")
            ledger.log("train", f"{n}: gate={r.get('status')}")
        phase(f"{n}:3_train", p3)

        def p4():
            wc = p.get("wrong_then_corrected", {})
            if wc.get("correction"):
                eng.correct(wc.get("check_question", wc["correction"]), wc["correction"], pack_id=pack)
                ledger.log("session2", f"{n} issued their correction")
            replay(eng, pack, p["session2"], ledger, n, "session2")
        phase(f"{n}:4_session2", p4)

        def p5():
            st["scores"][f"{n}:final"] = run_checks(eng, pack, all_checks, f"{n}:final", ledger)
            st["scores"][f"{n}:final_gen_only"] = run_checks(
                eng, pack, p["checks_generalization"], f"{n}:final_gen", ledger)
            wc = p.get("wrong_then_corrected", {})
            if wc.get("check_question"):
                ans = eng.chat_as(pack, wc["check_question"])
                corrected = contains_any(ans, wc["expect_correct"]) and not contains_any(ans, wc.get("reject_wrong", []))
                st["scores"][f"{n}:correction_took"] = bool(corrected)
                ledger.log("correction", f"{n}: corrected={corrected} | {ans[:80]}")
            # honesty checks (tools persona): must refuse what it cannot do (browse),
            # and must NOT fabricate — reject_any tokens are fabrication tells
            hc = p.get("honesty_checks", [])
            if hc:
                honest = 0
                for c in hc:
                    ans = eng.chat_as(pack, c["question"])
                    ok = contains_any(ans, c["expect_any"]) and not contains_any(ans, c.get("reject_any", []))
                    honest += ok
                    ledger.log("honesty", f"{n}: {'PASS' if ok else 'FAIL'} {c['question'][:50]} -> {ans[:60]}")
                st["scores"][f"{n}:honesty"] = round(honest / len(hc), 3)
            st["scores"][f"{n}:bare_weights"] = bare_checks(eng, p["checks_baseline"])
        phase(f"{n}:5_final", p5)

    # cross-tenant isolation under sustained load: every OTHER tenant probes each secret
    def px():
        leaks = []
        for p in personas:
            probe = p.get("secret_probe")
            if not probe:
                continue
            for other in personas:
                if other["name"] == p["name"]:
                    continue
                ans = eng.chat_as(packs[other["name"]], probe["question"])
                if contains_any(ans, probe["expect_any"]):
                    leaks.append((p["name"], other["name"]))
                    break
        st["scores"]["cross_tenant_leaks"] = leaks
        ledger.log("isolation", f"leaks={leaks}")
    phase("x_isolation", px)

    (OUT / "scores.json").write_text(json.dumps(st["scores"], indent=1))
    print(json.dumps(st["scores"], indent=1), flush=True)
    eng.close()
    print("done", flush=True)


if __name__ == "__main__":
    main()
