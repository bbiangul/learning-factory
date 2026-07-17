"""v299: REGRESSION re-run of the DeepSeek-v4-Pro legal head-to-head after the
v296-v298 product changes (unified suggest-only chat, teachable tools, supersede
with user-confirmed paraphrase zone, de-hardcoded routing, F45-F62 fixes).

Protocol = v285 exactly: same 8 frozen legal tasks (seed-282 verdicts + 2
HELDOUT memos), same deterministic scorers, FRESH empty DB, current code.
Frontier lines are reused from the pinned v283/v285 caches (temp-0 DeepSeek is
unaffected by our code changes; nothing to re-buy).

Adds the v283 arm-C factory portion (correction persistence) — the arm most
exposed to the new supersede machinery.

PINNED BASELINES (regression targets):
  fresh legal mean .......... 0.984   (v285 clean run)
  arm C correction mean ..... 1.000   (v283 factory)

Prereq: fresh product server on :8744 with
docs/runs/v299_regression_20260706/server_config.yaml

  .venv/bin/python scripts/v299_regression_legal.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import head2head_v282 as h2h  # noqa: E402
import head2head_v283 as x  # noqa: E402
import simulate_owner_session_legal as legal  # noqa: E402

V299 = ROOT / "docs/runs/v299_regression_20260706"
PINNED_LEGAL_MEAN = 0.984
PINNED_ARMC_MEAN = 1.000

h2h.OUT_DIR = V299
h2h.SERVER = "http://127.0.0.1:8744"


def main() -> None:
    V299.mkdir(parents=True, exist_ok=True)
    tasks = h2h.build_legal_tasks()

    pack = h2h.ensure_pack("v299-legal-regression", "supervising partner")
    print(f"pack id={pack}")
    marker = V299 / "legal_ingested.json"
    if not marker.exists():
        job = h2h.ingest_and_wait(pack, [
            {"source_file": "contract_playbook.md", "text": legal.CONTRACT_PLAYBOOK},
            {"source_file": "memo_guide.md", "text": legal.MEMO_GUIDE},
            {"source_file": "statute_card.md", "text": legal.STATUTE_CARD},
        ])
        marker.write_text(json.dumps(job, indent=1))
    job_row = json.loads(marker.read_text())
    ingest_res = job_row.get("result") or job_row.get("result_json")
    if isinstance(ingest_res, str):
        ingest_res = json.loads(ingest_res)
    chunks_added = (ingest_res or {}).get("chunks_added", 0)
    assert chunks_added > 0, f"ingestion produced no chunks: {ingest_res}"
    print(f"ingestion verified: chunks_added={chunks_added}")

    # --- the 8 frozen legal tasks on CURRENT code -----------------------------
    rows: dict[str, dict] = {}
    for task in tasks:
        r = h2h.factory_ask(pack, task["prompt"])
        s = h2h.score_legal(task, r["text"])
        rows[task["id"]] = {"kind": task["kind"], "score": s,
                            "text": r["text"], "latency_s": r["latency_s"]}
        print(f"{task['id']}: score={s['score']} failed={s['failed']} [{r['latency_s']}s]",
              flush=True)
    legal_mean = round(sum(rows[t["id"]]["score"]["score"] for t in tasks) / len(tasks), 3)

    # --- arm C: correction persistence on current code ------------------------
    out = h2h.http("POST", f"/packs/{pack}/correct",
                   {"question": x.CORRECTION_QUESTION, "correction": x.CORRECTION_MSG})
    print(f"/correct applied: chunk {out.get('retrievable_chunk_id')}")
    vtasks = {t["id"]: t for t in tasks if t["kind"] == "verdict"}
    armc: dict[str, dict] = {}
    for tid in x.CORRECTION_TASK_IDS:
        task = vtasks[tid]
        new_exp = x.corrected_expected(task["facts"])
        r = h2h.factory_ask(pack, task["prompt"])
        s = h2h.score_legal({**task, "expected": new_exp}, r["text"])
        armc[tid] = {"score": s, "text": r["text"]}
        print(f"C {tid}: score={s['score']} failed={s['failed']}", flush=True)
    armc_mean = round(sum(armc[tid]["score"]["score"] for tid in x.CORRECTION_TASK_IDS)
                      / len(x.CORRECTION_TASK_IDS), 3)

    verdict = {
        "legal_mean": {"pinned_v285": PINNED_LEGAL_MEAN, "v299": legal_mean,
                       "delta": round(legal_mean - PINNED_LEGAL_MEAN, 3),
                       "regressed": legal_mean < PINNED_LEGAL_MEAN - 0.02},
        "arm_c_correction_mean": {"pinned_v283": PINNED_ARMC_MEAN, "v299": armc_mean,
                                  "delta": round(armc_mean - PINNED_ARMC_MEAN, 3),
                                  "regressed": armc_mean < PINNED_ARMC_MEAN - 0.02},
        "frontier_reference": {"fresh_paste": 1.000, "amnesia_no_repaste": 0.627,
                               "correction_chat": 0.889,
                               "note": "pinned from v282/v283 caches; temp-0 frontier "
                                       "unaffected by our code changes"},
    }
    (V299 / "results.json").write_text(json.dumps(
        {"run": "v299_regression", "pack_id": pack, "per_task": rows,
         "arm_c": armc, "verdict": verdict}, indent=1))
    print("\n=== REGRESSION VERDICT ===")
    print(json.dumps(verdict, indent=1))


if __name__ == "__main__":
    main()
