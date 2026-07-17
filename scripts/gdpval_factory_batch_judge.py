"""Judge a GDPval factory batch JSONL lane-by-lane with a rubric LLM judge.

Run:

  LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src \
    .venv/bin/python scripts/gdpval_factory_batch_judge.py \
    docs/runs/gdpval_batch_gemma4_20260627_v2/records.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict
from pathlib import Path

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import judge_rubric  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402


JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")
DEFAULT_LANES = [
    "base",
    "tools_only",
    "skill_only",
    "adapter_only",
    "adapter_tools",
    "retrieval_only",
    "adapter_retrieval",
    "full",
    "full_with_adapter",
]


def chat(llm: TransformersLLM, prompt: str) -> str:
    try:
        return llm.tok.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    except TypeError:
        return llm.tok.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False,
            add_generation_prompt=True,
        )


def delivery_note(lane: dict) -> str:
    artifacts = lane.get("artifacts") or {}
    if not artifacts:
        return "FILE DELIVERY: No external file artifact was produced; this is plain text only."
    parts = [f"{kind.upper()}={path}" for kind, path in sorted(artifacts.items())]
    return "FILE DELIVERY: Real file artifact(s) were produced: " + "; ".join(parts)


def load_existing(path: Path) -> tuple[list[dict], set[tuple[str, str]]]:
    if not path.exists():
        return [], set()
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    done = {(r["held_out_task_id"], r["lane"]) for r in rows}
    return rows, done


def aggregate(rows: list[dict], lanes: list[str], out_dir: Path, records_path: Path) -> None:
    per_lane = defaultdict(list)
    by_task = defaultdict(dict)
    for row in rows:
        per_lane[row["lane"]].append(row["score"])
        by_task[row["held_out_task_id"]][row["lane"]] = row["score"]

    means = {lane: round(sum(per_lane[lane]) / len(per_lane[lane]), 3)
             if per_lane[lane] else None for lane in lanes}
    base = means.get("base")
    deltas = {lane: round(means[lane] - base, 3)
              for lane in lanes if lane != "base" and means[lane] is not None and base is not None}
    wins = {lane: 0 for lane in lanes if lane != "base"}
    for task_scores in by_task.values():
        if "base" not in task_scores:
            continue
        for lane in wins:
            if lane in task_scores and task_scores[lane] - task_scores["base"] > 0.05:
                wins[lane] += 1

    summary = {
        "records": str(records_path),
        "judge": JUDGE,
        "lanes": lanes,
        "n_lane_judgements": len(rows),
        "n_tasks": len(by_task),
        "mean_judge_scores": means,
        "mean_deltas_vs_base": deltas,
        "wins_vs_base": wins,
    }
    (out_dir / "judge_summary.json").write_text(json.dumps(summary, indent=2))

    lines = [
        "# GDPval Factory Batch Judge",
        "",
        f"Records: `{records_path}`",
        f"Judge: `{JUDGE}`",
        f"Tasks judged: `{len(by_task)}`",
        "",
        "| lane | mean judge score | delta vs base | wins vs base |",
        "|---|---:|---:|---:|",
    ]
    def fmt(value: float | None) -> str:
        return f"{value:.3f}" if value is not None else "pending"

    for lane in lanes:
        if lane == "base":
            lines.append(f"| `{lane}` | {fmt(means[lane])} | - | - |")
        else:
            delta = f"{deltas[lane]:+.3f}" if lane in deltas else "pending"
            lines.append(f"| `{lane}` | {fmt(means[lane])} | {delta} | {wins[lane]} |")
    (out_dir / "judge_summary.md").write_text("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("records", help="batch records.jsonl")
    ap.add_argument("--lanes", nargs="*", default=DEFAULT_LANES)
    ap.add_argument("--max-new-tokens", type=int, default=600)
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    args = ap.parse_args()

    records_path = Path(args.records)
    out_dir = records_path.parent
    out_path = out_dir / "judge.jsonl"
    rows, done = load_existing(out_path) if args.resume else ([], set())

    records = [json.loads(line) for line in records_path.read_text().splitlines() if line.strip()]
    pending = [
        (rec, lane)
        for rec in records
        for lane in args.lanes
        if lane in rec["lanes"] and (rec["held_out_task_id"], lane) not in done
    ]
    if not pending:
        aggregate(rows, args.lanes, out_dir, records_path)
        print("no pending judgements")
        return

    print(f"loading judge {JUDGE}", flush=True)
    llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_new_tokens))
    print(f"judge loaded on {llm.device}", flush=True)

    def gen(prompt: str) -> str:
        return llm.generate(chat(llm, prompt), max_new_tokens=args.max_new_tokens)

    for idx, (rec, lane_name) in enumerate(pending, 1):
        lane = rec["lanes"][lane_name]
        deliverable = delivery_note(lane) + "\n\n" + lane["deliverable"]
        print(f"[{idx}/{len(pending)}] {rec['held_out_task_id'][:8]} {lane_name}", flush=True)
        judged = judge_rubric(deliverable, rec["rubric"], gen)
        row = {
            "model": rec["model"],
            "judge": JUDGE,
            "occupation": rec["occupation"],
            "held_out_task_id": rec["held_out_task_id"],
            "lane": lane_name,
            "score": judged["score"],
            "parsed": judged.get("parsed"),
            "n": judged.get("n"),
            "verdicts": judged.get("verdicts"),
            "transcript": judged.get("transcript"),
        }
        with out_path.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        rows.append(row)
        aggregate(rows, args.lanes, out_dir, records_path)
        print(f"  score={judged['score']} parsed={judged.get('parsed')}/{judged.get('n')}", flush=True)

    print(f"\nwrote {out_dir / 'judge_summary.md'}")


if __name__ == "__main__":
    main()
