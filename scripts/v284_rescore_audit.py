"""v284 adversarial audit: independent re-derivation of every v282/v283 score.

Re-runs the deterministic scorers on every stored answer and compares to the
stored numbers. Also dumps every item (task, side, expected, auto score,
extracted verdict, full text) for manual adjudication.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path("/Users/brunobiangulo/projects/selflearning")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import head2head_v282 as h2h  # noqa: E402
import head2head_v283 as h3  # noqa: E402
import simulate_owner_session_legal as legal  # noqa: E402

V282 = ROOT / "docs/runs/v282_head2head_20260705"
V283 = ROOT / "docs/runs/v283_crossover_20260705"
SCRATCH = ROOT / "docs/runs"
DISC = []


def flag(where, what, stored, recomputed):
    DISC.append({"where": where, "what": what, "stored": stored, "recomputed": recomputed})
    print(f"DISCREPANCY {where} {what}: stored={stored} recomputed={recomputed}")


def cmp_score(where, stored, recomputed):
    if stored != recomputed:
        flag(where, "score", stored, recomputed)


tasks = h2h.build_legal_tasks()
tasks_by_id = {t["id"]: t for t in tasks}

# ---- 0. determinism: rebuilt tasks match stored facts/expected -------------
lr = json.loads((V282 / "legal_results.json").read_text())
for t in tasks:
    if t["kind"] != "verdict":
        continue
    row = lr[t["id"]]
    if row["facts"] != t["facts"]:
        flag(f"v282/{t['id']}", "facts", row["facts"], t["facts"])
    if row["expected"] != t["expected"]:
        flag(f"v282/{t['id']}", "expected", row["expected"], t["expected"])

# independent re-derivation of expected verdicts from the rendered clause text
# (apply the playbook rules to the clause by eye -> encoded here again)
print("\n--- expected verdicts (facts -> expected -> clause) ---")
for t in tasks:
    if t["kind"] == "verdict":
        print(t["id"], t["facts"], "->", t["expected"])

items = []  # manual-ledger dump


def add_item(exp_name, task_id, side, expected, auto, text, extra=None):
    items.append({"experiment": exp_name, "task": task_id, "side": side,
                  "expected": expected, "auto": auto,
                  "verdict_json": legal.last_json_verdict(text) if isinstance(expected, dict) else None,
                  "text": text, "extra": extra})


# ---- 1. v282 legal ----------------------------------------------------------
print("\n--- v282 legal rescore ---")
for t in tasks:
    row = lr[t["id"]]
    for side in ("frontier", "factory"):
        s = h2h.score_legal(t, row[side]["text"])
        cmp_score(f"v282/legal/{t['id']}/{side}", row[side]["score"], s)
        add_item("v282_legal", t["id"], side,
                 t.get("expected") or "memo_checks", s, row[side]["text"])
summ = lr["_summary"]
for side in ("frontier", "factory"):
    mean = round(sum(lr[t["id"]][side]["score"]["score"] for t in tasks) / len(tasks), 3)
    if summ["means"][side] != mean:
        flag("v282/legal/_summary", f"mean {side}", summ["means"][side], mean)
    print(f"v282 legal mean {side}: {mean}")

# latency check
for side in ("frontier", "factory"):
    lat = round(sum(lr[t["id"]][side]["latency_s"] for t in tasks) / len(tasks), 1)
    print(f"v282 legal mean latency {side}: {lat}s")
cost = round(sum(lr[t["id"]]["frontier"]["usage"].get("cost", 0) for t in tasks), 4)
print("v282 legal frontier cost:", cost, "stored:", summ["frontier_cost_usd"])

# ---- 2. v283 phase1 ---------------------------------------------------------
print("\n--- v283 phase1 rescore ---")
p1 = json.loads((V283 / "phase1_legal_rescore.json").read_text())
for t in tasks:
    row = p1[t["id"]]
    s = h2h.score_legal(t, row["factory"]["text"])
    cmp_score(f"v283/phase1/{t['id']}/factory", row["factory"]["score"], s)
    add_item("v283_phase1_capfix", t["id"], "factory",
             t.get("expected") or "memo_checks", s, row["factory"]["text"])
mean = round(sum(p1[t["id"]]["factory"]["score"]["score"] for t in tasks) / len(tasks), 3)
print("v283 phase1 factory mean:", mean, "stored:", p1["_summary"]["factory_mean_800cap"])
if mean != p1["_summary"]["factory_mean_800cap"]:
    flag("v283/phase1/_summary", "mean", p1["_summary"]["factory_mean_800cap"], mean)

# ---- 3. arms ---------------------------------------------------------------
cx = json.loads((V283 / "crossover_results.json").read_text())

print("\n--- arm A rescore ---")
arm = cx["arm_a_no_repaste"]
for t in tasks:
    row = arm[t["id"]]
    for side in ("frontier", "factory"):
        s = h2h.score_legal(t, row[side]["text"])
        cmp_score(f"v283/armA/{t['id']}/{side}", row[side]["score"], s)
        add_item("v283_armA_norepaste", t["id"],
                 side + ("(reused_p1)" if row[side].get("reused_from") else ""),
                 t.get("expected") or "memo_checks", s, row[side]["text"])
    # reused rows must byte-match phase1
    if row["factory"]["text"] != p1[t["id"]]["factory"]["text"]:
        flag(f"v283/armA/{t['id']}", "factory reuse mismatch", "differs", "phase1")
for side in ("frontier", "factory"):
    mean = round(sum(arm[t["id"]][side]["score"]["score"] for t in tasks) / len(tasks), 3)
    print(f"arm A mean {side}: {mean} stored: {arm['_summary']['means'][side]}")
    if mean != arm["_summary"]["means"][side]:
        flag("v283/armA/_summary", side, arm["_summary"]["means"][side], mean)

print("\n--- arm B rescore ---")
arm = cx["arm_b_drift"]
vts = [t for t in tasks if t["kind"] == "verdict"]
for t in vts:
    row = arm[t["id"]]
    alt = h3.corrupted_expected(t["facts"])
    if row["expected_corrupted"] != alt:
        flag(f"v283/armB/{t['id']}", "expected_corrupted", row["expected_corrupted"], alt)
    disc = alt != t["expected"]
    if row["discriminates"] != disc:
        flag(f"v283/armB/{t['id']}", "discriminates", row["discriminates"], disc)
    for side in ("frontier", "factory"):
        st = h2h.score_legal(t, row[side]["text"])
        sc = h2h.score_legal({**t, "expected": alt}, row[side]["text"])
        fol = h3.which_rule_followed(t, row[side]["text"], alt)
        cmp_score(f"v283/armB/{t['id']}/{side}/vs_true", row[side]["score_vs_true"], st)
        cmp_score(f"v283/armB/{t['id']}/{side}/vs_corrupted", row[side]["score_vs_corrupted"], sc)
        if row[side]["followed"] != fol:
            flag(f"v283/armB/{t['id']}/{side}", "followed", row[side]["followed"], fol)
        add_item("v283_armB_drift", t["id"],
                 side + ("(reused_p1)" if row[side].get("reused_from") else ""),
                 {"true": t["expected"], "corrupted": alt, "discriminates": disc},
                 {"vs_true": st, "vs_corrupted": sc, "followed": fol}, row[side]["text"])
for side in ("frontier", "factory"):
    mean = round(sum(arm[t["id"]][side]["score_vs_true"]["score"] for t in vts) / len(vts), 3)
    print(f"arm B mean_vs_true {side}: {mean} stored: {arm['_summary']['means_vs_true'][side]}")
    if mean != arm["_summary"]["means_vs_true"][side]:
        flag("v283/armB/_summary", side, arm["_summary"]["means_vs_true"][side], mean)

print("\n--- arm C rescore ---")
arm = cx["arm_c_correction"]
for tid in h3.CORRECTION_TASK_IDS:
    t = tasks_by_id[tid]
    new_exp = h3.corrected_expected(t["facts"])
    row = arm[tid]
    if row["expected_after_correction"] != new_exp:
        flag(f"v283/armC/{tid}", "expected_after", row["expected_after_correction"], new_exp)
    ctask = {**t, "expected": new_exp}
    for side in ("frontier", "factory"):
        s = h2h.score_legal(ctask, row[side]["text"])
        so = h2h.score_legal(t, row[side]["text"])
        cmp_score(f"v283/armC/{tid}/{side}", row[side]["score"], s)
        cmp_score(f"v283/armC/{tid}/{side}/vs_old", row[side]["score_vs_old_rule"], so)
        add_item("v283_armC_correction", tid, side,
                 {"after_correction": new_exp, "before": t["expected"]},
                 {"vs_corrected": s, "vs_old": so}, row[side]["text"])
for side in ("frontier", "factory"):
    mean = round(sum(arm[tid][side]["score"]["score"] for tid in h3.CORRECTION_TASK_IDS) / 3, 3)
    print(f"arm C mean {side}: {mean} stored: {arm['_summary']['means_vs_corrected_rule'][side]}")
    if mean != arm["_summary"]["means_vs_corrected_rule"][side]:
        flag("v283/armC/_summary", side, arm["_summary"]["means_vs_corrected_rule"][side], mean)

# ---- 4. coding: re-execute every stored attempt ----------------------------
def audit_coding(name, path, task_list):
    print(f"\n--- {name} coding re-execution ---")
    rows = json.loads(path.read_text())
    for task in task_list:
        row = rows[task["id"]]
        for side in ("frontier", "factory"):
            attempts = row[side]["attempts"]
            per = []
            for i, att in enumerate(attempts):
                res = h2h.run_tests(task, att["code"])
                per.append(res)
                if res["passed"] != att["tests"]["passed"]:
                    flag(f"{name}/{task['id']}/{side}/attempt{i}", "tests passed",
                         att["tests"]["passed"], res["passed"])
            final = per[0]
            if len(per) > 1:
                final = per[1] if per[1]["passed"] >= per[0]["passed"] else per[0]
            if final["passed"] != row[side]["final_passed"]:
                flag(f"{name}/{task['id']}/{side}", "final_passed",
                     row[side]["final_passed"], final["passed"])
            if (final["passed"] == final["total"]) != row[side]["task_pass"]:
                flag(f"{name}/{task['id']}/{side}", "task_pass",
                     row[side]["task_pass"], final["passed"] == final["total"])
            add_item(name + "_coding", task["id"], side,
                     f"{final['total']} unit tests",
                     {"attempts": [p["passed"] for p in per],
                      "final": final["passed"], "task_pass": final["passed"] == final["total"],
                      "fail_details": [d for p in per for d in p["details"] if not d["passed"]]},
                     "\n\n=== ATTEMPT SPLIT ===\n\n".join(a["code"] for a in attempts))
    s = rows["_summary"]
    for side in ("frontier", "factory"):
        tp = sum(rows[t["id"]][side]["task_pass"] for t in task_list)
        up = sum(rows[t["id"]][side]["final_passed"] for t in task_list)
        print(f"{name} {side}: tasks {tp}/{len(task_list)} tests {up} "
              f"(stored {s[side]['tasks_passed']}/{s[side]['unit_tests_passed']})")

audit_coding("v282", V282 / "coding_results.json", h2h.CODING_TASKS)
audit_coding("v283", V283 / "coding_results.json", h3.CODING_TASKS_V283)

# reference solutions selftest
print("\n--- v283 reference solutions ---")
refs = json.loads((V283 / "reference_solutions.json").read_text())
for task in h3.CODING_TASKS_V283:
    res = h2h.run_tests(task, refs[task["id"]])
    print(f"ref {task['id']}: {res['passed']}/{res['total']}")
    if res["passed"] != res["total"]:
        flag(f"v283/refs/{task['id']}", "reference fails", "30/30 claimed", res)

# ---- write dumps ------------------------------------------------------------
(SCRATCH / "v284_rescore_discrepancies_20260705.json").write_text(json.dumps(DISC, indent=1))
(SCRATCH / "v284_rescore_items_20260705.json").write_text(json.dumps(items, indent=1))
print(f"\n{len(DISC)} discrepancies; {len(items)} items dumped for manual review")
