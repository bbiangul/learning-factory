"""Run the real-user external-validity proof gates as one pipeline."""
from __future__ import annotations

import argparse
import json
import shlex
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_external_validity_status_audit import (
        audit_external_validity_status,
        load_json,
        write_markdown as write_external_markdown,
    )
    from scripts.domain_learning_real_user_pack_audit import (
        audit_real_user_pack,
        write_markdown as write_pack_markdown,
    )
    from scripts.domain_learning_real_user_proof_admission_audit import (
        audit_real_user_proof_admission,
        write_markdown as write_admission_markdown,
    )
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_external_validity_status_audit import (
        audit_external_validity_status,
        load_json,
        write_markdown as write_external_markdown,
    )
    from domain_learning_real_user_pack_audit import (
        audit_real_user_pack,
        write_markdown as write_pack_markdown,
    )
    from domain_learning_real_user_proof_admission_audit import (
        audit_real_user_proof_admission,
        write_markdown as write_admission_markdown,
    )


DEFAULT_GOAL_STATUS = "docs/runs/v36_goal_status_audit_20260630.json"
DEFAULT_BLIND_REVIEW_CONSENSUS = "docs/runs/v114_blind_review_consensus_hardened_20260630.json"
DEFAULT_MODEL = "google/gemma-4-E4B-it"


def _write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def _load_optional_json(path: Path | None) -> dict[str, Any] | None:
    if path is None:
        return None
    return json.loads(path.read_text())


def _cmd(parts: list[str | Path]) -> str:
    return " ".join(shlex.quote(str(part)) for part in parts)


def _pack_root(pack_dir: Path) -> Path:
    return pack_dir.parent if pack_dir.parent != Path("") else Path(".")


def build_next_commands(pack_dir: Path, out_dir: Path, *, model: str = DEFAULT_MODEL) -> dict[str, str]:
    manifest = out_dir / "domain_manifest.json"
    run_dir = out_dir / "domain_run"
    matrix = out_dir / "domain_proof_matrix.json"
    proof_audit = out_dir / "domain_proof_audit.json"
    pipeline = out_dir / "real_user_external_pipeline.json"
    script = Path("scripts/domain_learning_real_user_proof_pipeline.py")
    return {
        "make_manifest": _cmd([
            "PYTHONPATH=src",
            ".venv/bin/python",
            "scripts/domain_learning_trial.py",
            "--pack",
            pack_dir,
            "--manifest",
            manifest,
            "--model",
            model,
            "--make-manifest",
        ]),
        "run_trial": _cmd([
            "PYTHONPATH=src",
            ".venv/bin/python",
            "scripts/domain_learning_trial.py",
            "--pack",
            pack_dir,
            "--manifest",
            manifest,
            "--out-dir",
            run_dir,
            "--model",
            model,
            "--no-resume",
        ]),
        "build_matrix": _cmd([
            "PYTHONPATH=src",
            ".venv/bin/python",
            "scripts/domain_learning_proof_matrix.py",
            run_dir,
            "--out",
            matrix,
        ]),
        "proof_audit": _cmd([
            "PYTHONPATH=src",
            ".venv/bin/python",
            "scripts/domain_learning_proof_audit.py",
            matrix,
            "--pack-root",
            _pack_root(pack_dir),
            "--out",
            proof_audit,
        ]),
        "rerun_pipeline_with_artifacts": _cmd([
            "PYTHONPATH=src",
            ".venv/bin/python",
            script,
            "--pack-dir",
            pack_dir,
            "--out-dir",
            out_dir,
            "--matrix",
            matrix,
            "--proof-audit",
            proof_audit,
        ]),
        "pipeline_artifact": str(pipeline),
    }


def _pipeline_status(
    pack_intake: dict[str, Any],
    proof_admission: dict[str, Any],
    external_status: dict[str, Any],
    *,
    matrix_present: bool,
    proof_audit_present: bool,
) -> str:
    if external_status.get("goal_complete"):
        return "real_user_external_validity_complete"
    if proof_admission.get("goal_requirement_satisfied"):
        return "real_user_proof_admitted_external_validity_open"
    if pack_intake.get("goal_requirement_satisfied") and not (matrix_present and proof_audit_present):
        return "real_user_pack_ready_for_proof_run"
    return "real_user_pipeline_not_ready"


