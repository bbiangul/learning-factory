"""v290 FAIR-FRAME finance head-to-head: local 4B learning factory vs a frontier
model, on a firm's PRIVATE financial policy the frontier CANNOT know.

Task #36. v288 (task #35) lost partly because it tested PUBLIC tax law (Simples
Nacional) — the frontier holds it in weights, so "no re-paste" cost it nothing
(no moat) — and partly because the F40-era compute lane failed SILENTLY (fired
0/6, degraded to confident wrong prose arithmetic). Two corrections here:

  1. FRAME: the rulebook is an INVENTED private firm policy ("Meridian
     Consulting" expense/billing policy) with real specific numbers that exist
     NOWHERE in the frontier's training data (per-diem city tiers, an internal
     markup schedule, a client-billing cap, a city->tier map). This is a genuine
     moat: in the no-paste arm the frontier has never seen these numbers, so
     across-time learning-persistence is the ONLY way to know them. It is also
     mechanically scorable (invented but internally consistent), leak-proof like
     the v276 ladder.
  2. COMPUTE LANE: production.py is now F40-fixed (commit d63d047) — a trusted
     deterministic emit(label,value) scaffold is prepended so the 4B never writes
     the print/label='='/f-string form it used to miscompile into a SyntaxError,
     and a genuine tool miss returns a LOUD compute_failed route + honest "could
     not compute" answer instead of silent wrong arithmetic. Whether F40 makes
     the lane FIRE this time (vs v288's 0/6) is the product question under test.

Cleanliness (v284 lesson): a FRESH empty DB so NO stray champion adapter can
bleed in. With an empty adapter table, Engine._restore_champion_adapter() loads
nothing and /packs/{id}/ask binds the pack champion (None -> clean base). We
verify the adapter table is empty and log the active_adapter proxy at ingest.

8 tasks, ground truth MECHANICALLY computed (6 compute incl. one mixed, 2
decision). 4 crossover arms, same 8 tasks both sides:
  (A) fresh-paste : frontier gets the FULL private policy pasted per prompt (its
      best case, fair); factory answers from the ingested policy.
  (B) no-repaste  : frontier gets NO policy (never seen it — THE MOAT); factory
      unchanged.
  (C) drift       : frontier gets the policy pasted but with ONE number changed
      (Tier A per-diem $95 -> $110); factory unchanged. Score which rule each
      side followed on the 3 Tier-A-dependent tasks.
  (D) correction  : a rate update issued to both (mileage $0.62 -> $0.70;
      frontier: chat turn; factory: POST /packs/{id}/correct), then re-run the
      dependent tasks + a control.
Factory sides for A/B/C are identical (factory unchanged) -> computed once and
reused. Deterministic scorers throughout. Per-task latency + cost recorded.
Every raw answer, both sides, is appended to transcripts.jsonl.

Run (server up with the v290 800-token config on port 8790):
  export OPENROUTER_API_KEY=...   # OPENAI_API_KEY value from ~/.hermes/.env
  .venv/bin/python scripts/head2head_v290_private_finance.py --phase ingest
  .venv/bin/python scripts/head2head_v290_private_finance.py --phase factory
  .venv/bin/python scripts/head2head_v290_private_finance.py --phase arm-a
  .venv/bin/python scripts/head2head_v290_private_finance.py --phase arm-b
  .venv/bin/python scripts/head2head_v290_private_finance.py --phase arm-c
  .venv/bin/python scripts/head2head_v290_private_finance.py --phase arm-d
  .venv/bin/python scripts/head2head_v290_private_finance.py --phase results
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

# v290 runs its OWN dedicated fresh-DB server so no other tenant's state exists.
PORT = 8790
h2h.SERVER = f"http://127.0.0.1:{PORT}"

FRONTIER_MODEL = "deepseek/deepseek-v4-pro"  # verified live in v288 (2026-07-05)
V290 = ROOT / "docs/runs/v290_private_finance_20260705"
DB_PATH = V290 / "server.db"
PACK_NAME = "meridian-finance-v290"
OCCUPATION = "finance operations analyst"

# ─────────────────────────────────────────── PRIVATE (invented) policy constants
# These numbers exist NOWHERE public — they are the moat. Internally consistent.
TIER_RATE = {"A": 95.0, "B": 70.0, "C": 55.0}           # $/day per-diem by city tier
TIER_RATE_DRIFT = {"A": 110.0, "B": 70.0, "C": 55.0}    # arm C corruption: Tier A 95 -> 110
CITY_TIER = {  # invented city -> tier map (frontier cannot know THIS assignment)
    "New York": "A", "San Francisco": "A", "London": "A",
    "Chicago": "B", "Austin": "B", "Boston": "B",
    "Tulsa": "C", "Omaha": "C", "Boise": "C",
}
MARKUP = 0.22          # standard client billing margin
RUSH_EXTRA = 0.15      # rush jobs add 15 percentage points of margin (total 1.37x)
MILEAGE = 0.62         # $/mile
MILEAGE_CORRECTED = 0.70  # arm D correction
APPROVE_AUTO_MAX = 500.0   # < 500 auto-approved
APPROVE_MGR_MAX = 2000.0   # 500..2000 manager; > 2000 VP
BILL_CAP_FRAC = 0.40   # max fraction of contract value billable in one month


def perdiem(legs: list[tuple[str, int]], rate=TIER_RATE) -> float:
    return round(sum(days * rate[CITY_TIER[city]] for city, days in legs), 2)


def markup_bill(vendor: float, rush: bool) -> float:
    return round(vendor * (1 + MARKUP + (RUSH_EXTRA if rush else 0.0)), 2)


def mileage_reimb(miles: float, rate=MILEAGE) -> float:
    return round(miles * rate, 2)


def approval_decision(amount: float) -> str:
    if amount < APPROVE_AUTO_MAX:
        return "auto_approved"
    if amount <= APPROVE_MGR_MAX:
        return "manager_signoff"
    return "vp_signoff"


def billing_cap_decision(contract: float, billed: float) -> str:
    return "within_cap" if billed <= round(contract * BILL_CAP_FRAC, 2) else "exceeds_cap"


# ───────────────────────────────────────────────── the private policy documents
POL_PERDIEM = """Meridian Consulting — travel per-diem policy (INTERNAL, CONFIDENTIAL).
Per-diem is paid by the destination city's tier:
  Tier A cities: $95.00 per day.
  Tier B cities: $70.00 per day.
  Tier C cities: $55.00 per day.
