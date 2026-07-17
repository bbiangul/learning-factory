"""Receive external evidence and rerun the admission gates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_blind_review_consensus_audit import (
        audit_consensus,
        load_reviewer_manifest,
        load_review_rows,
        write_markdown as write_consensus_markdown,
    )
    from scripts.domain_learning_blind_review_score import (
        score_reviews,
        write_markdown as write_score_markdown,
    )
    from scripts.domain_learning_external_proof_dossier import (
        DEFAULTS as DOSSIER_DEFAULTS,
        audit_external_proof_dossier,
        write_markdown as write_dossier_markdown,
    )
    from scripts.domain_learning_external_validity_status_audit import (
        audit_external_validity_status,
        load_json,
        write_markdown as write_external_markdown,
    )
    from scripts.domain_learning_real_user_proof_pipeline import (
        DEFAULT_MODEL,
        run_pipeline,
    )
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_blind_review_consensus_audit import (
        audit_consensus,
        load_reviewer_manifest,
        load_review_rows,
        write_markdown as write_consensus_markdown,
    )
    from domain_learning_blind_review_score import (
        score_reviews,
        write_markdown as write_score_markdown,
    )
    from domain_learning_external_proof_dossier import (
        DEFAULTS as DOSSIER_DEFAULTS,
        audit_external_proof_dossier,
        write_markdown as write_dossier_markdown,
    )
    from domain_learning_external_validity_status_audit import (
        audit_external_validity_status,
        load_json,
        write_markdown as write_external_markdown,
    )
    from domain_learning_real_user_proof_pipeline import (
        DEFAULT_MODEL,
        run_pipeline,
    )


DEFAULT_ANSWER_KEY = "docs/runs/v81_blind_review_packet_six_domains_previewed_20260630/answer_key.json"
DEFAULT_INTERACTION_ANSWER_KEY = "docs/runs/v214_user_perspective_review_packet_20260701/answer_key.json"
DEFAULT_GOAL_STATUS = "docs/runs/v70_goal_status_audit_20260630.json"
DEFAULT_BLIND_CONSENSUS = "docs/runs/v114_blind_review_consensus_hardened_20260630.json"
DEFAULT_PACK_INTAKE = "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_pack_intake_audit.json"
DEFAULT_PROOF_ADMISSION = "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_proof_admission_audit.json"
DEFAULT_REAL_USER_PIPELINE = "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json"


def _write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def _strip_sources(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{key: value for key, value in row.items() if key != "_source_file"} for row in rows]


def _review_track_independence(
    blind_consensus: dict[str, Any],
    interaction_consensus: dict[str, Any],
    *,
    review_result_paths: list[Path],
    interaction_review_result_paths: list[Path],
) -> dict[str, Any]:
    standard_reviewers = set(blind_consensus.get("reviewers", [])) if review_result_paths else set()
    interaction_reviewers = (
        set(interaction_consensus.get("reviewers", []))
        if interaction_review_result_paths
        else set()
    )
    overlap = sorted(standard_reviewers & interaction_reviewers)
    supplied_both = bool(review_result_paths and interaction_review_result_paths)
    return {
        "required": supplied_both,
        "passed": (not supplied_both) or not overlap,
        "standard_reviewers": sorted(standard_reviewers),
        "interaction_reviewers": sorted(interaction_reviewers),
        "overlap_reviewer_ids": overlap,
    }


def _apply_review_track_independence(
    interaction_consensus: dict[str, Any],
    independence: dict[str, Any],
) -> dict[str, Any]:
    if independence["passed"]:
        return interaction_consensus
    blocked = dict(interaction_consensus)
    blocked_checks = list(blocked.get("checks", []))
    blocked_checks.append(check(
        "supplemental_reviewers_are_distinct_from_standard_reviewers",
        False,
        independence,
        "The supplemental user-loop review is an independent external gate and cannot reuse the same reviewer IDs as the standard artifact-quality review.",
    ))
    blocked["checks"] = blocked_checks
    blocked["passed"] = False
    blocked["goal_requirement_satisfied"] = False
    blocked["status"] = "blind_review_consensus_failed"
    blocked["next_action"] = (
        "Collect supplemental user-loop review rows and a manifest from reviewers "
        "whose reviewer IDs do not appear in the standard blind-review return."
    )
    return blocked


def _status(*, supplied_any: bool, goal_complete: bool) -> str:
    if goal_complete:
        return "external_evidence_admitted_goal_complete"
    if supplied_any:
        return "external_evidence_received_not_admitted"
    return "waiting_for_external_evidence"


def _goal_status_overlay(goal_status: dict[str, Any], external_status: dict[str, Any]) -> dict[str, Any]:
    external_by_name = {
        item.get("requirement"): item
        for item in external_status.get("requirements", [])
    }
    external_goal_complete = bool(external_status.get("goal_complete"))
    requirements = []
    for item in goal_status.get("requirements", []):
        row = dict(item)
        requirement = row.get("requirement")
        if requirement == "blind_human_or_expert_review":
            row["satisfied"] = bool(
                external_by_name.get("blind_human_or_expert_review", {}).get("satisfied")
            )
        elif requirement == "real_or_anonymized_user_domain_material":
            row["satisfied"] = bool(
                external_by_name.get("real_or_anonymized_user_domain_material", {}).get("satisfied")
            )
        requirements.append(row)
    open_requirements = [
        str(item.get("requirement"))
        for item in requirements
        if not item.get("satisfied")
    ]
    return {
        **goal_status,
        "status": "goal_complete" if not open_requirements else goal_status.get("status", "external_validity_open"),
        "goal_complete": external_goal_complete and not open_requirements,
        "requirements": requirements,
        "satisfied_count": len(requirements) - len(open_requirements),
        "requirement_count": len(requirements),
        "open_requirements": open_requirements,
        "overlay_source": {
            "external_validity_status": external_status.get("status"),
            "external_goal_complete": external_status.get("goal_complete"),
        },
    }


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def run_intake(
    *,
    out_dir: Path,
    answer_key_path: Path = Path(DEFAULT_ANSWER_KEY),
    review_result_paths: list[Path] | None = None,
    reviewer_manifest_path: Path | None = None,
    interaction_answer_key_path: Path = Path(DEFAULT_INTERACTION_ANSWER_KEY),
    interaction_review_result_paths: list[Path] | None = None,
    interaction_reviewer_manifest_path: Path | None = None,
    real_user_pack_dir: Path | None = None,
    real_user_matrix_path: Path | None = None,
    real_user_proof_audit_path: Path | None = None,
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
    out_dir.mkdir(parents=True, exist_ok=True)
    answer_key = json.loads(answer_key_path.read_text())
    interaction_answer_key = json.loads(interaction_answer_key_path.read_text())
    review_result_paths = review_result_paths or []
    interaction_review_result_paths = interaction_review_result_paths or []

    blind_consensus_path = default_blind_consensus_path
    blind_consensus = load_json(default_blind_consensus_path)
    blind_score_path: Path | None = None
    blind_score_md_path: Path | None = None
    reviewer_manifest = load_reviewer_manifest(reviewer_manifest_path) if reviewer_manifest_path else {"reviewers": []}
    review_rows: list[dict[str, Any]] = []
    if review_result_paths:
        review_rows = load_review_rows(review_result_paths)
        blind_score = score_reviews(answer_key, _strip_sources(review_rows))
        blind_score_path = out_dir / "blind_review_score.json"
        blind_score_md_path = out_dir / "blind_review_score.md"
        _write_json(blind_score, blind_score_path)
        write_score_markdown(blind_score, blind_score_md_path)

        blind_consensus = audit_consensus(
            answer_key,
            review_rows,
            reviewer_manifest=reviewer_manifest,
            min_reviewers=min_reviewers,
            min_factory_decisive_win_rate=min_factory_decisive_win_rate,
            min_decisive_fraction=min_decisive_fraction,
            max_reviewer_decisive_side_fraction=max_reviewer_decisive_side_fraction,
        )
        blind_consensus_path = out_dir / "blind_review_consensus_audit.json"
        _write_json(blind_consensus, blind_consensus_path)
        write_consensus_markdown(blind_consensus, blind_consensus_path.with_suffix(".md"))

    interaction_manifest = (
        load_reviewer_manifest(interaction_reviewer_manifest_path)
        if interaction_reviewer_manifest_path
        else {"reviewers": []}
    )
    interaction_review_rows: list[dict[str, Any]] = []
    interaction_score_path: Path | None = None
    interaction_score_md_path: Path | None = None
    if interaction_review_result_paths:
        interaction_review_rows = load_review_rows(interaction_review_result_paths)
        interaction_score = score_reviews(interaction_answer_key, _strip_sources(interaction_review_rows))
        interaction_score_path = out_dir / "user_perspective_interaction_review_score.json"
        interaction_score_md_path = out_dir / "user_perspective_interaction_review_score.md"
        _write_json(interaction_score, interaction_score_path)
        write_score_markdown(interaction_score, interaction_score_md_path)

    interaction_consensus = audit_consensus(
        interaction_answer_key,
        interaction_review_rows,
        reviewer_manifest=interaction_manifest,
        min_reviewers=min_reviewers,
        min_factory_decisive_win_rate=min_factory_decisive_win_rate,
        min_decisive_fraction=min_decisive_fraction,
        max_reviewer_decisive_side_fraction=max_reviewer_decisive_side_fraction,
    )
    review_track_independence = _review_track_independence(
        blind_consensus,
        interaction_consensus,
        review_result_paths=review_result_paths,
        interaction_review_result_paths=interaction_review_result_paths,
    )
    interaction_consensus = _apply_review_track_independence(
        interaction_consensus,
        review_track_independence,
    )
    interaction_consensus_path = out_dir / "user_perspective_interaction_review_consensus_audit.json"
    _write_json(interaction_consensus, interaction_consensus_path)
    write_consensus_markdown(interaction_consensus, interaction_consensus_path.with_suffix(".md"))

    pack_intake_path = default_pack_intake_path
    proof_admission_path = default_proof_admission_path
    real_user_pipeline_path = default_real_user_pipeline_path
    real_user_pipeline: dict[str, Any] = load_json(default_real_user_pipeline_path)
    if real_user_pack_dir is not None:
        real_user_out = out_dir / "real_user_external_pipeline"
        real_user_pipeline = run_pipeline(
            pack_dir=real_user_pack_dir,
            out_dir=real_user_out,
            goal_status_path=goal_status_path,
            blind_review_consensus_path=blind_consensus_path,
            matrix_path=real_user_matrix_path,
            proof_audit_path=real_user_proof_audit_path,
            min_training_examples=min_training_examples,
            min_heldout_tasks=min_heldout_tasks,
            min_source_files=min_source_files,
            min_heldout_cases=min_heldout_cases,
            model=model,
        )
        artifacts = real_user_pipeline.get("artifacts", {})
        pack_intake_path = Path(artifacts["pack_intake"])
        proof_admission_path = Path(artifacts["proof_admission"])
        real_user_pipeline_path = Path(artifacts["pipeline"])

    source_goal_status = load_json(goal_status_path)
    external_status = audit_external_validity_status(
        source_goal_status,
        blind_consensus,
        load_json(pack_intake_path),
        load_json(proof_admission_path),
        interaction_review_consensus=interaction_consensus,
    )
    external_status_path = out_dir / "external_validity_status_audit.json"
    _write_json(external_status, external_status_path)
    write_external_markdown(external_status, external_status_path.with_suffix(".md"))
    goal_status_overlay = _goal_status_overlay(source_goal_status, external_status)
    goal_status_overlay_path = out_dir / "goal_status_after_external_intake.json"
    _write_json(goal_status_overlay, goal_status_overlay_path)

    dossier_paths = {name: Path(path) for name, path in DOSSIER_DEFAULTS.items()}
    dossier_paths.update({
        "goal_status": goal_status_overlay_path,
        "blind_review_consensus": blind_consensus_path,
        "real_user_pack_intake": pack_intake_path,
        "external_validity_status": external_status_path,
        "real_user_proof_admission": proof_admission_path,
        "real_user_pipeline": real_user_pipeline_path,
        "user_perspective_review_consensus": interaction_consensus_path,
    })
    dossier = audit_external_proof_dossier(dossier_paths)
    dossier_path = out_dir / "external_proof_dossier.json"
    _write_json(dossier, dossier_path)
    write_dossier_markdown(dossier, dossier_path.with_suffix(".md"))

    supplied_any = bool(review_result_paths or interaction_review_result_paths or real_user_pack_dir)
    goal_complete = bool(
        external_status.get("goal_complete")
        and dossier.get("goal_complete")
        and interaction_consensus.get("goal_requirement_satisfied")
    )
    checks = [
        check(
            "blind_review_evidence_accounted",
            (not review_result_paths)
            or (
                blind_score_path is not None
                and blind_score_path.exists()
                and blind_consensus_path.exists()
                and blind_consensus.get("status")
                in {"waiting_for_reviews", "blind_review_consensus_failed", "blind_review_consensus_passed"}
            ),
            {
                "review_results_supplied": [str(path) for path in review_result_paths],
                "review_rows_received": len(review_rows),
                "reviewer_manifest": str(reviewer_manifest_path) if reviewer_manifest_path else None,
                "blind_score": str(blind_score_path) if blind_score_path else None,
                "blind_consensus": str(blind_consensus_path),
                "blind_status": blind_consensus.get("status"),
                "blind_goal_requirement_satisfied": blind_consensus.get("goal_requirement_satisfied"),
            },
        ),
        check(
            "user_perspective_interaction_review_accounted",
            interaction_consensus_path.exists()
            and interaction_consensus.get("status")
            in {"waiting_for_reviews", "blind_review_consensus_failed", "blind_review_consensus_passed"}
            and (
                not interaction_review_result_paths
                or (
                    interaction_score_path is not None
                    and interaction_score_path.exists()
                )
            ),
            {
                "interaction_answer_key": str(interaction_answer_key_path),
                "interaction_review_results_supplied": [str(path) for path in interaction_review_result_paths],
                "interaction_review_rows_received": len(interaction_review_rows),
                "interaction_reviewer_manifest": (
                    str(interaction_reviewer_manifest_path)
                    if interaction_reviewer_manifest_path
                    else None
                ),
                "interaction_score": str(interaction_score_path) if interaction_score_path else None,
                "interaction_consensus": str(interaction_consensus_path),
                "interaction_status": interaction_consensus.get("status"),
                "interaction_goal_requirement_satisfied": interaction_consensus.get("goal_requirement_satisfied"),
            },
            "The user-loop behavior review is separate from the older artifact-quality blind review.",
        ),
        check(
            "external_review_tracks_use_distinct_reviewers",
            review_track_independence["passed"],
            review_track_independence,
            "When both review gates are supplied, the supplemental user-loop review must use distinct reviewer IDs from the standard review.",
        ),
        check(
            "real_user_evidence_accounted",
            (real_user_pack_dir is None)
            or (
                real_user_pipeline_path.exists()
                and pack_intake_path.exists()
                and proof_admission_path.exists()
                and real_user_pipeline.get("status")
                in {
                    "real_user_pipeline_not_ready",
                    "real_user_pack_ready_for_proof_run",
                    "real_user_proof_admitted_external_validity_open",
                    "real_user_external_validity_complete",
                }
            ),
            {
                "real_user_pack_supplied": str(real_user_pack_dir) if real_user_pack_dir else None,
                "matrix": str(real_user_matrix_path) if real_user_matrix_path else None,
                "proof_audit": str(real_user_proof_audit_path) if real_user_proof_audit_path else None,
                "pipeline": str(real_user_pipeline_path),
                "pipeline_status": real_user_pipeline.get("status"),
                "pack_intake": str(pack_intake_path),
                "proof_admission": str(proof_admission_path),
            },
        ),
        check(
            "external_validity_recomputed",
            external_status_path.exists()
            and external_status.get("status")
            in {"external_validity_open", "external_validity_ready_for_real_user_proof", "goal_complete", "core_proof_open"},
            {
                "external_status": external_status.get("status"),
                "external_goal_complete": external_status.get("goal_complete"),
                "open_requirements": external_status.get("open_requirements", []),
                "path": str(external_status_path),
            },
        ),
        check(
            "dossier_recomputed_without_overclaim",
            dossier_path.exists()
            and bool(dossier.get("passed"))
            and bool(dossier.get("goal_complete")) == goal_complete,
            {
                "dossier_status": dossier.get("status"),
                "dossier_passed": dossier.get("passed"),
                "dossier_goal_complete": dossier.get("goal_complete"),
                "computed_goal_complete": goal_complete,
                "path": str(dossier_path),
            },
        ),
        check(
            "completion_requires_both_external_gates",
            (not goal_complete)
            or (
                blind_consensus.get("goal_requirement_satisfied") is True
                and interaction_consensus.get("goal_requirement_satisfied") is True
                and load_json(pack_intake_path).get("goal_requirement_satisfied") is True
                and load_json(proof_admission_path).get("goal_requirement_satisfied") is True
            ),
            {
                "goal_complete": goal_complete,
                "blind_goal_requirement_satisfied": blind_consensus.get("goal_requirement_satisfied"),
                "interaction_goal_requirement_satisfied": interaction_consensus.get("goal_requirement_satisfied"),
                "pack_goal_requirement_satisfied": load_json(pack_intake_path).get("goal_requirement_satisfied"),
                "proof_goal_requirement_satisfied": load_json(proof_admission_path).get("goal_requirement_satisfied"),
            },
        ),
    ]
    machinery_passed = all(item["passed"] for item in checks)
    status = _status(supplied_any=supplied_any, goal_complete=goal_complete)
    payload = {
        "status": status if machinery_passed else "external_evidence_intake_failed",
        "passed": machinery_passed,
        "goal_complete": goal_complete,
        "external_evidence_supplied": supplied_any,
        "checks": checks,
        "inputs": {
            "answer_key": str(answer_key_path),
            "review_results": [str(path) for path in review_result_paths],
            "reviewer_manifest": str(reviewer_manifest_path) if reviewer_manifest_path else None,
            "interaction_answer_key": str(interaction_answer_key_path),
            "interaction_review_results": [str(path) for path in interaction_review_result_paths],
            "interaction_reviewer_manifest": (
                str(interaction_reviewer_manifest_path)
                if interaction_reviewer_manifest_path
                else None
            ),
            "real_user_pack": str(real_user_pack_dir) if real_user_pack_dir else None,
            "real_user_matrix": str(real_user_matrix_path) if real_user_matrix_path else None,
            "real_user_proof_audit": str(real_user_proof_audit_path) if real_user_proof_audit_path else None,
        },
        "artifacts": {
            "blind_score": str(blind_score_path) if blind_score_path else None,
            "blind_score_markdown": str(blind_score_md_path) if blind_score_md_path else None,
            "blind_consensus": str(blind_consensus_path),
            "blind_consensus_markdown": str(blind_consensus_path.with_suffix(".md")),
            "interaction_review_score": str(interaction_score_path) if interaction_score_path else None,
            "interaction_review_score_markdown": str(interaction_score_md_path) if interaction_score_md_path else None,
            "interaction_review_consensus": str(interaction_consensus_path),
            "interaction_review_consensus_markdown": str(interaction_consensus_path.with_suffix(".md")),
            "real_user_pipeline": str(real_user_pipeline_path),
            "external_validity_status": str(external_status_path),
            "external_validity_status_markdown": str(external_status_path.with_suffix(".md")),
            "goal_status_after_external_intake": str(goal_status_overlay_path),
            "external_proof_dossier": str(dossier_path),
            "external_proof_dossier_markdown": str(dossier_path.with_suffix(".md")),
            "intake": str(out_dir / "external_evidence_intake.json"),
            "intake_markdown": str(out_dir / "external_evidence_intake.md"),
        },
        "child_statuses": {
            "blind_review_consensus": {
                "status": blind_consensus.get("status"),
                "goal_requirement_satisfied": blind_consensus.get("goal_requirement_satisfied"),
                "review_rows_received": blind_consensus.get("review_rows_received", 0),
            },
            "user_perspective_interaction_review": {
                "status": interaction_consensus.get("status"),
                "goal_requirement_satisfied": interaction_consensus.get("goal_requirement_satisfied"),
                "review_rows_received": interaction_consensus.get("review_rows_received", 0),
            },
            "review_track_independence": review_track_independence,
            "real_user_pipeline": {
                "status": real_user_pipeline.get("status"),
                "goal_complete": real_user_pipeline.get("goal_complete"),
                "child_statuses": real_user_pipeline.get("child_statuses", {}),
            },
            "external_validity": {
                "status": external_status.get("status"),
                "goal_complete": external_status.get("goal_complete"),
                "open_requirements": external_status.get("open_requirements", []),
            },
            "dossier": {
                "status": dossier.get("status"),
                "goal_complete": dossier.get("goal_complete"),
            },
        },
        "next_action": (
            "External evidence admitted. Mark the goal complete only after inspecting this artifact and the generated dossier."
            if goal_complete
            else "Collect missing or corrected external review rows, user-loop interaction review rows, and real/anonymized same-pack proof artifacts, then rerun this intake."
        ),
        "forbidden_claims": [] if goal_complete else [
            "External proof is complete.",
            "Blank reviewer templates satisfy human review.",
            "Artifact-quality blind review alone externally validates the user-perspective learning loop.",
            "The same reviewer IDs can satisfy both external review gates.",
            "A real-user pack is admitted without same-pack proof artifacts.",
        ],
    }
    intake_path = out_dir / "external_evidence_intake.json"
    _write_json(payload, intake_path)
    write_markdown(payload, intake_path.with_suffix(".md"))
    return payload


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# External Evidence Intake",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- External evidence supplied: `{payload['external_evidence_supplied']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Child Statuses",
        "",
        "| child | status | goal/completion |",
        "|---|---|---|",
    ]
    for name, child in payload["child_statuses"].items():
        lines.append(
            f"| `{name}` | `{child.get('status')}` | "
            f"`{child.get('goal_requirement_satisfied', child.get('goal_complete'))}` |"
        )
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
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--answer-key", default=DEFAULT_ANSWER_KEY)
    ap.add_argument("--review-results", nargs="*")
    ap.add_argument("--reviewer-manifest")
    ap.add_argument("--interaction-answer-key", default=DEFAULT_INTERACTION_ANSWER_KEY)
    ap.add_argument("--interaction-review-results", nargs="*")
    ap.add_argument("--interaction-reviewer-manifest")
    ap.add_argument("--real-user-pack-dir")
    ap.add_argument("--real-user-matrix")
    ap.add_argument("--real-user-proof-audit")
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
    payload = run_intake(
        out_dir=Path(args.out_dir),
        answer_key_path=Path(args.answer_key),
        review_result_paths=[Path(path) for path in args.review_results or []],
        reviewer_manifest_path=Path(args.reviewer_manifest) if args.reviewer_manifest else None,
        interaction_answer_key_path=Path(args.interaction_answer_key),
        interaction_review_result_paths=[Path(path) for path in args.interaction_review_results or []],
        interaction_reviewer_manifest_path=(
            Path(args.interaction_reviewer_manifest)
            if args.interaction_reviewer_manifest
            else None
        ),
        real_user_pack_dir=Path(args.real_user_pack_dir) if args.real_user_pack_dir else None,
        real_user_matrix_path=Path(args.real_user_matrix) if args.real_user_matrix else None,
        real_user_proof_audit_path=Path(args.real_user_proof_audit) if args.real_user_proof_audit else None,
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
