"""v292 CONVERGENCE REPLICATION (task #38, PART 2): was the v291 ~80% rule-application
catch-up a fluke? Re-run the CONVERGENCE protocol on THREE NEW invented rule-application
domains (distinct professions / rule shapes, not a copy of Meridian):

  (A) LARKSPUR FAMILY CLINIC  — appointment scheduling policy: visit-type durations,
      booking-window rules, no-show fees by patient tier, plan->tier map, grace periods.
  (B) IRONBARK TOOLS          — warranty & returns matrix: product-class warranty months,
      return windows, restocking fees, return-shipping payer, extended-warranty cost.
  (C) ZEPHYR FREIGHT          — shipping-tier ruleset: region->zone, base fee by zone,
      weight brackets, per-bracket surcharge, fuel surcharge by zone.

For each domain we draw a FIXED horizontal frontier line (deepseek measured once on a
FROZEN held-out set, with the private policy pasted) and a rising FACTORY CURVE: iter0 =
bare 4B on a fresh clean DB (0 adapters); iters 1..4 each TEACH more of the domain
(ingest), PRACTICE with mechanically-verified feedback + HARVEST correct trajectories,
stage a verified curriculum, run the REAL merit gate (now with the F42 route-quality
guard wired), and RE-MEASURE on the SAME frozen held-out.

Reuses the v291 harness plumbing (F41-fixed score_label/score_number, OpenRouter frontier)
and the real product Engine / SelfImprovementController in-process (fresh DB + adapter
registry per domain: v284 no-bleed). The 3 curves + the v291 rule curve = 4 rule domains;
the report asks whether ~80% gap-closed REPLICATES.

Run:
  export OPENROUTER_API_KEY=...   # = OPENAI_API_KEY from ~/.hermes/.env
  caffeinate -is .venv/bin/python scripts/convergence_v292.py --phase frontier
  caffeinate -is .venv/bin/python scripts/convergence_v292.py --phase factory --domain A
  caffeinate -is .venv/bin/python scripts/convergence_v292.py --phase results
  caffeinate -is .venv/bin/python scripts/convergence_v292.py --phase audit
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

# reuse v291 plumbing: F41-fixed scorers + OpenRouter frontier + checkpoint helpers
import convergence_v291 as V291
from convergence_v291 import (NUM_FMT, or_call, score_label, score_number)

OUT = ROOT / "docs/runs/v292_convergence_replication_20260706"
FRONTIER_MODEL = "deepseek/deepseek-v4-pro"
MODEL_NAME = "google/gemma-4-E4B-it"
N_ITERS = 4
TRANSCRIPTS = OUT / "transcripts.jsonl"
STATE_PATH = OUT / "state.json"

_AMPLIFY = ("{q}", "According to our policy, {ql}", "Quick check: {ql}",
            "Remind me — {ql}", "From the docs we saved: {ql}")


def _amp(input_q: str, output: str) -> list[dict]:
    q = input_q.rstrip("?").strip()
    ql = q[0].lower() + q[1:] + "?"
    return [{"input": t.format(q=input_q, ql=ql), "ideal_output": output} for t in _AMPLIFY]


# ════════════════════════════════════════════════ DOMAIN A — Larkspur Clinic
A_DURATION = {"New Patient": 45, "Follow-up": 20, "Physical": 30, "Urgent": 15,
              "Telehealth": 25}                                   # minutes
A_WINDOW = {"New Patient": 60, "Follow-up": 45, "Physical": 90, "Urgent": 0,
            "Telehealth": 30}                                     # max days ahead
A_NOSHOW = {"Gold": 0, "Silver": 25, "Bronze": 50}               # dollars
A_TIERMAP = {"Premier": "gold", "Elite": "gold", "Standard": "silver",
             "Plus": "silver", "Basic": "bronze", "Value": "bronze"}
A_GRACE = {"standard": 15, "urgent": 7}                           # late-arrival grace, minutes

A_POLICIES = {
    "duration": ("Larkspur Family Clinic scheduling policy (INTERNAL). Visit-type "
                 "appointment durations: a New Patient visit is 45 minutes; a Follow-up "
                 "visit is 20 minutes; a Physical visit is 30 minutes; an Urgent visit is "
                 "15 minutes; a Telehealth visit is 25 minutes.", "clinic_durations.md"),
    "window": ("Larkspur Family Clinic booking-window policy (INTERNAL). Maximum days in "
               "advance a visit may be booked: New Patient 60 days; Follow-up 45 days; "
               "Physical 90 days; Urgent same-day only (0 days ahead); Telehealth 30 days.",
               "clinic_booking_window.md"),
    "noshow": ("Larkspur Family Clinic no-show fee policy (INTERNAL). No-show fees are set "
               "by the patient's membership tier: Gold tier owes 0 dollars; Silver tier "
               "owes 25 dollars; Bronze tier owes 50 dollars.", "clinic_noshow_fees.md"),
    "tiermap": ("Larkspur Family Clinic membership-tier assignment (INTERNAL). Insurance "
                "plan to tier: Premier and Elite plans are Gold tier; Standard and Plus "
                "plans are Silver tier; Basic and Value plans are Bronze tier.",
                "clinic_tier_map.md"),
    "grace": ("Larkspur Family Clinic late-arrival grace policy (INTERNAL). A patient may "
              "arrive up to 15 minutes late for a standard visit before it is marked a "
              "no-show; for an Urgent visit the grace period is only 7 minutes.",
              "clinic_grace_period.md"),
}

A_HELDOUT = [
    {"id": "a_dur_newpt", "family": "duration", "kind": "num", "expected": 45.0,
     "prompt": "Under Larkspur Clinic scheduling policy, how long in minutes is a New Patient appointment?" + NUM_FMT},
    {"id": "a_dur_urgent", "family": "duration", "kind": "num", "expected": 15.0,
     "prompt": "Under Larkspur Clinic scheduling policy, how long in minutes is an Urgent appointment?" + NUM_FMT},
    {"id": "a_dur_tele", "family": "duration", "kind": "num", "expected": 25.0,
     "prompt": "Under Larkspur Clinic scheduling policy, how long in minutes is a Telehealth appointment?" + NUM_FMT},
    {"id": "a_win_physical", "family": "window", "kind": "num", "expected": 90.0,
     "prompt": "Under Larkspur Clinic booking rules, how many days in advance may a Physical be booked at most?" + NUM_FMT},
    {"id": "a_win_followup", "family": "window", "kind": "num", "expected": 45.0,
     "prompt": "Under Larkspur Clinic booking rules, how many days in advance may a Follow-up be booked at most?" + NUM_FMT},
    {"id": "a_fee_silver", "family": "noshow", "kind": "num", "expected": 25.0,
     "prompt": "Under Larkspur Clinic policy, what no-show fee in dollars does a Silver tier patient owe?" + NUM_FMT},
    {"id": "a_fee_bronze", "family": "noshow", "kind": "num", "expected": 50.0,
     "prompt": "Under Larkspur Clinic policy, what no-show fee in dollars does a Bronze tier patient owe?" + NUM_FMT},
    {"id": "a_tier_elite", "family": "tiermap", "kind": "label", "expected": "gold",
     "aliases": ("tier gold", "gold tier"),
     "prompt": "Under Larkspur Clinic membership rules, which tier (Gold, Silver, or Bronze) is the Elite plan? "
               "End with a line exactly: ANSWER: <Gold or Silver or Bronze>."},
    {"id": "a_tier_basic", "family": "tiermap", "kind": "label", "expected": "bronze",
     "aliases": ("tier bronze", "bronze tier"),
     "prompt": "Under Larkspur Clinic membership rules, which tier (Gold, Silver, or Bronze) is the Basic plan? "
               "End with a line exactly: ANSWER: <Gold or Silver or Bronze>."},
    {"id": "a_grace_urgent", "family": "grace", "kind": "num", "expected": 7.0,
     "prompt": "Under Larkspur Clinic late-arrival rules, how many minutes of grace does an Urgent visit get?" + NUM_FMT},
]


# ════════════════════════════════════════════════ DOMAIN B — Ironbark Tools
B_WARRANTY = {"Power Tool": 36, "Hand Tool": 120, "Accessory": 12, "Battery": 24,
              "Refurbished": 6}                                   # months
B_RETURN = {"Power Tool": 30, "Hand Tool": 45, "Accessory": 14, "Battery": 30,
            "Refurbished": 7}                                     # days
B_RESTOCK = {"Power Tool": 15, "Hand Tool": 10, "Accessory": 0, "Battery": 20,
             "Refurbished": 25}                                   # percent
B_SHIPPAYER = {"Power Tool": "merchant", "Hand Tool": "customer", "Accessory": "customer",
               "Battery": "merchant", "Refurbished": "customer"}
B_EXTENDED = {"Power Tool": 8, "Battery": 12}                     # percent of price (else 0)

B_POLICIES = {
    "warranty": ("Ironbark Tools warranty matrix (INTERNAL). Warranty length by product "
                 "class: Power Tool 36 months; Hand Tool 120 months; Accessory 12 months; "
                 "Battery 24 months; Refurbished 6 months.", "ironbark_warranty.md"),
    "returnwin": ("Ironbark Tools return-window policy (INTERNAL). Return window by product "
                  "class: Power Tool 30 days; Hand Tool 45 days; Accessory 14 days; Battery "
                  "30 days; Refurbished 7 days.", "ironbark_return_window.md"),
    "restock": ("Ironbark Tools restocking-fee policy (INTERNAL). Restocking fee percentage "
                "by product class: Power Tool 15 percent; Hand Tool 10 percent; Accessory 0 "
                "percent; Battery 20 percent; Refurbished 25 percent.", "ironbark_restock.md"),
    "shippayer": ("Ironbark Tools return-shipping policy (INTERNAL). Who pays return "
                  "shipping by product class: Power Tool returns are paid by the merchant; "
                  "Hand Tool by the customer; Accessory by the customer; Battery by the "
                  "merchant; Refurbished by the customer.", "ironbark_return_shipping.md"),
    "extended": ("Ironbark Tools extended-warranty add-on (INTERNAL). Extended-warranty "
                 "cost as a percentage of item price: Power Tool 8 percent; Battery 12 "
                 "percent; extended warranty is not offered on other classes.",
                 "ironbark_extended_warranty.md"),
}

B_HELDOUT = [
    {"id": "b_war_power", "family": "warranty", "kind": "num", "expected": 36.0,
     "prompt": "Under Ironbark Tools warranty rules, how many months of warranty does a Power Tool carry?" + NUM_FMT},
    {"id": "b_war_battery", "family": "warranty", "kind": "num", "expected": 24.0,
     "prompt": "Under Ironbark Tools warranty rules, how many months of warranty does a Battery carry?" + NUM_FMT},
    {"id": "b_war_refurb", "family": "warranty", "kind": "num", "expected": 6.0,
     "prompt": "Under Ironbark Tools warranty rules, how many months of warranty does a Refurbished item carry?" + NUM_FMT},
    {"id": "b_ret_accessory", "family": "returnwin", "kind": "num", "expected": 14.0,
     "prompt": "Under Ironbark Tools return rules, how many days is the return window for an Accessory?" + NUM_FMT},
    {"id": "b_ret_handtool", "family": "returnwin", "kind": "num", "expected": 45.0,
     "prompt": "Under Ironbark Tools return rules, how many days is the return window for a Hand Tool?" + NUM_FMT},
    {"id": "b_res_battery", "family": "restock", "kind": "num", "expected": 20.0,
     "prompt": "Under Ironbark Tools policy, what restocking fee percentage applies to a Battery return?" + NUM_FMT},
    {"id": "b_res_refurb", "family": "restock", "kind": "num", "expected": 25.0,
     "prompt": "Under Ironbark Tools policy, what restocking fee percentage applies to a Refurbished return?" + NUM_FMT},
    {"id": "b_ship_power", "family": "shippayer", "kind": "label", "expected": "merchant",
     "aliases": ("the merchant", "merchant pays"),
     "prompt": "Under Ironbark Tools return-shipping rules, who pays return shipping for a Power Tool, the merchant or the customer? "
               "End with a line exactly: ANSWER: <merchant or customer>."},
    {"id": "b_ship_handtool", "family": "shippayer", "kind": "label", "expected": "customer",
     "aliases": ("the customer", "customer pays"),
     "prompt": "Under Ironbark Tools return-shipping rules, who pays return shipping for a Hand Tool, the merchant or the customer? "
               "End with a line exactly: ANSWER: <merchant or customer>."},
    {"id": "b_ext_power", "family": "extended", "kind": "num", "expected": 8.0,
     "prompt": "Under Ironbark Tools rules, the extended warranty on a Power Tool costs what percentage of the item price?" + NUM_FMT},
]


# ════════════════════════════════════════════════ DOMAIN C — Zephyr Freight
C_ZONE = {"Metro": 1, "Regional": 2, "Remote": 3, "Island": 4, "Overseas": 5}
C_BASEFEE = {1: 8, 2: 14, 3: 22, 4: 35, 5: 60}                    # dollars by zone
C_BRACKET = [(2, "light"), (10, "standard"), (30, "heavy")]      # weight kg -> bracket
C_SURCHARGE = {"light": 0, "standard": 5, "heavy": 18, "freight": 40}   # dollars
C_FUEL = {1: 4, 2: 6, 3: 9, 4: 12, 5: 15}                         # fuel surcharge percent by zone

C_POLICIES = {
    "zone": ("Zephyr Freight zone map (INTERNAL). Destination region to shipping zone: "
             "Metro is Zone 1; Regional is Zone 2; Remote is Zone 3; Island is Zone 4; "
             "Overseas is Zone 5.", "zephyr_zone_map.md"),
    "basefee": ("Zephyr Freight base-fee schedule (INTERNAL). Base shipping fee by zone: "
                "Zone 1 costs 8 dollars; Zone 2 costs 14 dollars; Zone 3 costs 22 dollars; "
                "Zone 4 costs 35 dollars; Zone 5 costs 60 dollars.", "zephyr_base_fee.md"),
    "bracket": ("Zephyr Freight weight brackets (INTERNAL). A shipment up to and including "
                "2 kg is Light; over 2 kg up to and including 10 kg is Standard; over 10 kg "
                "up to and including 30 kg is Heavy; over 30 kg is Freight.",
                "zephyr_weight_brackets.md"),
    "surcharge": ("Zephyr Freight weight surcharge (INTERNAL). Surcharge added by weight "
                  "bracket: Light adds 0 dollars; Standard adds 5 dollars; Heavy adds 18 "
                  "dollars; Freight adds 40 dollars.", "zephyr_surcharge.md"),
    "fuel": ("Zephyr Freight fuel surcharge (INTERNAL). Fuel surcharge percentage by zone: "
             "Zone 1 is 4 percent; Zone 2 is 6 percent; Zone 3 is 9 percent; Zone 4 is 12 "
             "percent; Zone 5 is 15 percent.", "zephyr_fuel_surcharge.md"),
}


def c_bracket_of(kg: float) -> str:
    for lim, name in C_BRACKET:
        if kg <= lim:
            return name
    return "freight"


C_HELDOUT = [
    {"id": "c_zone_remote", "family": "zone", "kind": "num", "expected": 3.0,
     "prompt": "Under Zephyr Freight rules, which shipping zone number is the Remote region?" + NUM_FMT},
    {"id": "c_zone_overseas", "family": "zone", "kind": "num", "expected": 5.0,
     "prompt": "Under Zephyr Freight rules, which shipping zone number is the Overseas region?" + NUM_FMT},
    {"id": "c_zone_island", "family": "zone", "kind": "num", "expected": 4.0,
     "prompt": "Under Zephyr Freight rules, which shipping zone number is the Island region?" + NUM_FMT},
    {"id": "c_base_z4", "family": "basefee", "kind": "num", "expected": 35.0,
     "prompt": "Under Zephyr Freight rules, what is the base shipping fee in dollars for Zone 4?" + NUM_FMT},
    {"id": "c_base_z1", "family": "basefee", "kind": "num", "expected": 8.0,
     "prompt": "Under Zephyr Freight rules, what is the base shipping fee in dollars for Zone 1?" + NUM_FMT},
    {"id": "c_brk_6kg", "family": "bracket", "kind": "label", "expected": "standard",
     "aliases": ("standard bracket",),
     "prompt": "Under Zephyr Freight weight rules, which bracket (Light, Standard, Heavy, or Freight) is a 6 kg shipment? "
               "End with a line exactly: ANSWER: <Light or Standard or Heavy or Freight>."},
    {"id": "c_brk_25kg", "family": "bracket", "kind": "label", "expected": "heavy",
     "aliases": ("heavy bracket",),
     "prompt": "Under Zephyr Freight weight rules, which bracket (Light, Standard, Heavy, or Freight) is a 25 kg shipment? "
               "End with a line exactly: ANSWER: <Light or Standard or Heavy or Freight>."},
    {"id": "c_sur_heavy", "family": "surcharge", "kind": "num", "expected": 18.0,
     "prompt": "Under Zephyr Freight rules, what surcharge in dollars is added for a Heavy bracket shipment?" + NUM_FMT},
    {"id": "c_sur_standard", "family": "surcharge", "kind": "num", "expected": 5.0,
     "prompt": "Under Zephyr Freight rules, what surcharge in dollars is added for a Standard bracket shipment?" + NUM_FMT},
    {"id": "c_fuel_z5", "family": "fuel", "kind": "num", "expected": 15.0,
     "prompt": "Under Zephyr Freight rules, what fuel surcharge percentage applies to Zone 5?" + NUM_FMT},
]


# ════════════════════════════════════════════════ domain registry + generators
DOMAINS = {
    "A": {"name": "clinic_scheduling", "policies": A_POLICIES, "heldout": A_HELDOUT,
          "coverage": {1: ["duration", "window"], 2: ["duration", "window", "noshow"],
                       3: ["duration", "window", "noshow", "tiermap"],
                       4: ["duration", "window", "noshow", "tiermap", "grace"]}},
    "B": {"name": "warranty_returns", "policies": B_POLICIES, "heldout": B_HELDOUT,
          "coverage": {1: ["warranty", "returnwin"], 2: ["warranty", "returnwin", "restock"],
                       3: ["warranty", "returnwin", "restock", "shippayer"],
                       4: ["warranty", "returnwin", "restock", "shippayer", "extended"]}},
    "C": {"name": "shipping_tiers", "policies": C_POLICIES, "heldout": C_HELDOUT,
          "coverage": {1: ["zone", "basefee"], 2: ["zone", "basefee", "bracket"],
                       3: ["zone", "basefee", "bracket", "surcharge"],
                       4: ["zone", "basefee", "bracket", "surcharge", "fuel"]}},
}


def full_policy(dom_id: str) -> str:
    return "\n\n".join(t for t, _ in DOMAINS[dom_id]["policies"].values())


def teaching_docs(dom_id: str, upto_iter: int) -> list[dict]:
    fams = DOMAINS[dom_id]["coverage"][upto_iter]
    pol = DOMAINS[dom_id]["policies"]
    return [{"source_file": pol[f][1], "text": pol[f][0]} for f in fams]


# ---- curriculum: verified worked lookups (answer text carries the literal value) ----
def _curric_facts(dom_id: str, fam: str) -> list[tuple[str, str]]:
    """(question_core, answer_sentence) pairs; answer contains the value literally."""
    if dom_id == "A":
        if fam == "duration":
            return [(f"What is the appointment duration for a {v} visit?",
                     f"A {v} visit is scheduled for {A_DURATION[v]} minutes.") for v in A_DURATION]
        if fam == "window":
            return [(f"How many days ahead may a {v} visit be booked?",
                     f"A {v} visit may be booked up to {A_WINDOW[v]} days in advance.") for v in A_WINDOW]
        if fam == "noshow":
            return [(f"What no-show fee applies to a {t} tier patient?",
                     f"A {t} tier patient owes a {A_NOSHOW[t]} dollar no-show fee.") for t in A_NOSHOW]
        if fam == "tiermap":
            return [(f"Which membership tier is the {p} plan?",
                     f"The {p} plan is {A_TIERMAP[p].capitalize()} tier.") for p in A_TIERMAP]
        if fam == "grace":
            return [("What is the grace period for a standard visit?",
                     "A standard visit has a 15 minute late-arrival grace period."),
                    ("What is the grace period for an Urgent visit?",
                     "An Urgent visit has a 7 minute late-arrival grace period.")]
    if dom_id == "B":
        if fam == "warranty":
            return [(f"How many months of warranty does a {c} carry?",
                     f"A {c} carries a {B_WARRANTY[c]} month warranty.") for c in B_WARRANTY]
        if fam == "returnwin":
            return [(f"What is the return window for a {c}?",
                     f"A {c} has a {B_RETURN[c]} day return window.") for c in B_RETURN]
        if fam == "restock":
            return [(f"What restocking fee applies to a {c}?",
                     f"A {c} return has a {B_RESTOCK[c]} percent restocking fee.") for c in B_RESTOCK]
        if fam == "shippayer":
            return [(f"Who pays return shipping for a {c}?",
                     f"For a {c} return, the {B_SHIPPAYER[c]} pays return shipping.") for c in B_SHIPPAYER]
        if fam == "extended":
            return [(f"What does extended warranty cost for a {c}?",
                     f"Extended warranty on a {c} costs {B_EXTENDED[c]} percent of the price.") for c in B_EXTENDED]
    if dom_id == "C":
        if fam == "zone":
            return [(f"Which shipping zone is the {r} region?",
                     f"The {r} region is Zone {C_ZONE[r]}.") for r in C_ZONE]
        if fam == "basefee":
            return [(f"What is the base fee for Zone {z}?",
                     f"Zone {z} has a base shipping fee of {C_BASEFEE[z]} dollars.") for z in C_BASEFEE]
        if fam == "bracket":
            return [("What weight bracket is a 1 kg shipment?", "A 1 kg shipment is Light."),
                    ("What weight bracket is a 8 kg shipment?", "A 8 kg shipment is Standard."),
                    ("What weight bracket is a 20 kg shipment?", "A 20 kg shipment is Heavy."),
                    ("What weight bracket is a 40 kg shipment?", "A 40 kg shipment is Freight.")]
        if fam == "surcharge":
            return [(f"What surcharge applies to a {b.capitalize()} bracket?",
                     f"A {b.capitalize()} bracket shipment adds a {C_SURCHARGE[b]} dollar surcharge.")
                    for b in C_SURCHARGE]
        if fam == "fuel":
            return [(f"What fuel surcharge applies to Zone {z}?",
                     f"Zone {z} has a {C_FUEL[z]} percent fuel surcharge.") for z in C_FUEL]
    return []


def curriculum(dom_id: str, upto_iter: int) -> list[dict]:
    out: list[dict] = []
    for fam in DOMAINS[dom_id]["coverage"][upto_iter]:
        for q, a in _curric_facts(dom_id, fam):
            out += _amp(q, a)
    # dedupe by input
    seen, dedup = set(), []
    for e in out:
        if e["input"] not in seen:
            seen.add(e["input"])
            dedup.append(e)
    return dedup


# ---- practice: fresh instances with a DISTINCT phrasing (disjoint from held-out) ----
def practice_tasks(dom_id: str, iteration: int, n: int = 16) -> list[dict]:
    import random as _r
    rng = _r.Random(920000 + ord(dom_id) * 1000 + iteration)
    fams = DOMAINS[dom_id]["coverage"][iteration]
    tasks: list[dict] = []
    for k in range(n):
        fam = fams[k % len(fams)]
        tasks.append(_practice_one(dom_id, fam, rng))
    return tasks


def _num(prompt, expected):
    return {"prompt": prompt + NUM_FMT, "expected": float(expected), "kind": "num"}


def _lbl(prompt, expected, aliases=()):
    return {"prompt": prompt + " End with a line exactly: ANSWER: <label>.",
            "expected": expected, "kind": "label", "aliases": aliases}


def _practice_one(dom_id: str, fam: str, rng) -> dict:
    if dom_id == "A":
        if fam == "duration":
            v = rng.choice(list(A_DURATION)); return _num(f"How many minutes is a {v} appointment?", A_DURATION[v])
        if fam == "window":
            v = rng.choice(list(A_WINDOW)); return _num(f"Max days ahead to book a {v} visit?", A_WINDOW[v])
        if fam == "noshow":
            t = rng.choice(list(A_NOSHOW)); return _num(f"No-show fee for a {t} patient in dollars?", A_NOSHOW[t])
        if fam == "tiermap":
            p = rng.choice(list(A_TIERMAP)); return _lbl(f"Membership tier for the {p} plan (Gold, Silver, or Bronze)?",
                                                         A_TIERMAP[p], (f"tier {A_TIERMAP[p]}",))
        if fam == "grace":
            v = rng.choice(["standard", "Urgent"]); key = "urgent" if v == "Urgent" else "standard"
            return _num(f"Grace-period minutes for a {v} visit?", A_GRACE[key])
    if dom_id == "B":
        if fam == "warranty":
            c = rng.choice(list(B_WARRANTY)); return _num(f"Warranty months for a {c}?", B_WARRANTY[c])
        if fam == "returnwin":
            c = rng.choice(list(B_RETURN)); return _num(f"Return-window days for a {c}?", B_RETURN[c])
        if fam == "restock":
            c = rng.choice(list(B_RESTOCK)); return _num(f"Restocking fee percent for a {c}?", B_RESTOCK[c])
        if fam == "shippayer":
            c = rng.choice(list(B_SHIPPAYER)); return _lbl(f"Return shipping payer for a {c} (merchant or customer)?",
                                                          B_SHIPPAYER[c], (f"the {B_SHIPPAYER[c]}",))
        if fam == "extended":
            c = rng.choice(list(B_EXTENDED)); return _num(f"Extended-warranty percent for a {c}?", B_EXTENDED[c])
    if dom_id == "C":
        if fam == "zone":
            r = rng.choice(list(C_ZONE)); return _num(f"Shipping zone number for the {r} region?", C_ZONE[r])
        if fam == "basefee":
            z = rng.choice(list(C_BASEFEE)); return _num(f"Base fee dollars for Zone {z}?", C_BASEFEE[z])
        if fam == "bracket":
            kg = rng.choice([1, 3, 7, 12, 18, 26, 35]); b = c_bracket_of(kg)
            return _lbl(f"Weight bracket for a {kg} kg shipment (Light, Standard, Heavy, or Freight)?",
                        b, (f"{b} bracket",))
        if fam == "surcharge":
            b = rng.choice(list(C_SURCHARGE)); return _num(f"Surcharge dollars for a {b.capitalize()} bracket?", C_SURCHARGE[b])
        if fam == "fuel":
            z = rng.choice(list(C_FUEL)); return _num(f"Fuel surcharge percent for Zone {z}?", C_FUEL[z])
    raise ValueError(f"no practice for {dom_id}/{fam}")


# ---- inner gate tasks (keyword rubric; disjoint from frozen held-out) ----
def gate_tasks(dom_id: str) -> list[dict]:
    if dom_id == "A":
        g = [("What is the appointment duration for a Physical visit?", "30"),
             ("How many days ahead may a New Patient visit be booked?", "60"),
             ("No-show fee for a Gold tier patient?", "0"),
             ("Which tier is the Standard plan?", "silver"),
             ("Grace period minutes for a standard visit?", "15"),
             ("How long is a Follow-up appointment?", "20"),
             ("Which tier is the Premier plan?", "gold"),
             ("No-show fee for a Silver patient?", "25")]
    elif dom_id == "B":
        g = [("Warranty months for an Accessory?", "12"),
             ("Return window days for a Power Tool?", "30"),
             ("Restocking fee percent for a Power Tool?", "15"),
             ("Who pays return shipping for a Battery?", "merchant"),
             ("Extended-warranty percent for a Battery?", "12"),
             ("Warranty months for a Hand Tool?", "120"),
             ("Return window for a Refurbished item?", "7"),
             ("Restocking fee for an Accessory?", "0")]
    else:
        g = [("Shipping zone for the Metro region?", "1"),
             ("Base fee dollars for Zone 3?", "22"),
             ("Weight bracket for a 1 kg shipment?", "light"),
             ("Surcharge for a Freight bracket?", "40"),
             ("Fuel surcharge percent for Zone 1?", "4"),
             ("Shipping zone for the Regional region?", "2"),
             ("Base fee for Zone 5?", "60"),
             ("Surcharge for a Light bracket?", "0")]
    return [{"prompt": q, "reference": a, "keywords": [a]} for q, a in g]


def score_task(task: dict, text: str) -> dict:
    if task["kind"] == "num":
        return score_number(task["expected"], text)
    return score_label(task["expected"], text, task.get("aliases", ()))


def frontier_prompt(dom_id: str, task: dict, arm: str) -> str:
    if arm == "paste":
        return (task["prompt"] + "\n\n" + DOMAINS[dom_id]["name"].upper()
                + " PRIVATE POLICY (use ONLY this):\n" + full_policy(dom_id))
    return task["prompt"]


# ════════════════════════════════════════════════ checkpoint helpers
def load_state() -> dict:
    return json.loads(STATE_PATH.read_text()) if STATE_PATH.exists() else {}


def save_state(st: dict) -> None:
    STATE_PATH.write_text(json.dumps(st, indent=1))


def transcript(rec: dict) -> None:
    with TRANSCRIPTS.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


# ════════════════════════════════════════════════ FRONTIER phase
def run_frontier() -> None:
    st = load_state()
    fr = st.setdefault("frontier", {})
    # arm OUTER: finish every domain's paste (the fixed frontier LINE we need) before the
    # slow nodef moat arm, so a long nodef deliberation never blocks a line we depend on.
    for arm in ("paste", "nodef"):
        for dom_id in DOMAINS:
            tasks = DOMAINS[dom_id]["heldout"]
            drec = fr.setdefault(dom_id, {})
            rows = drec.setdefault(arm, {})
            mt = 12000 if arm == "nodef" else 4000
            for t in tasks:
                if t["id"] in rows:
                    continue
                prompt = frontier_prompt(dom_id, t, arm)
                try:
                    r = or_call(FRONTIER_MODEL, prompt, max_tokens=mt)
                    text, cost, lat = r["text"], r["usage"].get("cost", 0), r["latency_s"]
                except Exception as exc:  # noqa: BLE001
                    text, cost, lat = f"[FRONTIER_NO_ANSWER: {exc}]", 0, None
                s = score_task(t, text)
                rows[t["id"]] = {"score": s["score"], "parsed": s["parsed"],
                                 "expected": s["expected"], "cost": cost, "latency_s": lat}
                transcript({"phase": "frontier", "domain": dom_id, "arm": arm, "task": t["id"],
                            "side": "frontier", "prompt": prompt, "text": text,
                            "score": s["score"], "expected": s["expected"]})
                print(f"FRONTIER {dom_id}/{arm} {t['id']:16s} score={s['score']} "
                      f"parsed={s['parsed']} exp={s['expected']} ({lat}s)", flush=True)
                save_state(st)
            rows["_mean"] = round(sum(v["score"] for k, v in rows.items() if k != "_mean")
                                  / len(tasks), 3)
            print(f"FRONTIER {dom_id}/{arm} MEAN={rows['_mean']}", flush=True)
            save_state(st)
    print("frontier phase done", flush=True)


# ════════════════════════════════════════════════ FACTORY phase (per domain)
def build_engine(dom_id: str):
    from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                      ModelConfig, Settings)
    ddir = OUT / f"domain{dom_id}"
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


def measure_heldout(engine, pack: int, dom_id: str, iteration: int) -> dict:
    tasks = DOMAINS[dom_id]["heldout"]
    ws_scores, wo_scores, per = [], [], {}
    for t in tasks:
        r = engine.ask(t["prompt"], domain_pack_id=pack)
        ws = score_task(t, r.get("answer") or "")
        wo_text = engine.llm.generate(f"QUESTION: {t['prompt']}")
        wo = score_task(t, wo_text)
        ws_scores.append(ws["score"]); wo_scores.append(wo["score"])
        per[t["id"]] = {"ws": ws["score"], "wo": wo["score"], "route": r.get("route"),
                        "ws_parsed": ws["parsed"], "expected": t["expected"]}
        transcript({"phase": "factory_heldout", "domain": dom_id, "iteration": iteration,
                    "task": t["id"], "side": "factory_ws", "prompt": t["prompt"],
                    "text": r.get("answer") or "", "route": r.get("route"),
                    "score": ws["score"], "expected": t["expected"]})
        transcript({"phase": "factory_heldout", "domain": dom_id, "iteration": iteration,
                    "task": t["id"], "side": "factory_wo", "prompt": t["prompt"],
                    "text": wo_text, "score": wo["score"], "expected": t["expected"]})
    return {"ws_mean": round(sum(ws_scores) / len(tasks), 3),
            "wo_mean": round(sum(wo_scores) / len(tasks), 3), "per_task": per}


def seed_gate_tasks(engine, pack: int, dom_id: str) -> None:
    if engine.db.conn.execute("SELECT COUNT(*) c FROM gdpval_task WHERE domain_pack_id=?",
                              (pack,)).fetchone()["c"] > 0:
        return
    for g in gate_tasks(dom_id):
        engine.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
            "VALUES (?,?,?,?)", (pack, g["prompt"], g["reference"],
                                 json.dumps({"keywords": g["keywords"], "author": "v292_gate"})))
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


def run_factory_domain(dom_id: str) -> None:
    st = load_state()
    fac = st.setdefault("factory", {}).setdefault(dom_id, {})
    engine, ddir = build_engine(dom_id)
    pack_reg = fac.get("pack")
    if pack_reg is None:
        pack = engine.db.create_domain_pack(f"v292-domain{dom_id}", "operations analyst")
        fac["pack"] = pack
        save_state(st)
    else:
        pack = pack_reg
    seed_gate_tasks(engine, pack, dom_id)

    heldout_prompts = {t["prompt"] for t in DOMAINS[dom_id]["heldout"]}
    disj_path = ddir / "disjointness.json"

    if "iter0" not in fac:
        state = adapter_table_state(engine)
        assert state["clean_base_guaranteed"], f"NOT clean base at iter0: {state}"
        m = measure_heldout(engine, pack, dom_id, 0)
        fac["iter0"] = {"adapter_state": state, **m}
        print(f"FACTORY {dom_id} iter0 (BASE) ws={m['ws_mean']} wo={m['wo_mean']} "
              f"active_adapter={state['active_adapter']}", flush=True)
        save_state(st)

    all_staged_inputs: list[str] = list(fac.get("staged_inputs", []))
    for it in range(1, N_ITERS + 1):
        ikey = f"iter{it}"
        if ikey in fac:
            continue
        ingest_docs(engine, pack, teaching_docs(dom_id, it))
        # PRACTICE with verified feedback + HARVEST correct trajectories
        harvested, practice_log = [], []
        practice = practice_tasks(dom_id, it)
        for pt in practice:
            r = engine.ask(pt["prompt"], domain_pack_id=pack)
            ans = r.get("answer") or ""
            ok = score_task(pt, ans)["score"] == 1.0
            practice_log.append({"prompt": pt["prompt"], "route": r.get("route"), "correct": ok})
            transcript({"phase": "practice", "domain": dom_id, "iteration": it,
                        "side": "factory", "prompt": pt["prompt"], "text": ans,
                        "route": r.get("route"), "correct": ok, "expected": pt["expected"]})
            if ok:
                q = pt["prompt"].split(" End with")[0].split(" ANSWER:")[0].strip()
                harvested.append({"input": q, "ideal_output": ans.strip()})
        curric = curriculum(dom_id, it)
        stage_examples(engine, pack, curric, "v292_curriculum")
        stage_examples(engine, pack, harvested, "v292_harvest")
        for e in curric + harvested:
            all_staged_inputs.append(e["input"])
        fac["staged_inputs"] = all_staged_inputs
        leak = [i for i in all_staged_inputs if i in heldout_prompts]
        assert not leak, f"HELD-OUT LEAK into training: {leak[:3]}"
        disj_path.write_text(json.dumps({
            "heldout_prompts": sorted(heldout_prompts),
            "n_staged_inputs": len(all_staged_inputs),
            "heldout_in_staged": leak}, indent=1))
        # F42: wire the route-quality guard with THIS iteration's practice tasks as
        # the route probe set (mechanically scored, disjoint from held-out). The
        # default pack-scoped route_answer_fn respects the currently-active adapter.
        engine.controller.route_probes = practice
        gate = engine.controller.train_and_gate(pack)
        engine.controller.route_probes = None
        m = measure_heldout(engine, pack, dom_id, it)
        rg = gate.get("route_guard")
        fac[ikey] = {"harvested": len(harvested),
                     "harvest_rate": round(len(harvested) / max(1, len(practice_log)), 3),
                     "curriculum_staged": len(curric), "gate_status": gate.get("status"),
                     "gate_weightsonly_passed": gate.get("score_gates", {}).get("weightsonly", {}).get("passed"),
                     "gate_wholesystem_passed": gate.get("score_gates", {}).get("wholesystem", {}).get("passed"),
                     "route_guard_regressions": len(rg["lane_regressions"]) if rg else None,
                     "route_guard_fired": bool(rg and rg["lane_regressions"]),
                     "active_adapter_after": engine.llm.active_adapter, **m}
        print(f"FACTORY {dom_id} {ikey} ws={m['ws_mean']} wo={m['wo_mean']} "
              f"gate={gate.get('status')} guard_reg={fac[ikey]['route_guard_regressions']} "
              f"harvested={len(harvested)}/{len(practice_log)} active={engine.llm.active_adapter}", flush=True)
        save_state(st)
    print(f"factory domain {dom_id} done", flush=True)


# ════════════════════════════════════════════════ RESULTS + curves
def build_results() -> None:
    st = load_state()
    out = {"frontier_model": FRONTIER_MODEL, "factory_model": MODEL_NAME, "n_iters": N_ITERS,
           "domains": {}}
    for dom_id in DOMAINS:
        fr = st.get("frontier", {}).get(dom_id, {})
        fac = st.get("factory", {}).get(dom_id, {})
        curve = [fac.get(f"iter{i}", {}).get("ws_mean") for i in range(0, N_ITERS + 1)]
        wo_curve = [fac.get(f"iter{i}", {}).get("wo_mean") for i in range(0, N_ITERS + 1)]
        line = fr.get("paste", {}).get("_mean")
        base, final = curve[0], curve[-1]
        gap0 = None if (line is None or base is None) else round(line - base, 3)
        gapN = None if (line is None or final is None) else round(line - final, 3)
        gap_closed = None
        if gap0 not in (None, 0) and gapN is not None:
            gap_closed = round((gap0 - gapN) / gap0 * 100, 1) if gap0 != 0 else None
        cross = next((i for i, v in enumerate(curve)
                      if v is not None and line is not None and v >= line), None)
        out["domains"][dom_id] = {
            "name": DOMAINS[dom_id]["name"],
            "frontier_line_paste": line,
            "frontier_nodef": fr.get("nodef", {}).get("_mean"),
            "factory_curve_wholesystem": curve,
            "factory_curve_weightsonly": wo_curve,
            "gap_at_base": gap0, "gap_at_final": gapN, "gap_closed_pct": gap_closed,
            "iterations_to_cross": cross,
            "iter_details": {f"iter{i}": {k: fac.get(f"iter{i}", {}).get(k)
                             for k in ("gate_status", "gate_weightsonly_passed",
                                       "route_guard_regressions", "route_guard_fired",
                                       "harvested", "harvest_rate")}
                             for i in range(1, N_ITERS + 1)}}
    (OUT / "results.json").write_text(json.dumps(out, indent=1))
    # curve tables
    lines = ["# v292 convergence replication — 3 new rule domains vs fixed frontier lines\n"]
    for dom_id in DOMAINS:
        d = out["domains"][dom_id]
        lines.append(f"## Domain {dom_id}: {d['name']}\n")
        lines.append(f"Frontier line (policy pasted): **{d['frontier_line_paste']}**  ·  "
                     f"frontier no-def: **{d['frontier_nodef']}**\n")
        lines.append("| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |")
        lines.append("|---|---|---|---|---|---|---|")
        c = d["factory_curve_wholesystem"]
        lines.append("| whole-system | " + " | ".join(str(x) for x in c) + f" | {d['frontier_line_paste']} |")
        w = d["factory_curve_weightsonly"]
        lines.append("| weights-only | " + " | ".join(str(x) for x in w) + " | — |")
        lines.append(f"\ngap@base={d['gap_at_base']}  gap@final={d['gap_at_final']}  "
                     f"gap-closed={d['gap_closed_pct']}%  iterations-to-cross={d['iterations_to_cross']}\n")
        lines.append("```")
        fl = d["frontier_line_paste"]
        for i, v in enumerate(c):
            if v is None:
                continue
            bar = "#" * int(round(v * 40))
            flag = "  <-- crosses frontier" if (fl is not None and v >= fl) else ""
            lines.append(f"iter{i} |{bar:<40}| {v}{flag}")
        if fl is not None:
            lines.append(f"FRONT |{'=' * int(round(fl * 40)):<40}| {fl}")
        lines.append("```\n")
    (OUT / "curves.md").write_text("\n".join(lines))
    print(json.dumps(out, indent=1), flush=True)
    print("results + curves written", flush=True)


# ════════════════════════════════════════════════ ADVERSARIAL AUDIT
def run_audit() -> None:
    st = load_state()
    findings = []
    id2task = {}
    for dom_id in DOMAINS:
        for t in DOMAINS[dom_id]["heldout"]:
            id2task[(dom_id, t["id"])] = t

    # (1) independent score re-derivation from raw transcript text
    recomputed = {"frontier": 0, "factory_ws": 0, "factory_wo": 0}
    discrepancies = []
    with TRANSCRIPTS.open() as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("phase") not in ("frontier", "factory_heldout"):
                continue
            t = id2task.get((rec["domain"], rec["task"]))
            if not t:
                continue
            s = score_task(t, rec["text"])["score"]
            key = "frontier" if rec["phase"] == "frontier" else rec["side"]
            recomputed[key] = recomputed.get(key, 0) + 1
            if abs(s - rec["score"]) > 1e-9:
                discrepancies.append({"domain": rec["domain"], "task": rec["task"],
                                      "side": rec["side"], "recorded": rec["score"], "recomputed": s})
    findings.append({"check": "independent_score_rederivation", "n_rescored": recomputed,
                     "discrepancies": len(discrepancies), "detail": discrepancies[:10],
                     "verdict": "CONFIRMED" if not discrepancies else "DISCREPANCY"})

    # (2) MANUAL spot-ledger of the LABEL tasks specifically (the F41 class): raw text
    # head + recomputed score, at iter4, for every held-out label task across domains.
    label_ledger = []
    label_ids = {(d, t["id"]) for d in DOMAINS for t in DOMAINS[d]["heldout"] if t["kind"] == "label"}
    seen = set()
    with TRANSCRIPTS.open() as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("phase") != "factory_heldout" or rec.get("side") != "factory_ws":
                continue
            k = (rec["domain"], rec["task"])
            if k in label_ids and k not in seen and rec.get("iteration") == N_ITERS:
                seen.add(k)
                t = id2task[k]
                sc = score_task(t, rec["text"])
                label_ledger.append({"domain": rec["domain"], "task": rec["task"],
                                     "expected": t["expected"], "parsed": sc["parsed"],
                                     "route": rec.get("route"), "text_head": (rec["text"] or "")[:140],
                                     "recomputed_score": sc["score"]})
    findings.append({"check": "manual_label_spot_ledger_F41_class", "n_labels": len(label_ledger),
                     "verdict": "CONFIRMED" if len(label_ledger) == len(label_ids) else "INCOMPLETE"})

    # (3) held-out disjoint from all training/curriculum (per-domain disjointness files)
    leaks = {}
    for dom_id in DOMAINS:
        f = OUT / f"domain{dom_id}" / "disjointness.json"
        if f.exists():
            leaks[dom_id] = json.loads(f.read_text()).get("heldout_in_staged", [])
    findings.append({"check": "heldout_disjoint_from_training", "leaks": leaks,
                     "verdict": "CONFIRMED" if all(not v for v in leaks.values()) else "LEAK"})

    # (4) practice seeds disjoint from held-out instances
    seed_disj = {}
    for dom_id in DOMAINS:
        hp = {t["prompt"] for t in DOMAINS[dom_id]["heldout"]}
        pp = set()
        for it in range(1, N_ITERS + 1):
            pp |= {p["prompt"] for p in practice_tasks(dom_id, it)}
        seed_disj[dom_id] = len(hp & pp)
    findings.append({"check": "practice_heldout_seed_disjoint", "overlap_counts": seed_disj,
                     "verdict": "CONFIRMED" if all(v == 0 for v in seed_disj.values()) else "OVERLAP"})

    # (5) clean base at iter0 per domain (v284 no-adapter-bleed guard)
    clean = {}
    for dom_id in DOMAINS:
        s = st.get("factory", {}).get(dom_id, {}).get("iter0", {}).get("adapter_state", {})
        clean[dom_id] = s.get("clean_base_guaranteed")
    findings.append({"check": "clean_base_at_iter0", "per_domain": clean,
                     "verdict": "CONFIRMED" if all(clean.values()) else "BROKEN"})

    # (6) no adapter bleed: the active_adapter recorded after each iter belongs to that
    # domain's own registry dir (never another domain's path)
    bleed = {}
    for dom_id in DOMAINS:
        fac = st.get("factory", {}).get(dom_id, {})
        bad = []
        for it in range(1, N_ITERS + 1):
            a = fac.get(f"iter{it}", {}).get("active_adapter_after")
            if a and f"domain{dom_id}" not in a:
                bad.append({"iter": it, "adapter": a})
        bleed[dom_id] = bad
    findings.append({"check": "no_adapter_bleed_cross_domain", "cross_domain_adapters": bleed,
                     "verdict": "CONFIRMED" if all(not v for v in bleed.values()) else "BLEED"})

    audit = {"findings": findings, "manual_label_ledger": label_ledger,
             "worst_finding": next((f["check"] for f in findings if f["verdict"] != "CONFIRMED"),
                                   "none — all CONFIRMED")}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=1))
    print(json.dumps(audit, indent=1), flush=True)
    print("audit written", flush=True)


# ════════════════════════════════════════════════ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="all",
                    choices=["all", "frontier", "factory", "results", "audit"])
    ap.add_argument("--domain", type=str, default=None, choices=["A", "B", "C"])
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.phase in ("all", "frontier"):
        run_frontier()
    if args.phase in ("all", "factory"):
        for d in ([args.domain] if args.domain else ("A", "B", "C")):
            run_factory_domain(d)
    if args.phase in ("all", "results"):
        build_results()
    if args.phase in ("all", "audit"):
        run_audit()


if __name__ == "__main__":
    main()
