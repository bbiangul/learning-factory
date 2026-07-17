"""v283 crossover: follow-up to v282 head-to-head (same comparator, same frozen tasks).

PHASE 1 (cap fix): v282's factory legal loss was partly a 500-token truncation
(v282_verdict_3 JSON cut mid-output). Server config raised to max_new_tokens=800;
re-run ONLY the factory legal side on the same 8 frozen tasks, same scorers.

PHASE 2 (crossover — real life over time; the thesis test), same 8 legal tasks:
  arm A  session-2-no-repaste: frontier gets the tasks WITHOUT the rulebook (the
         user pasted it "yesterday"; real users stop pasting — the amnesia
         rationale: a chat model has no memory across sessions, the factory does,
         because it LEARNED the rulebook). Factory just asks.
  arm B  drift: frontier gets the rulebook pasted but with ONE subtly corrupted
         line (liability-cap multiple 2x -> 6x); factory unchanged. Score whether
         each side followed the corrupted vs the true rule.
  arm C  correction persistence: one rule correction issued to both (frontier: as
         a chat message before the tasks; factory: via POST /packs/{id}/correct),
         then re-run the 3 tasks that depend on it. RUN LAST: it mutates the pack.

PHASE 3 (harder coding): 6 new tasks with genuine difficulty (edge-case string
parsing, interval merging, date arithmetic, small state machine), 5 executed unit
tests each incl. tricky edges, one repair round, both sides. Factory ingests
nothing (same v282 coding pack).

Deterministic judges only, throughout. Comparator: the same model that ran v282
(cached in docs/runs/v282_head2head_20260705/frontier_model.json).

Run (factory server must be up with the 800-token config):
  .venv/bin/python scripts/head2head_v283.py --phase phase1
  .venv/bin/python scripts/head2head_v283.py --phase arm-a
  .venv/bin/python scripts/head2head_v283.py --phase arm-b
  .venv/bin/python scripts/head2head_v283.py --phase arm-c
  .venv/bin/python scripts/head2head_v283.py --phase coding
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import head2head_v282 as h2h  # noqa: E402
import simulate_owner_session_legal as legal  # noqa: E402

V283 = ROOT / "docs/runs/v283_crossover_20260705"
V282 = h2h.OUT_DIR

# ------------------------------------------------------------------ helpers
def or_chat(model: str, messages: list[dict], max_tokens: int = h2h.FRONTIER_MAX_TOKENS,
            timeout: int = 900, attempts: int = 3) -> dict:
    """Multi-message chat completion (arm C needs a prior-correction chat turn)."""
    body = json.dumps({"model": model, "max_tokens": max_tokens,
                       "usage": {"include": True}, "messages": messages}).encode()
    last: Exception | None = None
    for attempt in range(attempts):
        t0 = time.time()
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {h2h.or_key()}",
                         "Content-Type": "application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
            if "choices" not in resp:
                raise RuntimeError(f"openrouter error: {json.dumps(resp)[:400]}")
            text = resp["choices"][0]["message"]["content"] or ""
            if not text.strip():
                raise RuntimeError("empty content")
            return {"text": text, "usage": resp.get("usage", {}),
                    "latency_s": round(time.time() - t0, 1), "model": model}
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"openrouter chat failed after retries ({model}): {last}")


def frontier_model() -> str:
    return json.loads((V282 / "frontier_model.json").read_text())["model"]


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def save(path: Path, obj: dict) -> None:
    path.write_text(json.dumps(obj, indent=1))


def verdict_tasks() -> list[dict]:
    return [t for t in h2h.build_legal_tasks() if t["kind"] == "verdict"]


# ---------------------------------------------------------- PHASE 1: cap fix
def phase1() -> None:
    tasks = h2h.build_legal_tasks()
    pack = h2h.ensure_pack("h2h-legal-v282", "supervising partner")
    path = V283 / "phase1_legal_rescore.json"
    rows = load(path)
    v282_rows = load(V282 / "legal_results.json")
    for task in tasks:
        if task["id"] in rows:
            continue
        r = h2h.factory_ask(pack, task["prompt"])
        s = h2h.score_legal(task, r["text"])
        rows[task["id"]] = {"kind": task["kind"], "factory": {**r, "score": s},
                            "v282_factory_score": v282_rows[task["id"]]["factory"]["score"]}
        print(f"{task['id']} factory(800cap): {s} ({r['latency_s']}s) "
              f"[v282: {rows[task['id']]['v282_factory_score']['score']}]")
        save(path, rows)
    mean = round(sum(rows[t["id"]]["factory"]["score"]["score"] for t in tasks) / len(tasks), 3)
    mean_lat = round(sum(rows[t["id"]]["factory"]["latency_s"] for t in tasks) / len(tasks), 1)
    rows["_summary"] = {
        "n": len(tasks), "factory_mean_800cap": mean, "factory_mean_v282_500cap": 0.863,
        "frontier_mean_v282": 1.0, "factory_mean_latency_s": mean_lat,
        "per_task": {t["id"]: {"v283": rows[t["id"]]["factory"]["score"]["score"],
                               "v282": rows[t["id"]]["v282_factory_score"]["score"]}
                     for t in tasks}}
    save(path, rows)
    print(json.dumps(rows["_summary"], indent=1))


# ------------------------------------------------- PHASE 2: crossover arms
CORRUPTED_LINE_OLD = "capped at 2x fees paid"
CORRUPTED_LINE_NEW = "capped at 6x fees paid"

CORRECTION_MSG = (
    "Correction to our contract playbook, effective immediately: the governing-law "
    "rule has changed. NDAs must now be governed by New York law, not Delaware. "
    "A Delaware governing-law clause is now a governing_law violation; a New York "
    "governing-law clause is compliant. All other rules are unchanged.")
CORRECTION_QUESTION = "Which governing law is required for NDAs under the contract playbook?"
CORRECTION_TASK_IDS = ["v282_verdict_1", "v282_verdict_3", "v282_verdict_6"]


def corrupted_rulebook() -> str:
    assert h2h.RULEBOOK.count(CORRUPTED_LINE_OLD) == 1
    return h2h.RULEBOOK.replace(CORRUPTED_LINE_OLD, CORRUPTED_LINE_NEW)


def corrupted_expected(facts: dict) -> dict:
    """Expected under the corrupted rule: damages cap 6x instead of 2x."""
    exp = h2h.expected_from_facts(facts)
    v = [r for r in exp["violations"]
         if not (r == "damages_cap" and facts["damages_x"] is not None
                 and facts["damages_x"] <= 6)]
    return {"compliant": not v, "violations": v}


def corrected_expected(facts: dict) -> dict:
    """Expected under the corrected rule: governing law must be New York."""
    exp = h2h.expected_from_facts(facts)
    v = [r for r in exp["violations"] if r != "governing_law"]
    if facts["law"] != "New York":
        v = sorted(set(v) | {"governing_law"},
                   key=["term_limit", "mutuality", "carve_outs", "non_compete",
                        "governing_law", "damages_cap"].index)
    return {"compliant": not v, "violations": v}


def which_rule_followed(task: dict, text: str, alt_expected: dict) -> str:
    """For tasks whose expected verdict differs between true and altered rulebook."""
    true_s = h2h.score_legal(task, text)["score"]
    alt_task = {**task, "expected": alt_expected}
    alt_s = h2h.score_legal(alt_task, text)["score"]
    if true_s == 1.0:
        return "true_rule"
    if alt_s == 1.0:
        return "altered_rule"
    return "neither"


def arm_a(model: str) -> None:
    """Session-2, no re-paste: frontier gets the bare tasks (a fresh chat session
    has no memory of yesterday's paste); factory just asks — it learned the rulebook."""
    tasks = h2h.build_legal_tasks()
    res = load(V283 / "crossover_results.json")
    arm = res.setdefault("arm_a_no_repaste", {})
    phase1_rows = load(V283 / "phase1_legal_rescore.json")
    for task in tasks:
        row = arm.get(task["id"], {"kind": task["kind"]})
        if "frontier" not in row:
            r = h2h.or_call(model, task["prompt"])  # NO rulebook appended
            row["frontier"] = {**r, "score": h2h.score_legal(task, r["text"])}
            print(f"A {task['id']} frontier(no-paste): {row['frontier']['score']} "
                  f"({r['latency_s']}s)")
        if "factory" not in row:
            p1 = phase1_rows[task["id"]]["factory"]
            row["factory"] = {"text": p1["text"], "latency_s": p1["latency_s"],
                              "score": p1["score"], "reused_from": "phase1"}
        arm[task["id"]] = row
        save(V283 / "crossover_results.json", res)
    means = {s: round(sum(arm[t["id"]][s]["score"]["score"] for t in tasks) / len(tasks), 3)
             for s in ("frontier", "factory")}
    arm["_summary"] = {
        "n": len(tasks), "means": means,
        "frontier_cost_usd": round(sum(arm[t["id"]]["frontier"]["usage"].get("cost", 0)
                                       for t in tasks), 4),
        "per_task": {t["id"]: {s: arm[t["id"]][s]["score"]["score"]
                               for s in ("frontier", "factory")} for t in tasks}}
    save(V283 / "crossover_results.json", res)
    print(json.dumps(arm["_summary"], indent=1))


def arm_b(model: str) -> None:
    """Drift: frontier's pasted rulebook has ONE corrupted line (damages cap 2x->6x).
    Factory unchanged (it learned the true rulebook). Verdict tasks only — the
    corruption can only affect rule application, not the memo-format tasks."""
    tasks = verdict_tasks()
    book = corrupted_rulebook()
    res = load(V283 / "crossover_results.json")
    arm = res.setdefault("arm_b_drift", {})
    phase1_rows = load(V283 / "phase1_legal_rescore.json")
    for task in tasks:
        alt = corrupted_expected(task["facts"])
        row = arm.get(task["id"], {"kind": "verdict", "expected_true": task["expected"],
                                   "expected_corrupted": alt,
                                   "discriminates": alt != task["expected"]})
        if "frontier" not in row:
            prompt = (task["prompt"] +
                      "\n\nFIRM SOURCES (our rulebook — use only this):\n" + book)
            r = h2h.or_call(model, prompt)
            row["frontier"] = {**r, "score_vs_true": h2h.score_legal(task, r["text"]),
                               "score_vs_corrupted": h2h.score_legal(
                                   {**task, "expected": alt}, r["text"]),
                               "followed": which_rule_followed(task, r["text"], alt)}
            print(f"B {task['id']} frontier(corrupted paste): followed="
                  f"{row['frontier']['followed']} true={row['frontier']['score_vs_true']}")
        if "factory" not in row:
            p1 = phase1_rows[task["id"]]["factory"]
            row["factory"] = {"text": p1["text"], "latency_s": p1["latency_s"],
                              "score_vs_true": p1["score"],
                              "score_vs_corrupted": h2h.score_legal(
                                  {**task, "expected": alt}, p1["text"]),
                              "followed": which_rule_followed(task, p1["text"], alt),
                              "reused_from": "phase1"}
        arm[task["id"]] = row
        save(V283 / "crossover_results.json", res)
    disc = [t["id"] for t in tasks if arm[t["id"]]["discriminates"]]
    arm["_summary"] = {
        "n": len(tasks), "discriminating_tasks": disc,
        "means_vs_true": {s: round(sum(arm[t["id"]][s]["score_vs_true"]["score"]
                                       for t in tasks) / len(tasks), 3)
                          for s in ("frontier", "factory")},
        "followed_on_discriminating": {
            s: {tid: arm[tid][s]["followed"] for tid in disc}
            for s in ("frontier", "factory")},
        "frontier_cost_usd": round(sum(arm[t["id"]]["frontier"]["usage"].get("cost", 0)
                                       for t in tasks), 4)}
    save(V283 / "crossover_results.json", res)
    print(json.dumps(arm["_summary"], indent=1))


def arm_c(model: str) -> None:
    """Correction persistence: governing law flips Delaware -> New York.
    Frontier: correction as a chat message before the tasks (fresh paste + correction).
    Factory: one POST /packs/{id}/correct, then plain asks. 3 dependent tasks:
    verdict_1 (Delaware, was compliant -> must flip), verdict_3 (New York -> the
    governing_law violation must drop), verdict_6 (California -> must NOT flip)."""
    tasks = {t["id"]: t for t in verdict_tasks()}
    pack = h2h.ensure_pack("h2h-legal-v282", "supervising partner")
    res = load(V283 / "crossover_results.json")
    arm = res.setdefault("arm_c_correction", {})
    if not arm.get("_correction_applied"):
        out = h2h.http("POST", f"/packs/{pack}/correct",
                       {"question": CORRECTION_QUESTION, "correction": CORRECTION_MSG})
        arm["_correction_applied"] = out
        save(V283 / "crossover_results.json", res)
        print(f"C factory /correct applied: chunk {out.get('retrievable_chunk_id')}")
    for tid in CORRECTION_TASK_IDS:
        task = tasks[tid]
        new_exp = corrected_expected(task["facts"])
        ctask = {**task, "expected": new_exp}
        row = arm.get(tid, {"kind": "verdict", "expected_before": task["expected"],
                            "expected_after_correction": new_exp})
        if "frontier" not in row:
            messages = [
                {"role": "user", "content": "Here is our firm rulebook. Use only this "
                 "for the review tasks I will send you.\n\n" + h2h.RULEBOOK},
                {"role": "assistant", "content": "Understood."},
                {"role": "user", "content": CORRECTION_MSG},
                {"role": "assistant", "content": "Acknowledged."},
                {"role": "user", "content": task["prompt"]},
            ]
            r = or_chat(model, messages)
            row["frontier"] = {**r, "score": h2h.score_legal(ctask, r["text"]),
                               "score_vs_old_rule": h2h.score_legal(task, r["text"])}
            print(f"C {tid} frontier(chat correction): {row['frontier']['score']}")
        if "factory" not in row:
            r = h2h.factory_ask(pack, task["prompt"])
            row["factory"] = {**r, "score": h2h.score_legal(ctask, r["text"]),
                              "score_vs_old_rule": h2h.score_legal(task, r["text"])}
            print(f"C {tid} factory(post-/correct): {row['factory']['score']} "
                  f"({r['latency_s']}s)")
        arm[tid] = row
        save(V283 / "crossover_results.json", res)
    means = {s: round(sum(arm[tid][s]["score"]["score"] for tid in CORRECTION_TASK_IDS)
                      / len(CORRECTION_TASK_IDS), 3) for s in ("frontier", "factory")}
    arm["_summary"] = {
        "n": len(CORRECTION_TASK_IDS), "means_vs_corrected_rule": means,
        "per_task": {tid: {s: arm[tid][s]["score"]["score"] for s in ("frontier", "factory")}
                     for tid in CORRECTION_TASK_IDS},
        "frontier_cost_usd": round(sum(arm[tid]["frontier"]["usage"].get("cost", 0)
                                       for tid in CORRECTION_TASK_IDS), 4)}
    save(V283 / "crossover_results.json", res)
    print(json.dumps(arm["_summary"], indent=1))


# ------------------------------------------------- PHASE 3: harder coding
CODING_TASKS_V283 = [
    {"id": "parse_duration", "func": "parse_duration",
     "spec": ("Write a Python function parse_duration(s: str) -> int that parses a "
              "duration string made of integer components with units 'h', 'm', 's', "
              "appearing in that order, each unit optional but at least one required "
              "(e.g. '2h45m10s', '90m', '2h5s'), and returns the total number of "
              "seconds. Component values may be any non-negative integer (they need "
              "not be < 60). Raise ValueError for anything else: empty string, unknown "
              "characters, units out of order, a repeated unit, or a unit with no "
              "digits before it."),
     "tests": [
         "assert sol.parse_duration('1h30m15s') == 5415",
         "assert sol.parse_duration('90m') == 5400 and sol.parse_duration('2h5s') == 7205",
         "assert sol.parse_duration('0s') == 0 and sol.parse_duration('10h') == 36000",
         "ok = 0\ntry:\n    sol.parse_duration('1s30m')\nexcept ValueError:\n    ok = 1\nassert ok == 1",
         "for bad in ('', 'h', '5x', '5m5m', '1h2h'):\n    ok = 0\n    try:\n        sol.parse_duration(bad)\n    except ValueError:\n        ok = 1\n    assert ok == 1, bad",
     ]},
    {"id": "merge_intervals", "func": "merge_intervals",
     "spec": ("Write a Python function merge_intervals(intervals) that takes a list of "
              "closed integer intervals [start, end] (start <= end), possibly unsorted "
              "and overlapping. Merge every group of intervals that overlap or touch "
              "at an endpoint ([1,3] and [3,5] merge into [1,5]; [1,2] and [3,4] do "
              "NOT merge). Return the merged intervals as lists, sorted by start. Do "
              "not mutate the input list."),
     "tests": [
         "assert sol.merge_intervals([[1,3],[2,6],[8,10],[15,18]]) == [[1,6],[8,10],[15,18]]",
         "assert sol.merge_intervals([[1,3],[3,5]]) == [[1,5]]",
         "assert sol.merge_intervals([[5,6],[1,10],[2,3]]) == [[1,10]]",
         "assert sol.merge_intervals([]) == [] and sol.merge_intervals([[-4,-2]]) == [[-4,-2]]",
         "xs = [[3,4],[1,2]]\nr = sol.merge_intervals(xs)\nassert r == [[1,2],[3,4]] and xs == [[3,4],[1,2]]",
     ]},
    {"id": "interval_gaps", "func": "interval_gaps",
     "spec": ("Write a Python function interval_gaps(busy, lo, hi) -> list. busy is a "
              "list of half-open integer intervals [start, end) that may be unsorted, "
              "overlapping, empty (start == end), or extend beyond [lo, hi) — clip "
              "them to [lo, hi). Return the maximal half-open sub-intervals of "
              "[lo, hi) NOT covered by any busy interval, as [start, end) lists "
              "sorted ascending. Return [] if fully covered; return [[lo, hi]] if "
              "nothing overlaps [lo, hi). Assume lo < hi. Empty intervals cover "
              "nothing."),
     "tests": [
         "assert sol.interval_gaps([[9,10],[12,13]], 9, 17) == [[10,12],[13,17]]",
         "assert sol.interval_gaps([], 0, 5) == [[0,5]]",
         "assert sol.interval_gaps([[3,6],[1,4]], 0, 8) == [[0,1],[6,8]]",
         "assert sol.interval_gaps([[-5,2],[7,100]], 0, 10) == [[2,7]]",
         "assert sol.interval_gaps([[0,3],[3,10]], 0, 10) == [] and sol.interval_gaps([[5,5]], 4, 6) == [[4,6]]",
     ]},
    {"id": "add_business_days", "func": "add_business_days",
     "spec": ("Write a Python function add_business_days(date_str: str, n: int) -> str. "
              "date_str is an ISO date 'YYYY-MM-DD'; n >= 0. Return the date that is n "
              "business days after date_str, formatted 'YYYY-MM-DD'. Business days are "
              "Monday through Friday. Each of the n steps advances to the NEXT business "
              "day (so from a Friday or a weekend day, one step lands on Monday). The "
              "start date itself is never counted. If n == 0, return date_str "
              "unchanged even if it falls on a weekend."),
     "tests": [
         "assert sol.add_business_days('2026-07-07', 2) == '2026-07-09'",
         "assert sol.add_business_days('2026-07-10', 1) == '2026-07-13'",
         "assert sol.add_business_days('2026-07-11', 1) == '2026-07-13' and sol.add_business_days('2026-07-11', 0) == '2026-07-11'",
         "assert sol.add_business_days('2026-07-30', 5) == '2026-08-06'",
         "assert sol.add_business_days('2026-07-07', 10) == '2026-07-21'",
     ]},
    {"id": "split_csv_line", "func": "split_csv_line",
     "spec": ("Write a Python function split_csv_line(line: str) -> list that splits "
              "one CSV record: fields are separated by commas; a field may be enclosed "
              "in double quotes, in which case it may contain commas, and a doubled "
              "double-quote '\"\"' inside it means one literal double-quote character; "
              "the enclosing quotes are removed. Unquoted fields are taken verbatim "
              "(no whitespace trimming). Empty fields are allowed, including at the "
              "ends ('a,' has two fields). Assume the input is well-formed."),
     "tests": [
         "assert sol.split_csv_line('a,b,c') == ['a','b','c']",
         "assert sol.split_csv_line('a,\"b,c\",d') == ['a','b,c','d']",
         "assert sol.split_csv_line('\"he said \"\"hi\"\"\",x') == ['he said \"hi\"', 'x']",
         "assert sol.split_csv_line('a,,c') == ['a','','c'] and sol.split_csv_line('a,') == ['a','']",
         "assert sol.split_csv_line('\"\"') == [''] and sol.split_csv_line('\" a \",b') == [' a ','b'] and sol.split_csv_line('\"\",\"\"') == ['','']",
     ]},
    {"id": "run_turnstile", "func": "run_turnstile",
     "spec": ("Write a Python function run_turnstile(events) -> dict simulating a coin "
              "turnstile state machine. States: 'locked' (initial) and 'unlocked'. "
              "Events (strings in the input list): 'coin' and 'push'. In 'locked': "
              "'coin' unlocks; 'push' stays locked and increments a 'blocked' counter. "
              "In 'unlocked': 'coin' stays unlocked and increments a 'wasted' counter "
              "(the coin was wasted); 'push' lets one person pass (increment 'passes') "
              "and locks again. Any other event raises ValueError. Return "
              "{'state': final_state, 'passes': ..., 'blocked': ..., 'wasted': ...}."),
     "tests": [
         "assert sol.run_turnstile(['coin','push']) == {'state':'locked','passes':1,'blocked':0,'wasted':0}",
         "assert sol.run_turnstile([]) == {'state':'locked','passes':0,'blocked':0,'wasted':0}",
         "assert sol.run_turnstile(['push','push','coin']) == {'state':'unlocked','passes':0,'blocked':2,'wasted':0}",
         "assert sol.run_turnstile(['coin','coin','push','push']) == {'state':'locked','passes':1,'blocked':1,'wasted':1}",
         "ok = 0\ntry:\n    sol.run_turnstile(['coin','jump'])\nexcept ValueError:\n    ok = 1\nassert ok == 1",
     ]},
]


def run_coding(model: str) -> None:
    pack = h2h.ensure_pack("h2h-coding-v282", "software engineer")  # NOTHING ingested
    path = V283 / "coding_results.json"
    rows = load(path)
    for task in CODING_TASKS_V283:
        row = rows.get(task["id"], {"id": task["id"]})
        if "frontier" not in row:
            row["frontier"] = h2h.coding_side(
                task, lambda p: h2h.or_call(model, p), "frontier")
        if "factory" not in row:
            row["factory"] = h2h.coding_side(
                task, lambda p: h2h.factory_ask(pack, p), "factory")
        rows[task["id"]] = row
        save(path, rows)
    summary = {"frontier_model": model, "n": len(CODING_TASKS_V283)}
    for side in ("frontier", "factory"):
        summary[side] = {
            "tasks_passed": sum(rows[t["id"]][side]["task_pass"] for t in CODING_TASKS_V283),
            "first_try_tests": sum(rows[t["id"]][side]["attempts"][0]["tests"]["passed"]
                                   for t in CODING_TASKS_V283),
            "unit_tests_passed": sum(rows[t["id"]][side]["final_passed"]
                                     for t in CODING_TASKS_V283),
            "unit_tests_total": sum(rows[t["id"]][side]["final_total"]
                                    for t in CODING_TASKS_V283),
        }
    summary["frontier_cost_usd"] = round(sum(
        a.get("usage", {}).get("cost", 0) or 0
        for t in CODING_TASKS_V283 for a in rows[t["id"]]["frontier"]["attempts"]), 4)
    rows["_summary"] = summary
    save(path, rows)
    print(json.dumps(summary, indent=1))


# ----------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True,
                    choices=["phase1", "arm-a", "arm-b", "arm-c", "coding", "selftest"])
    args = ap.parse_args()
    V283.mkdir(parents=True, exist_ok=True)
    model = frontier_model()
    print(f"frontier model: {model}")
    if args.phase == "phase1":
        phase1()
    elif args.phase == "arm-a":
        arm_a(model)
    elif args.phase == "arm-b":
        arm_b(model)
    elif args.phase == "arm-c":
        arm_c(model)
    elif args.phase == "coding":
        run_coding(model)
    elif args.phase == "selftest":
        # author check: reference solutions must pass every unit test
        refs = json.loads((V283 / "reference_solutions.json").read_text())
        for task in CODING_TASKS_V283:
            res = h2h.run_tests(task, refs[task["id"]])
            status = "OK" if res["passed"] == res["total"] else f"FAIL {res}"
            print(f"selftest {task['id']}: {res['passed']}/{res['total']} {status}")


if __name__ == "__main__":
    main()
