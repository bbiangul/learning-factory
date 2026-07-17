"""Audit the returned-evidence contract for closing external admission gates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "completion": "docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json",
    "dossier": "docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.json",
    "collection_kit": "docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.json",
    "return_pipeline": "docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/external_return_pipeline.json",
    "receipt": "docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/inbox_run/external_evidence_receipt.json",
    "false_positive": "docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.json",
    "field_guide": "docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/FIELD_GUIDE.md",
    "inbox_readme": "docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/inbox/README.md",
}

OPEN_COMPLETION_REQUIREMENTS = {
    "real_or_anonymized_user_domain_material",
    "blind_human_or_domain_expert_review",
    "user_perspective_interaction_review",
}
OPEN_DOSSIER_REQUIREMENTS = {
    "real_or_anonymized_user_domain_material",
    "blind_human_or_expert_review",
    "user_perspective_interaction_review",
}
FALSE_POSITIVE_REQUIRED = {
    "partial_returns_do_not_complete_goal",
    "standard_review_plus_real_user_still_requires_interaction_review",
    "standard_and_interaction_reviews_still_require_real_user_proof",
    "swapped_review_bundles_do_not_admit",
    "answer_key_leak_blocks_intake",
    "shared_reviewers_across_review_tracks_do_not_admit",
    "bare_review_notes_do_not_admit",
    "item_base_advantage_does_not_admit",
    "fixture_inboxes_keep_answer_keys_private",
}
RECEIPT_MISSING = {
    "complete blind-review rows plus reviewer manifest",
    "supplemental user-loop review rows plus reviewer manifest",
    "real/anonymized pack plus same-pack matrix and proof audit",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _checks_by_name(payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        str(item.get("name")): item
        for item in payload.get("checks", [])
        if item.get("name")
    }


def _contains_all(text: str, needles: set[str]) -> dict[str, bool]:
    lowered = text.lower()
    return {needle: needle.lower() in lowered for needle in sorted(needles)}


def _all_true(row: dict[str, bool]) -> bool:
    return all(row.values())


def audit_external_admission_contract(paths: dict[str, Path]) -> dict[str, Any]:
    artifacts = {
        name: {"path": str(path), "exists": path.exists()}
        for name, path in paths.items()
    }
    missing = [name for name, item in artifacts.items() if not item["exists"]]
    payloads = {
        name: load_json(path)
        for name, path in paths.items()
        if path.exists() and path.suffix == ".json"
    }
    field_guide = paths["field_guide"].read_text(errors="ignore") if paths["field_guide"].exists() else ""
    inbox_readme = paths["inbox_readme"].read_text(errors="ignore") if paths["inbox_readme"].exists() else ""
    guide_and_inbox = f"{field_guide}\n{inbox_readme}"

    completion = payloads.get("completion", {})
    dossier = payloads.get("dossier", {})
    kit = payloads.get("collection_kit", {})
    pipeline = payloads.get("return_pipeline", {})
    receipt = payloads.get("receipt", {})
    false_positive = payloads.get("false_positive", {})

    completion_summary = completion.get("summary") or {}
    dossier_summary = dossier.get("evidence_summary") or {}
    kit_handoff = kit.get("handoff_summary") or {}
    pipeline_children = pipeline.get("child_statuses") or {}
    false_checks = _checks_by_name(false_positive)

    standard_terms = _contains_all(guide_and_inbox, {
        "review_results/",
        "reviewer_manifest.json",
        "answer_key.json",
        "30+ character rationale",
    })
    interaction_terms = _contains_all(guide_and_inbox, {
        "interaction_review_results/",
        "interaction_reviewer_manifest.json",
        "distinct",
        "user-loop",
        "answer_key.json",
    })
    real_user_terms = _contains_all(guide_and_inbox, {
        "real_user_pack",
        "domain_proof_matrix.json",
        "domain_proof_audit.json",
        "at least 40 words",
        "100 total",
        "held-out tasks excluded",
    })
    rerun_terms = _contains_all(guide_and_inbox, {
        "rerun",
        "v220",
        "external return pipeline",
    })
    false_check_state = {
        name: bool(false_checks.get(name, {}).get("passed"))
        for name in sorted(FALSE_POSITIVE_REQUIRED)
    }
    required_receipt_states = {
        "review_evidence_state": receipt.get("review_evidence_state") == "not_supplied",
        "interaction_review_evidence_state": receipt.get("interaction_review_evidence_state") == "not_supplied",
        "real_user_evidence_state": receipt.get("real_user_evidence_state") == "not_supplied",
        "missing_for_goal": set(receipt.get("missing_for_goal") or []) == RECEIPT_MISSING,
        "blocking_issues_empty": receipt.get("blocking_issues") == [],
        "goal_evidence_complete_candidate_false": receipt.get("goal_evidence_complete_candidate") is False,
    }

    checks = [
        check(
            "all_contract_artifacts_present",
            not missing,
            {"missing": missing, "artifact_count": len(artifacts)},
        ),
        check(
            "proof_state_open_and_contract_needed",
            completion.get("status") == "core_synthetic_objective_verified_external_open"
            and completion.get("passed") is True
            and completion.get("goal_complete") is False
            and completion_summary.get("external_requirements_satisfied") == 0
            and completion_summary.get("external_requirements") == 3
            and set(completion_summary.get("external_open_requirements") or []) == OPEN_COMPLETION_REQUIREMENTS
            and dossier.get("status") == "core_proof_ready_external_admission_open"
            and dossier.get("passed") is True
            and dossier.get("external_complete") is False
            and set(dossier_summary.get("external_open_requirements") or []) == OPEN_DOSSIER_REQUIREMENTS,
            {
                "completion_status": completion.get("status"),
                "completion_open": completion_summary.get("external_open_requirements"),
                "dossier_status": dossier.get("status"),
                "dossier_open": dossier_summary.get("external_open_requirements"),
            },
        ),
        check(
            "standard_blind_review_return_contract_complete",
            kit.get("passed") is True
            and kit_handoff.get("reviewer_items", 0) >= 24
            and kit_handoff.get("reviewer_bundle")
            and kit_handoff.get("standard_reviewer_manifest_return") == "reviewer_manifest.json"
            and _all_true(standard_terms),
            {
                "reviewer_bundle": kit_handoff.get("reviewer_bundle"),
                "reviewer_items": kit_handoff.get("reviewer_items"),
                "standard_reviewer_manifest_return": kit_handoff.get("standard_reviewer_manifest_return"),
                "text_contract_terms": standard_terms,
            },
            "This verifies the return contract, not completed human review.",
        ),
        check(
            "user_loop_review_return_contract_complete",
            kit.get("passed") is True
            and kit_handoff.get("interaction_reviewer_items", 0) >= 7
            and kit_handoff.get("interaction_reviewer_bundle")
            and kit_handoff.get("interaction_reviewer_manifest_return") == "interaction_reviewer_manifest.json"
            and kit_handoff.get("distinct_review_track_reviewer_ids_required") is True
            and _all_true(interaction_terms),
            {
                "interaction_reviewer_bundle": kit_handoff.get("interaction_reviewer_bundle"),
                "interaction_reviewer_items": kit_handoff.get("interaction_reviewer_items"),
                "interaction_reviewer_manifest_return": kit_handoff.get("interaction_reviewer_manifest_return"),
                "distinct_review_track_reviewer_ids_required": kit_handoff.get("distinct_review_track_reviewer_ids_required"),
                "text_contract_terms": interaction_terms,
            },
            "This verifies the supplemental review return contract, not completed review.",
        ),
        check(
            "real_user_same_pack_return_contract_complete",
            kit.get("passed") is True
            and kit_handoff.get("real_user_template")
            and _all_true(real_user_terms),
            {
                "real_user_template": kit_handoff.get("real_user_template"),
                "pipeline_status": kit_handoff.get("pipeline_status"),
                "text_contract_terms": real_user_terms,
            },
            "This verifies the real-user pack/proof return contract; it does not admit the template.",
        ),
        check(
            "receipt_reports_current_missing_evidence_without_admission",
            receipt.get("status") == "returned_evidence_receipt_clean"
            and receipt.get("ready_for_intake") is True
            and receipt.get("goal_evidence_complete_candidate") is False
            and _all_true(required_receipt_states),
            {
                "receipt_status": receipt.get("status"),
                "receipt_states": {
                    "review": receipt.get("review_evidence_state"),
                    "interaction": receipt.get("interaction_review_evidence_state"),
                    "real_user": receipt.get("real_user_evidence_state"),
                },
                "missing_for_goal": receipt.get("missing_for_goal"),
                "state_checks": required_receipt_states,
            },
        ),
        check(
            "false_positive_contract_covers_bad_returns",
            false_positive.get("status") == "external_return_false_positive_audit_passed"
            and false_positive.get("passed") is True
            and false_positive.get("goal_complete") is False
            and false_positive.get("fixture_only") is True
            and _all_true(false_check_state),
            {
                "status": false_positive.get("status"),
                "fixture_only": false_positive.get("fixture_only"),
                "required_checks": false_check_state,
            },
            "The all-three positive control remains fixture-only and cannot count as external evidence.",
        ),
        check(
            "rerun_path_refreshes_dossier_completion_and_kit",
            pipeline.get("status") == "external_return_pipeline_waiting"
            and pipeline.get("passed") is True
            and pipeline.get("goal_complete") is False
            and (pipeline_children.get("completion") or {}).get("core_synthetic_objective_complete") is True
            and (pipeline_children.get("external_evidence_kit") or {}).get("passed") is True
            and _all_true(rerun_terms),
            {
                "pipeline_status": pipeline.get("status"),
                "pipeline_children": pipeline_children,
                "text_contract_terms": rerun_terms,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "external_admission_contract_verified" if passed else "external_admission_contract_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": {
            "open_external_gates": 3,
            "required_return_groups": [
                "standard_blind_review",
                "user_loop_interaction_review",
                "real_user_same_pack_proof",
            ],
            "receipt_missing_count": len(receipt.get("missing_for_goal") or []),
            "blocking_issue_count": len(receipt.get("blocking_issues") or []),
            "goal_evidence_complete_candidate": receipt.get("goal_evidence_complete_candidate"),
            "false_positive_required_checks": len(FALSE_POSITIVE_REQUIRED),
            "false_positive_required_checks_passed": sum(false_check_state.values()),
        },
        "checks": checks,
        "allowed_claims": [
            "The external admission contract is explicit and machine-checked for the three open external gates.",
            "Returned evidence must include standard blind review, separate user-loop interaction review, and same-pack real/anonymized user proof before the goal can close.",
        ],
        "forbidden_claims": [
            "The external gates are complete.",
            "The current empty inbox is external evidence.",
            "Fixture returns or scaffold templates admit the full learning-factory goal.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# External Admission Contract Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        "- Caveat: This audits the returned-evidence contract; it does not supply external evidence.",
        "",
        "## Summary",
        "",
        f"- Open external gates: `{summary.get('open_external_gates')}`",
        f"- Required return groups: `{', '.join(summary.get('required_return_groups', []))}`",
        f"- Receipt missing count: `{summary.get('receipt_missing_count')}`",
        f"- Blocking issue count: `{summary.get('blocking_issue_count')}`",
        f"- Goal evidence complete candidate: `{summary.get('goal_evidence_complete_candidate')}`",
        f"- False-positive checks: `{summary.get('false_positive_required_checks_passed')}/{summary.get('false_positive_required_checks')}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 320:
            evidence = evidence[:317] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Allowed Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["allowed_claims"])
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    paths = {name: Path(getattr(args, name)) for name in DEFAULTS}
    payload = audit_external_admission_contract(paths)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({
        "passed": payload["passed"],
        "status": payload["status"],
        "goal_complete": payload["goal_complete"],
    }, indent=2))


if __name__ == "__main__":
    main()
