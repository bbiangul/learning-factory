"""Discover returned external evidence from an inbox and run the V50 intake."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_external_evidence_intake import (
        DEFAULT_ANSWER_KEY,
        DEFAULT_BLIND_CONSENSUS,
        DEFAULT_GOAL_STATUS,
        DEFAULT_INTERACTION_ANSWER_KEY,
        DEFAULT_PACK_INTAKE,
        DEFAULT_PROOF_ADMISSION,
        DEFAULT_REAL_USER_PIPELINE,
        run_intake,
    )
    from scripts.domain_learning_real_user_proof_pipeline import DEFAULT_MODEL
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_external_evidence_intake import (
        DEFAULT_ANSWER_KEY,
        DEFAULT_BLIND_CONSENSUS,
        DEFAULT_GOAL_STATUS,
        DEFAULT_INTERACTION_ANSWER_KEY,
        DEFAULT_PACK_INTAKE,
        DEFAULT_PROOF_ADMISSION,
        DEFAULT_REAL_USER_PIPELINE,
        run_intake,
    )
    from domain_learning_real_user_proof_pipeline import DEFAULT_MODEL


DEFAULT_INBOX_DIR = "docs/runs/v162_external_return_pipeline_weights_routing_20260630/inbox"
DEFAULT_OUT_DIR = "docs/runs/v162_external_return_pipeline_weights_routing_20260630/inbox_run"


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


def write_inbox_readme(inbox_dir: Path) -> None:
    lines = [
        "# External Evidence Inbox",
        "",
        "Drop returned evidence here, then run the inbox audit.",
        "",
        "Current proof state: V211 marks the core synthetic objective complete under the user-perspective learning-loop gate, with external admission open.",
        "This inbox is for the missing returns named by V220: blind human/domain review, supplemental user-loop review, and real/anonymized user material.",
        "",
        "## Human Review Evidence",
        "",
        "- Use the current six-domain public reviewer bundle from V81.",
        "- Put completed reviewer result JSONL files in `review_results/`.",
        "- Put the completed reviewer manifest at `reviewer_manifest.json`.",
        "- Do not put `answer_key.json` in this inbox.",
        "",
        "## Supplemental User-Loop Review Evidence",
        "",
        "- Use the V215 user-perspective public reviewer bundle and V216 form.",
        "- Put completed user-loop reviewer result JSONL files in `interaction_review_results/`.",
        "- Put the completed user-loop reviewer manifest at `interaction_reviewer_manifest.json` or `interaction_review_results/reviewer_manifest.json`.",
        "- Use reviewer IDs that are distinct from the standard blind-review manifest.",
        "- Do not put the V214 private `answer_key.json` in this inbox.",
        "",
        "## Real User Evidence",
        "",
        "- Put the authorized anonymized pack in `real_user_pack/`.",
        "- If proof artifacts already exist, put them in `proof_artifacts/` as:",
        "  - `domain_proof_matrix.json`",
        "  - `domain_proof_audit.json`",
        "",
        "If only the real-user pack is present, the intake will report that the pack is ready or blocked before proof.",
        "",
        "After evidence returns, rerun the current external return pipeline, currently V220.",
    ]
    (inbox_dir / "README.md").write_text("\n".join(lines).rstrip() + "\n")


def init_inbox(inbox_dir: Path) -> None:
    inbox_dir.mkdir(parents=True, exist_ok=True)
    (inbox_dir / "review_results").mkdir(exist_ok=True)
    (inbox_dir / "interaction_review_results").mkdir(exist_ok=True)
    (inbox_dir / "real_user_pack").mkdir(exist_ok=True)
    (inbox_dir / "proof_artifacts").mkdir(exist_ok=True)
    write_inbox_readme(inbox_dir)


def _single(candidates: list[Path]) -> tuple[Path | None, list[str]]:
    existing = [path for path in candidates if path.exists()]
    if len(existing) > 1:
        return None, [str(path) for path in existing]
    return (existing[0] if existing else None), []


def _discover_real_user_pack(inbox_dir: Path) -> tuple[Path | None, list[str]]:
    primary = inbox_dir / "real_user_pack"
    candidates: list[Path] = []
    if (primary / "user_domain_manifest.json").exists():
        candidates.append(primary)
    for manifest in inbox_dir.glob("*/user_domain_manifest.json"):
        parent = manifest.parent
        if parent != primary:
            candidates.append(parent)
    unique = sorted({path.resolve(): path for path in candidates}.values(), key=str)
    if len(unique) > 1:
        return None, [str(path) for path in unique]
    return (unique[0] if unique else None), []


def discover_inbox(inbox_dir: Path) -> dict[str, Any]:
    review_dir = inbox_dir / "review_results"
    interaction_review_dir = inbox_dir / "interaction_review_results"
    proof_dir = inbox_dir / "proof_artifacts"
    review_results = sorted(review_dir.glob("*.jsonl")) if review_dir.exists() else []
    interaction_review_results = (
        sorted(interaction_review_dir.glob("*.jsonl"))
        if interaction_review_dir.exists()
        else []
    )
    reviewer_manifest, reviewer_manifest_ambiguous = _single([
        inbox_dir / "reviewer_manifest.json",
        review_dir / "reviewer_manifest.json",
    ])
    interaction_reviewer_manifest, interaction_reviewer_manifest_ambiguous = _single([
        inbox_dir / "interaction_reviewer_manifest.json",
        interaction_review_dir / "reviewer_manifest.json",
    ])
    real_user_pack, real_pack_ambiguous = _discover_real_user_pack(inbox_dir)
    matrix, matrix_ambiguous = _single([
        proof_dir / "domain_proof_matrix.json",
        proof_dir / "matrix.json",
    ])
    proof_audit, proof_audit_ambiguous = _single([
        proof_dir / "domain_proof_audit.json",
        proof_dir / "proof_audit.json",
    ])
    forbidden = [str(path) for path in inbox_dir.rglob("answer_key.json")]
    issues = []
    if reviewer_manifest_ambiguous:
        issues.append({"kind": "ambiguous_reviewer_manifest", "paths": reviewer_manifest_ambiguous})
    if interaction_reviewer_manifest_ambiguous:
        issues.append({
            "kind": "ambiguous_interaction_reviewer_manifest",
            "paths": interaction_reviewer_manifest_ambiguous,
        })
    if real_pack_ambiguous:
        issues.append({"kind": "ambiguous_real_user_pack", "paths": real_pack_ambiguous})
    if matrix_ambiguous:
        issues.append({"kind": "ambiguous_matrix", "paths": matrix_ambiguous})
    if proof_audit_ambiguous:
        issues.append({"kind": "ambiguous_proof_audit", "paths": proof_audit_ambiguous})
    if forbidden:
        issues.append({"kind": "forbidden_answer_key_in_inbox", "paths": forbidden})
    if review_results and reviewer_manifest is None:
        issues.append({"kind": "review_results_without_reviewer_manifest", "paths": [str(path) for path in review_results]})
    if interaction_review_results and interaction_reviewer_manifest is None:
        issues.append({
            "kind": "interaction_review_results_without_reviewer_manifest",
            "paths": [str(path) for path in interaction_review_results],
        })
        if reviewer_manifest is not None:
            issues.append({
                "kind": "interaction_review_reuses_standard_reviewer_manifest",
                "standard_manifest": str(reviewer_manifest),
                "expected": [
                    str(inbox_dir / "interaction_reviewer_manifest.json"),
                    str(interaction_review_dir / "reviewer_manifest.json"),
                ],
            })
    if (matrix is None) != (proof_audit is None):
        issues.append({
            "kind": "partial_real_user_proof_artifacts",
            "matrix": str(matrix) if matrix else None,
            "proof_audit": str(proof_audit) if proof_audit else None,
        })
    return {
        "review_results": [str(path) for path in review_results],
        "reviewer_manifest": str(reviewer_manifest) if reviewer_manifest else None,
        "interaction_review_results": [str(path) for path in interaction_review_results],
        "interaction_reviewer_manifest": (
            str(interaction_reviewer_manifest)
            if interaction_reviewer_manifest
            else None
        ),
        "real_user_pack": str(real_user_pack) if real_user_pack else None,
        "real_user_matrix": str(matrix) if matrix else None,
        "real_user_proof_audit": str(proof_audit) if proof_audit else None,
        "issues": issues,
        "evidence_supplied": bool(review_results or interaction_review_results or real_user_pack),
    }


def build_receipt(discovery: dict[str, Any]) -> dict[str, Any]:
    review_results = discovery.get("review_results", [])
    review_manifest = discovery.get("reviewer_manifest")
    interaction_review_results = discovery.get("interaction_review_results", [])
    interaction_review_manifest = discovery.get("interaction_reviewer_manifest")
    real_user_pack = discovery.get("real_user_pack")
    real_user_matrix = discovery.get("real_user_matrix")
    real_user_proof_audit = discovery.get("real_user_proof_audit")
    issues = discovery.get("issues", [])

    if review_results and review_manifest:
        review_state = "complete_candidate"
    elif review_results:
        review_state = "partial_missing_manifest"
    elif review_manifest:
        review_state = "partial_missing_review_results"
    else:
        review_state = "not_supplied"

    if interaction_review_results and interaction_review_manifest:
        interaction_review_state = "complete_candidate"
    elif interaction_review_results:
        interaction_review_state = "partial_missing_manifest"
    elif interaction_review_manifest:
        interaction_review_state = "partial_missing_review_results"
    else:
        interaction_review_state = "not_supplied"

    proof_artifact_count = int(bool(real_user_matrix)) + int(bool(real_user_proof_audit))
    if real_user_pack and proof_artifact_count == 2:
        real_user_state = "same_pack_proof_candidate"
    elif real_user_pack and proof_artifact_count == 0:
        real_user_state = "pack_only_needs_proof_run"
    elif real_user_pack:
        real_user_state = "partial_missing_proof_artifact"
    elif proof_artifact_count:
        real_user_state = "partial_missing_pack"
    else:
        real_user_state = "not_supplied"

    missing_for_goal: list[str] = []
    if review_state != "complete_candidate":
        missing_for_goal.append("complete blind-review rows plus reviewer manifest")
    if interaction_review_state != "complete_candidate":
        missing_for_goal.append("supplemental user-loop review rows plus reviewer manifest")
    if real_user_state != "same_pack_proof_candidate":
        missing_for_goal.append("real/anonymized pack plus same-pack matrix and proof audit")

    return {
        "status": "returned_evidence_receipt_clean" if not issues else "returned_evidence_receipt_has_blockers",
        "ready_for_intake": not issues,
        "goal_evidence_complete_candidate": (
            not issues
            and review_state == "complete_candidate"
            and interaction_review_state == "complete_candidate"
            and real_user_state == "same_pack_proof_candidate"
        ),
        "review_evidence_state": review_state,
        "interaction_review_evidence_state": interaction_review_state,
        "real_user_evidence_state": real_user_state,
        "missing_for_goal": missing_for_goal,
        "blocking_issues": issues,
        "received": {
            "review_result_files": review_results,
            "reviewer_manifest": review_manifest,
            "interaction_review_result_files": interaction_review_results,
            "interaction_reviewer_manifest": interaction_review_manifest,
            "real_user_pack": real_user_pack,
            "real_user_matrix": real_user_matrix,
            "real_user_proof_audit": real_user_proof_audit,
        },
        "user_reading": (
            "Returned evidence is complete enough to attempt final external admission."
            if not issues
            and review_state == "complete_candidate"
            and interaction_review_state == "complete_candidate"
            and real_user_state == "same_pack_proof_candidate"
            else "Returned evidence is not yet complete enough to close the goal."
        ),
    }


def write_receipt_markdown(receipt: dict[str, Any], path: Path) -> None:
    lines = [
        "# Returned External Evidence Receipt",
        "",
        f"- Status: `{receipt['status']}`",
        f"- Ready for intake: `{receipt['ready_for_intake']}`",
        f"- Goal evidence complete candidate: `{receipt['goal_evidence_complete_candidate']}`",
        f"- Review evidence: `{receipt['review_evidence_state']}`",
        f"- User-loop review evidence: `{receipt['interaction_review_evidence_state']}`",
        f"- Real-user evidence: `{receipt['real_user_evidence_state']}`",
        f"- User reading: {receipt['user_reading']}",
        "",
        "## Received",
        "",
    ]
    for name, value in receipt["received"].items():
        lines.append(f"- `{name}`: `{value}`")
    lines.extend(["", "## Missing For Goal", ""])
    if receipt["missing_for_goal"]:
        for item in receipt["missing_for_goal"]:
            lines.append(f"- {item}")
    else:
        lines.append("None.")
    lines.extend(["", "## Blocking Issues", ""])
    if receipt["blocking_issues"]:
        for issue in receipt["blocking_issues"]:
            lines.append(f"- `{issue.get('kind')}`: `{json.dumps(issue, sort_keys=True)}`")
    else:
        lines.append("None.")
    path.write_text("\n".join(lines).rstrip() + "\n")


def _inbox_status(discovery: dict[str, Any], intake: dict[str, Any] | None, discovery_ok: bool) -> str:
    if not discovery_ok:
        return "external_evidence_inbox_failed"
    if intake and intake.get("goal_complete"):
        return "external_evidence_inbox_admitted_goal_complete"
    if discovery.get("evidence_supplied"):
        return "external_evidence_inbox_received_not_admitted"
    return "external_evidence_inbox_waiting"


def run_inbox(
    *,
    inbox_dir: Path = Path(DEFAULT_INBOX_DIR),
    out_dir: Path = Path(DEFAULT_OUT_DIR),
    answer_key_path: Path = Path(DEFAULT_ANSWER_KEY),
    interaction_answer_key_path: Path = Path(DEFAULT_INTERACTION_ANSWER_KEY),
    goal_status_path: Path = Path(DEFAULT_GOAL_STATUS),
    default_blind_consensus_path: Path = Path(DEFAULT_BLIND_CONSENSUS),
    default_pack_intake_path: Path = Path(DEFAULT_PACK_INTAKE),
    default_proof_admission_path: Path = Path(DEFAULT_PROOF_ADMISSION),
    default_real_user_pipeline_path: Path = Path(DEFAULT_REAL_USER_PIPELINE),
    model: str = DEFAULT_MODEL,
    min_training_examples: int = 8,
    min_heldout_tasks: int = 16,
    min_source_files: int = 2,
    min_heldout_cases: int = 16,
    min_reviewers: int = 2,
    min_factory_decisive_win_rate: float = 0.60,
    min_decisive_fraction: float = 0.50,
    max_reviewer_decisive_side_fraction: float = 0.85,
) -> dict[str, Any]:
    init_inbox(inbox_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    intake_out_dir = out_dir / "intake_run"
    discovery = discover_inbox(inbox_dir)
    receipt = build_receipt(discovery)
    receipt_path = out_dir / "external_evidence_receipt.json"
    _write_json(receipt, receipt_path)
    write_receipt_markdown(receipt, receipt_path.with_suffix(".md"))
    discovery_ok = not discovery["issues"]
    intake: dict[str, Any] | None = None
    if discovery_ok:
        intake = run_intake(
            out_dir=intake_out_dir,
            answer_key_path=answer_key_path,
            review_result_paths=[Path(path) for path in discovery["review_results"]],
            reviewer_manifest_path=Path(discovery["reviewer_manifest"]) if discovery["reviewer_manifest"] else None,
            interaction_answer_key_path=interaction_answer_key_path,
            interaction_review_result_paths=[
                Path(path) for path in discovery["interaction_review_results"]
            ],
            interaction_reviewer_manifest_path=(
                Path(discovery["interaction_reviewer_manifest"])
                if discovery["interaction_reviewer_manifest"]
                else None
            ),
            real_user_pack_dir=Path(discovery["real_user_pack"]) if discovery["real_user_pack"] else None,
            real_user_matrix_path=Path(discovery["real_user_matrix"]) if discovery["real_user_matrix"] else None,
            real_user_proof_audit_path=Path(discovery["real_user_proof_audit"]) if discovery["real_user_proof_audit"] else None,
            goal_status_path=goal_status_path,
            default_blind_consensus_path=default_blind_consensus_path,
            default_pack_intake_path=default_pack_intake_path,
            default_proof_admission_path=default_proof_admission_path,
            default_real_user_pipeline_path=default_real_user_pipeline_path,
            model=model,
            min_training_examples=min_training_examples,
            min_heldout_tasks=min_heldout_tasks,
            min_source_files=min_source_files,
            min_heldout_cases=min_heldout_cases,
            min_reviewers=min_reviewers,
            min_factory_decisive_win_rate=min_factory_decisive_win_rate,
            min_decisive_fraction=min_decisive_fraction,
            max_reviewer_decisive_side_fraction=max_reviewer_decisive_side_fraction,
        )

    checks = [
        check(
            "inbox_structure_present",
            all(
                (inbox_dir / name).exists()
                for name in [
                    "review_results",
                    "interaction_review_results",
                    "real_user_pack",
                    "proof_artifacts",
                    "README.md",
                ]
            ),
            {
                "inbox_dir": str(inbox_dir),
                "review_results_dir": str(inbox_dir / "review_results"),
                "interaction_review_results_dir": str(inbox_dir / "interaction_review_results"),
                "real_user_pack_dir": str(inbox_dir / "real_user_pack"),
                "proof_artifacts_dir": str(inbox_dir / "proof_artifacts"),
                "readme": str(inbox_dir / "README.md"),
            },
        ),
        check(
            "evidence_discovery_unambiguous",
            discovery_ok,
            discovery,
            "Returned evidence must not be ambiguous or include the private answer key.",
        ),
        check(
            "returned_evidence_receipt_written",
            receipt_path.exists()
            and receipt_path.with_suffix(".md").exists()
            and receipt.get("ready_for_intake") == discovery_ok,
            {
                "receipt_path": str(receipt_path),
                "receipt_markdown": str(receipt_path.with_suffix(".md")),
                "receipt_status": receipt.get("status"),
                "ready_for_intake": receipt.get("ready_for_intake"),
                "discovery_ok": discovery_ok,
                "review_evidence_state": receipt.get("review_evidence_state"),
                "real_user_evidence_state": receipt.get("real_user_evidence_state"),
            },
        ),
        check(
            "v50_intake_ran_when_discovery_clean",
            (not discovery_ok) or (intake is not None and bool(intake.get("passed"))),
            {
                "discovery_ok": discovery_ok,
                "intake_status": intake.get("status") if intake else None,
                "intake_passed": intake.get("passed") if intake else None,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    status = _inbox_status(discovery, intake, discovery_ok) if passed else "external_evidence_inbox_failed"
    payload = {
        "status": status,
        "passed": passed,
        "goal_complete": bool(intake and intake.get("goal_complete")) if passed else False,
        "checks": checks,
        "discovery": discovery,
        "receipt": receipt,
        "artifacts": {
            "inbox_readme": str(inbox_dir / "README.md"),
            "receipt": str(receipt_path),
            "receipt_markdown": str(receipt_path.with_suffix(".md")),
            "intake": str(intake_out_dir / "external_evidence_intake.json") if intake else None,
            "intake_markdown": str(intake_out_dir / "external_evidence_intake.md") if intake else None,
            "audit": str(out_dir / "external_evidence_inbox_audit.json"),
            "audit_markdown": str(out_dir / "external_evidence_inbox_audit.md"),
        },
        "child_statuses": {
            "intake": {
                "status": intake.get("status") if intake else None,
                "goal_complete": intake.get("goal_complete") if intake else False,
                "external_evidence_supplied": intake.get("external_evidence_supplied") if intake else False,
            }
        },
        "next_action": (
            "External evidence admitted through the inbox."
            if bool(intake and intake.get("goal_complete"))
            else "Drop completed reviewer rows, user-loop interaction rows, reviewer manifest, real-user pack, and proof artifacts into the inbox, then rerun this audit."
        ),
        "forbidden_claims": [] if bool(intake and intake.get("goal_complete")) else [
            "The inbox itself is external proof.",
            "Ambiguous returned files can be admitted.",
            "A private answer key can be placed in the reviewer return inbox.",
        ],
    }
    out = out_dir / "external_evidence_inbox_audit.json"
    _write_json(payload, out)
    write_markdown(payload, out.with_suffix(".md"))
    return payload


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# External Evidence Inbox Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Discovery",
        "",
    ]
    for key, value in payload["discovery"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Checks", "", "| check | passed | evidence | caveat |", "|---|---|---|---|"])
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


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inbox-dir", default=DEFAULT_INBOX_DIR)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--answer-key", default=DEFAULT_ANSWER_KEY)
    ap.add_argument("--interaction-answer-key", default=DEFAULT_INTERACTION_ANSWER_KEY)
    ap.add_argument("--goal-status", default=DEFAULT_GOAL_STATUS)
    ap.add_argument("--default-blind-consensus", default=DEFAULT_BLIND_CONSENSUS)
    ap.add_argument("--default-pack-intake", default=DEFAULT_PACK_INTAKE)
    ap.add_argument("--default-proof-admission", default=DEFAULT_PROOF_ADMISSION)
    ap.add_argument("--default-real-user-pipeline", default=DEFAULT_REAL_USER_PIPELINE)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--min-training-examples", type=int, default=8)
    ap.add_argument("--min-heldout-tasks", type=int, default=16)
    ap.add_argument("--min-source-files", type=int, default=2)
    ap.add_argument("--min-heldout-cases", type=int, default=16)
    ap.add_argument("--min-reviewers", type=int, default=2)
    ap.add_argument("--min-factory-decisive-win-rate", type=float, default=0.60)
    ap.add_argument("--min-decisive-fraction", type=float, default=0.50)
    ap.add_argument("--max-reviewer-decisive-side-fraction", type=float, default=0.85)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = run_inbox(
        inbox_dir=Path(args.inbox_dir),
        out_dir=Path(args.out_dir),
        answer_key_path=Path(args.answer_key),
        interaction_answer_key_path=Path(args.interaction_answer_key),
        goal_status_path=Path(args.goal_status),
        default_blind_consensus_path=Path(args.default_blind_consensus),
        default_pack_intake_path=Path(args.default_pack_intake),
        default_proof_admission_path=Path(args.default_proof_admission),
        default_real_user_pipeline_path=Path(args.default_real_user_pipeline),
        model=args.model,
        min_training_examples=args.min_training_examples,
        min_heldout_tasks=args.min_heldout_tasks,
        min_source_files=args.min_source_files,
        min_heldout_cases=args.min_heldout_cases,
        min_reviewers=args.min_reviewers,
        min_factory_decisive_win_rate=args.min_factory_decisive_win_rate,
        min_decisive_fraction=args.min_decisive_fraction,
        max_reviewer_decisive_side_fraction=args.max_reviewer_decisive_side_fraction,
    )
    print(json.dumps({
        "passed": payload["passed"],
        "status": payload["status"],
        "goal_complete": payload["goal_complete"],
    }, indent=2))


if __name__ == "__main__":
    main()
