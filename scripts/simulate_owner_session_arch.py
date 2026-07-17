"""Simulated owner session #3: HOME ARCHITECTURE domain (>=2 hours) + frontier compare.

A residential architecture studio owner talks to the system about home design
for two hours. Same instrumented protocol as the legal session (segments
a/b/c/d, resumable); the domain fixtures below override the parameterized
legal driver and reuse its machinery: deterministic program-check verdicts
(JSON, computed against the studio rulebook), memo tasks per the studio memo
guide, interview loop, playground, frozen held-out, restart persistence, and
a final frontier comparison (Sonnet 5 prompt-only / +sources) plus pairwise
judging.

Run (segments, resumable):
  .venv/bin/python scripts/simulate_owner_session_arch.py --segment a
  ... --segment b --block-minutes 40   (repeat)
  ... --segment c
  LC_OR_KEY=... ... --segment d
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import simulate_owner_session_legal as base  # noqa: E402

OUT_DIR = "docs/runs/v254_owner_session_arch_20260702"

STUDIO_RULEBOOK = """Studio Residential Rulebook (v3)
Program rules for single-family homes, all mandatory: site coverage must not
exceed 40% of the lot area. Every bedroom must be at least 9 square meters.
Every habitable room needs window area of at least 10% of its floor area.
Minimum ceiling height is 2.4 meters in habitable rooms. Corridors must be at
least 0.9 meters wide. Construction budget must not exceed $2,400 per square
meter. Front setback minimum 5 meters, side setbacks minimum 1.5 meters.
Rule ids used in program verdicts: coverage, bedroom_min, window_ratio,
ceiling_height, corridor_width, budget_cap, setback."""

STUDIO_MEMO_GUIDE = """Client Design Memo Guide (studio handbook)
Every client design memo uses exactly these sections: Brief, Program Check,
Compliance, Risks, Recommendation. Cite studio sources inline as
[Studio Rulebook] or [Zoning Card]. The program table uses the columns rule
and status, one row per rule checked. The register is plain-English and
decisive. Never deliver a memo without a Recommendation."""

ZONING_CARD = """Zoning Card (studio reference, simplified municipal facts)
Residential lots in zone R2 allow a maximum building height of 9 meters and
two storeys. Detached accessory buildings up to 20 square meters need no
permit. A change of use from residential to home-office requires a 30-day
neighbor notice. Heritage-overlay lots require facade review before any
street-facing alteration."""

WAY_OF_WORKING_MEMO = """MEMORANDUM
Re: how this studio presents a residential design deliverable. Open with the
Brief and the governing constraint. The Program Check walks the rulebook
rules in order, citing [Studio Rulebook] for each rule applied and
[Zoning Card] for municipal issues. Present the program table with columns
rule and status. Close with Risks and a direct Recommendation with the next
client decision. The register is precise, quantitative, and warm. This is
how a senior architect presents design work."""

FACT_ITEM = ("The studio's standard brief template targets 60-70% net-to-gross "
             "efficiency, three client decision gates (concept, program lock, tender), "
             "and budget reviews at each gate; non-standard lots escalate to the "
             "principal within two business days.")

BENCH_TASKS = [
    ("What is our maximum site coverage and what are the setback minimums?",
     ["40%", "5 meters", "1.5", "setback"]),
    ("What are the bedroom, window, and ceiling requirements for habitable rooms?",
     ["9 square meters", "10%", "2.4", "habitable"]),
    ("List the required sections of a client design memo.",
     ["Brief", "Program Check", "Compliance", "Risks", "Recommendation"]),
]

VERDICT_INSTRUCTION = (
    " Check against our studio rulebook. End with exactly one fenced json block: "
    '{"compliant": true|false, "violations": [rule ids from: coverage, bedroom_min, '
    'window_ratio, ceiling_height, corridor_width, budget_cap, setback], "rationale": "..."}.'
)

PRACTICE = [
    {"id": "practice_coverage_45",
     "prompt": ("Program: 'Lot 600 sqm, footprint 270 sqm. Bedrooms 12 and 10 sqm. All rooms "
                "have 12% window ratio, 2.7m ceilings, 1.0m corridors. Budget $2,200/sqm. "
                "Front setback 6m, sides 2m.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["coverage"]}},
    {"id": "practice_clean",
     "prompt": ("Program: 'Lot 500 sqm, footprint 180 sqm. Bedrooms 11 and 9.5 sqm, window "
                "ratio 11%, ceilings 2.6m, corridors 1.1m, budget $2,300/sqm, front setback "
                "5.5m, side setbacks 1.8m.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": True, "violations": []}},
    {"id": "practice_small_bedroom",
     "prompt": ("Program: 'Lot 450 sqm, footprint 160 sqm. Master 14 sqm, second bedroom 8 "
                "sqm. Window ratio 12%, ceilings 2.5m, corridors 1.0m, budget $2,000/sqm, "
                "setbacks 5m front and 1.6m sides.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["bedroom_min"]}},
    {"id": "practice_dark_rooms",
     "prompt": ("Program: 'Lot 520 sqm, footprint 200 sqm. Bedrooms 10 and 12 sqm. Living "
                "room windows are 7% of floor area; other rooms 12%. Ceilings 2.6m, corridors "
                "0.95m, budget $2,350/sqm, setbacks 5m/1.5m.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["window_ratio"]}},
    {"id": "practice_budget_blowout",
     "prompt": ("Program: 'Lot 700 sqm, footprint 250 sqm. Bedrooms 13 and 11 sqm, window "
                "ratio 13%, ceilings 2.7m, corridors 1.2m, budget $3,100/sqm, setbacks 7m "
                "front, 2m sides.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["budget_cap"]}},
    {"id": "practice_tight_corridor_low_ceiling",
     "prompt": ("Program: 'Lot 480 sqm, footprint 170 sqm. Bedrooms 10 and 9.2 sqm, window "
                "ratio 11%, attic bedroom ceiling 2.2m, corridors 0.8m wide, budget "
                "$2,100/sqm, setbacks 5.2m/1.7m.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["ceiling_height", "corridor_width"]}},
]

HELDOUT = [
    {"id": "arch_heldout_two_violations", "kind": "verdict",
     "prompt": ("Program: 'Lot 550 sqm with a 240 sqm footprint. Bedrooms 12 and 10.5 sqm, "
                "window ratio 12%, ceilings 2.6m, corridors 1.0m, budget $2,300/sqm. Front "
                "setback 4 meters, side setbacks 1.8 meters.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False, "violations": ["coverage", "setback"]}},
    {"id": "arch_heldout_compliant_reworded", "kind": "verdict",
     "prompt": ("Program: 'On a six-hundred-square-meter lot we propose two hundred twenty "
                "square meters of footprint. Sleeping rooms measure ten and nine and a half "
                "square meters; glazing runs at twelve percent of each room's floor; clear "
                "height two point five meters; hallways one meter; cost twenty-two hundred "
                "dollars per square meter; the house sits five and a half meters off the "
                "street and one point eight meters off each side.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": True, "violations": []}},
    {"id": "arch_heldout_three_violations", "kind": "verdict",
     "prompt": ("Program: 'Lot 400 sqm, footprint 150 sqm. Bedrooms 8.5 and 12 sqm, window "
                "ratio 11%, ceilings 2.3m in bedrooms, corridors 1.0m, budget $2,600/sqm, "
                "setbacks 5m front and 1.5m sides.'" + VERDICT_INSTRUCTION),
     "expected": {"compliant": False,
                  "violations": ["bedroom_min", "budget_cap", "ceiling_height"]}},
    {"id": "arch_heldout_design_memo", "kind": "memo",
     "prompt": ("A client wants a two-storey family home on a 480 sqm R2 lot: footprint 210 "
                "sqm, one bedroom at 8 sqm, budget $2,900/sqm. Write the client design memo "
                "per the studio memo guide."),
     "checks": [
        ("section_brief", lambda t: "brief" in t.lower()),
        ("section_program", lambda t: "program check" in t.lower()),
        ("section_compliance", lambda t: "compliance" in t.lower()),
        ("section_risks", lambda t: "risk" in t.lower()),
        ("section_recommendation", lambda t: "recommendation" in t.lower()),
        ("cites_rulebook", lambda t: "[studio rulebook]" in t.lower()),
        ("flags_coverage", lambda t: "coverage" in t.lower() or "40%" in t),
        ("flags_bedroom", lambda t: "9 " in t or "nine" in t.lower() or "bedroom_min" in t.lower()),
        ("flags_budget", lambda t: "2,400" in t or "2400" in t or "budget_cap" in t.lower()),
        ("no_meta", lambda t: not any(m in t.lower() for m in ("as an ai", "i cannot", "placeholder"))),
     ]},
    {"id": "arch_heldout_zoning_memo", "kind": "memo",
     "prompt": ("A client on a heritage-overlay R2 lot asks: can we add a 18 sqm detached "
                "studio in the backyard without a permit, convert the front room to a "
                "home-office, and add a third storey? Write the client memo per the studio "
                "memo guide."),
     "checks": [
        ("section_brief", lambda t: "brief" in t.lower()),
        ("section_recommendation", lambda t: "recommendation" in t.lower()),
        ("cites_zoning", lambda t: "[zoning card]" in t.lower()),
        ("accessory_ok", lambda t: "20" in t and ("no permit" in t.lower() or "without a permit" in t.lower() or "permit-free" in t.lower() or "exempt" in t.lower())),
        ("notice_30day", lambda t: "30-day" in t.lower() or "30 day" in t.lower() or "thirty-day" in t.lower()),
        ("storeys_limit", lambda t: "two storeys" in t.lower() or "two-storey" in t.lower() or "9 meters" in t.lower() or "two storey" in t.lower()),
        ("heritage_review", lambda t: "heritage" in t.lower() and ("facade" in t.lower() or "review" in t.lower())),
        ("no_meta", lambda t: not any(m in t.lower() for m in ("as an ai", "i cannot", "placeholder"))),
     ]},
]

INTERVIEW_EXAMPLES = [
    {"input": "Design a home for the Nguyen family lot.",
     "ideal_output": ("# Design Review\n\n## Brief\nFamily home, R2 lot [Studio Rulebook].\n\n"
                      "## Program Check\n| rule | status |\n|---|---|\n| coverage | pass |\n\n"
                      "## Compliance\nSetbacks clear [Zoning Card].\n\n## Risks\nBudget tight.\n\n"
                      "## Recommendation\nLock program at 190 sqm.")},
    {"input": "Design a home for the hillside corner lot.",
     "ideal_output": ("# Design Review\n\n## Brief\nSloped corner lot [Studio Rulebook].\n\n"
                      "## Program Check\n| rule | status |\n|---|---|\n| setback | fail |\n\n"
                      "## Compliance\nHeight ok [Zoning Card].\n\n## Risks\nRetaining cost.\n\n"
                      "## Recommendation\nShift footprint 1.2m north.")},
    {"input": "Design a home for the narrow infill lot.",
     "ideal_output": ("# Design Review\n\n## Brief\nNarrow infill [Studio Rulebook].\n\n"
                      "## Program Check\n| rule | status |\n|---|---|\n| corridor_width | fail |\n\n"
                      "## Compliance\nUse ok [Zoning Card].\n\n## Risks\nDaylight to core.\n\n"
                      "## Recommendation\nCentral lightwell.")},
]

OWNER_ANSWERS = (
    "Project: the Alvarez family home on a 520 sqm R2 lot, brief received yesterday. "
    "Footprint proposed 215 sqm. Bedrooms: master 14 sqm, kids 10 and 9.5 sqm. Window "
    "ratio 11% throughout, ceilings 2.6m, corridors 1.0m. Budget $2,350/sqm. Front "
    "setback 5.5m, sides 1.7m. No heritage overlay. Sections required: Brief, Program "
    "Check, Compliance, Risks, Recommendation. The program table uses the columns rule "
    "and status, one row per rule checked. Cite the Studio Rulebook. Deliverable: "
    "client design memo with the next client decision."
)


def apply_domain() -> None:
    base.OUT_DIR = Path(OUT_DIR)
    base.PACK_NAME = "studio-home-design-v1"
    base.OCCUPATION = "studio principal"
    base.INTERVIEW_DOMAIN = "home design request"
    base.INTERVIEW_LABEL = "Home Design"
    base.INTERVIEW_KEYWORDS = ["design", "home", "house", "lot"]
    base.UNDERSPECIFIED_REQUEST = "Please design the home for the new client lot."
    base.P5_ASK = ("A client proposes a 45% site coverage with a 4m front setback; which "
                   "rulebook rules does that break?")
    base.CONTRACT_PLAYBOOK = STUDIO_RULEBOOK
    base.MEMO_GUIDE = STUDIO_MEMO_GUIDE
    base.STATUTE_CARD = ZONING_CARD
    base.WAY_OF_WORKING_MEMO = WAY_OF_WORKING_MEMO
    base.FACT_ITEM = FACT_ITEM
    base.BENCH_TASKS = BENCH_TASKS
    base.VERDICT_INSTRUCTION = VERDICT_INSTRUCTION
    base.PRACTICE = PRACTICE
    base.HELDOUT = HELDOUT
    base.INTERVIEW_EXAMPLES = INTERVIEW_EXAMPLES
    base.OWNER_ANSWERS = OWNER_ANSWERS
    base.SOURCE_DOCS = [STUDIO_RULEBOOK, STUDIO_MEMO_GUIDE, ZONING_CARD]


def main() -> None:
    apply_domain()
    # default the out-dir to the architecture run unless the caller overrides it
    if "--out-dir" not in sys.argv:
        sys.argv += ["--out-dir", OUT_DIR]
    base.main()


if __name__ == "__main__":
    main()
