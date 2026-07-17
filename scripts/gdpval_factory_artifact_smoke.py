"""Fresh artifact-only GDPval smoke test for the full factory lane.

The clean v3/v4 content runs proved local system-level improvement but failed
artifact promotion. This script validates the current document/tooling path on
never-used text-only GDPval prompts without adapter training and without
claiming a new weights-learning result.

Examples:

  PYTHONPATH=src .venv/bin/python scripts/gdpval_factory_artifact_smoke.py \
    --make-manifest \
    --manifest docs/runs/gdpval_artifact_smoke_manifest_20260627.json \
    --case-limit 16

  PYTHONPATH=src .venv/bin/python scripts/gdpval_factory_artifact_smoke.py \
    --manifest docs/runs/gdpval_artifact_smoke_manifest_20260627.json \
    --out-dir docs/runs/gdpval_artifact_smoke_20260627
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdpval_factory_batch import (  # noqa: E402
    clean_artifact_markdown,
    create_artifacts,
    ensure_source_urls,
    generate_lane,
    requested_artifacts,
    slug,
    stable_hash,
    validate_artifact_output,
)
from gdpval_factory_proof import retrieve_sources, skill_text, structural_score  # noqa: E402


DEFAULT_MODEL = "google/gemma-4-E4B-it"
DEFAULT_MANIFEST = "docs/runs/gdpval_artifact_smoke_manifest_20260627.json"
DEFAULT_OUT_DIR = "docs/runs/gdpval_artifact_smoke_20260627"
ORIGINAL_PROOF_IDS = {
    # Original focused proof held-outs and sibling training tasks. They predate
    # the batch manifests, so exclude them explicitly from "never-used" smoke.
    "f84ea6ac-8f9f-428c-b96c-d0884e30f7c7",
    "401a07f1-d57e-4bb0-889b-22de8c900f0e",
    "a328feea-47db-4856-b4be-2bdc63dd88fb",
    "27e8912c-8bd5-44ba-ad87-64066ea05264",
    "afe56d05-dac8-47d7-a233-ad1d035ca5bd",
    "9a8c8e28-ce76-408b-83c3-488422892e58",
}


def load_text_tasks() -> list[dict[str, Any]]:
    from datasets import load_dataset

    return [dict(t) for t in load_dataset("openai/gdpval", split="train") if not t["reference_files"]]


def task_index() -> dict[str, dict[str, Any]]:
    return {task["task_id"]: task for task in load_text_tasks()}


def used_task_ids(manifest_glob: str) -> set[str]:
    used = set(ORIGINAL_PROOF_IDS)
    for path in Path().glob(manifest_glob):
        manifest = json.loads(path.read_text())
        for case in manifest.get("cases", []):
            used.add(case["held_out_task_id"])
            used.update(case.get("sibling_train_ids", []))
    return used


def make_manifest(args: argparse.Namespace) -> None:
    used = used_task_ids(args.exclude_manifest_glob)
    tasks = sorted(load_text_tasks(), key=lambda t: (t["occupation"], t["task_id"]))
    fresh = [task for task in tasks if task["task_id"] not in used]
    if args.case_limit:
        fresh = fresh[:args.case_limit]
    cases = [
        {
            "occupation": task["occupation"],
            "held_out_task_id": task["task_id"],
            "held_out_prompt_hash": stable_hash(task["prompt"]),
            "held_out_rubric_hash": stable_hash(task["rubric_json"] or ""),
            "requested_artifacts": requested_artifacts(task["prompt"]),
        }
        for task in fresh
    ]
    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "dataset": "openai/gdpval",
        "split": "train",
        "text_only": True,
        "purpose": "fresh artifact-only smoke test; no adapter training; no content promotion claim",
        "selection_rule": (
            "Select text-only GDPval tasks whose task IDs are not present in the "
            "2026-06-27 batch manifests and not in the original two-case proof."
        ),
        "exclude_manifest_glob": args.exclude_manifest_glob,
        "cases": cases,
    }
    path = Path(args.manifest)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2))
    print(f"wrote manifest: {path} ({len(cases)} fresh artifact-smoke cases)")


def load_existing(path: Path) -> tuple[list[dict[str, Any]], set[str]]:
    if not path.exists():
        return [], set()
    records = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    return records, {rec["held_out_task_id"] for rec in records}


def aggregate(records: list[dict[str, Any]], out_dir: Path, manifest: dict[str, Any]) -> None:
    failures = [rec for rec in records if not rec["artifact_validation"]["passed"]]
    artifact_counts = Counter(kind for rec in records for kind in rec["requested_artifacts"])
    issue_counts = Counter(issue for rec in failures for issue in rec["artifact_validation"]["issues"])
    structural_scores = [rec["score"]["structural_score"] for rec in records]
    summary = {
        "manifest_model": manifest["model"],
        "n_cases_run": len(records),
        "n_cases_manifest": len(manifest["cases"]),
        "artifact_validation_failures": len(failures),
        "artifact_gate_passed": len(failures) == 0 and len(records) == len(manifest["cases"]),
        "requested_artifact_counts": dict(sorted(artifact_counts.items())),
        "issue_counts": dict(sorted(issue_counts.items())),
        "mean_structural_score": round(sum(structural_scores) / len(structural_scores), 3)
        if structural_scores else None,
        "cases": [
            {
                "occupation": rec["occupation"],
                "held_out_task_id": rec["held_out_task_id"],
                "requested_artifacts": rec["requested_artifacts"],
                "artifact_validation": rec["artifact_validation"],
                "structural_score": rec["score"]["structural_score"],
            }
            for rec in records
        ],
        "verdict": "artifact_smoke_complete"
        if len(records) == len(manifest["cases"]) else "artifact_smoke_incomplete",
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))

    lines = [
        "# GDPval Artifact Smoke",
        "",
        f"Model: `{manifest['model']}`",
        f"Cases run: `{len(records)}` of `{len(manifest['cases'])}`",
        f"Artifact validation failures: `{len(failures)}`",
        f"Artifact gate passed: `{summary['artifact_gate_passed']}`",
        f"Mean structural score: `{summary['mean_structural_score']}`",
        "",
        "## Requested Artifacts",
        "",
    ]
    for kind, count in sorted(artifact_counts.items()):
        lines.append(f"- `{kind}`: `{count}`")
    if issue_counts:
        lines.extend(["", "## Issues", ""])
        for issue, count in sorted(issue_counts.items()):
            lines.append(f"- `{issue}`: `{count}`")
    lines.extend([
        "",
        "## Cases",
        "",
        "| task | occupation | requested | artifact ok | issues | structural |",
        "|---|---|---|---|---|---:|",
    ])
    for rec in records:
        validation = rec["artifact_validation"]
        lines.append(
            f"| `{rec['held_out_task_id']}` | {rec['occupation']} | "
            f"{', '.join(rec['requested_artifacts'])} | {validation['passed']} | "
            f"{', '.join(validation['issues'])} | {rec['score']['structural_score']:.3f} |"
        )
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n")


def run(args: argparse.Namespace) -> None:
    manifest = json.loads(Path(args.manifest).read_text())
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest_snapshot.json").write_text(json.dumps(manifest, indent=2))
    records_path = out_dir / "records.jsonl"
    records, done = load_existing(records_path) if args.resume else ([], set())

    cases = [case for case in manifest["cases"] if case["held_out_task_id"] not in done]
    if args.case_limit:
        cases = cases[:args.case_limit]
    if not cases:
        aggregate(records, out_dir, manifest)
        print("no pending artifact-smoke cases")
        return

    tasks_by_id = task_index()
    print(f"loading model: {manifest['model']}", flush=True)
    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=manifest["model"], device="auto", temperature=0.0,
                                      max_new_tokens=args.max_new_tokens))
    print(f"loaded on {llm.device} in {time.time() - t0:.1f}s", flush=True)

    for idx, case in enumerate(cases, 1):
        task = tasks_by_id[case["held_out_task_id"]]
        rubric = json.loads(task["rubric_json"] or "[]")
        print(f"\n[case {idx}/{len(cases)}] {case['occupation']} {task['task_id']}", flush=True)
        sources, sources_text, source_kind = retrieve_sources(
            args.source_kind,
            args.source_query,
            task["prompt"],
            args.source_count,
            args.since_year,
        )
        if source_kind:
            print(f"  retrieval: {source_kind} ({len(sources)} sources)", flush=True)

        text = generate_lane(
            llm,
            task["prompt"],
            adapter=None,
            skill=skill_text(args.skill),
            sources_text=sources_text,
            lane="full",
            max_new_tokens=args.max_new_tokens,
        )
        text = clean_artifact_markdown(text)
        text = ensure_source_urls(text, task["prompt"], sources)
        artifacts = create_artifacts(
            text,
            task["prompt"],
            out_dir,
            f"{slug(case['occupation'])}_{task['task_id'][:8]}_full",
        )
        validation = validate_artifact_output(task["prompt"], text, artifacts)
        rec = {
            "model": manifest["model"],
            "occupation": case["occupation"],
            "held_out_task_id": task["task_id"],
            "held_out_prompt_hash": stable_hash(task["prompt"]),
            "held_out_rubric_hash": stable_hash(task["rubric_json"] or ""),
            "prompt": task["prompt"],
            "source_kind": source_kind,
            "sources": sources,
            "skill_profile": args.skill,
            "requested_artifacts": requested_artifacts(task["prompt"]),
            "deliverable": text,
            "artifacts": artifacts,
            "artifact_validation": validation,
            "score": structural_score(
                text,
                has_docx="docx" in artifacts,
                has_pdf="pdf" in artifacts,
                has_xlsx="xlsx" in artifacts,
                has_pptx="pptx" in artifacts,
                rubric=rubric,
            ),
        }
        with records_path.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        records.append(rec)
        aggregate(records, out_dir, manifest)
        print(f"  artifact_ok={validation['passed']} issues={validation['issues']}", flush=True)

    aggregate(records, out_dir, manifest)
    print(f"\nwrote {out_dir / 'summary.md'}")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--make-manifest", action="store_true")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--case-limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    ap.add_argument("--max-new-tokens", type=int, default=750)
    ap.add_argument("--skill", choices=["research_table", "generic_doc"], default="generic_doc")
    ap.add_argument("--source-kind", choices=["auto", "academic", "web", "none"], default="auto")
    ap.add_argument("--source-query", default="")
    ap.add_argument("--source-count", type=int, default=5)
    ap.add_argument("--since-year", type=int, default=2020)
    ap.add_argument("--exclude-manifest-glob", default="docs/runs/gdpval_batch_manifest_20260627*.json")
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    if args.make_manifest:
        make_manifest(args)
    else:
        run(args)


if __name__ == "__main__":
    main()