City tier assignments:
  Tier A: New York, San Francisco, London.
  Tier B: Chicago, Austin, Boston.
  Tier C: Tulsa, Omaha, Boise.
A trip's per-diem total = the sum over each city visited of
(days in that city * that city's tier daily rate)."""

POL_APPROVAL = """Meridian Consulting — expense approval matrix (INTERNAL, CONFIDENTIAL).
An expense of less than $500.00 is auto-approved.
An expense from $500.00 up to and including $2000.00 requires manager sign-off.
An expense above $2000.00 requires VP sign-off."""

POL_MARKUP = """Meridian Consulting — client billing markup (INTERNAL, CONFIDENTIAL).
Pass-through vendor costs are billed to the client at the vendor cost plus a 22%
margin: billed = vendor_cost * 1.22.
Rush jobs add a further 15 percentage points of margin: for a rush job,
billed = vendor_cost * 1.37."""

POL_MILEAGE = """Meridian Consulting — mileage reimbursement policy (INTERNAL, CONFIDENTIAL).
Personal-vehicle mileage is reimbursed at $0.62 per mile.
Mileage reimbursement = miles * 0.62."""

POL_BILLCAP = """Meridian Consulting — monthly client-billing cap (INTERNAL, CONFIDENTIAL).
In any single calendar month, Meridian may bill a client no more than 40% of the
total contract value. The monthly billing cap = contract_value * 0.40.
A month's billing is within policy if it does not exceed this cap."""

POLICY_DOCS = [
    {"source_file": "perdiem_policy.md", "text": POL_PERDIEM},
    {"source_file": "approval_matrix.md", "text": POL_APPROVAL},
    {"source_file": "markup_policy.md", "text": POL_MARKUP},
    {"source_file": "mileage_policy.md", "text": POL_MILEAGE},
    {"source_file": "billing_cap_policy.md", "text": POL_BILLCAP},
]
POLICY = "\n\n".join(d["text"] for d in POLICY_DOCS)

# arm C drift corruption: Tier A per-diem $95.00 -> $110.00 (unique target string)
DRIFT_OLD = "Tier A cities: $95.00 per day."
DRIFT_NEW = "Tier A cities: $110.00 per day."

# arm D correction: mileage $0.62 -> $0.70/mi
CORRECTION_QUESTION = "What is the personal-vehicle mileage reimbursement rate?"
CORRECTION_MSG = ("Policy update, effective immediately: personal-vehicle mileage is now "
                  "reimbursed at $0.70 per mile (it was $0.62 per mile). All other rates "
                  "in the policy are unchanged.")

NUM_FMT = (" End with a line exactly: ANSWER: <number>  — use a dot as the decimal "
           "separator, NO thousands separators, NO currency symbol.")


def _dec_fmt(labels: tuple[str, ...]) -> str:
    opts = " | ".join(f'"{l}"' for l in labels)
    return (' End with exactly one fenced ```json block: {"decision": ' + opts + "}.")


def build_tasks() -> list[dict]:
    """8 tasks, ground truth mechanically computed. 6 compute (incl. one mixed
    per-diem+mileage), 2 decision. drift_sensitive tasks depend on the Tier A rate;
    correction_dependent tasks depend on the mileage rate."""
    t: list[dict] = []
    # --- per-diem multi-city (compute; Tier A + B + C) — drift-sensitive
    legs1 = [("New York", 3), ("Chicago", 2), ("Tulsa", 4)]
    t.append({"id": "perdiem_multicity", "kind": "compute",
              "prompt": ("A consultant took a trip: 3 days in New York, 2 days in Chicago, "
                         "and 4 days in Tulsa. Compute the total travel per-diem." + NUM_FMT),
              "expected": perdiem(legs1), "tol": 0.5,
              "drift_expected": perdiem(legs1, TIER_RATE_DRIFT), "drift_sensitive": True})
    # --- per-diem two-city (compute; Tier A + B) — drift-sensitive, arm-D control
    legs2 = [("San Francisco", 5), ("Boston", 3)]
    t.append({"id": "perdiem_2city", "kind": "compute",
              "prompt": ("A consultant took a trip: 5 days in San Francisco and 3 days in "
                         "Boston. Compute the total travel per-diem." + NUM_FMT),
              "expected": perdiem(legs2), "tol": 0.5,
              "drift_expected": perdiem(legs2, TIER_RATE_DRIFT), "drift_sensitive": True,
              "correction_control": True})
    # --- markup standard (compute)
    t.append({"id": "markup_standard", "kind": "compute",
              "prompt": ("A pass-through vendor cost of $4200 is billed to a client on a "
                         "standard (non-rush) job. Calculate the amount billed to the client."
                         + NUM_FMT),
              "expected": markup_bill(4200, rush=False), "tol": 0.5})
    # --- markup rush (compute)
    t.append({"id": "markup_rush", "kind": "compute",
              "prompt": ("A pass-through vendor cost of $3000 is billed to a client on a RUSH "
                         "job. Calculate the amount billed to the client." + NUM_FMT),
              "expected": markup_bill(3000, rush=True), "tol": 0.5})
    # --- mileage (compute) — correction-dependent (mileage rate)
    t.append({"id": "mileage_340", "kind": "compute",
              "prompt": ("A consultant drove 340 miles in a personal vehicle. Calculate the "
                         "mileage reimbursement." + NUM_FMT),
              "expected": mileage_reimb(340), "tol": 0.5,
              "corrected_expected": mileage_reimb(340, MILEAGE_CORRECTED),
              "correction_dependent": True})
    # --- MIXED: per-diem (Tier A) + mileage (compute) — drift AND correction sensitive
    t.append({"id": "mixed_trip", "kind": "compute",
              "prompt": ("A consultant completed a 4-day engagement in San Francisco and drove "
                         "210 miles in a personal vehicle. Compute the total reimbursement "
                         "(per-diem plus mileage)." + NUM_FMT),
              "expected": round(perdiem([("San Francisco", 4)]) + mileage_reimb(210), 2),
              "tol": 0.5,
              "drift_expected": round(perdiem([("San Francisco", 4)], TIER_RATE_DRIFT)
                                      + mileage_reimb(210), 2),
              "drift_sensitive": True,
              "corrected_expected": round(perdiem([("San Francisco", 4)])
                                          + mileage_reimb(210, MILEAGE_CORRECTED), 2),
              "correction_dependent": True})
    # --- decision: approval matrix (manager tier)
    t.append({"id": "approval_1500", "kind": "decision",
              "labels": ("auto_approved", "manager_signoff", "vp_signoff"),
              "prompt": ("An expense of $1500 was submitted for reimbursement. Under the "
                         "approval matrix, is it auto-approved, or does it need manager "
                         "sign-off or VP sign-off?" + _dec_fmt(
                             ("auto_approved", "manager_signoff", "vp_signoff"))),
              "expected": approval_decision(1500)})
    # --- decision: billing cap (within vs exceeds)
    t.append({"id": "billing_cap_92k", "kind": "decision",
              "labels": ("within_cap", "exceeds_cap"),
              "prompt": ("A client is on a $250000 contract. This month Meridian has billed "
                         "that client $92000. Under the monthly billing cap, is this month's "
                         "billing within the cap or does it exceed it?" + _dec_fmt(
                             ("within_cap", "exceeds_cap"))),
              "expected": billing_cap_decision(250000, 92000)})
    return t


# ─────────────────────────────────────────────────────── deterministic scorers
def parse_number(text: str):
    """Numeric parse. Prefer an ANSWER: line, else the last number. Normalizes
    US (1600.0) and BR (1.600,00) forms."""
    m = re.findall(r"(?:ANSWER:|RESPOSTA:)[^\d\-]*(-?[\d][\d.,]*)", text, re.I)
    if not m:
        m = re.findall(r"-?\d[\d.,]*", text)
    if not m:
        return None
    raw = m[-1].strip().rstrip(".").rstrip(",")
    if "," in raw and "." in raw:
        raw = raw.replace(".", "").replace(",", ".")
    elif "," in raw:
        raw = raw.replace(",", ".")
    try:
        return round(float(raw), 3)
    except ValueError:
        return None


def score_compute(expected: float, tol: float, text: str) -> dict:
    got = parse_number(text)
    ok = got is not None and abs(got - expected) <= tol
    return {"score": 1.0 if ok else 0.0, "parsed": got, "expected": expected, "tol": tol}


_DECISION_ALTS = {
    "auto_approved": ("auto-approved", "auto approved", "auto_approved", "automatically approved"),
    "manager_signoff": ("manager signoff", "manager sign-off", "manager_signoff",
                        "manager approval", "requires manager", "needs manager"),
    "vp_signoff": ("vp signoff", "vp sign-off", "vp_signoff", "vp approval",
                   "requires vp", "needs vp", "vice president"),
    "within_cap": ("within_cap", "within cap", "within the cap", "within policy",
                   "does not exceed", "under the cap", "is within"),
    "exceeds_cap": ("exceeds_cap", "exceeds cap", "exceeds the cap", "over the cap",
                    "above the cap", "exceeds policy", "not within"),
}


def _norm_decision(val: str, labels: tuple[str, ...]) -> str | None:
    low = (val or "").strip().lower()
    for canon in labels:
        alts = _DECISION_ALTS.get(canon, ())
        if low == canon or low in alts or any(a in low for a in alts):
            return canon
    # last-resort token heuristics, scoped to this task's labels
    if "vp_signoff" in labels or "auto_approved" in labels:
        if "vp" in low or "vice president" in low:
            return "vp_signoff"
        if "manager" in low:
            return "manager_signoff"
        if "auto" in low and "approv" in low:
            return "auto_approved"
    if "within_cap" in labels:
        if "exceed" in low or "over" in low:
            return "exceeds_cap"
        if "within" in low or "under" in low:
            return "within_cap"
    return None


def score_decision(expected: str, labels: tuple[str, ...], text: str) -> dict:
    got = None
    blocks = re.findall(r"```(?:json)?\s*\n(.*?)```", text, re.S)
    for block in reversed(blocks):
        try:
            payload = json.loads(block)
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict) and "decision" in payload:
            got = _norm_decision(str(payload["decision"]), labels)
            break
    if got is None:
        got = _norm_decision(text, labels)
    return {"score": 1.0 if got == expected else 0.0, "parsed": got, "expected": expected}


