"""v310: flywheel time-lapse — months of usage compressed into machine-hours.

The F53/F54 flywheel's untested half is the FULL TURN: experience accumulates
-> threshold -> gated train -> frozen-exam trajectory. Real usage would take
months to supply the volume; a synthetic user (seeded template x facts task
generator, the v282/v309 technique) removes the time variable while keeping
the mechanism real: every stored example is harvested by the actual F53/F54
code path, noise included.

Registered honesty bound: this validates the PIPELINE and the harvested-data
quality, not the human request distribution (real users are messier and less
self-specified). Stated in the REPORT regardless of outcome.

Protocol per simulated day: ~8 direct asks (answer_production; F53 harvests)
+ night_shift(rounds=6). On threshold, controller.train_and_gate runs — NOTE
the disclosed limitation of the first run: the product gate scores on
gdpval_task, i.e., THE EXAM ITSELF (gate = exam; the "protected trajectory"
is therefore the gate functioning, not an independent held-out — a probe
slice disjoint from the exam is the required upgrade before any deploy-side
claim). Exam: 20 tasks authored and LOCKED before any practice. Exam prompts
are explicitly excluded from the practice stream (the template space is
small; the first run drew 5 exam prompts as asks — none harvested, corpus
verified clean in the DB).

  .venv/bin/python scripts/flywheel_timelapse_v310.py --days 30
  (resumable: per-day checkpoint in state.json)
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

OUT = ROOT / "docs/runs/v310_flywheel_timelapse_20260709"
STATE = OUT / "state.json"
# ops knob, not a scientific variable (the science is whether experience-class
# data passes the gate). Started at 40; lowered to 16 at day 10 when measured
# yield (~0.7/day at this task distribution — 5-6/6 night rounds first-try
# pass) showed 40 would never fire within the run.
TRAIN_TRIGGER = 16
ASKS_PER_DAY = 8
NIGHT_ROUNDS = 6

TOPICS = ["a vendor NDA", "a SaaS subscription contract", "an office lease",
          "a consulting agreement", "an employment offer", "a data-processing addendum"]
CLAUSES = ["a {n}-year term", "auto-renewal with {n}-day notice",
           "liability capped at {n}x fees", "a {n}% late-payment penalty",
           "termination for convenience with {n} days notice",
           "an exclusivity commitment of {n} months"]
# plain strings (never .format()ed) — the first run shipped doubled braces
# ('{{"verdict"...}}') to every prompt; internally consistent across exam,
# baseline and practice, so relative comparisons held, but fixed and disclosed
SHAPES = [
    'Return JSON like {"verdict": "...", "issues": ["..."]}.',
    'Return JSON like {"summary": "...", "risks": ["..."]}.',
    'Return JSON like {"rating": "...", "recommendation": "..."}.',
]


def gen_request(rng: random.Random) -> str:
    topic = rng.choice(TOPICS)
    clause = rng.choice(CLAUSES).format(n=rng.choice([2, 3, 5, 7, 10, 15, 30, 60, 90]))
    shape = rng.choice(SHAPES)
    return f"Review {topic} containing {clause}. {shape}"


def build_engine():
    from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                      ModelConfig, Settings)
    from learning_core.engine import Engine
    s = Settings(db_path=str(OUT / "timelapse.db"),
                 model=ModelConfig(runtime="transformers",
                                   name="google/gemma-4-E4B-it", device="auto",
                                   temperature=0.0, max_new_tokens=512),
                 embedding=EmbeddingConfig(runtime="stub", dim=8),
                 grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(OUT / "adapters")))
    return Engine(s)


def author_frozen_exam(eng, pack: int, rng: random.Random, n: int = 20) -> None:
    """Locked BEFORE any practice. Rubric: the deliverable must be fenced json
    with the requested keys and echo the clause's number — checkable by the
    stub Judge's keyword scoring."""
    for _ in range(n):
        req = gen_request(rng)
        keys = [k.strip('"') for k in
                __import__("re").findall(r'"(\w+)"\s*:', req)]
        num = __import__("re").search(r"(\d+)", req).group(1)
        rubric = {"keywords": ["```json"] + keys + [num]}
        eng.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, "
            "rubric_json, locked) VALUES (?,?,?,?,1)",
            (pack, req, "", json.dumps(rubric)))
    eng.db.conn.commit()