def _next_action(status: str) -> str:
    if status == "real_user_external_validity_complete":
        return "The real-user same-pack proof and external-validity overlay passed."
    if status == "real_user_proof_admitted_external_validity_open":
        return "Real-user proof admission passed; complete any remaining external-validity gate such as blind human/expert consensus."
    if status == "real_user_pack_ready_for_proof_run":
        return "Run the ready pack through the trial, proof matrix, proof audit, then rerun this pipeline with those artifacts."
    return "Fix the pack intake and proof-admission failures before making any external-validity claim."


def run_pipeline(
    *,
    pack_dir: Path,
    out_dir: Path,
    goal_status_path: Path = Path(DEFAULT_GOAL_STATUS),
    blind_review_consensus_path: Path = Path(DEFAULT_BLIND_REVIEW_CONSENSUS),
    matrix_path: Path | None = None,
    proof_audit_path: Path | None = None,
    min_training_examples: int = 8,
    min_heldout_tasks: int = 16,
    min_source_files: int = 2,
    min_prompt_words: int = 8,
    min_rubric_items: int = 2,
    min_heldout_cases: int = 16,
    model: str = DEFAULT_MODEL,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)

    pack_intake = audit_real_user_pack(
        pack_dir,
        min_training_examples=min_training_examples,
        min_heldout_tasks=min_heldout_tasks,
        min_source_files=min_source_files,
        min_prompt_words=min_prompt_words,
        min_rubric_items=min_rubric_items,
    )
    pack_intake_path = out_dir / "real_user_pack_intake_audit.json"
    _write_json(pack_intake, pack_intake_path)
    write_pack_markdown(pack_intake, pack_intake_path.with_suffix(".md"))

    matrix = _load_optional_json(matrix_path)
    proof_audit = _load_optional_json(proof_audit_path)
    proof_admission = audit_real_user_proof_admission(
        pack_intake,
        matrix,
        proof_audit,
        min_heldout_cases=min_heldout_cases,
    )
    proof_admission_path = out_dir / "real_user_proof_admission_audit.json"
    _write_json(proof_admission, proof_admission_path)
    write_admission_markdown(proof_admission, proof_admission_path.with_suffix(".md"))

    external_status = audit_external_validity_status(
        load_json(goal_status_path),
        load_json(blind_review_consensus_path),
        pack_intake,
        proof_admission,
    )
    external_status_path = out_dir / "external_validity_status_audit.json"
    _write_json(external_status, external_status_path)
    write_external_markdown(external_status, external_status_path.with_suffix(".md"))

    status = _pipeline_status(
        pack_intake,
        proof_admission,
        external_status,
        matrix_present=matrix is not None,
        proof_audit_present=proof_audit is not None,
    )
    commands = build_next_commands(pack_dir, out_dir, model=model)
    payload = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "passed": status == "real_user_external_validity_complete",
        "goal_complete": bool(external_status.get("goal_complete")),
        "pack_dir": str(pack_dir),
        "model": model,
        "inputs": {
            "goal_status": str(goal_status_path),
            "blind_review_consensus": str(blind_review_consensus_path),
            "matrix": str(matrix_path) if matrix_path else None,
            "proof_audit": str(proof_audit_path) if proof_audit_path else None,
        },
        "artifacts": {
            "pack_intake": str(pack_intake_path),
            "pack_intake_markdown": str(pack_intake_path.with_suffix(".md")),
            "proof_admission": str(proof_admission_path),
            "proof_admission_markdown": str(proof_admission_path.with_suffix(".md")),
            "external_validity_status": str(external_status_path),
            "external_validity_status_markdown": str(external_status_path.with_suffix(".md")),
            "pipeline": str(out_dir / "real_user_external_pipeline.json"),
            "pipeline_markdown": str(out_dir / "real_user_external_pipeline.md"),
        },
        "child_statuses": {
            "pack_intake": {
                "status": pack_intake.get("status"),
                "passed": pack_intake.get("passed"),
                "goal_requirement_satisfied": pack_intake.get("goal_requirement_satisfied"),
            },
            "proof_admission": {
                "status": proof_admission.get("status"),
                "passed": proof_admission.get("passed"),
                "goal_requirement_satisfied": proof_admission.get("goal_requirement_satisfied"),
            },
            "external_validity": {
                "status": external_status.get("status"),
                "goal_complete": external_status.get("goal_complete"),
                "open_requirements": external_status.get("open_requirements", []),
            },
        },
        "next_action": _next_action(status),
        "next_commands": commands,
        "caveats": [
            "This pipeline is an orchestrator, not a shortcut: V42 still checks that every proof run manifest uses the same pack that passed intake.",
            "If heldout_tasks.json uses a domain id different from the pack folder name, proof_audit may need a matching pack_root/domain layout.",
            "A template, synthetic, or placeholder pack cannot satisfy the real-user external-validity requirement.",
        ],
    }

    pipeline_path = out_dir / "real_user_external_pipeline.json"
    _write_json(payload, pipeline_path)
    write_markdown(payload, pipeline_path.with_suffix(".md"))
    return payload


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Real User External Proof Pipeline",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Pack: `{payload['pack_dir']}`",
        f"- Model: `{payload['model']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Child Gates",
        "",
        "| gate | status | passed | goal requirement |",
        "|---|---|---:|---:|",
    ]
    for name, child in payload["child_statuses"].items():
        lines.append(
            f"| `{name}` | `{child.get('status')}` | `{child.get('passed', child.get('goal_complete'))}` | "
            f"`{child.get('goal_requirement_satisfied', child.get('goal_complete'))}` |"
        )
    lines.extend([
        "",
        "## Artifacts",
        "",
    ])
    for name, artifact_path in payload["artifacts"].items():
        lines.append(f"- `{name}`: `{artifact_path}`")
    lines.extend([
        "",
        "## Next Commands",
        "",
        "```bash",
    ])
    for name, command in payload["next_commands"].items():
        if name.endswith("_artifact"):
            continue
        lines.append(f"# {name}")
        lines.append(command)
        lines.append("")
    lines.extend([
        "```",
        "",
        "## Caveats",
        "",
    ])
    for caveat in payload["caveats"]:
        lines.append(f"- {caveat}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--goal-status", default=DEFAULT_GOAL_STATUS)
    ap.add_argument("--blind-review-consensus", default=DEFAULT_BLIND_REVIEW_CONSENSUS)
    ap.add_argument("--matrix")
    ap.add_argument("--proof-audit")
    ap.add_argument("--min-training-examples", type=int, default=8)
    ap.add_argument("--min-heldout-tasks", type=int, default=16)
    ap.add_argument("--min-source-files", type=int, default=2)
    ap.add_argument("--min-prompt-words", type=int, default=8)
    ap.add_argument("--min-rubric-items", type=int, default=2)
    ap.add_argument("--min-heldout-cases", type=int, default=16)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    args = ap.parse_args()

    payload = run_pipeline(
        pack_dir=Path(args.pack_dir),
        out_dir=Path(args.out_dir),
        goal_status_path=Path(args.goal_status),
        blind_review_consensus_path=Path(args.blind_review_consensus),
        matrix_path=Path(args.matrix) if args.matrix else None,
        proof_audit_path=Path(args.proof_audit) if args.proof_audit else None,
        min_training_examples=args.min_training_examples,
        min_heldout_tasks=args.min_heldout_tasks,
        min_source_files=args.min_source_files,
        min_prompt_words=args.min_prompt_words,
        min_rubric_items=args.min_rubric_items,
        min_heldout_cases=args.min_heldout_cases,
        model=args.model,
    )
    print(f"wrote {payload['artifacts']['pipeline']}")
    print(f"wrote {payload['artifacts']['pipeline_markdown']}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
