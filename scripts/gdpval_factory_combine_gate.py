"""Combine GDPval factory gate reports across frozen batch runs.

This is for anti-overfit reporting: each input run has already been judged and
gated independently, and this script creates a single aggregate view without
modifying the source run artifacts.

Example:

  PYTHONPATH=src .venv/bin/python scripts/gdpval_factory_combine_gate.py \
    docs/runs/gdpval_batch_gemma4_clean_v3_policy_off \
    docs/runs/gdpval_batch_gemma4_clean_v4_policy_off \
    --lane full \
    --out-json docs/runs/gdpval_clean_v3_v4_combined_gate_full.json \
    --out-md docs/runs/gdpval_clean_v3_v4_combined_gate_full.md
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any


def load_gate(run_dir: Path, lane: str) -> dict[str, Any]:
    path = run_dir / f"gate_{lane}.json"
    if not path.exists():
        raise FileNotFoundError(f"missing gate file: {path}")
    return json.loads(path.read_text())


def combine(args: argparse.Namespace) -> dict[str, Any]:
    rows = []
    for raw in args.run_dirs:
        run_dir = Path(raw)
        gate = load_gate(run_dir, args.lane)
        for row in gate["rows"]:
            rows.append({**row, "run_dir": str(run_dir)})

    if not rows:
        raise RuntimeError("no rows found in input gates")

    deltas = [row["delta"] for row in rows]
    base_scores = [row["base"] for row in rows]
    lane_scores = [row[args.lane] for row in rows]
    wins = sum(delta > args.eps for delta in deltas)
    losses = sum(delta < -args.eps for delta in deltas)
    artifact_failures = sum(row["artifact_validation_passed"] is False for row in rows)

    mean_delta = round(sum(deltas) / len(deltas), 3)
    median_delta = round(statistics.median(deltas), 3)
    loss_fraction = round(losses / len(deltas), 3)
    artifact_failure_fraction = round(artifact_failures / len(rows), 3)
    content_gate = (
        mean_delta > 0
        and median_delta > 0
        and loss_fraction <= args.max_loss_fraction
    )
    artifact_gate = artifact_failures <= args.allow_artifact_failures

    return {
        "run_dirs": [str(Path(raw)) for raw in args.run_dirs],
        "lane": args.lane,
        "n": len(rows),
        "base_mean": round(sum(base_scores) / len(base_scores), 3),
        f"{args.lane}_mean": round(sum(lane_scores) / len(lane_scores), 3),
        "mean_delta": mean_delta,
        "median_delta": median_delta,
        "wins": wins,
        "losses": losses,
        "ties": len(rows) - wins - losses,
        "eps": args.eps,
        "loss_fraction": loss_fraction,
        "max_loss_fraction": args.max_loss_fraction,
        "artifact_failures": artifact_failures,
        "artifact_failure_fraction": artifact_failure_fraction,
        "allow_artifact_failures": args.allow_artifact_failures,
        "content_gate_passed": content_gate,
        "artifact_gate_passed": artifact_gate,
        "promotion_gate_passed": content_gate and artifact_gate,
        "rows": rows,
    }


def write_markdown(gate: dict[str, Any], path: Path) -> None:
    lane = gate["lane"]
    lines = [
        "# GDPval Combined Factory Gate",
        "",
        f"Lane: `{lane}`",
        "",
        "Input runs:",
        "",
    ]
    for run_dir in gate["run_dirs"]:
        lines.append(f"- `{run_dir}`")
    lines.extend([
        "",
        "## Aggregate",
        "",
        f"- Cases: `{gate['n']}`",
        f"- Base mean: `{gate['base_mean']:.3f}`",
        f"- {lane} mean: `{gate[f'{lane}_mean']:.3f}`",
        f"- Mean delta: `{gate['mean_delta']:+.3f}`",
        f"- Median delta: `{gate['median_delta']:+.3f}`",
        f"- Wins/losses/ties: `{gate['wins']}/{gate['losses']}/{gate['ties']}`",
        f"- Loss fraction: `{gate['loss_fraction']:.3f}`",
        f"- Artifact validation failures: `{gate['artifact_failures']}` "
        f"(`{gate['artifact_failure_fraction']:.3f}`)",
        f"- Content gate passed: `{gate['content_gate_passed']}`",
        f"- Artifact gate passed: `{gate['artifact_gate_passed']}`",
        f"- Promotion gate passed: `{gate['promotion_gate_passed']}`",
        "",
        "## Rows",
        "",
        "| run | task | occupation | base | lane | delta | artifact ok | issues |",
        "|---|---|---|---:|---:|---:|---|---|",
    ])
    for row in gate["rows"]:
        issues = ", ".join(row["artifact_issues"])
        lines.append(
            f"| `{Path(row['run_dir']).name}` | `{row['held_out_task_id']}` | "
            f"{row['occupation']} | {row['base']:.3f} | {row[lane]:.3f} | "
            f"{row['delta']:+.3f} | {row['artifact_validation_passed']} | {issues} |"
        )
    path.write_text("\n".join(lines) + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dirs", nargs="+")
    ap.add_argument("--lane", default="full")
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--max-loss-fraction", type=float, default=0.25)
    ap.add_argument("--allow-artifact-failures", type=int, default=0)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-md", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    gate = combine(args)
    out_json = Path(args.out_json)
    out_md = Path(args.out_md)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(gate, indent=2))
    write_markdown(gate, out_md)
    print(json.dumps({k: gate[k] for k in gate if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
