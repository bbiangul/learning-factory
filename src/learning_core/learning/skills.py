"""P2 — Skills + self-authored validators (PRD §13 Phase 2, §10.1, §11.5).

* Skills are procedures whose steps have checkable postconditions (§10.1) — the bridge to
  the P3 tool executor. A skill is structurally validatable now; sandbox *replay* lands in P3.
* The model authors its own inner-loop validators (`propose_validator`), editable by the
  user or other agents via API. The inner-suite runner gives dense signal between GDPval runs.
"""
from __future__ import annotations

import json
import re
from typing import Callable, Optional

from .evaluator import Judge, grade_eval_case

AnswerFn = Callable[[str], str]


# ── self-authored validators (PRD §11.5) ────────────────────────────────────
def propose_validator(db, *, domain_pack_id: Optional[int], question_or_task: str,
                      pass_criteria: dict, expected_behavior: str = "",
                      author: str = "model", source: Optional[str] = None) -> int:
    """Create an inner-loop EvalCase. Starts 'draft'; only the validator promotes it (§11)."""
    if author not in ("model", "user", "agent"):
        raise ValueError("author must be model|user|agent")
    cur = db.conn.execute(
        "INSERT INTO eval_case(domain_pack_id, question_or_task, expected_behavior, "
        "pass_criteria_json, author, source, status) VALUES (?,?,?,?,?,?, 'draft')",
        (domain_pack_id, question_or_task, expected_behavior,
         json.dumps(pass_criteria), author, source))
    db.conn.commit()
    return int(cur.lastrowid)


def run_inner_suite(db, domain_pack_id: int, answer_fn: AnswerFn,
                    judge: Optional[Judge] = None,
                    statuses=("draft", "tested", "approved")) -> dict:
    """Run all eval cases for a pack against the system-under-test (PRD §11.2, §12.1)."""
    judge = judge or Judge()
    placeholders = ",".join("?" * len(statuses))
    rows = db.conn.execute(
        f"SELECT id, question_or_task, pass_criteria_json FROM eval_case "
        f"WHERE domain_pack_id=? AND status IN ({placeholders})",
        (domain_pack_id, *statuses)).fetchall()
    results = []
    passed = 0
    for r in rows:
        criteria = json.loads(r["pass_criteria_json"] or "{}")
        try:
            ok = grade_eval_case(answer_fn(r["question_or_task"]), criteria, judge=judge)
        except Exception:  # a malformed criteria fails closed
            ok = False
        passed += int(ok)
        results.append({"eval_case_id": r["id"], "passed": ok})
    return {"passed": passed, "total": len(rows), "results": results}


# ── skills (PRD §10.1) ──────────────────────────────────────────────────────
def create_skill(db, *, domain_pack_id: Optional[int], name: str, steps: list[dict],
                 trigger: str = "", goal: str = "") -> int:
    cur = db.conn.execute(
        "INSERT INTO skill(domain_pack_id, name, trigger, goal, steps_json, status) "
        "VALUES (?,?,?,?,?, 'draft')",
        (domain_pack_id, name, trigger, goal, json.dumps(steps)))
    db.conn.commit()
    return int(cur.lastrowid)


def validate_skill_structure(db, skill_id: int) -> bool:
    """A skill is replayable only if every step has a tool + a checkable postcondition
    (PRD §10.1). Structurally-valid skills advance draft→tested; replay confirms in P3."""
    row = db.conn.execute("SELECT steps_json FROM skill WHERE id=?", (skill_id,)).fetchone()
    steps = json.loads(row["steps_json"] or "[]")
    ok = bool(steps) and all(
        s.get("tool") and s.get("expected_postcondition") for s in steps)
    if ok:
        db.conn.execute("UPDATE skill SET status='tested' WHERE id=?", (skill_id,))
        db.conn.commit()
    return ok


def extract_skill_from_text(text: str, name: str = "extracted-skill") -> dict:
    """Heuristic procedure extractor: numbered/bulleted lines → steps. Steps have no tool yet
    (intent-only), so the skill stays 'draft' until tools/postconditions are attached in P3.
    The real extractor uses the LLM behind this same shape."""
    steps = []
    for line in text.splitlines():
        m = re.match(r"^\s*(?:\d+[.)]|[-*])\s+(.*)$", line)
        if m and m.group(1).strip():
            steps.append({"intent": m.group(1).strip(), "tool": None,
                          "args": {}, "expected_postcondition": None})
    return {"name": name, "steps": steps}