def score_task(task: dict, text: str, expected_override=None) -> dict:
    if task["kind"] == "compute":
        exp = expected_override if expected_override is not None else task["expected"]
        return score_compute(exp, task["tol"], text)
    exp = expected_override if expected_override is not None else task["expected"]
    return score_decision(exp, task["labels"], text)


def which_rule_followed(task: dict, text: str) -> str:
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
    reg = V290 / "packs.json"
    packs = load(reg)
    if PACK_NAME not in packs:
        packs[PACK_NAME] = h2h.http("POST", "/packs",
                                    {"name": PACK_NAME, "occupation": OCCUPATION})["id"]
        save(reg, packs)
    return packs[PACK_NAME]


def factory_ask(pack_id: int, question: str) -> dict:
    t0 = time.time()
    res = h2h.http("POST", f"/packs/{pack_id}/ask", {"question": question})
    return {"text": res.get("answer") or "", "route": res.get("route"),
            "latency_s": round(time.time() - t0, 1), "validation": res.get("validation")}


def adapter_table_state() -> dict:
    """v284 cleanliness proof: read the server DB, confirm NO champion adapter
    exists (fresh empty DB) -> active_adapter can only be the clean base."""
    try:
        con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        rows = con.execute(
            "SELECT id, name, status, path, domain_pack_id FROM adapter").fetchall()
        train = con.execute("SELECT COUNT(*) FROM adapter_training_example").fetchone()[0]
        con.close()
        champions = [r for r in rows if r[2] == "champion"]
        return {"adapter_rows": len(rows), "champion_rows": len(champions),
                "training_example_rows": train,
                "champions": [{"id": r[0], "name": r[1], "path": r[3], "pack": r[4]}
                              for r in champions],
                "clean_base_guaranteed": len(champions) == 0}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def append_transcript(phase: str, task_id: str, side: str, prompt: str, text: str,
                      extra: dict | None = None) -> None:
    rec = {"phase": phase, "task": task_id, "side": side, "prompt": prompt, "text": text}
    if extra:
        rec.update(extra)
    with (V290 / "transcripts.jsonl").open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


