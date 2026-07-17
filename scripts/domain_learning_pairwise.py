"""Dual-order pairwise judging for domain-learning runs.

This complements the static executable validators by asking a separate judge
model to compare the user-visible selected factory lane against the base lane.
The judge runs in both orders; any position disagreement is demoted to a tie.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import winrate_judge_detailed  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402


JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")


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


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def delivery_note(lane: dict[str, Any]) -> str:
    artifacts = lane.get("artifacts") or {}
    if not artifacts:
        return "FILE DELIVERY: No external file artifact was produced; this is plain text only."
    parts = [f"{kind.upper()}={path}" for kind, path in sorted(artifacts.items())]
    return "FILE DELIVERY: Real file artifact(s) were produced: " + "; ".join(parts)


def lane_text(lane: dict[str, Any]) -> str:
    return delivery_note(lane) + "\n\n" + lane.get("deliverable", "")


def normalize_rubric(rubric: list[Any]) -> list[dict[str, Any]]:
    out = []
    for item in rubric:
        if isinstance(item, dict):
            out.append({
                "criterion": str(item.get("criterion", "")).strip(),
                "score": item.get("score", 1),
            })
        else:
            out.append({"criterion": str(item).strip(), "score": 1})
    return [item for item in out if item["criterion"]]


def load_existing(path: Path) -> tuple[list[dict[str, Any]], set[tuple[str, str, str]]]:
    if not path.exists():
        return [], set()
    rows = load_jsonl(path)
    done = {(row["run_dir"], row["task_id"], row["lane"]) for row in rows}
    return rows, done


def aggregate(rows: list[dict[str, Any]], out: Path) -> None:
    by_lane: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_lane.setdefault(row["lane"], []).append(row)

    summary = {
        "judge": JUDGE,
        "records": str(out),
        "lanes": {},
    }
    for lane, lane_rows in sorted(by_lane.items()):
        n = len(lane_rows)
        candidate_wins = sum(row["verdict"] == "model" for row in lane_rows)
        base_wins = sum(row["verdict"] == "reference" for row in lane_rows)
        ties = sum(row["verdict"] == "tie" for row in lane_rows)
        agreed = sum(bool(row["agreed"]) for row in lane_rows)
        summary["lanes"][lane] = {
            "n": n,
            "candidate_wins": candidate_wins,
            "base_wins": base_wins,
            "ties": ties,
            "candidate_win_fraction": round(candidate_wins / n, 3) if n else 0,
            "candidate_win_tie_fraction": round((candidate_wins + ties) / n, 3) if n else 0,
            "agreement_fraction": round(agreed / n, 3) if n else 0,
        }

    summary_json = out.with_suffix(".summary.json")
    summary_json.write_text(json.dumps(summary, indent=2))

    lines = [
        "# Domain Learning Pairwise Judge",
        "",
        f"Judge: `{JUDGE}`",
        f"Records: `{out}`",
        "",
        "| lane | n | candidate wins | base wins | ties | win frac | win+tie frac | agreement |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lane, stats in summary["lanes"].items():
        lines.append(
            f"| `{lane}` | {stats['n']} | {stats['candidate_wins']} | "
            f"{stats['base_wins']} | {stats['ties']} | "
            f"{stats['candidate_win_fraction']:.3f} | "
            f"{stats['candidate_win_tie_fraction']:.3f} | "
            f"{stats['agreement_fraction']:.3f} |"
        )
    out.with_suffix(".summary.md").write_text("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dirs", nargs="+")
    ap.add_argument("--lane", default="full_selected")
    ap.add_argument("--baseline-lane", default="base")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-new-tokens", type=int, default=120)
    ap.add_argument("--max-chars", type=int, default=3500)
    ap.add_argument("--case-limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    args = ap.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows, done = load_existing(out) if args.resume else ([], set())

    pending = []
    for raw_run in args.run_dirs:
        run_dir = Path(raw_run)
        for rec in load_jsonl(run_dir / "records.jsonl"):
            key = (str(run_dir), rec["task_id"], args.lane)
            if key in done:
                continue
            if args.baseline_lane not in rec["lanes"] or args.lane not in rec["lanes"]:
                continue
            pending.append((str(run_dir), rec))
    if args.case_limit:
        pending = pending[:args.case_limit]

    if not pending:
        aggregate(rows, out)
        print("no pending pairwise judgements")
        return

    print(f"loading pairwise judge {JUDGE}", flush=True)
    llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_new_tokens))
    print(f"judge loaded on {llm.device}", flush=True)

    def gen(prompt: str) -> str:
        return llm.generate(chat(llm, prompt), max_new_tokens=args.max_new_tokens)

    for idx, (run_dir, rec) in enumerate(pending, 1):
        print(f"[{idx}/{len(pending)}] {rec['task_id']} {args.lane} vs {args.baseline_lane}", flush=True)
        result = winrate_judge_detailed(
            lane_text(rec["lanes"][args.lane]),
            lane_text(rec["lanes"][args.baseline_lane]),
            rec["prompt"],
            gen,
            max_chars=args.max_chars,
            rubric=normalize_rubric(rec.get("rubric", [])),
        )
        row = {
            "run_dir": run_dir,
            "model": rec["model"],
            "judge": JUDGE,
            "domain": rec["domain"],
            "task_id": rec["task_id"],
            "title": rec["title"],
            "lane": args.lane,
            "baseline_lane": args.baseline_lane,
            **result,
        }
        with out.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        rows.append(row)
        aggregate(rows, out)
        print(
            f"  verdict={row['verdict']} pick1={row['pick1']} "
            f"pick2={row['pick2']} agreed={row['agreed']}",
            flush=True,
        )

    aggregate(rows, out)
    print(f"\nwrote {out.with_suffix('.summary.md')}")


if __name__ == "__main__":
    main()
