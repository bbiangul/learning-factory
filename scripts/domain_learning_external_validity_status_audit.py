"""Integrate core proof status with external-validity gates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


CORE_EXTERNAL_REQUIREMENTS = {
    "real_or_anonymized_user_domain_material",
    "blind_human_or_expert_review",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def item(requirement: str, status: str, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "requirement": requirement,
        "status": status,
        "satisfied": status == "satisfied",
        "evidence": evidence,
        "caveat": caveat,
    }


def _core_requirements_satisfied(goal_status: dict[str, Any]) -> bool:
    for requirement in goal_status.get("requirements", []):
        if requirement.get("requirement") in CORE_EXTERNAL_REQUIREMENTS:
            continue
        if not requirement.get("satisfied"):
            return False
    return True


def _real_user_requirement(
    real_user_pack_intake: dict[str, Any],
    real_user_proof_admission: dict[str, Any] | None,
) -> dict[str, Any]:
    pack_ready = bool(real_user_pack_intake.get("goal_requirement_satisfied"))
    proof_admitted = bool(real_user_proof_admission and real_user_proof_admission.get("goal_requirement_satisfied"))
    evidence = {
        "pack_intake_status": real_user_pack_intake.get("status"),
        "pack_intake_goal_requirement_satisfied": real_user_pack_intake.get("goal_requirement_satisfied"),
        "pack_summary": real_user_pack_intake.get("summary", {}),
        "real_user_proof_admission_status": real_user_proof_admission.get("status") if real_user_proof_admission else None,
        "real_user_proof_admitted": proof_admitted,
    }
    if pack_ready and proof_admitted:
        return item(
            "real_or_anonymized_user_domain_material",
            "satisfied",
            evidence,
            "Real/anonymized user material has passed intake and same-pack proof admission.",
        )
    if pack_ready:
        return item(
            "real_or_anonymized_user_domain_material",
            "ready_for_proof",
            evidence,
            "The pack can enter the proof matrix, but intake alone is not final evidence.",
        )
    return item(
        "real_or_anonymized_user_domain_material",
        "open",
        evidence,
        "Synthetic packs and templates cannot satisfy the real-user external-validity requirement.",
    )


def _interaction_review_requirement(interaction_review_consensus: dict[str, Any]) -> dict[str, Any]:
    satisfied = bool(interaction_review_consensus.get("goal_requirement_satisfied"))
    return item(
        "user_perspective_interaction_review",
        "satisfied" if satisfied else "open",
        {
            "consensus_status": interaction_review_consensus.get("status"),
            "consensus_passed": interaction_review_consensus.get("passed"),
            "reviewers": interaction_review_consensus.get("reviewers", []),
            "review_rows_received": interaction_review_consensus.get("review_rows_received", 0),
            "criteria": interaction_review_consensus.get("criteria", {}),
        },
        "The nontechnical plan/ask/learn/reuse behavior must be reviewed separately from artifact quality.",
    )


def audit_external_validity_status(
    goal_status: dict[str, Any],
    blind_review_consensus: dict[str, Any],
    real_user_pack_intake: dict[str, Any],
    real_user_proof_admission: dict[str, Any] | None = None,
    interaction_review_consensus: dict[str, Any] | None = None,
) -> dict[str, Any]:
    core_satisfied = _core_requirements_satisfied(goal_status)
    blind_satisfied = bool(blind_review_consensus.get("goal_requirement_satisfied"))

    requirements = [
        item(
            "synthetic_core_system_proof",
            "satisfied" if core_satisfied else "open",
            {
                "source_status": goal_status.get("status"),
                "source_goal_complete": goal_status.get("goal_complete"),
                "source_satisfied_count": goal_status.get("satisfied_count"),
                "source_requirement_count": goal_status.get("requirement_count"),
                "source_open_requirements": goal_status.get("open_requirements", []),
            },
            "This core proof remains synthetic/local unless the real-user proof path also passes.",
        ),
        item(
            "blind_human_or_expert_review",
            "satisfied" if blind_satisfied else "open",
            {
                "consensus_status": blind_review_consensus.get("status"),
                "consensus_passed": blind_review_consensus.get("passed"),
                "reviewers": blind_review_consensus.get("reviewers", []),
                "review_rows_received": blind_review_consensus.get("review_rows_received", 0),
                "criteria": blind_review_consensus.get("criteria", {}),
            },
            "Readiness bundles or blank templates do not satisfy completed human/expert review.",
        ),
        _real_user_requirement(real_user_pack_intake, real_user_proof_admission),
    ]
    if interaction_review_consensus is not None:
        requirements.append(_interaction_review_requirement(interaction_review_consensus))

    open_or_pending = [entry for entry in requirements if not entry["satisfied"]]
    goal_complete = not open_or_pending
    if goal_complete:
        status = "goal_complete"
    elif not core_satisfied:
        status = "core_proof_open"
    elif any(entry["status"] == "ready_for_proof" for entry in open_or_pending):
        status = "external_validity_ready_for_real_user_proof"
    else:
        status = "external_validity_open"

    return {
        "status": status,
        "goal_complete": goal_complete,
        "requirements": requirements,
        "satisfied_count": len([entry for entry in requirements if entry["satisfied"]]),
        "requirement_count": len(requirements),
        "open_requirements": [entry["requirement"] for entry in open_or_pending],
        "completion_rule": (
            "V36 synthetic core proof must remain satisfied; V38 blind-review consensus must pass; "
            "V39 real/anonymized user pack intake must pass; V42 same-pack real-user proof admission must pass; "
            "and, when claimed, the user-perspective interaction review must pass."
        ),
        "current_safe_claim": (
            "Synthetic system-level learning and layer attribution are verified; "
            "external-validity gates are executable but not yet satisfied."
        ),
        "current_forbidden_claims": [
            "The proof is complete.",
            "The current proof uses real/anonymized user material.",
            "The current proof is blind human/expert-reviewed.",
            "A passing real-user intake template is the same thing as a passing same-pack real-user proof admission.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Learning Factory External Validity Status Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Requirements satisfied: `{payload['satisfied_count']}/{payload['requirement_count']}`",
        f"- Completion rule: {payload['completion_rule']}",
        f"- Current safe claim: {payload['current_safe_claim']}",
        "",
        "## Requirements",
        "",
        "| requirement | status | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for entry in payload["requirements"]:
        evidence = json.dumps(entry["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(
            f"| `{entry['requirement']}` | `{entry['status']}` | `{evidence}` | {entry.get('caveat') or ''} |"
        )
    lines.extend(["", "## Remaining Open Requirements", ""])
    for requirement in payload["open_requirements"]:
        lines.append(f"- `{requirement}`")
    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["current_forbidden_claims"]:
        lines.append(f"- {claim}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--goal-status", required=True)
    ap.add_argument("--blind-review-consensus", required=True)
    ap.add_argument("--real-user-pack-intake", required=True)
    ap.add_argument("--real-user-proof-admission")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_external_validity_status(
        load_json(Path(args.goal_status)),
        load_json(Path(args.blind_review_consensus)),
        load_json(Path(args.real_user_pack_intake)),
        load_json(Path(args.real_user_proof_admission)) if args.real_user_proof_admission else None,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"goal_complete": payload["goal_complete"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