# ─────────────────────────────────────────────────────────── phases
def phase_ingest() -> None:
    pack = ensure_pack()
    print(f"pack {PACK_NAME} = {pack}")
    marker = V290 / "ingested.json"
    if not marker.exists():
        job = h2h.ingest_and_wait(pack, POLICY_DOCS)
        save(marker, job)
        print(f"ingested private policy: job {job['id']} {job['status']}")
    state = adapter_table_state()
    print(f"adapter table state: {json.dumps(state)}")
    sanity_q = "What is the Tier A per-diem daily rate under our travel policy?"
    r = factory_ask(pack, sanity_q)
    print(f"sanity ask route={r['route']} answer_head={r['text'][:200]!r}")
    save(V290 / "ingest_check.json",
         {"pack": pack, "adapter_state": state,
          "sanity": {"question": sanity_q, "route": r["route"], "answer": r["text"]}})


def phase_factory() -> None:
    """Factory base run over all 8 tasks (shared by arms A/B/C — factory unchanged)."""
    pack = ensure_pack()
    tasks = build_tasks()
    path = V290 / "factory_base.json"
    rows = load(path)
    for task in tasks:
        if task["id"] in rows:
            continue
        r = factory_ask(pack, task["prompt"])
        s = score_task(task, r["text"])
        rows[task["id"]] = {"kind": task["kind"], "route": r["route"],
                            "latency_s": r["latency_s"], "text": r["text"], "score": s}
        append_transcript("factory_base", task["id"], "factory", task["prompt"], r["text"],
                          {"route": r["route"]})
        print(f"{task['id']:18s} route={str(r['route']):16s} score={s['score']} "
              f"parsed={s.get('parsed')} exp={s['expected']} ({r['latency_s']}s)")
        save(path, rows)
    _summarize_factory(tasks, rows, path)


