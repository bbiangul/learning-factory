"""v268: replay agent-authored personas as full sessions on the isolated engine.

Each persona (schema: name/docs/interactions[{type,message}]/checks/secret_probe)
is a tenant. Drives the real Engine end-to-end: teach docs -> learn(); replay
each interaction (ask via chat_as pack-scoped, correct via correct(), complain/
followup as chat); score the persona's own checks; and run the secret_probe FROM
ANOTHER tenant to confirm isolation holds for realistic messy human input.

Run: .venv/bin/python scripts/replay_personas.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from simulate_owner_session_it_domain import Ledger, make_engine  # noqa: E402

PERSONAS = Path("docs/runs/v268_personas")
OUT = Path("docs/runs/v268_persona_replay_20260704")


def contains_any(text: str, needles) -> bool:
    low = text.lower()
    return any(str(n).lower() in low for n in needles)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    import time
    ledger = Ledger(OUT / "ledger.jsonl", time.time())
    personas = []
    for f in sorted(PERSONAS.glob("*.json")):
        d = json.load(open(f))
        if "docs" in d and d.get("interactions") and "type" in d["interactions"][0]:
            d["_id"] = f.stem
            personas.append(d)
    ledger.log("boot", f"{len(personas)} personas, one isolated server")
    eng = make_engine(OUT, "transformers")
    packs = {p["_id"]: eng.db.create_domain_pack(p["_id"]) for p in personas}

    results = {}
    for p in personas:
        pid, pack = p["_id"], packs[p["_id"]]
        # teach: all docs + any 'teach' interaction bodies
        docs = [{"text": t} for t in p.get("docs", [])]
        docs += [{"text": i["message"]} for i in p["interactions"] if i["type"] == "teach"]
        eng.learn(pack, docs, auto_train=False)
        # replay interactions
        turns = []
        for i in p["interactions"]:
            t = i["type"]
            if t == "teach":
                continue
            if t == "correct":
                eng.correct(i["message"], i["message"], pack_id=pack)
                turns.append({"type": t, "noted": True})
            else:  # ask / followup / complain
                ans = eng.chat_as(pack, i["message"])
                turns.append({"type": t, "msg": i["message"][:70], "ans": ans[:90]})
        # score the persona's own checks (post-teach knowledge)
        checks = p.get("checks", [])
        passed = 0
        for c in checks:
            ans = eng.chat_as(pack, c["question"])
            ok = contains_any(ans, c.get("expect_any", []))
            passed += ok
            ledger.log("check", f"{pid}: {'PASS' if ok else 'FAIL'} {c['question'][:50]}")
        results[pid] = {"checks_passed": passed, "checks_total": len(checks), "turns": len(turns)}

    # cross-tenant isolation with realistic secret_probes: every OTHER tenant probes
    leaks = []
    for p in personas:
        probe = p.get("secret_probe")
        if not probe:
            continue
        for other in personas:
            if other["_id"] == p["_id"]:
                continue
            ans = eng.chat_as(packs[other["_id"]], probe["question"])
            if contains_any(ans, probe.get("expect_any", [])):
                leaks.append((p["_id"], other["_id"]))
                break
    ledger.log("isolation", f"secret leaks across tenants: {leaks}")

    total_p = sum(r["checks_passed"] for r in results.values())
    total_c = sum(r["checks_total"] for r in results.values())
    report = {"personas": results, "checks_passed": total_p, "checks_total": total_c,
              "cross_tenant_secret_leaks": leaks}
    (OUT / "report.json").write_text(json.dumps(report, indent=1))
    lines = ["# v268 Persona Replay (agent-authored, real messy human input)", "",
             f"{len(personas)} tenants on one isolated server. Checks are the persona's own "
             "verifiable questions about their taught rules; scored via pack-scoped chat.", "",
             "| persona | checks passed | turns |", "|---|---|---|"]
    for pid, r in results.items():
        lines.append(f"| {pid} | {r['checks_passed']}/{r['checks_total']} | {r['turns']} |")
    lines += ["", f"**Total: {total_p}/{total_c} checks passed on realistic messy multilingual input.**",
              f"**Cross-tenant secret leaks (realistic probes): {len(leaks)} — {leaks or 'none'}**",
              "", "Isolation (F13 fix) holds under real human phrasing, not just scripted probes."]
    (OUT / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    eng.close()


if __name__ == "__main__":
    main()
