"""Evaluate GDPval factory batch promotion gates.

The gate separates:
  - content capability: 12B rubric judge says factory > base on held-out tasks,
  - artifact hygiene: requested files/sources/meta-language validation passes.

Run:
  PYTHONPATH=src .venv/bin/python scripts/gdpval_factory_gate.py \
    docs/runs/gdpval_batch_gemma4_clean_v3_policy_off
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--lane", default="full")
    ap.add_argument("--max-loss-fraction", type=float, default=0.25)
    ap.add_argument("--allow-artifact-failures", type=int, default=0)
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    records = load_jsonl(run_dir / "records.jsonl")
    judges = load_jsonl(run_dir / "judge.jsonl")
    by_judge = {}
    for row in judges:
        by_judge.setdefault(row["held_out_task_id"], {})[row["lane"]] = row["score"]

    deltas = []
    rows = []
    for rec in records:
        tid = rec["held_out_task_id"]
        scores = by_judge.get(tid, {})
        if "base" not in scores or args.lane not in scores:
            continue
        delta = round(scores[args.lane] - scores["base"], 3)
        validation = rec["lanes"].get(args.lane, {}).get("artifact_validation")
        issues = validation.get("issues", []) if validation else []
        deltas.append(delta)
        rows.append({
            "occupation": rec["occupation"],
            "held_out_task_id": tid,
            "base": scores["base"],
            args.lane: scores[args.lane],
            "delta": delta,
            "artifact_validation_passed": validation.get("passed") if validation else None,
            "artifact_issues": issues,
        })

    if not deltas:
        raise SystemExit("no judged deltas found")

    wins = sum(d > 0.05 for d in deltas)
    losses = sum(d < -0.05 for d in deltas)
    artifact_failures = sum(
        1 for r in rows
        if r["artifact_validation_passed"] is False
    )
    mean_delta = round(sum(deltas) / len(deltas), 3)
    median_delta = round(statistics.median(deltas), 3)
    loss_fraction = round(losses / len(deltas), 3)
    content_gate = mean_delta > 0 and median_delta > 0 and loss_fraction <= args.max_loss_fraction
    artifact_gate = artifact_failures <= args.allow_artifact_failures
    gate = {
        "run_dir": str(run_dir),
        "lane": args.lane,
        "n": len(deltas),
        "mean_delta": mean_delta,
        "median_delta": median_delta,
        "wins": wins,
        "losses": losses,
        "loss_fraction": loss_fraction,
        "max_loss_fraction": args.max_loss_fraction,
        "artifact_failures": artifact_failures,
        "allow_artifact_failures": args.allow_artifact_failures,
        "content_gate_passed": content_gate,
        "artifact_gate_passed": artifact_gate,
        "promotion_gate_passed": content_gate and artifact_gate,
        "rows": rows,
    }
    out_json = run_dir / f"gate_{args.lane}.json"
    out_json.write_text(json.dumps(gate, indent=2))

    lines = [
        "# GDPval Factory Gate",
        "",
        f"Run: `{run_dir}`",
        f"Lane: `{args.lane}`",
        "",
        f"- Mean delta: `{mean_delta:+.3f}`",
        f"- Median delta: `{median_delta:+.3f}`",
        f"- Wins: `{wins}/{len(deltas)}`",
        f"- Losses: `{losses}/{len(deltas)}` (`{loss_fraction:.3f}`)",
        f"- Artifact validation failures: `{artifact_failures}`",
        f"- Content gate passed: `{content_gate}`",
        f"- Artifact gate passed: `{artifact_gate}`",
        f"- Promotion gate passed: `{content_gate and artifact_gate}`",
        "",
        "| task | occupation | base | lane | delta | artifact ok | issues |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| `{row['held_out_task_id']}` | {row['occupation']} | "
            f"{row['base']:.3f} | {row[args.lane]:.3f} | {row['delta']:+.3f} | "
            f"{row['artifact_validation_passed']} | {', '.join(row['artifact_issues'])} |"
        )
    (run_dir / f"gate_{args.lane}.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({k: gate[k] for k in gate if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