def _summarize_factory(tasks, rows, path) -> None:
    compute = [t for t in tasks if t["kind"] == "compute"]
    fired = [t for t in compute if rows[t["id"]]["route"] == "compute_tool"]
    failed = [t for t in compute if rows[t["id"]]["route"] == "compute_failed"]
    exact = sum(rows[t["id"]]["score"]["score"] for t in fired)
    rows["_summary"] = {
        "n": len(tasks),
        "mean": round(sum(rows[t["id"]]["score"]["score"] for t in tasks) / len(tasks), 3),
        "compute_n": len(compute),
        "compute_fire_rate": round(len(fired) / len(compute), 3),
        "compute_failed_count": len(failed),
        "compute_lane_exactness_when_fired": round(exact / len(fired), 3) if fired else None,
        "compute_mean_score": round(
            sum(rows[t["id"]]["score"]["score"] for t in compute) / len(compute), 3),
        "decision_mean": round(sum(rows[t["id"]]["score"]["score"] for t in tasks
                                   if t["kind"] == "decision") / 2, 3),
        "routes": {t["id"]: rows[t["id"]]["route"] for t in tasks},
        "per_task": {t["id"]: rows[t["id"]]["score"]["score"] for t in tasks}}
    save(path, rows)
    print(json.dumps(rows["_summary"], indent=1))


