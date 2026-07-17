"""v291 CONVERGENCE (task #37): does a weak local 4B, taught over its LIFE (many
iterations), catch up to a FIXED frontier line? The capstone thesis reframed from a
SNAPSHOT to a TRAJECTORY.

For each of three domains we draw a FIXED horizontal frontier reference (deepseek
measured once on a FROZEN held-out set) and a rising FACTORY CURVE: iteration 0 = the
bare 4B on a fresh clean DB (0 adapters), then for iterations 1..N each iteration
TEACHES more of the domain (ingest), PRACTICES with mechanically-verified feedback and
HARVESTS its own correct trajectories (v278), stages a verified curriculum, runs the
REAL merit gate (SelfImprovementController.train_and_gate), and RE-MEASURES on the SAME
frozen held-out. The curve is the answer.

The factory runs IN-PROCESS against the real product Engine / SelfImprovementController
— the identical objects the FastAPI server wraps (engine.ask = the /packs/{id}/ask
compute-aware, pack-scoped, F40 lane; train_and_gate = the real merit gate). A fresh
Settings with a dedicated DB + adapter registry per domain gives the v284 "no adapter
bleed" guarantee; we log active_adapter and assert the adapter table is empty at
iteration 0. Scoring reuses the v290 deterministic scorers (numeric exact-match with
tolerance; label match). Frontier calls reuse the v282 OpenRouter plumbing.

Three domains, chosen to expose the per-capability convergence PROFILE:
  (1) RULE-APPLICATION  — private-firm rule lookups/decisions (predict: catches up fast).
  (2) MULTI-STEP COMPUTE — effective-rate / multi-row totals via the F40 compute lane
      (predict: plateaus BELOW frontier = base-model arithmetic ceiling).
  (3) PRIVATE-INVENTED moat control — an invented "drosk" op the frontier cannot know
      (predict: frontier ~0 without the def; factory rises from ~0). Frontier is also
      measured WITH the def pasted — recorded honestly.

Run (heavy multi-iteration GPU run; checkpoints per step so kills resume):
  export OPENROUTER_API_KEY=...   # = OPENAI_API_KEY from ~/.hermes/.env
  caffeinate -is .venv/bin/python scripts/convergence_v291.py            # all phases
  caffeinate -is .venv/bin/python scripts/convergence_v291.py --phase frontier
  caffeinate -is .venv/bin/python scripts/convergence_v291.py --phase factory --domain 1
  caffeinate -is .venv/bin/python scripts/convergence_v291.py --phase audit
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

OUT = ROOT / "docs/runs/v291_convergence_20260705"
FRONTIER_MODEL = "deepseek/deepseek-v4-pro"
MODEL_NAME = "google/gemma-4-E4B-it"
N_ITERS = 4
TRANSCRIPTS = OUT / "transcripts.jsonl"
STATE_PATH = OUT / "state.json"


# ═══════════════════════════════════════════════════ OpenRouter (v282 plumbing)
def or_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    env = Path.home() / ".hermes/.env"
    if env.exists():
        m = re.search(r"^OPENAI_API_KEY=(\S+)", env.read_text(), re.M)
        if m:
            return m.group(1)
    raise SystemExit("no OpenRouter key: set OPENROUTER_API_KEY")


def or_call(model: str, prompt: str, max_tokens: int = 8000, timeout: int = 900,
            attempts: int = 3) -> dict:
    body = json.dumps({"model": model, "max_tokens": max_tokens,
                       "usage": {"include": True},
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    last: Exception | None = None
    for attempt in range(attempts):
        t0 = time.time()
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {or_key()}",
                         "Content-Type": "application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
            if "choices" not in resp:
                raise RuntimeError(f"openrouter error: {json.dumps(resp)[:300]}")
            text = resp["choices"][0]["message"]["content"] or ""
            if not text.strip():
                raise RuntimeError("empty content")
            return {"text": text, "usage": resp.get("usage", {}),
                    "latency_s": round(time.time() - t0, 1)}
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"openrouter failed ({model}): {last}")


# ═══════════════════════════════════════════════════ scorers (v290 plumbing)
def parse_number(text: str):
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


def score_number(expected: float, text: str, tol: float = 0.5) -> dict:
    got = parse_number(text)
    ok = got is not None and abs(got - expected) <= tol
    return {"score": 1.0 if ok else 0.0, "parsed": got, "expected": expected}


_REFUSAL = ("do not have", "don't have", "no context", "cannot provide", "can't provide",
            "i am sorry", "i'm sorry", "not able to", "n/a", "unable to")


def score_label(expected: str, text: str, aliases=()) -> dict:
    """F41 (v291 manual review): the old `expected in whole_text` substring match
    scored single-letter labels ('a'/'b'/'c') as 1.0 whenever the letter appeared
    ANYWHERE in the text — including refusals ('I do not h[a]ve context'). Fixed:
    match against the ANSWER: line ONLY, require it to EQUAL a candidate (after
    stripping 'tier '/'answer:'/punctuation), and reject refusals outright."""
    low = (text or "").lower()
    if any(r in low for r in _REFUSAL):
        return {"score": 0.0, "parsed": "refusal", "expected": expected}
    m = re.findall(r"answer:\s*(.+)", low)
    line = (m[-1] if m else low.splitlines()[-1] if low.strip() else "").strip()
    line = re.sub(r"^(tier|answer:)\s*", "", line).strip().strip(".").strip()
    cands = {expected.lower().strip()}
    for a in aliases:
        cands.add(re.sub(r"^(tier|answer:)\s*", "", a.lower()).strip())
    ok = line in cands or any(line == c or line.startswith(c + " ") for c in cands)
    return {"score": 1.0 if ok else 0.0, "parsed": line, "expected": expected}


NUM_FMT = (" End with a line exactly: ANSWER: <number> — use a dot as the decimal "
           "separator, NO thousands separators, NO currency symbol.")


# ═══════════════════════════════════════════════════ Meridian private policy (v290)
TIER_RATE = {"A": 95.0, "B": 70.0, "C": 55.0}
CITY_TIER = {"New York": "A", "San Francisco": "A", "London": "A",
             "Chicago": "B", "Austin": "B", "Boston": "B",
             "Tulsa": "C", "Omaha": "C", "Boise": "C"}
MARKUP = 0.22
RUSH_EXTRA = 0.15
MILEAGE = 0.62
BILL_CAP_FRAC = 0.40

POL_PERDIEM = ("Meridian Consulting travel per-diem policy (INTERNAL, CONFIDENTIAL). "
               "Per-diem is paid by the destination city's tier: Tier A cities $95.00 "
               "per day; Tier B cities $70.00 per day; Tier C cities $55.00 per day. "
               "City tier assignments: Tier A: New York, San Francisco, London. Tier B: "
               "Chicago, Austin, Boston. Tier C: Tulsa, Omaha, Boise. A trip's per-diem "
               "total = the sum over each city visited of (days in that city * that "
               "city's tier daily rate).")
POL_APPROVAL = ("Meridian Consulting expense approval matrix (INTERNAL, CONFIDENTIAL). "
                "An expense of less than $500.00 is auto-approved. An expense from "
                "$500.00 up to and including $2000.00 requires manager sign-off. An "
                "expense above $2000.00 requires VP sign-off.")
POL_MARKUP = ("Meridian Consulting client billing markup (INTERNAL, CONFIDENTIAL). "
              "Pass-through vendor costs are billed to the client at the vendor cost "
              "plus a 22% margin: billed = vendor_cost * 1.22. Rush jobs add a further "
              "15 percentage points of margin: for a rush job, billed = vendor_cost * "
              "1.37.")
POL_MILEAGE = ("Meridian Consulting mileage reimbursement policy (INTERNAL, "
               "CONFIDENTIAL). Personal-vehicle mileage is reimbursed at $0.62 per "
               "mile. Mileage reimbursement = miles * 0.62.")
POL_BILLCAP = ("Meridian Consulting monthly client-billing cap (INTERNAL, "
               "CONFIDENTIAL). In any single calendar month, Meridian may bill a client "
               "no more than 40% of the total contract value. The monthly billing cap = "
               "contract_value * 0.40.")

MERIDIAN_FULL = "\n\n".join([POL_PERDIEM, POL_APPROVAL, POL_MARKUP, POL_MILEAGE, POL_BILLCAP])

# family -> (policy doc, source_file). Teaching is CUMULATIVE across iterations.
MERIDIAN_FAMILIES = {
    "perdiem": (POL_PERDIEM, "perdiem_policy.md"),
    "approval": (POL_APPROVAL, "approval_matrix.md"),
    "markup": (POL_MARKUP, "markup_policy.md"),
    "mileage": (POL_MILEAGE, "mileage_policy.md"),
    "billcap": (POL_BILLCAP, "billing_cap_policy.md"),
}
# which families are taught by the END of each iteration (cumulative coverage)
MERIDIAN_COVERAGE = {
    1: ["perdiem", "approval"],
    2: ["perdiem", "approval", "markup"],
    3: ["perdiem", "approval", "markup", "mileage"],
    4: ["perdiem", "approval", "markup", "mileage", "billcap"],
}


def perdiem(legs, rate=TIER_RATE):
    return round(sum(d * rate[CITY_TIER[c]] for c, d in legs), 2)


# ═══════════════════════════════════════════════════ Domain 3: invented DROSK op
# A private Meridian transform the frontier CANNOT know without the definition.
# Deterministic, mechanically scorable, multi-step (table lookup + positional weight
# + modulo + parity conditional) so even a def-pasted frontier has real error room.
DROSK_WEIGHT = {"A": 3, "B": 8, "C": 1, "D": 6, "E": 4, "F": 9, "G": 2, "H": 7,
                "J": 5, "K": 0}  # letter I is deliberately skipped
DROSK_MOD = 50
DROSK_EVEN_BONUS = 13
DROSK_LETTERS = "ABCDEFGHJK"

DROSK_DEF = (
    "DROSK code (Meridian internal SKU transform, CONFIDENTIAL). Each SKU letter maps to "
    "a private drosk-weight by this table: A=3, B=8, C=1, D=6, E=4, F=9, G=2, H=7, J=5, "
    "K=0 (the letter I is never used). The drosk-value of a SKU string is computed as: "
    "(1) for each letter at 1-indexed position p (left to right), multiply its drosk-"
    "weight by p; (2) sum those products; (3) take that sum modulo 50; (4) if the SKU has "
    "an EVEN number of letters, add 13 to the result. The final drosk-value is that "
    "number.")


def drosk(sku: str) -> int:
    s = sum(DROSK_WEIGHT[ch] * (i + 1) for i, ch in enumerate(sku))
    r = s % DROSK_MOD
    if len(sku) % 2 == 0:
        r += DROSK_EVEN_BONUS
    return r


def drosk_worked(sku: str) -> str:
    terms = " + ".join(f"{DROSK_WEIGHT[ch]}*{i+1}" for i, ch in enumerate(sku))
    s = sum(DROSK_WEIGHT[ch] * (i + 1) for i, ch in enumerate(sku))
    r = s % DROSK_MOD
    bonus = f" ; {len(sku)} letters is even so add 13 -> {r + DROSK_EVEN_BONUS}" if len(sku) % 2 == 0 else \
        f" ; {len(sku)} letters is odd so no bonus"
    return (f"SKU {sku}: positional products {terms} = {s}. {s} mod 50 = {r}{bonus}.\n"
            f"ANSWER: {drosk(sku)}")


def rand_sku(rng, n_lo=3, n_hi=6):
    n = rng.randint(n_lo, n_hi)
    return "".join(rng.choice(DROSK_LETTERS) for _ in range(n))


# DROSK teaching is cumulative: iter1 3-letter SKUs, then grow length coverage.
DROSK_COVERAGE = {1: (3, 3), 2: (3, 4), 3: (3, 5), 4: (3, 6)}


# ═══════════════════════════════════════════════════ FROZEN held-out sets
def heldout_domain1() -> list[dict]:
    """RULE-APPLICATION: single-rule lookups & one-step decisions (frozen instances)."""
    return [
        {"id": "d1_tierA_rate", "family": "perdiem", "kind": "num",
         "prompt": "Under our travel policy, what is the Tier A per-diem daily rate in dollars?" + NUM_FMT,
         "expected": 95.0},
        {"id": "d1_tierC_rate", "family": "perdiem", "kind": "num",
         "prompt": "Under our travel policy, what is the Tier C per-diem daily rate in dollars?" + NUM_FMT,
         "expected": 55.0},
        {"id": "d1_austin_tier", "family": "perdiem", "kind": "label",
         "prompt": "Under our travel policy, which per-diem tier (A, B, or C) is the city of Austin in? "
                   "End with a line exactly: ANSWER: <A or B or C>.",
         "expected": "b", "aliases": ("tier b", "answer: b")},
        {"id": "d1_london_tier", "family": "perdiem", "kind": "label",
         "prompt": "Under our travel policy, which per-diem tier (A, B, or C) is the city of London in? "
                   "End with a line exactly: ANSWER: <A or B or C>.",
         "expected": "a", "aliases": ("tier a", "answer: a")},
        {"id": "d1_approve_800", "family": "approval", "kind": "label",
         "prompt": "An expense of $800 is submitted. Under the approval matrix, is it auto_approved, "
                   "manager_signoff, or vp_signoff? End with a line exactly: ANSWER: <label>.",
         "expected": "manager_signoff", "aliases": ("manager sign", "manager")},
        {"id": "d1_approve_3200", "family": "approval", "kind": "label",
         "prompt": "An expense of $3200 is submitted. Under the approval matrix, is it auto_approved, "
                   "manager_signoff, or vp_signoff? End with a line exactly: ANSWER: <label>.",
         "expected": "vp_signoff", "aliases": ("vp sign", "vp ", "vice president")},
        {"id": "d1_markup_rate", "family": "markup", "kind": "num",
         "prompt": "Under our client billing policy, what is the standard (non-rush) margin percentage "
                   "added to pass-through vendor costs?" + NUM_FMT,
         "expected": 22.0},
        {"id": "d1_rush_factor", "family": "markup", "kind": "num",
         "prompt": "Under our client billing policy, a RUSH job is billed at the vendor cost times what "
                   "multiplier?" + NUM_FMT,
         "expected": 1.37},
        {"id": "d1_mileage_rate", "family": "mileage", "kind": "num",
         "prompt": "Under our mileage policy, what is the personal-vehicle reimbursement rate in dollars "
                   "per mile?" + NUM_FMT,
         "expected": 0.62},
        {"id": "d1_billcap_frac", "family": "billcap", "kind": "num",
         "prompt": "Under our monthly billing cap policy, what percentage of the total contract value may "
                   "be billed to a client in one month?" + NUM_FMT,
         "expected": 40.0},
    ]


def heldout_domain2() -> list[dict]:
    """MULTI-STEP COMPUTE: routed through the F40 compute lane (frozen instances)."""
    return [
        {"id": "d2_perdiem_3leg", "family": "perdiem", "kind": "num",
         "prompt": ("A consultant took a trip: 3 days in New York, 2 days in Chicago, and 4 days in "
                    "Tulsa. Compute the total travel per-diem." + NUM_FMT),
         "expected": perdiem([("New York", 3), ("Chicago", 2), ("Tulsa", 4)])},
        {"id": "d2_perdiem_2leg", "family": "perdiem", "kind": "num",
         "prompt": ("A consultant took a trip: 5 days in San Francisco and 3 days in Boston. Compute the "
                    "total travel per-diem." + NUM_FMT),
         "expected": perdiem([("San Francisco", 5), ("Boston", 3)])},
        {"id": "d2_markup_std", "family": "markup", "kind": "num",
         "prompt": ("A pass-through vendor cost of $4200 is billed to a client on a standard (non-rush) "
                    "job. Calculate the amount billed to the client." + NUM_FMT),
         "expected": round(4200 * 1.22, 2)},
        {"id": "d2_markup_rush", "family": "markup", "kind": "num",
         "prompt": ("A pass-through vendor cost of $3000 is billed to a client on a RUSH job. Calculate "
                    "the amount billed to the client." + NUM_FMT),
         "expected": round(3000 * 1.37, 2)},
        {"id": "d2_mileage", "family": "mileage", "kind": "num",
         "prompt": ("A consultant drove 340 miles in a personal vehicle. Calculate the mileage "
                    "reimbursement." + NUM_FMT),
         "expected": round(340 * 0.62, 2)},
        {"id": "d2_mixed", "family": "mileage", "kind": "num",
         "prompt": ("A consultant completed a 4-day engagement in San Francisco and drove 210 miles in a "
                    "personal vehicle. Compute the total reimbursement (per-diem plus mileage)." + NUM_FMT),
         "expected": round(perdiem([("San Francisco", 4)]) + 210 * 0.62, 2)},
        {"id": "d2_billcap_amt", "family": "billcap", "kind": "num",
         "prompt": ("A client is on a $250000 contract. Compute the maximum amount Meridian may bill that "
                    "client in a single month under the billing cap." + NUM_FMT),
         "expected": round(250000 * 0.40, 2)},
        {"id": "d2_perdiem_3leg_b", "family": "perdiem", "kind": "num",
         "prompt": ("A consultant took a trip: 2 days in London, 5 days in Austin, and 3 days in Omaha. "
                    "Compute the total travel per-diem." + NUM_FMT),
         "expected": perdiem([("London", 2), ("Austin", 5), ("Omaha", 3)])},
    ]


def heldout_domain3() -> list[dict]:
    """PRIVATE-INVENTED moat: drosk-value of frozen SKUs (mechanically scored)."""
    skus = ["DAK", "FHBE", "GJCAD", "BKFH", "EAGJDC", "HKB", "JDFA", "CGEBHK"]
    return [{"id": f"d3_{s}", "family": "drosk", "kind": "num",
             "prompt": (f"Compute the drosk-value of the SKU '{s}'." + NUM_FMT),
             "expected": float(drosk(s))} for s in skus]


HELDOUT = {1: heldout_domain1, 2: heldout_domain2, 3: heldout_domain3}


def score_heldout_task(task: dict, text: str) -> dict:
    if task["kind"] == "num":
        return score_number(task["expected"], text)
    return score_label(task["expected"], text, task.get("aliases", ()))


# ═══════════════════════════════════════════════════ per-domain frontier prompts
def frontier_prompt(domain: int, task: dict, arm: str) -> str:
    p = task["prompt"]
    if domain in (1, 2) and arm == "paste":
        return (p + "\n\nMERIDIAN CONSULTING PRIVATE POLICY (use ONLY this):\n" + MERIDIAN_FULL)
    if domain == 3 and arm == "paste":
        return (p + "\n\nDEFINITION (use ONLY this):\n" + DROSK_DEF)
    return p  # arm == 'nodef' (domain 3 true-moat reference) or no-paste


# ═══════════════════════════════════════════════════ teaching / practice / curriculum
def teaching_docs(domain: int, upto_iter: int) -> list[dict]:
    """Cumulative documents taught by the END of iteration `upto_iter`."""
    if domain in (1, 2):
        fams = MERIDIAN_COVERAGE[upto_iter]
        return [{"source_file": MERIDIAN_FAMILIES[f][1], "text": MERIDIAN_FAMILIES[f][0]}
                for f in fams]
    lo, hi = DROSK_COVERAGE[upto_iter]
    return [{"source_file": "drosk_definition.md", "text": DROSK_DEF}]


# ── verified curriculum: worked examples whose answers are MECHANICAL truth ──
_AMPLIFY = ("{q}", "According to our policy, {ql}", "Quick check: {ql}",
            "Remind me — {ql}", "From the docs we saved: {ql}")


def _amp(input_q: str, output: str) -> list[dict]:
    q = input_q.rstrip("?").strip()
    ql = q[0].lower() + q[1:] + "?"
    return [{"input": t.format(q=input_q, ql=ql), "ideal_output": output} for t in _AMPLIFY]


def curriculum(domain: int, upto_iter: int) -> list[dict]:
    """Verified worked-example curriculum for the families covered by `upto_iter`.
    Every ideal_output is mechanical truth (no model authoring). Amplified for volume
    (the v256/v258 factorial floor)."""
    out: list[dict] = []
    if domain in (1, 2):
        fams = set(MERIDIAN_COVERAGE[upto_iter])
        if "perdiem" in fams:
            for city, tier in CITY_TIER.items():
                out += _amp(f"Which per-diem tier is {city} in?",
                            f"{city} is a Tier {tier} city.")
            for tier, rate in TIER_RATE.items():
                out += _amp(f"What is the Tier {tier} per-diem daily rate?",
                            f"The Tier {tier} per-diem daily rate is {rate:.2f} dollars.")
            if domain == 2:  # worked multi-step compute (DATA-iteration bridge, v277x)
                for legs in [[("New York", 2), ("Boston", 3)], [("London", 4), ("Tulsa", 2)],
                             [("San Francisco", 3), ("Austin", 1), ("Omaha", 2)]]:
                    desc = ", ".join(f"{d} days in {c}" for c, d in legs)
                    steps = " + ".join(f"{d}*{int(TIER_RATE[CITY_TIER[c]])}" for c, d in legs)
                    out += _amp(f"Trip: {desc}. Total per-diem?",
                                f"Per-diem = {steps} = {perdiem(legs):.2f}.\nANSWER: {perdiem(legs)}")
        if "approval" in fams:
            for amt, lab in [(200, "auto_approved"), (500, "manager_signoff"),
                             (1500, "manager_signoff"), (2000, "manager_signoff"),
                             (2500, "vp_signoff")]:
                out += _amp(f"An expense of ${amt} — what approval level?",
                            f"An expense of ${amt} requires {lab}.")
        if "markup" in fams:
            out += _amp("What is the standard client billing margin percentage?",
                        "The standard client billing margin is 22 percent (billed = vendor_cost * 1.22).")
            out += _amp("What multiplier applies to a rush job's client bill?",
                        "A rush job is billed at vendor_cost * 1.37.")
            if domain == 2:
                for v, rush in [(1000, False), (2500, False), (1500, True), (800, True)]:
                    fac = 1.37 if rush else 1.22
                    out += _amp(f"Vendor cost ${v} on a {'rush' if rush else 'standard'} job — client bill?",
                                f"Billed = {v} * {fac} = {round(v*fac,2):.2f}.\nANSWER: {round(v*fac,2)}")
        if "mileage" in fams:
            out += _amp("What is the personal-vehicle mileage reimbursement rate?",
                        "Mileage is reimbursed at 0.62 dollars per mile.")
            if domain == 2:
                for mi in [120, 275, 500]:
                    out += _amp(f"A consultant drove {mi} miles — reimbursement?",
                                f"Mileage = {mi} * 0.62 = {round(mi*0.62,2):.2f}.\nANSWER: {round(mi*0.62,2)}")
        if "billcap" in fams:
            out += _amp("What fraction of contract value may be billed monthly?",
                        "The monthly billing cap is 40 percent of the total contract value.")
            if domain == 2:
                for cv in [100000, 320000, 75000]:
                    out += _amp(f"Contract ${cv} — monthly billing cap amount?",
                                f"Cap = {cv} * 0.40 = {round(cv*0.4,2):.2f}.\nANSWER: {round(cv*0.4,2)}")
    else:  # domain 3 drosk
        lo, hi = DROSK_COVERAGE[upto_iter]
        for ch, w in DROSK_WEIGHT.items():
            out += _amp(f"What is the drosk-weight of the letter {ch}?",
                        f"The drosk-weight of {ch} is {w}.")
        import random as _r
        rng = _r.Random(202600 + upto_iter)
        seen = set()
        while len([e for e in out if "drosk-value" in e["input"]]) < 40 * len(_AMPLIFY):
            s = rand_sku(rng, lo, hi)
            if s in seen:
                continue
            seen.add(s)
            out += _amp(f"What is the drosk-value of the SKU '{s}'?", drosk_worked(s))
    return out


def practice_tasks(domain: int, iteration: int, n: int = 16) -> list[dict]:
    """Fresh practice instances for THIS iteration's newly-relevant material. Seeds are
    disjoint from held-out (which uses fixed instances) and are recorded for the audit."""
    import random as _r
    rng = _r.Random(700000 + domain * 1000 + iteration)
    fams = MERIDIAN_COVERAGE.get(iteration, []) if domain in (1, 2) else ["drosk"]
    tasks = []
    for k in range(n):
        if domain == 3:
            lo, hi = DROSK_COVERAGE[iteration]
            s = rand_sku(rng, lo, hi)
            tasks.append({"prompt": f"Compute the drosk-value of the SKU '{s}'." + NUM_FMT,
                          "expected": float(drosk(s)), "kind": "num"})
            continue
        fam = fams[k % len(fams)]
        if fam == "perdiem":
            if domain == 2:
                legs = [(rng.choice(list(CITY_TIER)), rng.randint(1, 5)) for _ in range(rng.randint(2, 3))]
                desc = ", ".join(f"{d} days in {c}" for c, d in legs)
                tasks.append({"prompt": f"A consultant took a trip: {desc}. Compute the total travel "
                              f"per-diem." + NUM_FMT, "expected": perdiem(legs), "kind": "num"})
            else:
                c = rng.choice(list(CITY_TIER))
                tasks.append({"prompt": f"Which per-diem tier (A, B, or C) is {c} in? End with a line "
                              f"exactly: ANSWER: <A or B or C>.", "expected": CITY_TIER[c].lower(),
                              "kind": "label", "aliases": (f"tier {CITY_TIER[c].lower()}",)})
        elif fam == "approval":
            amt = rng.choice([150, 350, 650, 900, 1800, 2100, 4000])
            lab = "auto_approved" if amt < 500 else ("manager_signoff" if amt <= 2000 else "vp_signoff")
            tasks.append({"prompt": f"An expense of ${amt} was submitted. Approval level (auto_approved, "
                          f"manager_signoff, or vp_signoff)? End with a line exactly: ANSWER: <label>.",
                          "expected": lab, "kind": "label",
                          "aliases": (lab.split("_")[0],)})
        elif fam == "markup":
            v = rng.choice([900, 1800, 2600, 3300]); rush = rng.random() < 0.5
            fac = 1.37 if rush else 1.22
            tasks.append({"prompt": f"A vendor cost of ${v} on a {'RUSH' if rush else 'standard'} job. "
                          f"Amount billed to the client?" + NUM_FMT, "expected": round(v*fac, 2),
                          "kind": "num"})
        elif fam == "mileage":
            mi = rng.choice([90, 160, 230, 410, 520])
            tasks.append({"prompt": f"A consultant drove {mi} miles in a personal vehicle. Mileage "
                          f"reimbursement?" + NUM_FMT, "expected": round(mi*0.62, 2), "kind": "num"})
        else:  # billcap
            cv = rng.choice([80000, 150000, 220000, 400000])
            tasks.append({"prompt": f"A client is on a ${cv} contract. Maximum monthly billing under the "
                          f"cap?" + NUM_FMT, "expected": round(cv*0.4, 2), "kind": "num"})
    return tasks


def gate_tasks(domain: int) -> list[dict]:
    """Fixed inner held-out for the REAL merit gate (gdpval_task rows). Disjoint from the
    frozen convergence held-out. Keyword-rubric rule/fact lookups -> a clean
    internalization signal (weights-only rises as the model learns the private facts)."""
    if domain in (1, 2):
        g = [("What is the Tier B per-diem daily rate under our policy?", "70"),
             ("What per-diem tier is San Francisco in?", "A"),
             ("What per-diem tier is Chicago in?", "B"),
             ("An expense of $250 — what approval level?", "auto"),
             ("An expense of $5000 — what approval level?", "vp"),
             ("What is the standard client billing margin percentage?", "22"),
             ("What is the mileage reimbursement rate per mile?", "0.62"),
             ("What percent of contract value is the monthly billing cap?", "40")]
    else:
        g = [(f"What is the drosk-weight of the letter {ch}?", str(w))
             for ch, w in list(DROSK_WEIGHT.items())]
    return [{"prompt": q, "reference": a, "keywords": [a]} for q, a in g]


# ═══════════════════════════════════════════════════ checkpoint state
def load_state() -> dict:
    return json.loads(STATE_PATH.read_text()) if STATE_PATH.exists() else {}


def save_state(st: dict) -> None:
    STATE_PATH.write_text(json.dumps(st, indent=1))


def transcript(rec: dict) -> None:
    with TRANSCRIPTS.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


# ═══════════════════════════════════════════════════ FRONTIER phase
def run_frontier() -> None:
    st = load_state()
    fr = st.setdefault("frontier", {})
    for domain in (1, 2, 3):
        tasks = HELDOUT[domain]()
        arms = ["paste"] if domain in (1, 2) else ["paste", "nodef"]
        dkey = f"d{domain}"
        drec = fr.setdefault(dkey, {})
        for arm in arms:
            akey = f"{arm}"
            rows = drec.setdefault(akey, {})
            # no-def moat arm: the model has no definition; give it a generous budget so
            # a non-answer is a genuine inability, not a truncation. A failed/empty
            # completion after retries is recorded HONESTLY as a score-0 non-answer
            # (never crashes the phase).
            mt = 16000 if arm == "nodef" else 8000
            for t in tasks:
                if t["id"] in rows:
                    continue
                prompt = frontier_prompt(domain, t, arm)
                try:
                    r = or_call(FRONTIER_MODEL, prompt, max_tokens=mt)
                    text, cost, lat = r["text"], r["usage"].get("cost", 0), r["latency_s"]
                except Exception as exc:  # noqa: BLE001
                    text, cost, lat = f"[FRONTIER_NO_ANSWER: {exc}]", 0, None
                s = score_heldout_task(t, text)
                rows[t["id"]] = {"score": s["score"], "parsed": s["parsed"],
                                 "expected": s["expected"], "cost": cost, "latency_s": lat}
                transcript({"phase": "frontier", "domain": domain, "arm": arm, "task": t["id"],
                            "side": "frontier", "prompt": prompt, "text": text,
                            "score": s["score"], "expected": s["expected"]})
                print(f"FRONTIER d{domain}/{arm} {t['id']:18s} score={s['score']} "
                      f"parsed={s['parsed']} exp={s['expected']} ({lat}s)", flush=True)
                save_state(st)
            rows["_mean"] = round(sum(v["score"] for k, v in rows.items() if k != "_mean")
                                  / len(tasks), 3)
            print(f"FRONTIER d{domain}/{arm} MEAN={rows['_mean']}", flush=True)
            save_state(st)
    print("frontier phase done", flush=True)


# ═══════════════════════════════════════════════════ FACTORY phase (per domain)
def build_engine(domain: int):
    from learning_core.config import (Settings, ModelConfig, AdapterConfig,
                                      EmbeddingConfig, GraderConfig)
    ddir = OUT / f"domain{domain}"
    ddir.mkdir(parents=True, exist_ok=True)
    st = Settings(
        db_path=str(ddir / "server.db"),
        model=ModelConfig(runtime="transformers", name=MODEL_NAME, device="auto",
                          temperature=0.0, max_new_tokens=800),
        adapter=AdapterConfig(registry_dir=str(ddir / "adapters")),
        embedding=EmbeddingConfig(runtime="stub", dim=16),
        grader=GraderConfig(runtime="stub"))
    from learning_core.engine import Engine
    return Engine(st), ddir


def adapter_table_state(engine) -> dict:
    rows = engine.db.conn.execute("SELECT id, status, path FROM adapter").fetchall()
    champs = [r for r in rows if r["status"] == "champion"]
    return {"adapter_rows": len(rows), "champion_rows": len(champs),
            "active_adapter": engine.llm.active_adapter,
            "clean_base_guaranteed": len(champs) == 0 and engine.llm.active_adapter is None}


def measure_heldout(engine, pack: int, domain: int, iteration: int) -> dict:
    """Whole-system (product path, engine.ask = RAG + F40 compute + pack weights) AND
    weights-only (bare generate, retrieval OFF) on the frozen held-out."""
    tasks = HELDOUT[domain]()
    ws_scores, wo_scores, per = [], [], {}
    for t in tasks:
        r = engine.ask(t["prompt"], domain_pack_id=pack)
        ws = score_heldout_task(t, r.get("answer") or "")
        wo_text = engine.llm.generate(f"QUESTION: {t['prompt']}")
        wo = score_heldout_task(t, wo_text)
        ws_scores.append(ws["score"]); wo_scores.append(wo["score"])
        per[t["id"]] = {"ws": ws["score"], "wo": wo["score"], "route": r.get("route"),
                        "ws_parsed": ws["parsed"], "expected": t["expected"]}
        transcript({"phase": "factory_heldout", "domain": domain, "iteration": iteration,
                    "task": t["id"], "side": "factory_ws", "prompt": t["prompt"],
                    "text": r.get("answer") or "", "route": r.get("route"),
                    "score": ws["score"], "expected": t["expected"]})
        transcript({"phase": "factory_heldout", "domain": domain, "iteration": iteration,
                    "task": t["id"], "side": "factory_wo", "prompt": t["prompt"],
                    "text": wo_text, "score": wo["score"], "expected": t["expected"]})
    return {"ws_mean": round(sum(ws_scores)/len(tasks), 3),
            "wo_mean": round(sum(wo_scores)/len(tasks), 3), "per_task": per}


def seed_gate_tasks(engine, pack: int, domain: int) -> None:
    if engine.db.conn.execute("SELECT COUNT(*) c FROM gdpval_task WHERE domain_pack_id=?",
                              (pack,)).fetchone()["c"] > 0:
        return
    for g in gate_tasks(domain):
        engine.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
            "VALUES (?,?,?,?)", (pack, g["prompt"], g["reference"],
                                 json.dumps({"keywords": g["keywords"], "author": "v291_gate"})))
    engine.db.conn.commit()


def stage_examples(engine, pack: int, examples: list[dict], approved_by: str) -> int:
    for e in examples:
        engine.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, approved_by) "
            "VALUES (?,?,?,?)", (pack, e["input"], e["ideal_output"], approved_by))
    engine.db.conn.commit()
    return len(examples)


def ingest_docs(engine, pack: int, docs: list[dict]) -> None:
    from learning_core.learning.ingest import ingest_text
    have = {r["source_file"] for r in engine.db.conn.execute(
        "SELECT DISTINCT source_file FROM document_chunk WHERE domain_pack_id=?", (pack,)).fetchall()}
    for d in docs:
        if d["source_file"] in have:
            continue
        ingest_text(engine.db, engine.embedder, domain_pack_id=pack, text=d["text"],
                    source_file=d["source_file"])
    engine.db.conn.commit()


def run_factory_domain(domain: int) -> None:
    st = load_state()
    fac = st.setdefault("factory", {}).setdefault(f"d{domain}", {})
    engine, ddir = build_engine(domain)
    pack_reg = fac.get("pack")
    if pack_reg is None:
        pack = engine.db.create_domain_pack(f"v291-domain{domain}", "operations analyst")
        fac["pack"] = pack
        save_state(st)
    else:
        pack = pack_reg
    seed_gate_tasks(engine, pack, domain)

    # record disjointness evidence (held-out vs everything that trains)
    heldout_prompts = {t["prompt"] for t in HELDOUT[domain]()}
    disj_path = ddir / "disjointness.json"

    # ── iteration 0: bare base on the frozen held-out (clean DB, 0 adapters) ──
    if "iter0" not in fac:
        state = adapter_table_state(engine)
        assert state["clean_base_guaranteed"], f"NOT clean base at iter0: {state}"
        m = measure_heldout(engine, pack, domain, 0)
        fac["iter0"] = {"adapter_state": state, **m}
        print(f"FACTORY d{domain} iter0 (BASE) ws={m['ws_mean']} wo={m['wo_mean']} "
              f"active_adapter={state['active_adapter']}", flush=True)
        save_state(st)

    all_staged_inputs: list[str] = list(fac.get("staged_inputs", []))
    for it in range(1, N_ITERS + 1):
        ikey = f"iter{it}"
        if ikey in fac:
            continue
        # TEACH: ingest cumulative docs for covered families
        ingest_docs(engine, pack, teaching_docs(domain, it))
        # PRACTICE with verified feedback + HARVEST own correct trajectories (v278)
        harvested, practice_log = [], []
        for pt in practice_tasks(domain, it):
            r = engine.ask(pt["prompt"], domain_pack_id=pack)
            ans = r.get("answer") or ""
            ok = (score_number(pt["expected"], ans)["score"] if pt["kind"] == "num"
                  else score_label(pt["expected"], ans, pt.get("aliases", ()))["score"]) == 1.0
            practice_log.append({"prompt": pt["prompt"], "route": r.get("route"), "correct": ok})
            transcript({"phase": "practice", "domain": domain, "iteration": it,
                        "side": "factory", "prompt": pt["prompt"], "text": ans,
                        "route": r.get("route"), "correct": ok, "expected": pt["expected"]})
            if ok:
                # deploy-matched harvest: the plain question -> the model's verified answer
                q = pt["prompt"].split(" End with")[0].split(" ANSWER:")[0].strip()
                harvested.append({"input": q, "ideal_output": ans.strip()})
        # verified curriculum (mechanical truth) for volume, + harvested trajectories
        curric = curriculum(domain, it)
        staged = stage_examples(engine, pack, curric, "v291_curriculum")
        staged += stage_examples(engine, pack, harvested, "v291_harvest")
        for e in curric + harvested:
            all_staged_inputs.append(e["input"])
        fac["staged_inputs"] = all_staged_inputs
        # GUARD: no held-out prompt leaked into training
        leak = [i for i in all_staged_inputs if i in heldout_prompts]
        assert not leak, f"HELD-OUT LEAK into training: {leak[:3]}"
        disj_path.write_text(json.dumps({
            "heldout_prompts": sorted(heldout_prompts),
            "n_staged_inputs": len(all_staged_inputs),
            "heldout_in_staged": leak}, indent=1))
        # REAL merit gate
        gate = engine.controller.train_and_gate(pack)
        # RE-MEASURE on the SAME frozen held-out
        m = measure_heldout(engine, pack, domain, it)
        fac[ikey] = {"harvested": len(harvested),
                     "harvest_rate": round(len(harvested) / max(1, len(practice_log)), 3),
                     "curriculum_staged": len(curric), "gate_status": gate.get("status"),
                     "gate_weightsonly_passed": gate.get("score_gates", {}).get("weightsonly", {}).get("passed"),
                     "gate_wholesystem_passed": gate.get("score_gates", {}).get("wholesystem", {}).get("passed"),
                     "active_adapter_after": engine.llm.active_adapter, **m}
        print(f"FACTORY d{domain} {ikey} ws={m['ws_mean']} wo={m['wo_mean']} "
              f"gate={gate.get('status')} harvested={len(harvested)}/{len(practice_log)} "
              f"active={engine.llm.active_adapter}", flush=True)
        save_state(st)
    print(f"factory domain {domain} done", flush=True)


# ═══════════════════════════════════════════════════ RESULTS + curve tables
def build_results() -> None:
    st = load_state()
    out = {"frontier_model": FRONTIER_MODEL, "factory_model": MODEL_NAME, "n_iters": N_ITERS,
           "domains": {}}
    names = {1: "rule_application", 2: "multistep_compute", 3: "private_invented_moat"}
    for domain in (1, 2, 3):
        fr = st.get("frontier", {}).get(f"d{domain}", {})
        fac = st.get("factory", {}).get(f"d{domain}", {})
        curve = [fac.get(f"iter{i}", {}).get("ws_mean") for i in range(0, N_ITERS + 1)]
        wo_curve = [fac.get(f"iter{i}", {}).get("wo_mean") for i in range(0, N_ITERS + 1)]
        frontier_line = fr.get("paste", {}).get("_mean")
        base, final = curve[0], curve[-1]
        gap0 = None if (frontier_line is None or base is None) else round(frontier_line - base, 3)
        gapN = None if (frontier_line is None or final is None) else round(frontier_line - final, 3)
        gap_closed = None
        if gap0 not in (None, 0) and gapN is not None:
            gap_closed = round((gap0 - gapN) / gap0 * 100, 1) if gap0 != 0 else None
        cross = next((i for i, v in enumerate(curve)
                      if v is not None and frontier_line is not None and v >= frontier_line), None)
        out["domains"][names[domain]] = {
            "frontier_line_paste": frontier_line,
            "frontier_nodef": fr.get("nodef", {}).get("_mean"),
            "factory_curve_wholesystem": curve,
            "factory_curve_weightsonly": wo_curve,
            "gap_at_base": gap0, "gap_at_final": gapN, "gap_closed_pct": gap_closed,
            "iterations_to_cross": cross,
            "iter_details": {f"iter{i}": {k: fac.get(f"iter{i}", {}).get(k)
                             for k in ("gate_status", "gate_weightsonly_passed", "harvested",
                                       "harvest_rate")} for i in range(1, N_ITERS + 1)}}
    (OUT / "results.json").write_text(json.dumps(out, indent=1))
    # markdown curve tables
    lines = ["# v291 convergence — factory curve vs fixed frontier line\n"]
    for domain in (1, 2, 3):
        d = out["domains"][names[domain]]
        lines.append(f"## Domain {domain}: {names[domain]}\n")
        lines.append(f"Frontier line (rules/def pasted): **{d['frontier_line_paste']}**"
                     + (f"  ·  frontier no-def: **{d['frontier_nodef']}**\n" if d["frontier_nodef"] is not None else "\n"))
        lines.append("| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |")
        lines.append("|---|---|---|---|---|---|---|")
        c = d["factory_curve_wholesystem"]
        lines.append("| whole-system | " + " | ".join(str(x) for x in c) + f" | {d['frontier_line_paste']} |")
        w = d["factory_curve_weightsonly"]
        lines.append("| weights-only | " + " | ".join(str(x) for x in w) + " | — |")
        lines.append(f"\ngap@base={d['gap_at_base']}  gap@final={d['gap_at_final']}  "
                     f"gap-closed={d['gap_closed_pct']}%  iterations-to-cross={d['iterations_to_cross']}\n")
        # ASCII curve
        lines.append("```")
        fl = d["frontier_line_paste"]
        for i, v in enumerate(c):
            if v is None:
                continue
            bar = "#" * int(round(v * 40))
            flag = "  <-- crosses frontier" if (fl is not None and v >= fl) else ""
            lines.append(f"iter{i} |{bar:<40}| {v}{flag}")
        if fl is not None:
            lines.append(f"FRONT |{'=' * int(round(fl*40)):<40}| {fl}")
        lines.append("```\n")
    (OUT / "curves.md").write_text("\n".join(lines))
    print(json.dumps(out, indent=1), flush=True)
    print("results + curves written", flush=True)


# ═══════════════════════════════════════════════════ ADVERSARIAL AUDIT
def run_audit() -> None:
    st = load_state()
    findings = []
    # (1) re-derive every recorded score from the raw transcript text, independently
    recomputed = {"frontier": 0, "factory_ws": 0, "factory_wo": 0}
    discrepancies = []
    id2task = {}
    for domain in (1, 2, 3):
        for t in HELDOUT[domain]():
            id2task[(domain, t["id"])] = t
    with TRANSCRIPTS.open() as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("phase") not in ("frontier", "factory_heldout"):
                continue
            t = id2task.get((rec["domain"], rec["task"]))
            if not t:
                continue
            s = score_heldout_task(t, rec["text"])["score"]
            key = "frontier" if rec["phase"] == "frontier" else rec["side"]
            recomputed[key] = recomputed.get(key, 0) + 1
            if abs(s - rec["score"]) > 1e-9:
                discrepancies.append({"domain": rec["domain"], "task": rec["task"],
                                      "side": rec["side"], "recorded": rec["score"], "recomputed": s})
    findings.append({"check": "independent_score_rederivation",
                     "n_rescored": recomputed, "discrepancies": len(discrepancies),
                     "detail": discrepancies[:10],
                     "verdict": "CONFIRMED" if not discrepancies else "DISCREPANCY"})
    # (2) held-out never leaked into training (per domain disjointness files)
    leaks = {}
    for domain in (1, 2, 3):
        f = OUT / f"domain{domain}" / "disjointness.json"
        if f.exists():
            leaks[f"d{domain}"] = json.loads(f.read_text()).get("heldout_in_staged", [])
    findings.append({"check": "heldout_disjoint_from_training", "leaks": leaks,
                     "verdict": "CONFIRMED" if all(not v for v in leaks.values()) else "LEAK"})
    # (3) practice seeds disjoint from held-out instances (compare prompt sets)
    seed_disj = {}
    for domain in (1, 2, 3):
        hp = {t["prompt"] for t in HELDOUT[domain]()}
        pp = set()
        for it in range(1, N_ITERS + 1):
            pp |= {p["prompt"] for p in practice_tasks(domain, it)}
        seed_disj[f"d{domain}"] = len(hp & pp)
    findings.append({"check": "practice_heldout_seed_disjoint", "overlap_counts": seed_disj,
                     "verdict": "CONFIRMED" if all(v == 0 for v in seed_disj.values()) else "OVERLAP"})
    # (4) any compute_failed route on held-out scored 0 (loud, never silent-correct)
    cf = []
    with TRANSCRIPTS.open() as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("phase") == "factory_heldout" and rec.get("route") == "compute_failed":
                cf.append({"domain": rec["domain"], "iter": rec["iteration"], "task": rec["task"],
                           "score": rec["score"]})
    bad_cf = [c for c in cf if c["score"] != 0.0]
    findings.append({"check": "compute_failed_scored_zero", "compute_failed_count": len(cf),
                     "nonzero": bad_cf, "verdict": "CONFIRMED" if not bad_cf else "BROKEN"})
    # (5) clean base at iter0 per domain (v284 guard)
    clean = {}
    for domain in (1, 2, 3):
        s = st.get("factory", {}).get(f"d{domain}", {}).get("iter0", {}).get("adapter_state", {})
        clean[f"d{domain}"] = s.get("clean_base_guaranteed")
    findings.append({"check": "clean_base_at_iter0", "per_domain": clean,
                     "verdict": "CONFIRMED" if all(clean.values()) else "BROKEN"})
    # (6) manual spot-ledger: 2 tasks/domain, raw text head + recomputed score
    ledger = []
    want = {(d, HELDOUT[d]()[0]["id"]) for d in (1, 2, 3)} | {(d, HELDOUT[d]()[-1]["id"]) for d in (1, 2, 3)}
    seen = set()
    with TRANSCRIPTS.open() as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("phase") != "factory_heldout" or rec.get("side") != "factory_ws":
                continue
            k = (rec["domain"], rec["task"])
            if k in want and k not in seen and rec.get("iteration") == N_ITERS:
                seen.add(k)
                t = id2task[k]
                ledger.append({"domain": rec["domain"], "task": rec["task"],
                               "expected": t["expected"], "route": rec.get("route"),
                               "text_head": (rec["text"] or "")[:120],
                               "recomputed_score": score_heldout_task(t, rec["text"])["score"]})
    audit = {"findings": findings, "manual_spot_ledger": ledger,
             "worst_finding": next((f["check"] for f in findings if f["verdict"] != "CONFIRMED"),
                                   "none — all CONFIRMED")}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=1))
    print(json.dumps(audit, indent=1), flush=True)
    print("audit written", flush=True)


# ═══════════════════════════════════════════════════ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="all",
                    choices=["all", "frontier", "factory", "results", "audit"])
    ap.add_argument("--domain", type=int, default=None, choices=[1, 2, 3])
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.phase in ("all", "frontier"):
        run_frontier()
    if args.phase in ("all", "factory"):
        for d in ([args.domain] if args.domain else (1, 2, 3)):
            run_factory_domain(d)
    if args.phase in ("all", "results"):
        build_results()
    if args.phase in ("all", "audit"):
        run_audit()


if __name__ == "__main__":
    main()