def exam_score(eng, pack: int) -> float:
    return eng.controller.grader.score(
        eng.db, pack, eng.controller._weights_only_answer)["score"]


def n_experience(eng, pack: int) -> int:
    return eng.db.conn.execute(
        "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=? "
        "AND approved_by IN ('experience','experience_teacher')", (pack,)).fetchone()["c"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    state = json.loads(STATE.read_text()) if STATE.exists() else {
        "days": [], "gates": [], "last_trained_at": 0}

    eng = build_engine()
    from learning_core.learning.tools import log_episode
    pack_row = eng.db.conn.execute(
        "SELECT id FROM domain_pack WHERE name='timelapse'").fetchone()
    if pack_row:
        pack = pack_row["id"]
    else:
        pack = eng.db.create_domain_pack("timelapse")
        author_frozen_exam(eng, pack, random.Random(310))       # BEFORE practice
        base = exam_score(eng, pack)
        state["exam_base"] = base
        STATE.write_text(json.dumps(state, indent=1))
        print(f"[v310] frozen exam authored; base score {base}", flush=True)

    # adversarial-review fix: exam and practice draw from the SAME 972-combo
    # template space with different seeds — verbatim collisions are expected
    # (~5 in 240 asks; the first run drew 5, none harvested, verified clean in
    # the DB). Exclude locked exam prompts from practice explicitly.
    exam_prompts = {r["prompt"] for r in eng.db.conn.execute(
        "SELECT prompt FROM gdpval_task WHERE domain_pack_id=?", (pack,))}

    day0 = len(state["days"])
    for day in range(day0, args.days):
        rng = random.Random(310000 + day)       # practice stream, separate seed
        t0 = time.time()
        day_stats = {"day": day, "asks": 0, "ask_harvested": 0}
        for _ in range(ASKS_PER_DAY):
            req = gen_request(rng)
            while req in exam_prompts:
                req = gen_request(rng)
            log_episode(eng.db, task="answer_production", user_request=req)
            res = eng.answer_production(req, domain_pack_id=pack)
            day_stats["asks"] += 1
            day_stats["ask_harvested"] += int(bool(res.get("experience_harvested")))
        ns = eng.night_shift(pack, rounds=NIGHT_ROUNDS)
        day_stats["night"] = ns
        day_stats["experience_total"] = n_experience(eng, pack)
        day_stats["minutes"] = round((time.time() - t0) / 60, 1)

        # persist BEFORE the gate: a kill during train_and_gate must not replay
        # the day and re-fire the gate on resume (adversarial-review fix)
        state["days"].append(day_stats)
        STATE.write_text(json.dumps(state, indent=1))
        if day_stats["experience_total"] - state["last_trained_at"] >= TRAIN_TRIGGER:
            print(f"[v310] day {day}: threshold crossed "
                  f"({day_stats['experience_total']} experience) -> train_and_gate",
                  flush=True)
            gate = eng.controller.train_and_gate(pack)
            state["last_trained_at"] = day_stats["experience_total"]
            rec = {"day": day, "experience": day_stats["experience_total"],
                   "status": gate.get("status", "gated"),
                   "improved": gate.get("improved"),
                   "baseline": gate.get("baseline"), "candidate": gate.get("candidate")}
            state["gates"].append(rec)
            STATE.write_text(json.dumps(state, indent=1))
            print(f"[v310] gate: {json.dumps(rec)}", flush=True)

        print(f"[v310] day {day}: +{day_stats['ask_harvested']} ask-harvest, "
              f"night {ns.get('harvested', 0)} "
              f"(first-try {ns.get('first_try_pass', 0)}, repair-fail "
              f"{ns.get('repair_failed', 0)}, num-skip {ns.get('number_skipped', 0)}), "
              f"total {day_stats['experience_total']} "
              f"[{day_stats['minutes']} min]", flush=True)

    final = exam_score(eng, pack)
    state["exam_final"] = final
    STATE.write_text(json.dumps(state, indent=1))
    print(f"[v310] DONE {args.days} days: exam {state.get('exam_base')} -> {final}; "
          f"gates: {len(state['gates'])}", flush=True)
    eng.close()


if __name__ == "__main__":
    main()