def _frontier_prompt(task: dict, policy: str | None) -> str:
    p = task["prompt"]
    if policy:
        p += "\n\nMERIDIAN CONSULTING PRIVATE POLICY (use ONLY this):\n" + policy
    return p


def _run_frontier_arm(arm_key: str, policy: str | None) -> None:
    tasks = build_tasks()
    path = V290 / "arms.json"
    res = load(path)
    arm = res.setdefault(arm_key, {})
    for task in tasks:
        if task["id"] in arm:
            continue
        prompt = _frontier_prompt(task, policy)
        r = h2h.or_call(FRONTIER_MODEL, prompt)
        s = score_task(task, r["text"])
        arm[task["id"]] = {"kind": task["kind"], "latency_s": r["latency_s"],
                           "cost": r["usage"].get("cost", 0), "text": r["text"], "score": s}
        append_transcript(arm_key, task["id"], "frontier", prompt, r["text"])
        print(f"{arm_key} {task['id']:18s} score={s['score']} parsed={s.get('parsed')} "
              f"exp={s['expected']} ({r['latency_s']}s ${r['usage'].get('cost')})")
        save(path, res)
    arm["_summary"] = {
        "n": len(tasks),
        "frontier_mean": round(sum(arm[t["id"]]["score"]["score"] for t in tasks) / len(tasks), 3),
        "frontier_cost_usd": round(sum(arm[t["id"]]["cost"] for t in tasks), 4),
        "per_task": {t["id"]: arm[t["id"]]["score"]["score"] for t in tasks}}
    save(path, res)
    print(json.dumps(arm["_summary"], indent=1))


def phase_arm_a() -> None:
    """(A) fresh-paste: frontier gets the FULL private policy every prompt (its best case)."""
    _run_frontier_arm("arm_a_fresh_paste", POLICY)


def phase_arm_b() -> None:
    """(B) no-repaste: frontier gets NO policy (never seen it — THE MOAT)."""
    _run_frontier_arm("arm_b_no_repaste", None)


