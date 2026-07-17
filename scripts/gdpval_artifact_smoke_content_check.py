"""Judge base vs repaired full outputs for the GDPval artifact-smoke tail.

This is deliberately labeled as a repair-validation content check, not a clean
promotion batch: the full outputs come from the artifact-smoke repair run after
two cleaner gaps were discovered. It answers a narrower question:

  On the remaining GDPval text-only artifact prompts, does the current full
  factory lane still look stronger than a fresh base output while preserving
  artifact validation?

Stages are split so the 4B generator and 12B judge do not need to be resident at
the same time:

  PYTHONPATH=src .venv/bin/python scripts/gdpval_artifact_smoke_content_check.py \
    docs/runs/gdpval_artifact_smoke_20260627_v2_repair --stage generate-base

  LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src \
    .venv/bin/python scripts/gdpval_artifact_smoke_content_check.py \
    docs/runs/gdpval_artifact_smoke_20260627_v2_repair --stage judge
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import statistics
import sys
from pathlib import Path
from typing import Any

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import judge_rubric  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdpval_factory_batch import stable_hash  # noqa: E402


DEFAULT_JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")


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
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def task_index() -> dict[str, dict[str, Any]]:
    from datasets import load_dataset

    return {
        task["task_id"]: dict(task)
        for task in load_dataset("openai/gdpval", split="train")
        if not task["reference_files"]
    }


def delivery_note_from_artifacts(artifacts: dict[str, str] | None) -> str:
    artifacts = artifacts or {}
    if not artifacts:
        return "FILE DELIVERY: No external file artifact was produced; this is plain text only."
    parts = [f"{kind.upper()}={path}" for kind, path in sorted(artifacts.items())]
    return "FILE DELIVERY: Real file artifact(s) were produced: " + "; ".join(parts)


def full_deliverable(rec: dict[str, Any]) -> str:
    return delivery_note_from_artifacts(rec.get("artifacts")) + "\n\n" + rec.get("deliverable", "")


def base_deliverable(row: dict[str, Any]) -> str:
    return delivery_note_from_artifacts({}) + "\n\n" + row.get("deliverable", "")


def unload_model(llm: TransformersLLM) -> None:
    try:
        llm.set_adapter(None)
    except Exception:
        pass
    del llm
    gc.collect()
    try:
        import torch

        if hasattr(torch, "mps") and torch.backends.mps.is_available():
            torch.mps.empty_cache()
    except Exception:
        pass


def generate_base(args: argparse.Namespace) -> None:
    run_dir = Path(args.run_dir)
    full_records = load_jsonl(run_dir / "records.jsonl")
    out_path = run_dir / "base_outputs.jsonl"
    existing = load_jsonl(out_path) if args.resume else []
    done = {row["held_out_task_id"] for row in existing}
    pending = [rec for rec in full_records if rec["held_out_task_id"] not in done]
    if args.case_limit:
        pending = pending[:args.case_limit]
    if not pending:
        print("no pending base generations")
        return

    model = full_records[0]["model"] if full_records else "google/gemma-4-E4B-it"
    print(f"loading base generator {model}", flush=True)
    llm = TransformersLLM(ModelConfig(name=model, device="auto", temperature=0.0,
                                      max_new_tokens=args.max_new_tokens))
    print(f"generator loaded on {llm.device}", flush=True)
    for idx, rec in enumerate(pending, 1):
        print(f"[{idx}/{len(pending)}] base {rec['held_out_task_id'][:8]}", flush=True)
        text = llm.generate(chat(llm, rec["prompt"]), max_new_tokens=args.max_new_tokens)
        row = {
            "model": model,
            "occupation": rec["occupation"],
            "held_out_task_id": rec["held_out_task_id"],
            "held_out_prompt_hash": stable_hash(rec["prompt"]),
            "prompt": rec["prompt"],
            "deliverable": text,
        }
        with out_path.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
    unload_model(llm)
    print(f"wrote {out_path}")


def judge(args: argparse.Namespace) -> None:
    run_dir = Path(args.run_dir)
    full_records = {rec["held_out_task_id"]: rec for rec in load_jsonl(run_dir / "records.jsonl")}
    base_rows = {row["held_out_task_id"]: row for row in load_jsonl(run_dir / "base_outputs.jsonl")}
    out_path = run_dir / "content_judge.jsonl"
    existing = load_jsonl(out_path) if args.resume else []
    done = {row["held_out_task_id"] for row in existing}
    task_by_id = task_index()
    pending = [tid for tid in full_records if tid in base_rows and tid not in done]
    if args.case_limit:
        pending = pending[:args.case_limit]
    if not pending:
        aggregate(existing, run_dir, args)
        print("no pending content judgements")
        return

    print(f"loading judge {args.judge_model}", flush=True)
    llm = TransformersLLM(ModelConfig(name=args.judge_model, device="auto", temperature=0.0,
                                      max_new_tokens=args.judge_max_new_tokens))
    print(f"judge loaded on {llm.device}", flush=True)

    def gen(prompt: str) -> str:
        return llm.generate(chat(llm, prompt), max_new_tokens=args.judge_max_new_tokens)

    rows = list(existing)
    for idx, tid in enumerate(pending, 1):
        full = full_records[tid]
        base = base_rows[tid]
        task = task_by_id[tid]
        rubric = json.loads(task["rubric_json"] or "[]")
        print(f"[{idx}/{len(pending)}] judge {tid[:8]}", flush=True)
        base_judged = judge_rubric(base_deliverable(base), rubric, gen)
        full_judged = judge_rubric(full_deliverable(full), rubric, gen)
        row = {
            "model": full["model"],
            "judge": args.judge_model,
            "occupation": full["occupation"],
            "held_out_task_id": tid,
            "base_score": base_judged["score"],
            "full_score": full_judged["score"],
            "delta": round(full_judged["score"] - base_judged["score"], 3),
            "artifact_validation": full.get("artifact_validation"),
            "base": base_judged,
            "full": full_judged,
        }
        with out_path.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        rows.append(row)
        aggregate(rows, run_dir, args)
        print(f"  base={row['base_score']:.3f} full={row['full_score']:.3f} delta={row['delta']:+.3f}",
              flush=True)
    unload_model(llm)
    print(f"wrote {run_dir / 'content_judge_summary.md'}")


def aggregate(rows: list[dict[str, Any]], run_dir: Path, args: argparse.Namespace) -> None:
    if not rows:
        return
    deltas = [row["delta"] for row in rows]
    base_scores = [row["base_score"] for row in rows]
    full_scores = [row["full_score"] for row in rows]
    wins = sum(delta > args.eps for delta in deltas)
    losses = sum(delta < -args.eps for delta in deltas)
    ties = len(deltas) - wins - losses
    artifact_failures = sum(
        row.get("artifact_validation", {}).get("passed") is False
        for row in rows
    )
    mean_delta = round(sum(deltas) / len(deltas), 3)
    median_delta = round(statistics.median(deltas), 3)
    loss_fraction = round(losses / len(deltas), 3)
    content_gate = mean_delta > 0 and median_delta > 0 and loss_fraction <= args.max_loss_fraction
    artifact_gate = artifact_failures == 0
    summary = {
        "run_dir": str(run_dir),
        "model": rows[0]["model"],
        "judge": args.judge_model,
        "n": len(rows),
        "base_mean": round(sum(base_scores) / len(base_scores), 3),
        "full_mean": round(sum(full_scores) / len(full_scores), 3),
        "mean_delta": mean_delta,
        "median_delta": median_delta,
        "wins": wins,
        "losses": losses,
        "ties": ties,
        "eps": args.eps,
        "loss_fraction": loss_fraction,
        "max_loss_fraction": args.max_loss_fraction,
        "artifact_failures": artifact_failures,
        "content_gate_passed": content_gate,
        "artifact_gate_passed": artifact_gate,
        "combined_gate_passed": content_gate and artifact_gate,
        "claim_scope": (
            "repair-validation tail check; not a clean promotion batch because "
            "full outputs come from the artifact-smoke repair run"
        ),
    }
    (run_dir / "content_judge_summary.json").write_text(json.dumps(summary, indent=2))

    lines = [
        "# GDPval Artifact-Smoke Content Check",
        "",
        f"Run: `{run_dir}`",
        f"Judge: `{args.judge_model}`",
        "",
        "Scope: repair-validation tail check, not a clean promotion batch.",
        "",
        f"- Cases: `{len(rows)}`",
        f"- Base mean: `{summary['base_mean']:.3f}`",
        f"- Full mean: `{summary['full_mean']:.3f}`",
        f"- Mean delta: `{mean_delta:+.3f}`",
        f"- Median delta: `{median_delta:+.3f}`",
        f"- Wins/losses/ties: `{wins}/{losses}/{ties}`",
        f"- Loss fraction: `{loss_fraction:.3f}`",
        f"- Artifact failures: `{artifact_failures}`",
        f"- Content gate passed: `{content_gate}`",
        f"- Artifact gate passed: `{artifact_gate}`",
        f"- Combined gate passed: `{content_gate and artifact_gate}`",
        "",
        "| task | occupation | base | full | delta | artifact ok |",
        "|---|---|---:|---:|---:|---|",
    ]
    for row in rows:
        artifact_ok = row.get("artifact_validation", {}).get("passed")
        lines.append(
            f"| `{row['held_out_task_id']}` | {row['occupation']} | "
            f"{row['base_score']:.3f} | {row['full_score']:.3f} | "
            f"{row['delta']:+.3f} | {artifact_ok} |"
        )
    (run_dir / "content_judge_summary.md").write_text("\n".join(lines) + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--stage", choices=["generate-base", "judge", "all"], default="all")
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    ap.add_argument("--case-limit", type=int, default=0)
    ap.add_argument("--max-new-tokens", type=int, default=750)
    ap.add_argument("--judge-model", default=DEFAULT_JUDGE)
    ap.add_argument("--judge-max-new-tokens", type=int, default=600)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--max-loss-fraction", type=float, default=0.25)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    if args.stage in {"generate-base", "all"}:
        generate_base(args)
    if args.stage in {"judge", "all"}:
        judge(args)


if __name__ == "__main__":
    main()
