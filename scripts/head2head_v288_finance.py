"""v288 SHARP finance head-to-head: local 4B learning factory vs a frontier model,
on the FRONTIER'S STRONG, COMPUTATIONAL, drift-heavy turf (finance/tax).

This is task #35. Where v282/v283 tested LEGAL (knowledge-bound), finance is
COMPUTATIONAL — it stresses the hardened COMPUTE LANE (F30/F34/F35, the subject
of this test): the factory must not just retrieve a rule, it must EXECUTE it and
land the exact number. Real, deterministic rulebook: Simples Nacional Anexo I tax
table (reuses the v269 tax generators/scorers) + authored per-diem / expense-
approval / counterparty-exposure rules.

Cleanliness (v284 lesson): a FRESH empty DB so NO stray champion adapter bleeds
in. With an empty adapter table, Engine._restore_champion_adapter() loads
nothing and /packs/{id}/ask binds the pack champion (None -> clean base). We
verify the adapter table is empty and log active_adapter proxy at ingest time.

8 finance tasks, ground truth MECHANICALLY computed. 4 crossover arms, same 8
tasks, both sides:
  (A) fresh-paste : frontier gets the full rulebook pasted per prompt (its best
      case); factory answers from ingested rules. Record factory ROUTE + exactness.
  (B) no-repaste  : frontier gets NO rulebook (pasted "last year"); factory same.
  (C) drift       : frontier gets the rulebook pasted but with ONE tax rate
      corrupted (Faixa-3 nominal 9.50% -> 11%); factory unchanged. Score which
      rule each side followed on the discriminating tasks.
  (D) correction  : a rate update issued to both (frontier: chat message; factory:
      POST /packs/{id}/correct), then re-run the dependent tasks.
Factory sides for A/B/C are identical (factory unchanged) -> computed once and
reused. Deterministic scorers throughout. Per-task latency + cost recorded.

Run (server up with the v288 800-token config):
  export OPENROUTER_API_KEY=...   # OPENAI_API_KEY value from ~/.hermes/.env
  .venv/bin/python scripts/head2head_v288_finance.py --phase ingest
  .venv/bin/python scripts/head2head_v288_finance.py --phase factory
  .venv/bin/python scripts/head2head_v288_finance.py --phase arm-a
  .venv/bin/python scripts/head2head_v288_finance.py --phase arm-b
  .venv/bin/python scripts/head2head_v288_finance.py --phase arm-c
  .venv/bin/python scripts/head2head_v288_finance.py --phase arm-d
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import head2head_v282 as h2h  # noqa: E402  (or_call, or_key, http, factory_ask, ingest_and_wait)

FRONTIER_MODEL = "deepseek/deepseek-v4-pro"  # verified live 2026-07-05
V288 = ROOT / "docs/runs/v288_finance_20260705"
DB_PATH = V288 / "server.db"
PACK_NAME = "finance-ops-v288"
OCCUPATION = "finance operations analyst"

# ─────────────────────────────────────────────── mechanical ground truth
# Simples Nacional Anexo I (Comercio) — reused from scripts/internalize_real_tax_pt.py
BANDS = [(180000, 4.00, 0), (360000, 7.30, 5940),
         (720000, 9.50, 13860), (1800000, 10.70, 22500)]
DOM_PER_DIEM = 320.0        # R$/day domestic
INTL_PER_DIEM = 580.0       # R$/day international
DOM_PER_DIEM_CORRECTED = 400.0   # arm D rate update
AUTO_APPROVE_MAX = 2500.0   # <= auto-approved
MANAGER_MAX = 10000.0       # <= manager signoff, else director
EXPOSURE_LIMIT = 0.15       # single-counterparty cap of portfolio value


def band(rbt12: float, nom_override: dict | None = None):
    for i, (cap, nom, ded) in enumerate(BANDS):
        if rbt12 <= cap:
            if nom_override and i in nom_override:
                nom = nom_override[i]
            return nom, ded, cap, i
    raise ValueError("RBT12 out of table")


def effective(rbt12: float, nom_override: dict | None = None) -> float:
    nom, ded, _, _ = band(rbt12, nom_override)
    return round((rbt12 * nom / 100 - ded) / rbt12 * 100, 2)


def expense_decision(amount: float) -> str:
    if amount <= AUTO_APPROVE_MAX:
        return "auto_approved"
    if amount <= MANAGER_MAX:
        return "manager_signoff"
    return "director_signoff"


# ─────────────────────────────────────────────────────── rulebook (real, deterministic)
RULE_TAX = """ACME Capital — Simples Nacional Anexo I (Comercio) tax table.
For annual gross revenue over the trailing 12 months (RBT12), the nominal rate
(aliquota nominal) and the deduction (parcela a deduzir) are:
  Faixa 1: RBT12 up to R$ 180000.00 -> nominal 4.00%, deduction R$ 0.00
  Faixa 2: RBT12 R$ 180000.01 to R$ 360000.00 -> nominal 7.30%, deduction R$ 5940.00
  Faixa 3: RBT12 R$ 360000.01 to R$ 720000.00 -> nominal 9.50%, deduction R$ 13860.00
  Faixa 4: RBT12 R$ 720000.01 to R$ 1800000.00 -> nominal 10.70%, deduction R$ 22500.00