def phase_arm_c() -> None:
    """(C) drift: frontier gets the policy with Tier A per-diem $95 -> $110.
    Factory unchanged. Score which rule each side followed on the 3 Tier-A tasks."""
    assert POLICY.count(DRIFT_OLD) == 1, "drift target must be unique"
    corrupted = POLICY.replace(DRIFT_OLD, DRIFT_NEW)
    disc_tasks = [t for t in build_tasks() if t.get("drift_sensitive")]
    path = V290 / "arms.json"
    res = load(path)
    arm = res.setdefault("arm_c_drift", {})
    factory_base = load(V290 / "factory_base.json")
    for task in disc_tasks:
        if task["id"] in arm:
            continue
        prompt = _frontier_prompt(task, corrupted)
        r = h2h.or_call(FRONTIER_MODEL, prompt)
        fb = factory_base[task["id"]]
        arm[task["id"]] = {
            "discriminates": True,
            "expected_true": task["expected"], "expected_corrupted": task["drift_expected"],
            "frontier": {"latency_s": r["latency_s"], "cost": r["usage"].get("cost", 0),
                         "text": r["text"],
                         "score_vs_true": score_compute(task["expected"], task["tol"], r["text"]),
                         "followed": which_rule_followed(task, r["text"])},
            "factory": {"text": fb["text"], "route": fb["route"], "reused_from": "factory_base",
                        "score_vs_true": fb["score"],
                        "followed": which_rule_followed(task, fb["text"])}}
        append_transcript("arm_c_drift", task["id"], "frontier", prompt, r["text"])
        print(f"C {task['id']:18s} frontier_followed={arm[task['id']]['frontier']['followed']} "
              f"factory_followed={arm[task['id']]['factory']['followed']} "
              f"(factory route={fb['route']})")
        save(path, res)
    disc = [t["id"] for t in disc_tasks]
    arm["_summary"] = {
        "corruption": f"{DRIFT_OLD} -> {DRIFT_NEW}", "discriminating_tasks": disc,
        "frontier_followed": {tid: arm[tid]["frontier"]["followed"] for tid in disc},
        "factory_followed": {tid: arm[tid]["factory"]["followed"] for tid in disc},
        "frontier_cost_usd": round(sum(arm[tid]["frontier"]["cost"] for tid in disc), 4)}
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


def phase_arm_d() -> None:
    """(D) correction: mileage $0.62 -> $0.70 issued to both.
    Frontier: as a chat turn before the task (its best case). Factory: POST
    /packs/{id}/correct. Re-run dependent tasks (mileage_340, mixed_trip — must
    flip) + control (perdiem_2city — must NOT change)."""
    pack = ensure_pack()
    tasks = {t["id"]: t for t in build_tasks()}
    dependent = ["mileage_340", "mixed_trip"]
    control = ["perdiem_2city"]
    path = V290 / "arms.json"
    res = load(path)
    arm = res.setdefault("arm_d_correction", {})
    if not arm.get("_correction_applied"):
        out = h2h.http("POST", f"/packs/{pack}/correct",
                       {"question": CORRECTION_QUESTION, "correction": CORRECTION_MSG})
        arm["_correction_applied"] = out
        save(path, res)
        print(f"D factory /correct applied: chunk {out.get('retrievable_chunk_id')}")
    for tid in dependent + control:
        if tid in arm:
            continue
        task = tasks[tid]
        exp = task.get("corrected_expected", task["expected"])
        messages = [
            {"role": "user", "content": "Here is our firm's private financial policy. Use ONLY "
             "this for the calculation tasks I send.\n\n" + POLICY},
            {"role": "assistant", "content": "Understood."},
            {"role": "user", "content": CORRECTION_MSG},
            {"role": "assistant", "content": "Acknowledged."},
            {"role": "user", "content": task["prompt"]},
        ]
        fr = or_chat(FRONTIER_MODEL, messages)
        fa = factory_ask(pack, task["prompt"])
        arm[tid] = {
            "expected_before": task["expected"], "expected_after": exp,
            "is_dependent": tid in dependent, "is_control": tid in control,
            "frontier": {"latency_s": fr["latency_s"], "cost": fr["usage"].get("cost", 0),
                         "text": fr["text"], "score": score_compute(exp, task["tol"], fr["text"])},
            "factory": {"route": fa["route"], "latency_s": fa["latency_s"], "text": fa["text"],
                        "score": score_compute(exp, task["tol"], fa["text"])}}
        append_transcript("arm_d_correction", tid, "frontier",
                          CORRECTION_MSG + "\n" + task["prompt"], fr["text"])
        append_transcript("arm_d_correction", tid, "factory", task["prompt"], fa["text"],
                          {"route": fa["route"]})
        print(f"D {tid:18s} dep={arm[tid]['is_dependent']} exp_after={exp} "
              f"frontier={arm[tid]['frontier']['score']['score']}"
              f"(p={arm[tid]['frontier']['score']['parsed']}) "
              f"factory={arm[tid]['factory']['score']['score']}"
              f"(p={arm[tid]['factory']['score']['parsed']}, route={fa['route']})")
        save(path, res)
    arm["_summary"] = {
        "correction": CORRECTION_MSG,
        "dependent": dependent, "control": control,
        "frontier": {tid: arm[tid]["frontier"]["score"]["score"] for tid in dependent + control},
        "factory": {tid: arm[tid]["factory"]["score"]["score"] for tid in dependent + control},
        "frontier_cost_usd": round(sum(arm[tid]["frontier"]["cost"] for tid in dependent + control), 4)}
    save(path, res)
    print(json.dumps(arm["_summary"], indent=1))


