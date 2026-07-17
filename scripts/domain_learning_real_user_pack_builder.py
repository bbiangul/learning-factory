"""Assemble and preflight a real/anonymized user-domain pack from an inbox."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_real_user_pack_audit import (
        audit_real_user_pack,
        write_markdown as write_pack_audit_markdown,
    )
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_real_user_pack_audit import (
        audit_real_user_pack,
        write_markdown as write_pack_audit_markdown,
    )


DEFAULT_INBOX_DIR = "docs/runs/v53_real_user_pack_builder_20260630/inbox"
DEFAULT_OUT_DIR = "docs/runs/v53_real_user_pack_builder_20260630"
SOURCE_README_TEXT = (
    "# Source Files\n\n"
    "Replace with real/anonymized `.md` or `.pdf` source files. "
    "For text sources, provide at least 40 words per file and at least "
    "100 total source words across the pack; do not duplicate the same source "
    "content under multiple filenames.\n"
)


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def _write_if_missing(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(text)


def write_inbox_readme(inbox_dir: Path) -> None:
    lines = [
        "# Real User Pack Builder Inbox",
        "",
        "Use this folder to assemble an authorized real/anonymized domain pack.",
        "",
        "Required files:",
        "",
        "- `user_domain_manifest.json`",
        "- `training_examples.jsonl`",
        "- `heldout_tasks.json`",
        "- `source/` with at least two `.md` or `.pdf` files for the goal proof",
        "",
        "Rules:",
        "",
        "- Training examples may be used for learning.",
        "- Held-out tasks must be frozen before proof and excluded from training.",
        "- Held-out tasks must be GDP-style work samples with action-oriented prompts, requested artifacts, and itemized rubrics.",
        "- Text source files must be substantive: at least 40 words per file, at least 100 total source words, and not near-duplicate copies.",
        "- Remove or replace raw personal identifiers before placing material here.",
        "- Do not use placeholders in the final pack.",
    ]
    _write_if_missing(inbox_dir / "README.md", "\n".join(lines).rstrip() + "\n")


def init_builder_inbox(inbox_dir: Path) -> None:
    inbox_dir.mkdir(parents=True, exist_ok=True)
    (inbox_dir / "source").mkdir(exist_ok=True)
    write_inbox_readme(inbox_dir)
    _write_if_missing(inbox_dir / "source" / "README.md", SOURCE_README_TEXT)
    _write_if_missing(inbox_dir / "user_domain_manifest.json", json.dumps({
        "domain_id": "replace_with_real_domain_id",
        "material_status": "real_anonymized",
        "user_role": "replace_with_user_role",
        "anonymization": {
            "attestation": False,
            "method": "Describe how names, addresses, client identifiers, emails, phone numbers, and sensitive fields were removed or replaced.",
            "removed_identifiers": [],
        },
        "consent": {
            "permission_to_use_for_eval": False,
            "permission_to_train_adapters": False,
        },
        "split_policy": "Heldout tasks are frozen before proof runs and excluded from training examples.",
        "source_origin": "user_supplied",
        "notes": "Replace placeholders before running the final proof.",
    }, indent=2) + "\n")
    _write_if_missing(
        inbox_dir / "training_examples.jsonl",
        json.dumps({
            "id": "train_001",
            "input": "Replace with a real anonymized learning request.",
            "ideal_output": "Replace with the approved answer.",
        }) + "\n",
    )
    _write_if_missing(inbox_dir / "heldout_tasks.json", json.dumps({
        "domain": "replace_with_real_domain_id",
        "tasks": [
            {
                "id": "holdout_001",
                "title": "Replace With Held-Out Task Title",
                "requested_artifacts": ["pdf"],
                "prompt": "Replace with a real anonymized held-out task not used for training.",
                "rubric": ["Replace with expert-reviewable requirements."],
            }
        ],
    }, indent=2) + "\n")


def _copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)


def _copy_source_dir(src_dir: Path, dst_dir: Path) -> None:
    dst_dir.mkdir(parents=True, exist_ok=True)
    for path in sorted(src_dir.iterdir()):
        if not path.is_file():
            continue
        if path.name == "README.md" and path.read_text(errors="ignore") == SOURCE_README_TEXT:
            continue
        _copy_file(path, dst_dir / path.name)


def assemble_pack(
    *,
    inbox_dir: Path,
    pack_dir: Path,
    out_dir: Path,
    overwrite: bool = False,
    min_training_examples: int = 8,
    min_heldout_tasks: int = 16,
    min_source_files: int = 2,
    min_prompt_words: int = 8,
    min_rubric_items: int = 2,
) -> dict[str, Any]:
    init_builder_inbox(inbox_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if pack_dir.exists() and overwrite:
        shutil.rmtree(pack_dir)
    pack_dir.mkdir(parents=True, exist_ok=True)
    (pack_dir / "source").mkdir(exist_ok=True)

    for filename in ["user_domain_manifest.json", "training_examples.jsonl", "heldout_tasks.json", "README.md"]:
        src = inbox_dir / filename
        if src.exists():
            _copy_file(src, pack_dir / filename)
    _copy_source_dir(inbox_dir / "source", pack_dir / "source")

    assembled_files = {
        "user_domain_manifest.json": (pack_dir / "user_domain_manifest.json").exists(),
        "training_examples.jsonl": (pack_dir / "training_examples.jsonl").exists(),
        "heldout_tasks.json": (pack_dir / "heldout_tasks.json").exists(),
        "source/": (pack_dir / "source").exists(),
    }
    try:
        pack_audit = audit_real_user_pack(
            pack_dir,
            min_training_examples=min_training_examples,
            min_heldout_tasks=min_heldout_tasks,
            min_source_files=min_source_files,
            min_prompt_words=min_prompt_words,
            min_rubric_items=min_rubric_items,
        )
    except Exception as exc:  # pragma: no cover - exact parser exceptions vary by malformed input
        pack_audit = {
            "status": "real_user_pack_not_ready",
            "passed": False,
            "goal_requirement_satisfied": False,
            "pack_dir": str(pack_dir),
            "checks": [
                check(
                    "real_user_pack_audit_completed",
                    False,
                    {"error_type": type(exc).__name__, "error": str(exc)},
                )
            ],
            "next_action": "Fix malformed pack files, then rerun the builder.",
        }
    pack_audit_path = out_dir / "real_user_pack_intake_audit.json"
    _write_json(pack_audit, pack_audit_path)
    write_pack_audit_markdown(pack_audit, pack_audit_path.with_suffix(".md"))

    checks = [
        check(
            "builder_inbox_structure_present",
            all((inbox_dir / name).exists() for name in ["source", "user_domain_manifest.json", "training_examples.jsonl", "heldout_tasks.json", "README.md"]),
            {
                "inbox_dir": str(inbox_dir),
                "source_dir": str(inbox_dir / "source"),
                "manifest": str(inbox_dir / "user_domain_manifest.json"),
                "training_examples": str(inbox_dir / "training_examples.jsonl"),
                "heldout_tasks": str(inbox_dir / "heldout_tasks.json"),
            },
        ),
        check(
            "assembled_pack_files_present",
            all(assembled_files.values()),
            {"pack_dir": str(pack_dir), "files": assembled_files},
        ),
        check(
            "real_user_intake_audit_ran",
            pack_audit_path.exists() and pack_audit.get("status") in {"real_user_pack_ready", "real_user_pack_not_ready"},
            {
                "audit_path": str(pack_audit_path),
                "audit_status": pack_audit.get("status"),
                "audit_passed": pack_audit.get("passed"),
            },
        ),
    ]
    machinery_passed = all(item["passed"] for item in checks)
    pack_ready = bool(pack_audit.get("goal_requirement_satisfied"))
    if not machinery_passed:
        status = "real_user_pack_builder_failed"
    elif pack_ready:
        status = "real_user_pack_ready_for_proof"
    else:
        status = "real_user_pack_builder_waiting_for_material"
    payload = {
        "status": status,
        "passed": machinery_passed,
        "goal_complete": False,
        "pack_goal_requirement_satisfied": pack_ready,
        "checks": checks,
        "inbox_dir": str(inbox_dir),
        "assembled_pack_dir": str(pack_dir),
        "artifacts": {
            "builder_audit": str(out_dir / "real_user_pack_builder_audit.json"),
            "builder_audit_markdown": str(out_dir / "real_user_pack_builder_audit.md"),
            "pack_intake_audit": str(pack_audit_path),
            "pack_intake_audit_markdown": str(pack_audit_path.with_suffix(".md")),
            "inbox_readme": str(inbox_dir / "README.md"),
        },
        "pack_audit_summary": {
            "status": pack_audit.get("status"),
            "passed": pack_audit.get("passed"),
            "goal_requirement_satisfied": pack_ready,
            "summary": pack_audit.get("summary", {}),
            "failed_checks": [
                item["name"]
                for item in pack_audit.get("checks", [])
                if not item.get("passed")
            ],
        },
        "next_action": (
            "Run this assembled pack through the real-user proof pipeline."
            if pack_ready
            else "Replace placeholders with authorized real/anonymized material until the pack intake audit passes."
        ),
        "forbidden_claims": [] if pack_ready else [
            "The builder inbox is real-user evidence.",
            "An assembled pack with placeholders satisfies real-user proof.",
            "Passing pack intake alone completes same-pack proof admission.",
        ],
    }
    out = out_dir / "real_user_pack_builder_audit.json"
    _write_json(payload, out)
    write_markdown(payload, out.with_suffix(".md"))
    return payload


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Real User Pack Builder Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Pack goal requirement satisfied: `{payload['pack_goal_requirement_satisfied']}`",
        f"- Inbox: `{payload['inbox_dir']}`",
        f"- Assembled pack: `{payload['assembled_pack_dir']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Pack Intake Summary",
        "",
        f"- Status: `{payload['pack_audit_summary']['status']}`",
        f"- Passed: `{payload['pack_audit_summary']['passed']}`",
        f"- Failed checks: `{payload['pack_audit_summary']['failed_checks']}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 300:
            evidence = evidence[:297] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Artifacts", ""])
    for name, artifact_path in payload["artifacts"].items():
        lines.append(f"- `{name}`: `{artifact_path}`")
    if payload["forbidden_claims"]:
        lines.extend(["", "## Forbidden Claims", ""])
        for claim in payload["forbidden_claims"]:
            lines.append(f"- {claim}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inbox-dir", default=DEFAULT_INBOX_DIR)
    ap.add_argument("--pack-dir", required=True)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--min-training-examples", type=int, default=8)
    ap.add_argument("--min-heldout-tasks", type=int, default=16)
    ap.add_argument("--min-source-files", type=int, default=2)
    ap.add_argument("--min-prompt-words", type=int, default=8)
    ap.add_argument("--min-rubric-items", type=int, default=2)
    args = ap.parse_args()

    payload = assemble_pack(
        inbox_dir=Path(args.inbox_dir),
        pack_dir=Path(args.pack_dir),
        out_dir=Path(args.out_dir),
        overwrite=args.overwrite,
        min_training_examples=args.min_training_examples,
        min_heldout_tasks=args.min_heldout_tasks,
        min_source_files=args.min_source_files,
        min_prompt_words=args.min_prompt_words,
        min_rubric_items=args.min_rubric_items,
    )
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
