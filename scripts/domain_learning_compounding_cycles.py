"""Compounding learning cycles: verified self-practice -> assets -> held-out growth.

Phase B of docs/proof_to_paper_plan_20260701.md (Gate 4, compounding proof).

Design:
- The frozen held-out tasks are NEVER read by any learning step; they are only
  scored after each cycle with the same validators as the official matrix.
- Each cycle the factory practices on training-side prompts (the pack's
  training-example inputs plus deterministic parameter/paraphrase variants).
- Practice attempts are verified automatically: the attempt's final SQL must
  produce the same result set as the reference SQL on multiple seeded synthetic
  practice databases, and the memo must carry the required structure. No human
  looks at practice outputs.
- Verified attempts are harvested as new training examples (verified
  self-distillation). Failed attempts trigger lessons from a fixed,
  pre-registered lesson library keyed by failure category; lessons are appended
  to the domain skill text for later cycles.
- Cycle N+1 trains a fresh adapter on original + harvested examples and
  generates with the lesson-augmented skill. Zero manual interventions.

Leakage rules:
- Practice DBs are generated programmatically from seeds; they never reuse the
  held-out tasks' setup_sql fixtures.
- Reference SQL comes from training-example ideal outputs only.
- The lesson library is fixed in this file before any cycle runs; a failure can
  only select a lesson, not author new text from held-out content.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

import domain_learning_trial as trial  # noqa: E402
from gdpval_factory_batch import (  # noqa: E402
    clean_artifact_markdown,
    create_artifacts,
    slug,
    validate_artifact_output,
)
from gdpval_factory_proof import chat  # noqa: E402


DEFAULT_PACK = "docs/domain_packs/analytics_sql_v1"
DEFAULT_OUT_DIR = "docs/runs/v235_compounding_cycles_analytics_sql_20260701"
DEFAULT_MODEL = "google/gemma-4-E4B-it"
MAX_NEW_TOKENS = 700
PRACTICE_DB_SEEDS = (42, 1337)
MAX_HARVESTED = 12
EVAL_GEN_LANES = ["skill_only", "adapter_only", "full", "full_with_adapter"]

REQUIRED_HEADINGS = ["Objective", "Metric Definition", "SQL", "Validation Notes", "Decision Use"]
CITE_TOKENS = ["[Metric Handbook]", "[Schema Card]"]
META_MARKERS = ["as an ai", "i cannot", "i can't", "placeholder", "lorem ipsum", "[insert"]

# Pre-registered lesson library: failure category -> corrective rule.
# Fixed before any cycle runs; cycles can only select from it.
LESSON_LIBRARY = {
    "no_sql_block": (
        "Always end the memo with exactly one final SQLite-compatible SQL query "
        "inside a fenced ```sql block."
    ),
    "sql_execution_error": (
        "The SQL must run on SQLite as written: use only tables and columns from "
        "the schema card, prefer date()/julianday() for date math, and never "
        "invent tables, columns, or vendor-specific functions."
    ),
    "wrong_result": (
        "Re-derive the metric from the handbook definition before writing SQL: "
        "check the cohort filter dates, the join keys, the numerator/denominator "
        "definitions, nullif() guards, and rounding. The query result must match "
        "the definition exactly, not approximately."
    ),
    "missing_sections": (
        "Use exactly the required memo sections as level-2 headings: Objective, "
        "Metric Definition, SQL, Validation Notes, Decision Use."
    ),
    "missing_citation": (
        "Cite the provided sources inline as [Metric Handbook] and [Schema Card] "
        "where their content is used."
    ),
    "meta_language": (
        "Never use refusals, meta commentary, or placeholder text; write the "
        "finished deliverable directly."
    ),
}


def practice_items(pack: dict[str, Any]) -> list[dict[str, Any]]:
    """Training-side practice playground: original inputs + deterministic variants."""
    by_id = {ex["id"]: ex for ex in pack["training_examples"]}

    def ref_sql(ex_id: str, subs: list[tuple[str, str]] | None = None) -> str:
        m = re.search(r"```sql\n(.*?)```", by_id[ex_id]["ideal_output"], re.S)
        if not m:
            raise RuntimeError(f"training example {ex_id} has no reference sql")
        sql = m.group(1)
        for old, new in subs or []:
            if old not in sql:
                raise RuntimeError(f"variant substitution {old!r} not in reference sql of {ex_id}")
            sql = sql.replace(old, new)
        return sql

    items: list[dict[str, Any]] = []
    # Originals.
    for ex in pack["training_examples"]:
        items.append({"id": f"practice_{ex['id']}", "input": ex["input"], "reference_sql": ref_sql(ex["id"])})
    # Month-shift variants (input and reference SQL get the same substitution).
    items.append({
        "id": "practice_analytics_train_001_activation_july",
        "input": (
            "Write a metric memo and SQL for signup activation by acquisition "
            "source for the July 2026 signup cohort (signup_date from 2026-07-01 "
            "through 2026-07-31). Use the analytics style guide."
        ),
        "reference_sql": ref_sql(
            "analytics_train_001_activation",
            [("'2026-07-01'", "'2026-08-01'"), ("'2026-06-01'", "'2026-07-01'")],
        ),
    })
    items.append({
        "id": "practice_analytics_train_001_activation_may",
        "input": (
            "Write a metric memo and SQL for signup activation by acquisition "
            "source for the May 2026 signup cohort (signup_date from 2026-05-01 "
            "through 2026-05-31). Use the analytics style guide."
        ),
        "reference_sql": ref_sql(
            "analytics_train_001_activation",
            [("'2026-07-01'", "'2026-08-01'"), ("'2026-06-01'", "'2026-05-01'"),
             ("'2026-08-01'", "'2026-06-01'")],
        ),
    })
    items.append({
        "id": "practice_analytics_train_002_revenue_june",
        "input": (
            "Write SQL for net revenue by plan in June 2026 (invoice_date from "
            "2026-06-01 through 2026-06-30). Use the analytics style guide."
        ),
        "reference_sql": ref_sql(
            "analytics_train_002_revenue",
            [("'2026-06-01'", "'2026-07-01'"), ("'2026-05-01'", "'2026-06-01'")],
        ),
    })
    items.append({
        "id": "practice_analytics_train_002_revenue_april",
        "input": (
            "Write SQL for net revenue by plan in April 2026 (invoice_date from "
            "2026-04-01 through 2026-04-30). Use the analytics style guide."
        ),
        "reference_sql": ref_sql(
            "analytics_train_002_revenue",
            [("'2026-06-01'", "'2026-07-01'"), ("'2026-05-01'", "'2026-04-01'"),
             ("'2026-07-01'", "'2026-05-01'")],
        ),
    })
    items.append({
        "id": "practice_analytics_train_002_revenue_july",
        "input": (
            "Write SQL for net revenue by plan in July 2026 (invoice_date from "
            "2026-07-01 through 2026-07-31). Use the analytics style guide."
        ),
        "reference_sql": ref_sql(
            "analytics_train_002_revenue",
            [("'2026-06-01'", "'2026-08-01'"), ("'2026-05-01'", "'2026-07-01'")],
        ),
    })
    # Paraphrase variants (same reference SQL, different phrasing).
    items.append({
        "id": "practice_analytics_train_001_activation_paraphrase",
        "input": (
            "Measure June 2026 signup activation by acquisition channel: a user "
            "is activated if they created a project within seven days of signup. "
            "Deliver the standard metric memo with SQL. Use the analytics style guide."
        ),
        "reference_sql": ref_sql("analytics_train_001_activation"),
    })
    items.append({
        "id": "practice_analytics_train_003_sla_report",
        "input": (
            "Produce an SLA breach-rate report per support team over closed "
            "tickets, including closed and breached counts. Use the analytics "
            "style guide."
        ),
        "reference_sql": ref_sql("analytics_train_003_sla"),
    })
    items.append({
        "id": "practice_analytics_train_003_sla_paraphrase",
        "input": (
            "Which support teams are missing SLA on closed tickets? Provide "
            "breached ticket counts and the breach rate per team, worst first. "
            "Use the analytics style guide."
        ),
        "reference_sql": ref_sql("analytics_train_003_sla"),
    })
    items.append({
        "id": "practice_analytics_train_004_inventory_paraphrase",
        "input": (
            "Which SKUs are at stockout risk before replenishment arrives? "
            "Include days of cover and the reorder point for each at-risk SKU. "
            "Use the analytics style guide."
        ),
        "reference_sql": ref_sql("analytics_train_004_inventory"),
    })
    return items


def build_practice_db(conn: sqlite3.Connection, seed: int) -> None:
    rng = random.Random(seed)
    cur = conn.cursor()
    cur.executescript(
        """
        create table users(user_id integer, signup_date text, channel text);
        create table events(user_id integer, event_name text, event_date text);
        create table subscriptions(account_id integer, plan text);
        create table invoices(account_id integer, invoice_date text, gross_revenue real, refund_amount real);
        create table tickets(ticket_id integer, team text, opened_at text, closed_at text, sla_hours real);
        create table inventory(sku text, category text, on_hand real, avg_daily_demand real, lead_time_days real);
        """
    )

    def day(month: int, dmax: int = 28) -> str:
        return f"2026-{month:02d}-{rng.randint(1, dmax):02d}"

    channels = ["organic", "paid", "referral", "partner"]
    for uid in range(1, 41):
        month = rng.choice([5, 6, 7])
        signup = day(month)
        cur.execute("insert into users values (?,?,?)", (uid, signup, rng.choice(channels)))
        for _ in range(rng.randint(0, 3)):
            name = rng.choice(["created_project", "viewed_template", "invited_user"])
            offset = rng.randint(0, 20)
            cur.execute(
                "insert into events values (?,?,date(?, ?))",
                (uid, name, signup, f"+{offset} day"),
            )
    plans = ["starter", "pro", "enterprise"]
    for acct in range(1, 21):
        cur.execute("insert into subscriptions values (?,?)", (acct, rng.choice(plans)))
    for _ in range(60):
        acct = rng.randint(1, 20)
        month = rng.choice([4, 5, 6, 7])
        gross = round(rng.uniform(50, 900), 2)
        refund = round(gross * rng.choice([0.0, 0.0, 0.1, 0.25]), 2)
        cur.execute("insert into invoices values (?,?,?,?)", (acct, day(month), gross, refund))
    teams = ["tier1", "tier2", "billing"]
    for tid in range(1, 51):
        opened_month = rng.choice([5, 6])
        opened = f"{day(opened_month)} {rng.randint(0, 23):02d}:00:00"
        closed = None
        if rng.random() < 0.85:
            hours = rng.randint(1, 72)
            closed_row = cur.execute(
                "select datetime(?, ?)", (opened, f"+{hours} hour")
            ).fetchone()
            closed = closed_row[0]
        cur.execute(
            "insert into tickets values (?,?,?,?,?)",
            (tid, rng.choice(teams), opened, closed, rng.choice([4.0, 8.0, 24.0])),
        )
    cats = ["fasteners", "power tools", "safety", "electrical"]
    for i in range(30):
        cur.execute(
            "insert into inventory values (?,?,?,?,?)",
            (
                f"SKU-{i:03d}",
                rng.choice(cats),
                float(rng.randint(0, 400)),
                round(rng.uniform(0.5, 25.0), 1),
                float(rng.choice([3, 7, 14, 21])),
            ),
        )
    conn.commit()


def run_select(sql: str, seed: int) -> list[tuple]:
    conn = sqlite3.connect(":memory:")
    try:
        build_practice_db(conn, seed)
        budget = [0]

        def guard() -> int:
            budget[0] += 1
            return 1 if budget[0] > 2_000_000 else 0

        conn.set_progress_handler(guard, 10_000)
        rows = conn.execute(sql).fetchall()
    finally:
        conn.close()

    def norm(value: Any) -> Any:
        if isinstance(value, float):
            return round(value, 3)
        return value

    # key=repr: rows can mix NULLs with strings/numbers, which plain tuple
    # comparison cannot order (found by the Qwen3 portability run)
    return sorted((tuple(norm(v) for v in row) for row in rows), key=repr)


def verify_practice(item: dict[str, Any], output: str) -> dict[str, Any]:
    failures: list[str] = []
    lower = output.lower()
    if any(marker in lower for marker in META_MARKERS):
        failures.append("meta_language")
    missing = [h for h in REQUIRED_HEADINGS if not re.search(rf"^##+\s*{re.escape(h)}", output, re.M | re.I)]
    if missing:
        failures.append("missing_sections")
    if not any(tok.lower() in lower for tok in CITE_TOKENS):
        failures.append("missing_citation")
    queries = trial.extract_sql_queries(output)
    if not queries:
        failures.append("no_sql_block")
        return {"passed": False, "failures": failures}
    attempt_sql = queries[-1]
    for seed in PRACTICE_DB_SEEDS:
        try:
            expected = run_select(item["reference_sql"], seed)
        except sqlite3.Error as exc:  # reference must always run
            raise RuntimeError(f"reference sql failed for {item['id']}: {exc}") from exc
        try:
            actual = run_select(attempt_sql, seed)
        except sqlite3.Error:
            failures.append("sql_execution_error")
            break
        if actual != expected:
            failures.append("wrong_result")
            break
    failures = sorted(set(failures))
    return {"passed": not failures, "failures": failures}


def cycle_pack(base_pack: dict[str, Any], examples: list[dict[str, Any]], lessons: dict[str, int]) -> dict[str, Any]:
    pack = dict(base_pack)
    pack["training_examples"] = examples
    skill = base_pack.get("domain_skill") or ""
    if lessons:
        lines = [f"- {LESSON_LIBRARY[cat]}" for cat in sorted(lessons)]
        skill = skill + " LEARNED LESSONS (from verified practice): " + " ".join(lines)
    pack["domain_skill"] = skill
    return pack


def eval_lane_record(task: dict[str, Any], text: str, out_dir: Path, lane: str) -> dict[str, Any]:
    domain_text = trial.clean_domain_markdown(text)
    artifact_text = clean_artifact_markdown(domain_text)
    rubric = [{"criterion": r} for r in task.get("rubric", [])]
    artifacts = create_artifacts(artifact_text, task["prompt"], out_dir, f"{slug(task['id'])}_{lane}", rubric=rubric)
    artifact_validation = validate_artifact_output(task["prompt"], artifact_text, artifacts, rubric=rubric)
    return {
        "deliverable": domain_text,
        "artifacts": artifacts,
        "artifact_validation": artifact_validation,
        "domain_validation": trial.validate_domain_output(task, domain_text, artifacts),
    }


def run_eval(
    llm: TransformersLLM,
    pack: dict[str, Any],
    adapter: str | None,
    out_dir: Path,
    base_records: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    records = []
    for task in pack["tasks"]:
        lane_records: dict[str, Any] = {"base": base_records[task["id"]]}
        for lane in EVAL_GEN_LANES:
            llm.set_adapter(adapter if lane in trial.ADAPTER_LANES else None)
            prompt = trial.build_prompt(task, pack, lane)
            text = llm.generate(chat(llm, prompt), max_new_tokens=MAX_NEW_TOKENS)
            lane_records[lane] = eval_lane_record(task, text, out_dir, lane)
            print(f"    {task['id']} {lane}: {lane_records[lane]['domain_validation']['score']:.3f}", flush=True)
        picked_from, picked = trial.select_validated_candidate(lane_records, tuple(EVAL_GEN_LANES))
        selected = dict(picked)
        selected["selected_from"] = picked_from
        lane_records["learning_selected"] = selected
        records.append({
            "model": llm.cfg.name,
            "domain": pack["domain"],
            "task_id": task["id"],
            "title": task["title"],
            "lanes": lane_records,
            "adapter_path": adapter,
        })
    return records


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    lanes = ["base", *EVAL_GEN_LANES, "learning_selected"]
    means: dict[str, float] = {}
    strict: dict[str, int] = {}
    wins: dict[str, int] = {}
    for lane in lanes:
        scores = [r["lanes"][lane]["domain_validation"]["score"] for r in records if lane in r["lanes"]]
        means[lane] = round(sum(scores) / len(scores), 3) if scores else 0.0
        strict[lane] = sum(
            1 for r in records if lane in r["lanes"] and trial.lane_strictly_passed(r["lanes"][lane])
        )
        wins[lane] = sum(
            1
            for r in records
            if lane in r["lanes"]
            and r["lanes"][lane]["domain_validation"]["score"]
            - r["lanes"]["base"]["domain_validation"]["score"]
            > 0.05
        )
    return {"lane_means": means, "strict_pass_counts": strict, "wins_vs_base": wins, "cases": len(records)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", default=DEFAULT_PACK)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--cycles", type=int, default=3)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--rank", type=int, default=4)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    state_path = out_dir / "cycle_state.json"
    base_pack = trial.load_pack(Path(args.pack))
    items = practice_items(base_pack)

    state: dict[str, Any] = {"cycles": [], "harvested": [], "lessons": {}, "harvested_item_ids": []}
    if state_path.exists():
        state = json.loads(state_path.read_text())

    print(f"loading model: {args.model}", flush=True)
    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=args.model, device="auto", temperature=0.0, max_new_tokens=MAX_NEW_TOKENS))
    print(f"loaded on {llm.device} in {time.time() - t0:.1f}s", flush=True)

    # Base lane: generated once with the untouched pack, cached for every cycle.
    base_path = out_dir / "base_records.json"
    if base_path.exists():
        base_records = json.loads(base_path.read_text())
    else:
        print("[base] generating frozen base lane", flush=True)
        base_records = {}
        llm.set_adapter(None)
        for task in base_pack["tasks"]:
            text = llm.generate(chat(llm, task["prompt"]), max_new_tokens=MAX_NEW_TOKENS)
            base_records[task["id"]] = eval_lane_record(task, text, out_dir, "base")
            print(f"    base {task['id']}: {base_records[task['id']]['domain_validation']['score']:.3f}", flush=True)
        base_path.write_text(json.dumps(base_records, indent=1))

    while len(state["cycles"]) < args.cycles:
        cycle_no = len(state["cycles"]) + 1
        cycle_dir = out_dir / f"cycle_{cycle_no}"
        cycle_dir.mkdir(parents=True, exist_ok=True)
        examples = base_pack["training_examples"] + state["harvested"]
        lessons = dict(state["lessons"])
        pack = cycle_pack(base_pack, examples, lessons)
        print(
            f"\n=== cycle {cycle_no}: examples={len(examples)} "
            f"(harvested {len(state['harvested'])}), lessons={sorted(lessons)} ===",
            flush=True,
        )

        train_args = SimpleNamespace(
            resume=True, epochs=args.epochs, lr=2e-4, rank=args.rank, seed=0,
            max_length=768, include_mlp_lora=False, model=args.model,
        )
        adapter = trial.train_adapter(llm, pack, cycle_dir, train_args)

        # Practice playground: attempt, verify, harvest, mine lessons.
        practice_log = []
        new_examples = []
        new_lessons: dict[str, int] = {}
        llm.set_adapter(adapter)
        for item in items:
            prompt = item["input"] + "\n\nDOMAIN SOURCES:\n" + trial.source_text(pack) + trial.skill_text(pack)
            text = trial.clean_domain_markdown(llm.generate(chat(llm, prompt), max_new_tokens=MAX_NEW_TOKENS))
            verdict = verify_practice(item, text)
            practice_log.append({"id": item["id"], **verdict, "output": text})
            print(f"  practice {item['id']}: {'PASS' if verdict['passed'] else verdict['failures']}", flush=True)
            if verdict["passed"]:
                already = item["id"] in state["harvested_item_ids"]
                if not already and len(state["harvested"]) + len(new_examples) < MAX_HARVESTED:
                    new_examples.append({
                        "id": f"harvest_c{cycle_no}_{item['id']}",
                        "input": item["input"],
                        "ideal_output": text,
                    })
                    state["harvested_item_ids"].append(item["id"])
            else:
                for cat in verdict["failures"]:
                    new_lessons[cat] = new_lessons.get(cat, 0) + 1
        (cycle_dir / "practice.jsonl").write_text(
            "\n".join(json.dumps(p) for p in practice_log) + "\n"
        )

        # Held-out evaluation with this cycle's assets (frozen tasks, same validators).
        print("  [eval] frozen held-out", flush=True)
        records = run_eval(llm, pack, adapter, cycle_dir, base_records)
        (cycle_dir / "eval_records.jsonl").write_text("\n".join(json.dumps(r) for r in records) + "\n")
        summary = summarize(records)
        cycle_summary = {
            "cycle": cycle_no,
            "training_examples": len(examples),
            "harvested_before": len(state["harvested"]),
            "harvested_new": len(new_examples),
            "lessons_active": sorted(lessons),
            "lessons_new": new_lessons,
            "practice_pass": sum(1 for p in practice_log if p["passed"]),
            "practice_total": len(practice_log),
            "manual_interventions": 0,
            **summary,
        }
        (cycle_dir / "summary.json").write_text(json.dumps(cycle_summary, indent=1))
        print(f"  cycle {cycle_no} lane means: {summary['lane_means']}", flush=True)

        # Commit assets for the next cycle.
        state["harvested"].extend(new_examples)
        for cat, count in new_lessons.items():
            state["lessons"][cat] = state["lessons"].get(cat, 0) + count
        state["cycles"].append(cycle_summary)
        state_path.write_text(json.dumps(state, indent=1))

    # Final report.
    lanes = ["base", *EVAL_GEN_LANES, "learning_selected"]
    lines = [
        "# Compounding Learning Cycles: analytics_sql_v1",
        "",
        f"Model: `{args.model}` | Pack: `{args.pack}` | Cycles: {len(state['cycles'])}",
        "",
        "Frozen held-out tasks are never read by any learning step. Practice uses",
        "training-side prompts plus deterministic variants; attempts are verified by",
        "executing the attempt SQL against seeded synthetic databases and comparing",
        "result sets with the training-side reference SQL. Verified attempts become",
        "training examples; failures select lessons from a pre-registered library.",
        "Manual interventions per cycle: 0.",
        "",
        "## Held-out score per cycle (mean domain score, 4 frozen cases)",
        "",
        "| cycle | examples | practice pass | " + " | ".join(lanes) + " |",
        "|---|---|---|" + "---|" * len(lanes),
    ]
    for c in state["cycles"]:
        lines.append(
            f"| {c['cycle']} | {c['training_examples']} | "
            f"{c['practice_pass']}/{c['practice_total']} | "
            + " | ".join(f"{c['lane_means'][lane]:.3f}" for lane in lanes)
            + " |"
        )
    lines += ["", "## Cycle decision cards (user view)", ""]
    for c in state["cycles"]:
        lines += [
            f"### Cycle {c['cycle']}",
            f"- Practiced {c['practice_total']} tasks, verified {c['practice_pass']} as correct.",
            f"- Learned {c['harvested_new']} new verified examples"
            f" and {len(c['lessons_new'])} new lesson categories: {sorted(c['lessons_new']) or 'none'}.",
            f"- Held-out selected score: {c['lane_means']['learning_selected']:.3f}"
            f" vs base {c['lane_means']['base']:.3f}.",
            f"- Manual interventions: {c['manual_interventions']}.",
            "",
        ]
    (out_dir / "compounding_report.md").write_text("\n".join(lines) + "\n")
    print(f"\nwrote {out_dir / 'compounding_report.md'}")


if __name__ == "__main__":
    main()