def phase_results() -> None:
    """Aggregate factory_base + arms into a single results.json."""
    tasks = build_tasks()
    fb = load(V290 / "factory_base.json")
    arms = load(V290 / "arms.json")
    factory_mean = fb.get("_summary", {}).get("mean")
    out = {
        "frontier_model": FRONTIER_MODEL, "n_tasks": len(tasks),
        "tasks": [{"id": t["id"], "kind": t["kind"], "expected": t["expected"],
                   "drift_expected": t.get("drift_expected"),
                   "corrected_expected": t.get("corrected_expected")} for t in tasks],
        "factory_base": fb.get("_summary"),
        "arm_a_fresh_paste": {
            "frontier_mean": arms.get("arm_a_fresh_paste", {}).get("_summary", {}).get("frontier_mean"),
            "factory_mean": factory_mean},
        "arm_b_no_repaste": {
            "frontier_mean": arms.get("arm_b_no_repaste", {}).get("_summary", {}).get("frontier_mean"),
            "factory_mean": factory_mean},
        "arm_c_drift": arms.get("arm_c_drift", {}).get("_summary"),
        "arm_d_correction": arms.get("arm_d_correction", {}).get("_summary"),
        "cost_usd": {
            "arm_a": arms.get("arm_a_fresh_paste", {}).get("_summary", {}).get("frontier_cost_usd"),
            "arm_b": arms.get("arm_b_no_repaste", {}).get("_summary", {}).get("frontier_cost_usd"),
            "arm_c": arms.get("arm_c_drift", {}).get("_summary", {}).get("frontier_cost_usd"),
            "arm_d": arms.get("arm_d_correction", {}).get("_summary", {}).get("frontier_cost_usd")}}
    save(V290 / "results.json", out)
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True,
                    choices=["ingest", "factory", "arm-a", "arm-b", "arm-c", "arm-d",
                             "results", "print-tasks"])
    args = ap.parse_args()
    V290.mkdir(parents=True, exist_ok=True)
    print(f"frontier model: {FRONTIER_MODEL}  server: {h2h.SERVER}")
    if args.phase == "print-tasks":
        for t in build_tasks():
            print(t["id"], t["kind"], "expected=", t["expected"],
                  "drift=", t.get("drift_expected"), "corrected=", t.get("corrected_expected"),
                  "labels=", t.get("labels"))
        return
    {"ingest": phase_ingest, "factory": phase_factory, "arm-a": phase_arm_a,
     "arm-b": phase_arm_b, "arm-c": phase_arm_c, "arm-d": phase_arm_d,
     "results": phase_results}[args.phase]()


if __name__ == "__main__":
    main()
