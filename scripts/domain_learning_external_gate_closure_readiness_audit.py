"""Audit that open external gates are actionable and non-admitting until returned."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "completion_audit": "docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json",
    "external_proof_dossier": "docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.json",
    "external_evidence_kit": "docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.json",
    "external_return_pipeline": "docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/external_return_pipeline.json",
    "external_return_false_positive": "docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.json",
    "external_admission_contract": "docs/runs/v234_external_admission_contract_audit_20260701.json",
    "adversarial_critique": "docs/runs/v224_adversarial_critique_readiness_audit_20260701.json",
    "field_guide": "docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/FIELD_GUIDE.md",
}

COMPLETION_OPEN_REQUIREMENTS = {
    "real_or_anonymized_user_domain_material",
    "blind_human_or_domain_expert_review",
    "user_perspective_interaction_review",
}
DOSSIER_OPEN_REQUIREMENTS = {
    "real_or_anonymized_user_domain_material",
    "blind_human_or_expert_review",
    "user_perspective_interaction_review",
}
REQUIRED_KIT_CHECKS = {
    "blind_review_public_bundle_key_free_and_checksum_clean",
    "blind_review_templates_actionable",
    "user_perspective_interaction_review_ready",
    "review_track_return_contract_separates_manifests",
    "real_user_template_is_intake_ready_scaffold",
    "real_user_pipeline_next_commands_present",
    "external_dossier_open_and_consistent",
    "completion_audit_core_ready_external_open",
}
REQUIRED_PIPELINE_CHECKS = {
    "inbox_ran",
    "completion_refreshed_from_return_dossier",
    "kit_refreshed_or_not_needed",
    "goal_completion_follows_completion_audit",
}
REQUIRED_FALSE_POSITIVE_CHECKS = {
    "partial_returns_do_not_complete_goal",
    "standard_review_plus_real_user_still_requires_interaction_review",
    "standard_and_interaction_reviews_still_require_real_user_proof",
    "all_three_fixture_is_positive_control_only",
    "swapped_review_bundles_do_not_admit",
    "answer_key_leak_blocks_intake",
    "shared_reviewers_across_review_tracks_do_not_admit",
    "bare_review_notes_do_not_admit",
    "item_base_advantage_does_not_admit",
    "fixture_inboxes_keep_answer_keys_private",
}
REQUIRED_SCENARIOS = {
    "no_evidence_waits",
    "standard_review_only_rejected",
    "interaction_review_only_rejected",
    "real_user_only_rejected",
    "standard_plus_real_without_interaction_rejected",
    "standard_plus_interaction_without_real_user_rejected",
    "all_three_fixture_admits_mechanically",
    "swapped_review_bundles_rejected",
    "answer_key_leak_rejected",
    "shared_reviewers_across_review_tracks_rejected",
    "bare_review_notes_rejected",
    "item_base_advantage_rejected",
}
REQUIRED_ADMISSION_RETURN_GROUPS = {
    "standard_blind_review",
    "user_loop_interaction_review",
    "real_user_same_pack_proof",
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


def _passed_checks(payload: dict[str, Any], required: set[str]) -> dict[str, bool]:
    checks = _checks_by_name(payload)
    return {name: bool(checks.get(name, {}).get("passed")) for name in sorted(required)}


def _path_exists(path_value: str | None) -> bool:
    return bool(path_value) and Path(path_value).exists()


def _pipeline_artifact_state(pipeline: dict[str, Any]) -> dict[str, Any]:
    artifacts = pipeline.get("artifacts") or {}
    required = {
        "pipeline",
        "pipeline_markdown",
        "inbox",
        "receipt",
        "receipt_markdown",
        "intake",
        "return_dossier",
        "completion",
        "completion_markdown",
        "external_evidence_kit",
        "external_evidence_field_guide",
    }
    return {
        "required": sorted(required),
        "missing_keys": sorted(required - set(artifacts)),
        "exists": {name: _path_exists(artifacts.get(name)) for name in sorted(required & set(artifacts))},
    }


def _scenario_state(false_positive: dict[str, Any]) -> dict[str, Any]:
    scenarios = false_positive.get("scenarios") or {}
    rows = {}
    for name, payload in scenarios.items():
        config = payload.get("config") or {}
        summary = payload.get("summary") or {}
        expected_goal = bool(config.get("expect_goal"))
        goal_complete = bool(summary.get("goal_complete"))
        rows[name] = {
            "expected_goal_complete": expected_goal,
            "goal_complete": goal_complete,
            "passed_matches_expectation": goal_complete == expected_goal,
            "pipeline_passed": summary.get("passed"),
            "status": summary.get("status"),
            "intake_status": summary.get("intake_status"),
        }
    return rows


def audit_external_gate_closure_readiness(paths: dict[str, Path]) -> dict[str, Any]:
    artifacts = {
        name: {
            "path": str(path),
            "exists": path.exists(),
        }
        for name, path in paths.items()
    }
    missing = [name for name, item in artifacts.items() if not item["exists"]]
    payloads = {name: load_json(path) for name, path in paths.items() if path.exists() and path.suffix == ".json"}
    field_guide = paths["field_guide"].read_text(errors="ignore") if paths.get("field_guide", Path()).exists() else ""

    completion = payloads.get("completion_audit", {})
    dossier = payloads.get("external_proof_dossier", {})
    kit = payloads.get("external_evidence_kit", {})
    pipeline = payloads.get("external_return_pipeline", {})
    false_positive = payloads.get("external_return_false_positive", {})
    admission_contract = payloads.get("external_admission_contract", {})
    critique = payloads.get("adversarial_critique", {})

    completion_summary = completion.get("summary") or {}
    dossier_summary = dossier.get("evidence_summary") or {}
    kit_handoff = kit.get("handoff_summary") or {}
    pipeline_children = pipeline.get("child_statuses") or {}
    pipeline_artifacts = _pipeline_artifact_state(pipeline)
    admission_contract_summary = admission_contract.get("summary") or {}
    scenario_state = _scenario_state(false_positive)

    completion_open = set(completion_summary.get("external_open_requirements") or [])
    dossier_open = set(dossier_summary.get("external_open_requirements") or [])
    kit_open = set(kit_handoff.get("open_requirements") or [])
    critique_open = set((critique.get("summary") or {}).get("external_open_requirements") or [])

    kit_required_check_state = _passed_checks(kit, REQUIRED_KIT_CHECKS)
    pipeline_check_state = _passed_checks(pipeline, REQUIRED_PIPELINE_CHECKS)
    false_positive_check_state = _passed_checks(false_positive, REQUIRED_FALSE_POSITIVE_CHECKS)
    admission_return_groups = set(admission_contract_summary.get("required_return_groups") or [])
    scenario_missing = sorted(REQUIRED_SCENARIOS - set(scenario_state))
    non_fixture_scenario_failures = [
        name
        for name, row in scenario_state.items()
        if name != "all_three_fixture_admits_mechanically"
        and row["goal_complete"]
    ]
    scenario_expectation_failures = [
        name
        for name, row in scenario_state.items()
        if not row["passed_matches_expectation"]
    ]

    checks = [
        check(
            "all_gate_readiness_artifacts_present",
            not missing,
            {"missing": missing, "artifact_count": len(artifacts)},
        ),
        check(
            "core_complete_but_external_truthfully_open",
            bool(completion.get("passed"))
            and completion.get("status") == "core_synthetic_objective_verified_external_open"
            and completion.get("core_synthetic_objective_complete") is True
            and completion.get("goal_complete") is False
            and completion.get("external_admission_complete") is False
            and completion_open == COMPLETION_OPEN_REQUIREMENTS
            and bool(dossier.get("passed"))
            and dossier.get("status") == "core_proof_ready_external_admission_open"
            and dossier.get("goal_complete") is False
            and dossier.get("external_complete") is False
            and dossier_open == DOSSIER_OPEN_REQUIREMENTS,
            {
                "completion_status": completion.get("status"),
                "completion_open_requirements": sorted(completion_open),
                "dossier_status": dossier.get("status"),
                "dossier_open_requirements": sorted(dossier_open),
            },
            "This proves only that the external boundary is truthful; it does not satisfy the external gates.",
        ),
        check(
            "collection_kit_is_actionable_key_free_and_separated",
            bool(kit.get("passed"))
            and kit.get("status") == "external_evidence_collection_ready"
            and kit.get("goal_complete") is False
            and all(kit_required_check_state.values())
            and int(kit_handoff.get("reviewer_items") or 0) >= 8
            and int(kit_handoff.get("interaction_reviewer_items") or 0) >= 7
            and kit_handoff.get("distinct_review_track_reviewer_ids_required") is True
            and kit_open == DOSSIER_OPEN_REQUIREMENTS,
            {
                "kit_status": kit.get("status"),
                "kit_required_checks": kit_required_check_state,
                "handoff_summary": kit_handoff,
            },
            "The kit is a collection path, not completed external evidence.",
        ),
        check(
            "field_guide_names_all_three_external_returns",
            all(
                token in field_guide
                for token in (
                    "review_results/",
                    "interaction_review_results/",
                    "interaction_reviewer_manifest.json",
                    "Real-user pack scaffold",
                    "Do not send `answer_key.json`",
                    "30+ character rationale note",
                    "Use reviewer IDs distinct",
                    "Rerun the V220 external return pipeline",
                )
            ),
            {
                "field_guide": str(paths.get("field_guide")),
                "has_standard_review_results": "review_results/" in field_guide,
                "has_interaction_review_results": "interaction_review_results/" in field_guide,
                "has_real_user_pack_scaffold": "Real-user pack scaffold" in field_guide,
                "has_answer_key_warning": "Do not send `answer_key.json`" in field_guide,
            },
        ),
        check(
            "return_pipeline_waits_and_refreshes_child_artifacts",
            bool(pipeline.get("passed"))
            and pipeline.get("status") == "external_return_pipeline_waiting"
            and pipeline.get("goal_complete") is False
            and pipeline.get("external_evidence_supplied") is False
            and all(pipeline_check_state.values())
            and pipeline_children.get("inbox", {}).get("status") == "external_evidence_inbox_waiting"
            and pipeline_children.get("intake", {}).get("status") == "waiting_for_external_evidence"
            and pipeline_children.get("completion", {}).get("core_synthetic_objective_complete") is True
            and pipeline_children.get("completion", {}).get("external_admission_complete") is False
            and not pipeline_artifacts["missing_keys"]
            and all(pipeline_artifacts["exists"].values()),
            {
                "pipeline_status": pipeline.get("status"),
                "pipeline_checks": pipeline_check_state,
                "child_statuses": pipeline_children,
                "artifact_state": pipeline_artifacts,
            },
        ),
        check(
            "external_admission_contract_is_explicit_and_non_admitting",
            bool(admission_contract.get("passed"))
            and admission_contract.get("status") == "external_admission_contract_verified"
            and admission_contract.get("goal_complete") is False
            and admission_contract_summary.get("open_external_gates") == 3
            and admission_return_groups == REQUIRED_ADMISSION_RETURN_GROUPS
            and admission_contract_summary.get("receipt_missing_count") == 3
            and admission_contract_summary.get("blocking_issue_count") == 0
            and admission_contract_summary.get("goal_evidence_complete_candidate") is False
            and admission_contract_summary.get("false_positive_required_checks_passed")
            == admission_contract_summary.get("false_positive_required_checks"),
            {
                "admission_contract_status": admission_contract.get("status"),
                "summary": admission_contract_summary,
                "allowed_claims": admission_contract.get("allowed_claims", []),
                "forbidden_claims": admission_contract.get("forbidden_claims", []),
            },
            "This is the external returned-evidence acceptance contract; it is not external evidence.",
        ),
        check(
            "false_positive_replay_blocks_partial_or_contaminated_returns",
            bool(false_positive.get("passed"))
            and false_positive.get("status") == "external_return_false_positive_audit_passed"
            and false_positive.get("goal_complete") is False
            and false_positive.get("fixture_only") is True
            and all(false_positive_check_state.values())
            and not scenario_missing
            and not scenario_expectation_failures
            and not non_fixture_scenario_failures,
            {
                "false_positive_status": false_positive.get("status"),
                "fixture_only": false_positive.get("fixture_only"),
                "required_checks": false_positive_check_state,
                "scenario_missing": scenario_missing,
                "scenario_expectation_failures": scenario_expectation_failures,
                "non_fixture_scenario_failures": non_fixture_scenario_failures,
                "scenario_state": scenario_state,
            },
            "The all-three fixture is allowed to close mechanics only as fixture evidence; V221 explicitly forbids counting it as real external proof.",
        ),
        check(
            "critique_ledger_keeps_external_gates_open",
            bool(critique.get("passed"))
            and critique.get("status") == "adversarial_critique_readiness_verified"
            and critique.get("goal_complete") is False
            and (critique.get("summary") or {}).get("open_external_gates") == 3
            and (critique.get("summary") or {}).get("unanswered") == 0
            and critique_open == COMPLETION_OPEN_REQUIREMENTS,
            {
                "critique_status": critique.get("status"),
                "critique_summary": critique.get("summary"),
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    summary = {
        "completion_open_requirements": sorted(completion_open),
        "dossier_open_requirements": sorted(dossier_open),
        "kit_open_requirements": sorted(kit_open),
        "critique_open_requirements": sorted(critique_open),
        "kit_required_checks_passed": sum(kit_required_check_state.values()),
        "kit_required_checks": len(kit_required_check_state),
        "pipeline_required_checks_passed": sum(pipeline_check_state.values()),
        "pipeline_required_checks": len(pipeline_check_state),
        "admission_contract_status": admission_contract.get("status"),
        "admission_contract_required_return_groups": sorted(admission_return_groups),
        "admission_contract_false_positive_checks_passed": (
            admission_contract_summary.get("false_positive_required_checks_passed")
            == admission_contract_summary.get("false_positive_required_checks")
        ),
        "false_positive_required_checks_passed": sum(false_positive_check_state.values()),
        "false_positive_required_checks": len(false_positive_check_state),
        "false_positive_scenarios": len(scenario_state),
        "non_fixture_scenario_failures": non_fixture_scenario_failures,
        "scenario_expectation_failures": scenario_expectation_failures,
        "goal_complete": False,
    }
    return {
        "status": "external_gate_closure_readiness_verified" if passed else "external_gate_closure_readiness_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "artifacts": artifacts,
        "caveat": (
            "This proves the external gates are actionable, key-free, and false-positive guarded. "
            "It does not provide real/anonymized user material or completed independent review rows."
        ),
        "next_action": (
            "Collect real external returns through V220: standard blind review, supplemental user-loop review, "
            "and same-pack real/anonymized user proof."
        ),
        "forbidden_claims": [
            "V227 is external evidence.",
            "The all-three V221 fixture proves external validity.",
            "A ready collection kit satisfies human/domain review.",
            "The real-user scaffold is admitted user material.",
            "The V234 admission contract is itself returned external evidence.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# External Gate Closure Readiness Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Caveat: {payload['caveat']}",
        f"- Next action: {payload['next_action']}",
        "",
        "## Summary",
        "",
        f"- Completion open requirements: `{summary['completion_open_requirements']}`",
        f"- Dossier open requirements: `{summary['dossier_open_requirements']}`",
        f"- Kit open requirements: `{summary['kit_open_requirements']}`",
        f"- Critique open requirements: `{summary['critique_open_requirements']}`",
        f"- Kit checks: `{summary['kit_required_checks_passed']}/{summary['kit_required_checks']}`",
        f"- Pipeline checks: `{summary['pipeline_required_checks_passed']}/{summary['pipeline_required_checks']}`",
        f"- Admission contract status: `{summary['admission_contract_status']}`",
        f"- Admission return groups: `{summary['admission_contract_required_return_groups']}`",
        f"- Admission false-positive checks passed: `{summary['admission_contract_false_positive_checks_passed']}`",
        f"- False-positive checks: `{summary['false_positive_required_checks_passed']}/{summary['false_positive_required_checks']}`",
        f"- False-positive scenarios: `{summary['false_positive_scenarios']}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 360:
            evidence = evidence[:357] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Artifacts", ""])
    for name, item in payload["artifacts"].items():
        lines.append(f"- `{name}`: `{item['path']}` exists `{item['exists']}`")
    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["forbidden_claims"]:
        lines.append(f"- {claim}")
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
    payload = audit_external_gate_closure_readiness(paths)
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
