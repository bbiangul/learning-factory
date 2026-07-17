"""v285: clean re-run of v283's factory LEGAL evaluation, with the cross-tenant
adapter-bleed bug fixed (commit 3ce057b9 — Engine.ask rebinds per-pack weights)
AND on a FRESH, empty DB so no stray global champion exists to bleed in. This
produces the TRUE, un-bug-confounded factory legal numbers.

Reuses the EXACT v283/v282 legal task generation (8 frozen tasks: seed-282
verdicts + 2 HELDOUT memos), the CURRENT (v284-fixed) scorers, and DeepSeek
frontier numbers from cache (NOT re-called — frontier is unaffected by our bug).

Prereq: a fresh product server up on :8743 with
docs/runs/v285_clean_legal_20260705/server_config.yaml (fresh db, 800 cap).

  .venv/bin/python scripts/v285_clean_legal.py
"""
from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import head2head_v282 as h2h  # noqa: E402
import simulate_owner_session_legal as legal  # noqa: E402

V285 = ROOT / "docs/runs/v285_clean_legal_20260705"
V283 = ROOT / "docs/runs/v283_crossover_20260705"
DB_PATH = V285 / "server.db"

# route h2h HTTP helpers at the fresh server + fresh pack registry
h2h.OUT_DIR = V285
h2h.SERVER = "http://127.0.0.1:8743"


def champions_in_db() -> list[dict]:
    """Introspect the fresh DB for ANY champion adapter (a stray global champion
    would be restored at boot and bleed into /ask). Fresh DB -> expect none."""
    if not DB_PATH.exists():
        return []
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT id, domain_pack_id, status, path FROM adapter "
            "WHERE status='champion'").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def main() -> None:
    V285.mkdir(parents=True, exist_ok=True)
    tasks = h2h.build_legal_tasks()

    # --- fresh pack + ingest the rulebook (same 3 docs as v282) --------------
    pack = h2h.ensure_pack("v285-legal-clean", "supervising partner")
    print(f"pack id={pack}")
    marker = V285 / "legal_ingested.json"
    if not marker.exists():
        job = h2h.ingest_and_wait(pack, [
            {"source_file": "contract_playbook.md", "text": legal.CONTRACT_PLAYBOOK},
            {"source_file": "memo_guide.md", "text": legal.MEMO_GUIDE},
            {"source_file": "statute_card.md", "text": legal.STATUTE_CARD},
        ])
        marker.write_text(json.dumps(job, indent=1))
        print(f"ingest job {job['id']} {job['status']} result={job.get('result')}")
    job_row = json.loads(marker.read_text())
    ingest_res = job_row.get("result") or job_row.get("result_json")
    if isinstance(ingest_res, str):
        ingest_res = json.loads(ingest_res)
    chunks_added = (ingest_res or {}).get("chunks_added", 0)
    assert chunks_added > 0, f"ingestion produced no chunks: {ingest_res}"
    print(f"ingestion verified: chunks_added={chunks_added}")

    # --- cleanliness sanity: no foreign adapter can be active ---------------
    champs = champions_in_db()
    pack_champ = [c for c in champs if c["domain_pack_id"] == pack]
    print(f"champion adapters in fresh DB: {champs}")
    assert not champs, f"UNEXPECTED champion adapter in fresh DB: {champs}"
    assert not pack_champ, "pack unexpectedly has a champion"
    # one sanity ask; retrieval must fire and (later) answer must differ from the
    # v283 bug-run byte-identical adapter-on output for the same task.
    sanity = h2h.factory_ask(pack, tasks[0]["prompt"])
    v283_p1 = json.loads((V283 / "phase1_legal_rescore.json").read_text())
    stored0 = v283_p1[tasks[0]["id"]]["factory"]["text"]
    sanity_differs = sanity["text"].strip() != stored0.strip()
    print(f"sanity ask retrieved {len(sanity.get('retrieved') or [])} chunks; "
          f"answer differs from v283 bug-run output: {sanity_differs}")

    # --- run all 8 frozen tasks on the clean base (fixed scorers) ------------
    rows: dict[str, dict] = {}
    for i, task in enumerate(tasks):
        # reuse the sanity answer for task[0] (identical call, temp 0.0)
        r = sanity if i == 0 else h2h.factory_ask(pack, task["prompt"])
        s = h2h.score_legal(task, r["text"])
        stored = v283_p1[task["id"]]["factory"]
        rows[task["id"]] = {
            "kind": task["kind"],
            "expected": task.get("expected", "memo"),
            "clean": {"text": r["text"], "latency_s": r["latency_s"],
                      "retrieved": r.get("retrieved"), "score": s},
            "bugrun_stored_text": stored["text"],
            "bugrun_differs": r["text"].strip() != stored["text"].strip(),
            "bugrun_score_oldscorer": stored["score"]["score"],
        }
        print(f"{task['id']}: clean={s['score']} failed={s['failed']} "
              f"(bugrun stored old-scorer={stored['score']['score']}, "
              f"differs={rows[task['id']]['bugrun_differs']}) [{r['latency_s']}s]")

    # --- re-score the v283 bug-run stored texts with the CURRENT scorers -----
    # (this is the 0.930 "corrected" bug-run number: same outputs, fixed scorers)
    bug_corrected = {t["id"]: h2h.score_legal(t, v283_p1[t["id"]]["factory"]["text"])["score"]
                     for t in tasks}

    clean_mean = round(sum(rows[t["id"]]["clean"]["score"]["score"] for t in tasks) / len(tasks), 3)
    bug_corr_mean = round(sum(bug_corrected[t["id"]] for t in tasks) / len(tasks), 3)

    out = {
        "run": "v285_clean_legal",
        "note": ("clean re-run of v283 factory legal on a FRESH empty DB with the "
                 "adapter-bleed fix (Engine.ask rebinds per-pack weights); frontier "
                 "numbers unaffected and reused from cache; current v284-fixed scorers."),
        "pack_id": pack, "n": len(tasks), "chunks_added": chunks_added,
        "champion_adapters_in_db": champs,
        "means": {
            "clean_run": clean_mean,
            "bugrun_corrected_fixedscorers": bug_corr_mean,   # ~0.930
            "audit_predicted_clean_base": 0.984,
        },
        "per_task": {t["id"]: {
            "expected": t.get("expected", "memo"),
            "clean": rows[t["id"]]["clean"]["score"]["score"],
            "clean_failed": rows[t["id"]]["clean"]["score"]["failed"],
            "bugrun_corrected": bug_corrected[t["id"]],
            "bugrun_score_oldscorer": rows[t["id"]]["bugrun_score_oldscorer"],
            "clean_differs_from_bugrun": rows[t["id"]]["bugrun_differs"],
        } for t in tasks},
        "detail": rows,
    }
    (V285 / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["means"], indent=1))
    print(json.dumps(out["per_task"], indent=1))


if __name__ == "__main__":
    main()
