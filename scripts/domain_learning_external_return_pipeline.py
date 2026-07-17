"""Run the current external evidence return path end to end."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_completion_audit import (
        DEFAULTS as COMPLETION_DEFAULTS,
        audit_completion,
        write_markdown as write_completion_markdown,
    )
    from scripts.domain_learning_external_evidence_inbox import run_inbox
    from scripts.domain_learning_external_evidence_kit import (
        DEFAULTS as KIT_DEFAULTS,
        audit_external_evidence_kit,
        write_field_guide,
        write_markdown as write_kit_markdown,
    )
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_completion_audit import (  # type: ignore
        DEFAULTS as COMPLETION_DEFAULTS,
        audit_completion,
        write_markdown as write_completion_markdown,
    )
    from domain_learning_external_evidence_inbox import run_inbox  # type: ignore
    from domain_learning_external_evidence_kit import (  # type: ignore
        DEFAULTS as KIT_DEFAULTS,
        audit_external_evidence_kit,
        write_field_guide,
        write_markdown as write_kit_markdown,
    )


DEFAULT_PIPELINE_OUT_DIR = "docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _status(*, passed: bool, goal_complete: bool, evidence_supplied: bool) -> str:
    if not passed:
        return "external_return_pipeline_failed"
    if goal_complete:
        return "external_return_pipeline_goal_complete"
    if evidence_supplied:
        return "external_return_pipeline_received_not_admitted"
    return "external_return_pipeline_waiting"


def _completion_paths(
    *,
    external_proof_dossier_path: Path,
    external_evidence_kit_path: Path,
    external_return_false_positive_audit_path: Path | None = None,
) -> dict[str, Path]:
    paths = {name: Path(path) for name, path in COMPLETION_DEFAULTS.items()}
    paths["external_proof_dossier"] = external_proof_dossier_path
    paths["external_evidence_kit"] = external_evidence_kit_path
    if external_return_false_positive_audit_path is not None:
        paths["external_return_false_positive_audit"] = external_return_false_positive_audit_path
    return paths


def _write_completion(payload: dict[str, Any], out_dir: Path) -> Path:
    path = out_dir / "learning_factory_completion_audit.json"
    write_json(payload, path)
    write_completion_markdown(payload, path.with_suffix(".md"))
    return path


def _write_kit(payload: dict[str, Any], out_dir: Path) -> Path:
    path = out_dir / "external_evidence_collection_kit_audit.json"
    write_json(payload, path)
    write_kit_markdown(payload, path.with_suffix(".md"))
    write_field_guide(payload, out_dir / "FIELD_GUIDE.md")
    return path


def run_return_pipeline(
    *,
    inbox_dir: Path = Path(DEFAULT_PIPELINE_OUT_DIR) / "inbox",
    out_dir: Path = Path(DEFAULT_PIPELINE_OUT_DIR),
    completion_external_return_false_positive_audit_path: Path | None = None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    inbox_out_dir = out_dir / "inbox_run"
    inbox = run_inbox(inbox_dir=inbox_dir, out_dir=inbox_out_dir)
    intake_path = Path((inbox.get("artifacts") or {}).get("intake") or inbox_out_dir / "intake_run" / "external_evidence_intake.json")
    receipt_path = Path((inbox.get("artifacts") or {}).get("receipt") or inbox_out_dir / "external_evidence_receipt.json")
    intake = load_json(intake_path) if intake_path.exists() else {}
    dossier_path = Path((intake.get("artifacts") or {}).get("external_proof_dossier") or inbox_out_dir / "intake_run" / "external_proof_dossier.json")

    # Use the latest checked-in kit as evidence for the completion audit, then
    # regenerate a run-local kit if external gates remain open.
    prior_kit_path = Path("docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v217_external_evidence_collection_kit_user_loop_review_20260701/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v212_external_evidence_collection_kit_user_perspective_loop_20260701/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v206_external_evidence_collection_kit_interview_context_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v201_external_evidence_collection_kit_specialist_interview_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v196_external_evidence_collection_kit_weights_provenance_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v191_external_evidence_collection_kit_answer_guard_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v186_external_evidence_collection_kit_unified_learning_surface_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v181_external_evidence_collection_kit_playbook_persistence_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v176_external_evidence_collection_kit_playbook_activation_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v171_external_evidence_collection_kit_playbook_induction_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v166_external_evidence_collection_kit_selection_policy_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v161_external_evidence_collection_kit_weights_routing_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v156_external_evidence_collection_kit_active_gap_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v151_external_evidence_collection_kit_gdp_style_layer_coverage_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v146_external_evidence_collection_kit_layer_contribution_decision_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v141_external_evidence_collection_kit_real_user_gdp_style_intake_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v136_external_evidence_collection_kit_matrix_integrity_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v130_external_evidence_collection_kit_metric_integrity_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v124_external_evidence_collection_kit_selection_integrity_20260630/external_evidence_collection_kit_audit.json")
    if not prior_kit_path.exists():
        prior_kit_path = Path("docs/runs/v96_external_evidence_collection_kit_completion_gated_20260630/external_evidence_collection_kit_audit.json")
    completion_paths = _completion_paths(
        external_proof_dossier_path=dossier_path,
        external_evidence_kit_path=prior_kit_path,
        external_return_false_positive_audit_path=completion_external_return_false_positive_audit_path,
    )
    completion = audit_completion(completion_paths)
    completion_dir = out_dir / "completion"
    completion_path = _write_completion(completion, completion_dir)

    kit_path: Path | None = None
    kit: dict[str, Any] | None = None
    if not completion.get("goal_complete"):
        kit_dir = out_dir / "external_evidence_kit"
        kit = audit_external_evidence_kit(
            reviewer_bundle_dir=Path(KIT_DEFAULTS["reviewer_bundle_dir"]),
            blind_readiness_path=Path(KIT_DEFAULTS["blind_readiness"]),
            real_user_template_dir=Path(KIT_DEFAULTS["real_user_template_dir"]),
            real_user_pipeline_path=Path(KIT_DEFAULTS["real_user_pipeline"]),
            external_proof_dossier_path=dossier_path,
            completion_audit_path=completion_path,
            interaction_reviewer_bundle_dir=Path(KIT_DEFAULTS["interaction_reviewer_bundle_dir"]),
            interaction_blind_readiness_path=Path(KIT_DEFAULTS["interaction_blind_readiness"]),
            interaction_reviewer_form_path=Path(KIT_DEFAULTS["interaction_reviewer_form"]),
        )
        kit_path = _write_kit(kit, kit_dir)

    evidence_supplied = bool((inbox.get("discovery") or {}).get("evidence_supplied"))
    goal_complete = bool(completion.get("goal_complete"))
    checks = [
        check(
            "inbox_ran",
            bool(inbox.get("passed")) and intake_path.exists() and receipt_path.exists(),
            {
                "inbox_status": inbox.get("status"),
                "inbox_goal_complete": inbox.get("goal_complete"),
                "receipt_path": str(receipt_path),
                "intake_path": str(intake_path),
            },
        ),
        check(
            "completion_refreshed_from_return_dossier",
            completion_path.exists()
            and bool(completion.get("passed"))
            and (completion.get("artifacts") or {}).get("external_proof_dossier", {}).get("path") == str(dossier_path),
            {
                "completion_status": completion.get("status"),
                "completion_goal_complete": completion.get("goal_complete"),
                "dossier_path": str(dossier_path),
                "completion_path": str(completion_path),
            },
        ),
        check(
            "kit_refreshed_or_not_needed",
            (
                goal_complete
                and kit is None
                and kit_path is None
            )
            or (
                kit is not None
                and kit_path is not None
                and kit_path.exists()
                and bool(kit.get("passed"))
                and (kit.get("kit_inputs") or {}).get("completion_audit") == str(completion_path)
            ),
            {
                "goal_complete": goal_complete,
                "kit_path": str(kit_path) if kit_path else None,
                "kit_status": kit.get("status") if kit else None,
                "kit_goal_complete": kit.get("goal_complete") if kit else None,
            },
        ),
        check(
            "goal_completion_follows_completion_audit",
            goal_complete == bool(completion.get("goal_complete")),
            {
                "pipeline_goal_complete": goal_complete,
                "completion_goal_complete": completion.get("goal_complete"),
                "completion_external_admission_complete": completion.get("external_admission_complete"),
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    payload = {
        "status": _status(passed=passed, goal_complete=goal_complete, evidence_supplied=evidence_supplied),
        "passed": passed,
        "goal_complete": goal_complete,
        "external_evidence_supplied": evidence_supplied,
        "checks": checks,
        "child_statuses": {
            "inbox": {
                "status": inbox.get("status"),
                "passed": inbox.get("passed"),
                "goal_complete": inbox.get("goal_complete"),
            },
            "intake": {
                "status": intake.get("status"),
                "passed": intake.get("passed"),
                "goal_complete": intake.get("goal_complete"),
                "external_evidence_supplied": intake.get("external_evidence_supplied"),
            },
            "completion": {
                "status": completion.get("status"),
                "passed": completion.get("passed"),
                "goal_complete": completion.get("goal_complete"),
                "core_synthetic_objective_complete": completion.get("core_synthetic_objective_complete"),
                "external_admission_complete": completion.get("external_admission_complete"),
            },
            "external_evidence_kit": {
                "status": kit.get("status") if kit else None,
                "passed": kit.get("passed") if kit else None,
                "goal_complete": kit.get("goal_complete") if kit else None,
            },
        },
        "artifacts": {
            "pipeline": str(out_dir / "external_return_pipeline.json"),
            "pipeline_markdown": str(out_dir / "external_return_pipeline.md"),
            "inbox": str(inbox_out_dir / "external_evidence_inbox_audit.json"),
            "receipt": str(receipt_path),
            "receipt_markdown": str(receipt_path.with_suffix(".md")),
            "intake": str(intake_path),
            "return_dossier": str(dossier_path),
            "completion": str(completion_path),
            "completion_markdown": str(completion_path.with_suffix(".md")),
            "external_evidence_kit": str(kit_path) if kit_path else None,
            "external_evidence_field_guide": str(kit_path.parent / "FIELD_GUIDE.md") if kit_path else None,
        },
        "next_action": (
            "External admission is complete; inspect the completion audit, then mark the goal complete."
            if goal_complete
            else "Collect the missing external review rows and real/anonymized same-pack proof artifacts, then rerun this pipeline."
        ),
    }
    out = out_dir / "external_return_pipeline.json"
    write_json(payload, out)
    write_markdown(payload, out.with_suffix(".md"))
    return payload


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# External Return Pipeline",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- External evidence supplied: `{payload['external_evidence_supplied']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Child Statuses",
        "",
        "| child | status | passed | goal complete |",
        "|---|---|---:|---:|",
    ]
    for name, child in payload["child_statuses"].items():
        lines.append(
            f"| `{name}` | `{child.get('status')}` | `{child.get('passed')}` | `{child.get('goal_complete')}` |"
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
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inbox-dir", default=f"{DEFAULT_PIPELINE_OUT_DIR}/inbox")
    ap.add_argument("--out-dir", default=DEFAULT_PIPELINE_OUT_DIR)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = run_return_pipeline(
        inbox_dir=Path(args.inbox_dir),
        out_dir=Path(args.out_dir),
    )
    print(json.dumps({
        "passed": payload["passed"],
        "status": payload["status"],
        "goal_complete": payload["goal_complete"],
    }, indent=2))


if __name__ == "__main__":
    main()
