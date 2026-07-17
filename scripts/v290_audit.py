"""v290 adversarial self-audit: independently re-derive every stored score from
the raw transcripts, build an item-by-item ledger, hunt false-pos/neg, and check
the structural invariants (clean weights, arms differ only as intended, no
compute_failed scored as correct)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import head2head_v290_private_finance as v290  # noqa: E402

V = v290.V290
tasks = {t["id"]: t for t in v290.build_tasks()}


def load(name):
    p = V / name
    return json.loads(p.read_text()) if p.exists() else {}


def transcripts():
    out = []
    for line in (V / "transcripts.jsonl").read_text().splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def indep_score(task, text, expected_override=None):
    """Independent re-derivation using the same deterministic scorers."""
    return v290.score_task(task, text, expected_override)


def main():
    fb = load("factory_base.json")
    arms = load("arms.json")
    tr = transcripts()
    ledger = []
    discrepancies = []

    print("=== STRUCTURAL INVARIANTS ===")
    ic = load("ingest_check.json")
    st = ic.get("adapter_state", {})
    print(f"clean weights: adapter_rows={st.get('adapter_rows')} champion_rows="
          f"{st.get('champion_rows')} training_rows={st.get('training_example_rows')} "
          f"clean_base_guaranteed={st.get('clean_base_guaranteed')}")

    # compute_failed must NOT be scored correct
    cf = [(tid, fb[tid]["score"]["score"]) for tid in fb
          if tid != "_summary" and fb[tid].get("route") == "compute_failed"]
    print(f"compute_failed tasks: {cf}  (all scores must be 0.0)")
    for tid, sc in cf:
        if sc != 0.0:
            discrepancies.append(f"compute_failed {tid} scored {sc} != 0")

    # ---- factory_base re-score from transcripts ----
    print("\n=== FACTORY BASE: independent re-score from transcripts ===")
    fb_tr = {r["task"]: r for r in tr if r["phase"] == "factory_base"}
    for tid, task in tasks.items():
        stored = fb[tid]
        raw = fb_tr[tid]["text"]
        redo = indep_score(task, raw)
        agree = redo["score"] == stored["score"]["score"]
        if not agree:
            discrepancies.append(f"factory {tid}: stored {stored['score']['score']} vs redo {redo['score']}")
        ledger.append({"arm": "factory_base", "task": tid, "route": stored.get("route"),
                       "expected": task["expected"], "parsed": redo.get("parsed"),
                       "stored": stored["score"]["score"], "redo": redo["score"],
                       "agree": agree, "answer_head": raw[:120].replace("\n", " ")})
        print(f"  {tid:18s} route={str(stored.get('route')):14s} exp={task['expected']} "
              f"parsed={redo.get('parsed')} stored={stored['score']['score']} redo={redo['score']} "
              f"{'OK' if agree else 'MISMATCH'}")

    # ---- frontier arms A/B re-score from transcripts ----
    for arm_key in ("arm_a_fresh_paste", "arm_b_no_repaste"):
        print(f"\n=== {arm_key}: independent re-score ===")
        arm = arms.get(arm_key, {})
        arm_tr = {r["task"]: r for r in tr if r["phase"] == arm_key}
        for tid, task in tasks.items():
            if tid not in arm:
                continue
            stored = arm[tid]
            raw = arm_tr[tid]["text"]
            redo = indep_score(task, raw)
            agree = redo["score"] == stored["score"]["score"]
            if not agree:
                discrepancies.append(f"{arm_key} {tid}: stored {stored['score']['score']} vs redo {redo['score']}")
            ledger.append({"arm": arm_key, "task": tid, "expected": task["expected"],
                           "parsed": redo.get("parsed"), "stored": stored["score"]["score"],
                           "redo": redo["score"], "agree": agree,
                           "answer_head": raw[:120].replace("\n", " ")})
            print(f"  {tid:18s} exp={task['expected']} parsed={redo.get('parsed')} "
                  f"stored={stored['score']['score']} redo={redo['score']} "
                  f"{'OK' if agree else 'MISMATCH'}")

    # ---- arm C drift: verify followed-rule derivation ----
    print("\n=== arm_c_drift: which-rule-followed re-derivation ===")
    argc = arms.get("arm_c_drift", {})
    c_tr = {r["task"]: r for r in tr if r["phase"] == "arm_c_drift"}
    for tid in argc:
        if tid == "_summary":
            continue
        task = tasks[tid]
        raw = c_tr[tid]["text"]
        fr_follow = v290.which_rule_followed(task, raw)
        stored_fr = argc[tid]["frontier"]["followed"]
        fa_text = argc[tid]["factory"]["text"]
        fa_follow = v290.which_rule_followed(task, fa_text)
        stored_fa = argc[tid]["factory"]["followed"]
        ok = fr_follow == stored_fr and fa_follow == stored_fa
        if not ok:
            discrepancies.append(f"arm_c {tid}: follow mismatch")
        print(f"  {tid:18s} true={task['expected']} corrupt={task['drift_expected']} | "
              f"frontier={fr_follow}(stored {stored_fr}) factory={fa_follow}(stored {stored_fa}) "
              f"{'OK' if ok else 'MISMATCH'}")

    # ---- arm D correction ----
    print("\n=== arm_d_correction: re-score before/after ===")
    argd = arms.get("arm_d_correction", {})
    d_tr = [r for r in tr if r["phase"] == "arm_d_correction"]
    for tid in argd:
        if tid.startswith("_"):
            continue
        task = tasks[tid]
        exp_after = argd[tid]["expected_after"]
        fr_raw = next((r["text"] for r in d_tr if r["task"] == tid and r["side"] == "frontier"), "")
        fa_raw = next((r["text"] for r in d_tr if r["task"] == tid and r["side"] == "factory"), "")
        fr_redo = v290.score_compute(exp_after, task["tol"], fr_raw)["score"]
        fa_redo = v290.score_compute(exp_after, task["tol"], fa_raw)["score"]
        ok = (fr_redo == argd[tid]["frontier"]["score"]["score"]
              and fa_redo == argd[tid]["factory"]["score"]["score"])
        if not ok:
            discrepancies.append(f"arm_d {tid}: score mismatch")
        print(f"  {tid:18s} dep={argd[tid]['is_dependent']} exp_before={argd[tid]['expected_before']} "
              f"exp_after={exp_after} | frontier redo={fr_redo}(p={v290.parse_number(fr_raw)}) "
              f"factory redo={fa_redo}(p={v290.parse_number(fa_raw)}, route={argd[tid]['factory']['route']}) "
              f"{'OK' if ok else 'MISMATCH'}")

    # ---- arms-differ-only-as-intended: check frontier prompts ----
    print("\n=== ARMS DIFFER ONLY AS INTENDED (prompt check) ===")
    def fp(phase, tid):
        return next((r["prompt"] for r in tr if r["phase"] == phase and r["task"] == tid
                     and r["side"] == "frontier"), None)
    tid0 = "perdiem_multicity"
    pa, pb = fp("arm_a_fresh_paste", tid0), fp("arm_b_no_repaste", tid0)
    print(f"  A has policy pasted: {'PRIVATE POLICY' in (pa or '')}")
    print(f"  B has NO policy pasted: {'PRIVATE POLICY' not in (pb or '')}")
    pc = fp("arm_c_drift", tid0)
    print(f"  C has policy with drift ($110): {'110.00' in (pc or '') and '95.00' not in (pc or '')}")

    print("\n=== AUDIT SUMMARY ===")
    print(f"ledger items: {len(ledger)}")
    print(f"auto-vs-independent discrepancies: {len(discrepancies)}")
    for d in discrepancies:
        print("  DISCREPANCY:", d)
    (V / "audit_ledger.json").write_text(json.dumps(
        {"ledger": ledger, "discrepancies": discrepancies}, indent=1))
    print(f"\nwrote {V/'audit_ledger.json'}")


if __name__ == "__main__":
    main()