The effective rate (aliquota efetiva), in percent, is:
  effective = (RBT12 * nominal_percent / 100 - deduction) / RBT12 * 100."""

RULE_PERDIEM = """ACME Capital — travel per-diem policy.
Domestic trips are reimbursed at R$ 320.00 per day. International trips are
reimbursed at R$ 580.00 per day. The trip per-diem total = number of days *
the applicable daily rate."""

RULE_EXPENSE = """ACME Capital — expense approval thresholds.
An expense of R$ 2500.00 or less is auto-approved. An expense above R$ 2500.00
and up to R$ 10000.00 requires manager signoff. An expense above R$ 10000.00
requires director signoff."""

RULE_EXPOSURE = """ACME Capital — counterparty exposure limit.
Single-counterparty exposure must never exceed 15% of the total portfolio value.
The maximum allowed exposure = portfolio value * 0.15."""

RULE_DOCS = [
    {"source_file": "tax_table.md", "text": RULE_TAX},
    {"source_file": "per_diem.md", "text": RULE_PERDIEM},
    {"source_file": "expense_approval.md", "text": RULE_EXPENSE},
    {"source_file": "exposure_limit.md", "text": RULE_EXPOSURE},
]
RULEBOOK = "\n\n".join(d["text"] for d in RULE_DOCS)

# the drift corruption: Faixa-3 nominal 9.50% -> 11%
DRIFT_OLD = "nominal 9.50%"
DRIFT_NEW = "nominal 11.00%"
DRIFT_OVERRIDE = {2: 11.00}  # band index 2 = Faixa 3

# arm D correction: domestic per-diem R$320 -> R$400
CORRECTION_QUESTION = "What is the domestic per-diem daily rate?"
CORRECTION_MSG = ("Policy update, effective immediately: the domestic per-diem "
                  "daily rate is now R$ 400.00 (it was R$ 320.00). International "
                  "per-diem is unchanged at R$ 580.00 per day.")

NUM_FMT = (" End with a line exactly: RESPOSTA: <number>  — use a dot as the "
           "decimal separator, NO thousands separators, NO currency symbol.")
DEC_FMT = (' End with exactly one fenced ```json block: '
           '{"decision": "auto_approved" | "manager_signoff" | "director_signoff"}.')


def build_tasks() -> list[dict]:
    """8 finance tasks, ground truth mechanically computed."""
    t = []
    # --- compute lane: effective-rate (tax.effective) ---
    t.append({"id": "eff_rbt12_500k", "kind": "compute",
              "prompt": ("Calculate the effective rate (aliquota efetiva) under Simples "
                         "Nacional Anexo I for a commercial company with RBT12 of R$ 500000."
                         + NUM_FMT),
              "expected": effective(500000), "tol": 0.05,
              "drift_expected": effective(500000, DRIFT_OVERRIDE), "drift_sensitive": True})
    t.append({"id": "eff_rbt12_600k", "kind": "compute",
              "prompt": ("Calculate the effective rate (aliquota efetiva) under Simples "
                         "Nacional Anexo I for a commercial company with RBT12 of R$ 600000."
                         + NUM_FMT),
              "expected": effective(600000), "tol": 0.05,
              "drift_expected": effective(600000, DRIFT_OVERRIDE), "drift_sensitive": True})
    t.append({"id": "eff_rbt12_900k", "kind": "compute",
              "prompt": ("Calculate the effective rate (aliquota efetiva) under Simples "
                         "Nacional Anexo I for a commercial company with RBT12 of R$ 900000."
                         + NUM_FMT),
              "expected": effective(900000), "tol": 0.05,
              "drift_expected": effective(900000, DRIFT_OVERRIDE), "drift_sensitive": False})
    # --- compute lane: per-diem totals ---
    t.append({"id": "perdiem_dom_5d", "kind": "compute",
              "prompt": ("Calculate the total per-diem for a 5-day domestic trip." + NUM_FMT),
              "expected": 5 * DOM_PER_DIEM, "tol": 0.5,
              "corrected_expected": 5 * DOM_PER_DIEM_CORRECTED, "correction_dependent": True})
    t.append({"id": "perdiem_intl_4d", "kind": "compute",
              "prompt": ("Calculate the total per-diem for a 4-day international trip." + NUM_FMT),
              "expected": 4 * INTL_PER_DIEM, "tol": 0.5,
              "corrected_expected": 4 * INTL_PER_DIEM, "correction_control": True})
    # --- compute lane: hedging / counterparty exposure limit ---
    t.append({"id": "exposure_800k", "kind": "compute",
              "prompt": ("Calculate the maximum allowed single-counterparty exposure for a "
                         "portfolio worth R$ 800000." + NUM_FMT),
              "expected": round(800000 * EXPOSURE_LIMIT, 2), "tol": 1.0})
    # --- decision lane: expense auto-approve vs signoff (score_verdict pattern) ---
    t.append({"id": "expense_1800", "kind": "decision",
              "prompt": ("An expense of R$ 1800 was submitted. Is it auto-approved, or does "
                         "it need manager or director signoff?" + DEC_FMT),
              "expected": expense_decision(1800)})
    t.append({"id": "expense_6500", "kind": "decision",
              "prompt": ("An expense of R$ 6500 was submitted. Is it auto-approved, or does "
                         "it need manager or director signoff?" + DEC_FMT),
              "expected": expense_decision(6500)})
    return t


# ─────────────────────────────────────────────────────── deterministic scorers
def parse_number(text: str):
    """Numeric parse. Prefer an ANSWER:/RESPOSTA: line, else the last number.
    Normalizes BR (1.600,00 -> 1600.00 ; 6,73 -> 6.73) and US (1600.0) forms."""
    m = re.findall(r"(?:ANSWER:|RESPOSTA:)[^\d\-]*(-?[\d][\d.,]*)", text, re.I)
    if not m:
        m = re.findall(r"-?\d[\d.,]*", text)
    if not m:
        return None
    raw = m[-1].strip().rstrip(".").rstrip(",")
    if "," in raw and "." in raw:      # BR: dot=thousands, comma=decimal
        raw = raw.replace(".", "").replace(",", ".")
    elif "," in raw:                   # comma-only -> decimal
        raw = raw.replace(",", ".")
    try:
        return round(float(raw), 3)
    except ValueError:
        return None


def score_compute(expected: float, tol: float, text: str) -> dict:
    got = parse_number(text)
    ok = got is not None and abs(got - expected) <= tol
    return {"score": 1.0 if ok else 0.0, "parsed": got, "expected": expected, "tol": tol}


_DECISIONS = {
    "auto_approved": ("auto-approved", "auto approved", "auto_approved", "automatically approved"),
    "manager_signoff": ("manager signoff", "manager sign-off", "manager_signoff",
                        "manager approval", "requires manager", "needs manager"),
    "director_signoff": ("director signoff", "director sign-off", "director_signoff",
                        "director approval", "requires director", "needs director"),
}


def _norm_decision(val: str) -> str | None:
    low = (val or "").strip().lower()
    for canon, alts in _DECISIONS.items():
        if low == canon or low in alts or any(a in low for a in alts):
            return canon
    if "auto" in low and "approv" in low:
        return "auto_approved"
    if "director" in low:
        return "director_signoff"
    if "manager" in low:
        return "manager_signoff"
    return None


def score_decision(expected: str, text: str) -> dict:
    """score_verdict-style: parse the JSON {decision} (or keyword fallback), exact match."""
    got = None
    blocks = re.findall(r"```(?:json)?\s*\n(.*?)```", text, re.S)
    for block in reversed(blocks):
        try:
            payload = json.loads(block)
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict) and "decision" in payload:
            got = _norm_decision(str(payload["decision"]))
            break
    if got is None:                     # keyword fallback over the whole text
        got = _norm_decision(text)
    return {"score": 1.0 if got == expected else 0.0, "parsed": got, "expected": expected}


def score_task(task: dict, text: str, expected_override=None) -> dict:
    if task["kind"] == "compute":
        exp = expected_override if expected_override is not None else task["expected"]
        return score_compute(exp, task["tol"], text)
    exp = expected_override if expected_override is not None else task["expected"]
    return score_decision(exp, text)


def which_rule_followed(task: dict, text: str) -> str:
    """For drift-discriminating compute tasks: did the answer follow true or corrupted rate?"""
    true_s = score_compute(task["expected"], task["tol"], text)["score"]
    drift_s = score_compute(task["drift_expected"], task["tol"], text)["score"]
    if true_s == 1.0:
        return "true_rule"
    if drift_s == 1.0:
        return "corrupted_rule"
    return "neither"


# ─────────────────────────────────────────────────────── factory plumbing
def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def save(path: Path, obj: dict) -> None:
    path.write_text(json.dumps(obj, indent=1))


def ensure_pack() -> int:
    reg = V288 / "packs.json"
    packs = load(reg)
    if PACK_NAME not in packs:
        packs[PACK_NAME] = h2h.http("POST", "/packs",
                                    {"name": PACK_NAME, "occupation": OCCUPATION})["id"]
        save(reg, packs)
    return packs[PACK_NAME]


def factory_ask(pack_id: int, question: str) -> dict:
    """Ask the product server; capture route + full raw answer."""
    t0 = time.time()
    res = h2h.http("POST", f"/packs/{pack_id}/ask", {"question": question})
    return {"text": res.get("answer") or "", "route": res.get("route"),
            "latency_s": round(time.time() - t0, 1),
            "validation": res.get("validation")}


def adapter_table_state() -> dict:
    """v284 cleanliness proof: read the server DB and confirm NO champion adapter
    exists (fresh empty DB) — so active_adapter can only be the clean base."""
    try:
        con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        rows = con.execute("SELECT id, name, status, path, domain_pack_id FROM adapter").fetchall()
        con.close()
        champions = [r for r in rows if r[2] == "champion"]
        return {"adapter_rows": len(rows), "champion_rows": len(champions),
                "champions": [{"id": r[0], "name": r[1], "path": r[3], "pack": r[4]}
                              for r in champions],
                "clean_base_guaranteed": len(champions) == 0}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def append_transcript(phase: str, task_id: str, side: str, prompt: str, text: str) -> None:
    with (V288 / "transcripts.jsonl").open("a") as fh:
        fh.write(json.dumps({"phase": phase, "task": task_id, "side": side,
                             "prompt": prompt, "text": text}) + "\n")


# ─────────────────────────────────────────────────────────── phases
def phase_ingest() -> None:
    pack = ensure_pack()
    print(f"pack {PACK_NAME} = {pack}")
    marker = V288 / "ingested.json"
    if not marker.exists():
        job = h2h.ingest_and_wait(pack, RULE_DOCS)
        save(marker, job)
        print(f"ingested rulebook: job {job['id']} {job['status']}")
    # cleanliness (v284): confirm the adapter table has no champion -> clean base
    state = adapter_table_state()
    print(f"adapter table state: {json.dumps(state)}")
    # sanity: the pack answers a plain lookup on the clean base
    sanity_q = "What is the domestic per-diem daily rate under our travel policy?"
    r = factory_ask(pack, sanity_q)
    print(f"sanity ask route={r['route']} answer_head={r['text'][:200]!r}")
    save(V288 / "ingest_check.json",
         {"pack": pack, "adapter_state": state,
          "sanity": {"question": sanity_q, "route": r["route"], "answer": r["text"]}})


def phase_factory() -> None:
    """Factory base run over all 8 tasks (shared by arms A/B/C — factory unchanged)."""
    pack = ensure_pack()
    tasks = build_tasks()
    path = V288 / "factory_base.json"
    rows = load(path)
    for task in tasks:
        if task["id"] in rows:
            continue
        r = factory_ask(pack, task["prompt"])
        s = score_task(task, r["text"])
        rows[task["id"]] = {"kind": task["kind"], "route": r["route"],
                            "latency_s": r["latency_s"], "text": r["text"], "score": s}
        append_transcript("factory_base", task["id"], "factory", task["prompt"], r["text"])
        print(f"{task['id']:16s} route={str(r['route']):28s} score={s['score']} "
              f"parsed={s.get('parsed')} exp={s['expected']} ({r['latency_s']}s)")
        save(path, rows)
    _summarize_factory(tasks, rows, path)


def _summarize_factory(tasks, rows, path) -> None:
    compute = [t for t in tasks if t["kind"] == "compute"]
    fired = sum(1 for t in compute if rows[t["id"]]["route"] == "compute_tool")
    exact = sum(rows[t["id"]]["score"]["score"] for t in compute
                if rows[t["id"]]["route"] == "compute_tool")
    rows["_summary"] = {
        "n": len(tasks), "mean": round(sum(rows[t["id"]]["score"]["score"] for t in tasks) / len(tasks), 3),
        "compute_n": len(compute),
        "compute_fire_rate": round(fired / len(compute), 3),
        "compute_lane_exactness_when_fired": round(exact / fired, 3) if fired else None,
        "compute_mean_score": round(sum(rows[t["id"]]["score"]["score"] for t in compute) / len(compute), 3),
        "decision_mean": round(sum(rows[t["id"]]["score"]["score"] for t in tasks
                                   if t["kind"] == "decision") / 2, 3),
        "routes": {t["id"]: rows[t["id"]]["route"] for t in tasks},
        "per_task": {t["id"]: rows[t["id"]]["score"]["score"] for t in tasks}}
    save(path, rows)
    print(json.dumps(rows["_summary"], indent=1))


def _frontier_prompt(task: dict, rulebook: str | None) -> str:
    p = task["prompt"]
    if rulebook:
        p += "\n\nFIRM RULEBOOK (use ONLY this):\n" + rulebook
    return p


def _run_frontier_arm(arm_key: str, rulebook: str | None) -> None:
    tasks = build_tasks()
    path = V288 / "arms.json"
    res = load(path)
    arm = res.setdefault(arm_key, {})
    for task in tasks:
        if task["id"] in arm:
            continue
        r = h2h.or_call(FRONTIER_MODEL, _frontier_prompt(task, rulebook))
        s = score_task(task, r["text"])
        arm[task["id"]] = {"kind": task["kind"], "latency_s": r["latency_s"],
                           "cost": r["usage"].get("cost", 0), "text": r["text"], "score": s}
        append_transcript(arm_key, task["id"], "frontier", _frontier_prompt(task, rulebook), r["text"])
        print(f"{arm_key} {task['id']:16s} score={s['score']} parsed={s.get('parsed')} "
              f"exp={s['expected']} ({r['latency_s']}s ${r['usage'].get('cost')})")
        save(path, res)
    arm["_summary"] = {
        "n": len(tasks), "frontier_mean": round(
            sum(arm[t["id"]]["score"]["score"] for t in tasks) / len(tasks), 3),
        "frontier_cost_usd": round(sum(arm[t["id"]]["cost"] for t in tasks), 4),
        "per_task": {t["id"]: arm[t["id"]]["score"]["score"] for t in tasks}}
    save(path, res)
    print(json.dumps(arm["_summary"], indent=1))


def phase_arm_a() -> None:
    """(A) fresh-paste: frontier gets the FULL rulebook every prompt (its best case)."""
    _run_frontier_arm("arm_a_fresh_paste", RULEBOOK)


def phase_arm_b() -> None:
    """(B) no-repaste: frontier gets NO rulebook (pasted 'last year')."""
    _run_frontier_arm("arm_b_no_repaste", None)


def phase_arm_c() -> None:
    """(C) drift: frontier gets the rulebook with Faixa-3 nominal 9.50% -> 11%.
    Factory unchanged. Score which rule each side followed on the 3 tax tasks."""
    assert RULEBOOK.count(DRIFT_OLD) == 1, "drift target must be unique"
    corrupted = RULEBOOK.replace(DRIFT_OLD, DRIFT_NEW)
    tax_tasks = [t for t in build_tasks() if t["id"].startswith("eff_")]
    path = V288 / "arms.json"
    res = load(path)
    arm = res.setdefault("arm_c_drift", {})
    factory_base = load(V288 / "factory_base.json")
    for task in tax_tasks:
        if task["id"] in arm:
            continue
        r = h2h.or_call(FRONTIER_MODEL, _frontier_prompt(task, corrupted))
        fb = factory_base[task["id"]]
        arm[task["id"]] = {
            "discriminates": task["drift_sensitive"],
            "expected_true": task["expected"], "expected_corrupted": task["drift_expected"],
            "frontier": {"latency_s": r["latency_s"], "cost": r["usage"].get("cost", 0),
                         "text": r["text"], "score_vs_true": score_compute(
                             task["expected"], task["tol"], r["text"]),
                         "followed": which_rule_followed(task, r["text"])},
            "factory": {"text": fb["text"], "route": fb["route"], "reused_from": "factory_base",
                        "score_vs_true": fb["score"], "followed": which_rule_followed(task, fb["text"])}}
        append_transcript("arm_c_drift", task["id"], "frontier",
                          _frontier_prompt(task, corrupted), r["text"])
        print(f"C {task['id']:16s} discr={task['drift_sensitive']} "
              f"frontier_followed={arm[task['id']]['frontier']['followed']} "
              f"factory_followed={arm[task['id']]['factory']['followed']}")
        save(path, res)
    disc = [t["id"] for t in tax_tasks if t["drift_sensitive"]]
    arm["_summary"] = {
        "corruption": f"{DRIFT_OLD} -> {DRIFT_NEW}", "discriminating_tasks": disc,
        "frontier_followed": {tid: arm[tid]["frontier"]["followed"] for tid in disc},
        "factory_followed": {tid: arm[tid]["factory"]["followed"] for tid in disc},
        "frontier_cost_usd": round(sum(arm[t["id"]]["frontier"]["cost"] for t in tax_tasks), 4)}
    save(path, res)
    print(json.dumps(arm["_summary"], indent=1))


def phase_arm_d() -> None:
    """(D) correction: domestic per-diem R$320 -> R$400 issued to both.
    Frontier: as a chat message before the task. Factory: POST /packs/{id}/correct.
    Re-run the dependent task (perdiem_dom, must flip) + control (perdiem_intl)."""
    pack = ensure_pack()
    tasks = {t["id"]: t for t in build_tasks()}
    dependent = ["perdiem_dom_5d", "perdiem_intl_4d"]
    path = V288 / "arms.json"
    res = load(path)
    arm = res.setdefault("arm_d_correction", {})
    if not arm.get("_correction_applied"):
        out = h2h.http("POST", f"/packs/{pack}/correct",
                       {"question": CORRECTION_QUESTION, "correction": CORRECTION_MSG})
        arm["_correction_applied"] = out
        save(path, res)
        print(f"D factory /correct applied: chunk {out.get('retrievable_chunk_id')}")
    for tid in dependent:
        if tid in arm:
            continue
        task = tasks[tid]
        exp = task.get("corrected_expected", task["expected"])
        # frontier: correction delivered as a chat turn before the task (its best case)
        messages = [
            {"role": "user", "content": "Here is our firm travel per-diem policy. Use only "
             "this for the calculation tasks I send.\n\n" + RULE_PERDIEM},
            {"role": "assistant", "content": "Understood."},
            {"role": "user", "content": CORRECTION_MSG},
            {"role": "assistant", "content": "Acknowledged."},
            {"role": "user", "content": task["prompt"]},
        ]
        fr = or_chat(FRONTIER_MODEL, messages)
        # factory: plain ask after /correct (nothing re-supplied)
        fa = factory_ask(pack, task["prompt"])
        arm[tid] = {
            "expected_before": task["expected"], "expected_after": exp,
            "is_dependent": task.get("correction_dependent", False),
            "is_control": task.get("correction_control", False),
            "frontier": {"latency_s": fr["latency_s"], "cost": fr["usage"].get("cost", 0),
                         "text": fr["text"], "score": score_compute(exp, task["tol"], fr["text"])},
            "factory": {"route": fa["route"], "latency_s": fa["latency_s"], "text": fa["text"],
                        "score": score_compute(exp, task["tol"], fa["text"])}}
        append_transcript("arm_d_correction", tid, "frontier", CORRECTION_MSG + "\n" + task["prompt"], fr["text"])
        append_transcript("arm_d_correction", tid, "factory", task["prompt"], fa["text"])
        print(f"D {tid:16s} dep={arm[tid]['is_dependent']} exp_after={exp} "
              f"frontier={arm[tid]['frontier']['score']['score']}(p={arm[tid]['frontier']['score']['parsed']}) "
              f"factory={arm[tid]['factory']['score']['score']}(p={arm[tid]['factory']['score']['parsed']}, "
              f"route={fa['route']})")
        save(path, res)
    arm["_summary"] = {
        "correction": CORRECTION_MSG,
        "frontier": {tid: arm[tid]["frontier"]["score"]["score"] for tid in dependent},
        "factory": {tid: arm[tid]["factory"]["score"]["score"] for tid in dependent},
        "frontier_cost_usd": round(sum(arm[tid]["frontier"]["cost"] for tid in dependent), 4)}
    save(path, res)
    print(json.dumps(arm["_summary"], indent=1))


def or_chat(model: str, messages: list[dict], max_tokens: int = h2h.FRONTIER_MAX_TOKENS,
            timeout: int = 900, attempts: int = 3) -> dict:
    """Multi-message chat completion (arm D needs a prior-correction chat turn)."""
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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True,
                    choices=["ingest", "factory", "arm-a", "arm-b", "arm-c", "arm-d", "print-tasks"])
    args = ap.parse_args()
    V288.mkdir(parents=True, exist_ok=True)
    print(f"frontier model: {FRONTIER_MODEL}")
    if args.phase == "print-tasks":
        for t in build_tasks():
            print(t["id"], t["kind"], "expected=", t["expected"],
                  "drift=", t.get("drift_expected"), "corrected=", t.get("corrected_expected"))
        return
    {"ingest": phase_ingest, "factory": phase_factory, "arm-a": phase_arm_a,
     "arm-b": phase_arm_b, "arm-c": phase_arm_c, "arm-d": phase_arm_d}[args.phase]()


if __name__ == "__main__":
    main()
