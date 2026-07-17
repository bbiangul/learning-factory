"""Audit the handoff kit for collecting external learning-factory evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


REVIEWER_PUBLIC_FILES = {
    "PUBLIC_MANIFEST.json",
    "REVIEWER_INSTRUCTIONS.md",
    "review_items.jsonl",
    "review_packet.md",
    "review_results_template.jsonl",
    "reviewer_manifest_template.json",
}
FORBIDDEN_REVIEWER_FILES = {"answer_key.json"}
FORBIDDEN_PUBLIC_KEYS = {"labels", "factory_lane", "factory_leaf_lane", "base_score", "factory_score"}
REAL_USER_TEMPLATE_FILES = {
    "README.md",
    "user_domain_manifest.json",
    "training_examples.jsonl",
    "heldout_tasks.json",
    "source/README.md",
}
REQUIRED_PIPELINE_COMMANDS = {
    "make_manifest",
    "run_trial",
    "build_matrix",
    "proof_audit",
    "rerun_pipeline_with_artifacts",
}
EXTERNAL_OPEN_REQUIREMENTS = {
    "blind_human_or_expert_review",
    "real_or_anonymized_user_domain_material",
}
INTERACTION_OPEN_REQUIREMENT = "user_perspective_interaction_review"


DEFAULTS = {
    "reviewer_bundle_dir": "docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630",
    "blind_readiness": "docs/runs/v81_blind_review_readiness_audit_20260630.json",
    "real_user_template_dir": "docs/domain_packs/_templates/real_user_pack",
    "real_user_pipeline": "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json",
    "external_proof_dossier": "docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/inbox_run/intake_run/external_proof_dossier.json",
    "completion_audit": "docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json",
    "interaction_reviewer_bundle_dir": "docs/runs/v215_user_perspective_review_public_bundle_20260701",
    "interaction_blind_readiness": "docs/runs/v215_user_perspective_review_readiness_audit_20260701.json",
    "interaction_reviewer_form": "docs/runs/v216_user_perspective_reviewer_form_20260701/external_reviewer_form_audit.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _reviewer_bundle_check(bundle_dir: Path) -> dict[str, Any]:
    files = {path.name for path in bundle_dir.iterdir()} if bundle_dir.exists() else set()
    manifest_path = bundle_dir / "PUBLIC_MANIFEST.json"
    manifest = load_json(manifest_path) if manifest_path.exists() else {}
    checksums = manifest.get("checksums", {})
    checksum_results = {}
    for filename, digest in checksums.items():
        path = bundle_dir / filename
        checksum_results[filename] = path.exists() and sha256(path) == digest
    items_path = bundle_dir / "review_items.jsonl"
    public_keys: set[str] = set()
    if items_path.exists():
        for item in load_jsonl(items_path):
            public_keys.update(item.keys())
    result_template_path = bundle_dir / "review_results_template.jsonl"
    template_rows = load_jsonl(result_template_path) if result_template_path.exists() else []
    manifest_template_path = bundle_dir / "reviewer_manifest_template.json"
    reviewer_manifest_template = load_json(manifest_template_path) if manifest_template_path.exists() else {}
    manifest_reviewers = reviewer_manifest_template.get("reviewers", [])
    reviewer_fields = set(manifest_reviewers[0].keys()) if manifest_reviewers else set()
    instructions = (bundle_dir / "REVIEWER_INSTRUCTIONS.md").read_text(errors="ignore") if (bundle_dir / "REVIEWER_INSTRUCTIONS.md").exists() else ""
    return {
        "files": sorted(files),
        "required_missing": sorted(REVIEWER_PUBLIC_FILES - files),
        "forbidden_present": sorted(FORBIDDEN_REVIEWER_FILES & files),
        "manifest_private_excluded": sorted(manifest.get("private_files_excluded", [])),
        "manifest_checksum_self_present": "PUBLIC_MANIFEST.json" in checksums,
        "checksum_results": checksum_results,
        "public_keys": sorted(public_keys),
        "forbidden_public_keys": sorted(FORBIDDEN_PUBLIC_KEYS & public_keys),
        "template_rows": len(template_rows),
        "template_blank": all(not row.get("reviewer_id") and not row.get("choice") for row in template_rows),
        "reviewer_manifest_fields": sorted(reviewer_fields),
        "instructions_mentions_answer_key_excluded": "answer key" in instructions.lower() and "not included" in instructions.lower(),
        "instructions_mentions_substantive_notes": "30" in instructions and "rationale" in instructions.lower(),
    }


def _real_user_template_check(template_dir: Path) -> dict[str, Any]:
    files = {
        str(path.relative_to(template_dir))
        for path in template_dir.rglob("*")
        if path.is_file()
    } if template_dir.exists() else set()
    manifest_path = template_dir / "user_domain_manifest.json"
    manifest = load_json(manifest_path) if manifest_path.exists() else {}
    readme = (template_dir / "README.md").read_text(errors="ignore") if (template_dir / "README.md").exists() else ""
    return {
        "files": sorted(files),
        "required_missing": sorted(REAL_USER_TEMPLATE_FILES - files),
        "material_status": manifest.get("material_status"),
        "anonymization_attested": (manifest.get("anonymization") or {}).get("attestation"),
        "eval_consent": (manifest.get("consent") or {}).get("permission_to_use_for_eval"),
        "has_placeholders": "replace_with" in json.dumps(manifest).lower() or "placeholder" in readme.lower(),
        "readme_mentions_minimums": all(token in readme.lower() for token in ["8 training", "16 held-out", "2 supported source"]),
        "readme_mentions_audit_command": "domain_learning_real_user_pack_audit.py" in readme,
    }


def _pipeline_check(pipeline: dict[str, Any]) -> dict[str, Any]:
    commands = pipeline.get("next_commands", {})
    return {
        "status": pipeline.get("status"),
        "goal_complete": pipeline.get("goal_complete"),
        "pack_dir": pipeline.get("pack_dir"),
        "command_names": sorted(commands),
        "missing_commands": sorted(REQUIRED_PIPELINE_COMMANDS - set(commands)),
        "child_statuses": pipeline.get("child_statuses", {}),
    }


def _dossier_check(dossier: dict[str, Any]) -> dict[str, Any]:
    evidence_summary = dossier.get("evidence_summary") or {}
    open_requirements = set(evidence_summary.get("external_open_requirements", []))
    return {
        "status": dossier.get("status"),
        "passed": dossier.get("passed"),
        "goal_complete": dossier.get("goal_complete"),
        "external_complete": dossier.get("external_complete"),
        "open_requirements": sorted(open_requirements),
        "external_gate_state": evidence_summary.get("external_gate_state", {}),
        "expected_open_requirements_present": sorted(EXTERNAL_OPEN_REQUIREMENTS & open_requirements),
    }


def _completion_check(completion: dict[str, Any]) -> dict[str, Any]:
    summary = completion.get("summary") or {}
    return {
        "status": completion.get("status"),
        "passed": completion.get("passed"),
        "goal_complete": completion.get("goal_complete"),
        "core_synthetic_objective_complete": completion.get("core_synthetic_objective_complete"),
        "external_admission_complete": completion.get("external_admission_complete"),
        "core_requirements_satisfied": summary.get("core_requirements_satisfied"),
        "core_requirements": summary.get("core_requirements"),
        "external_requirements_satisfied": summary.get("external_requirements_satisfied"),
        "external_requirements": summary.get("external_requirements"),
        "external_open_requirements": summary.get("external_open_requirements", []),
    }


def audit_external_evidence_kit(
    *,
    reviewer_bundle_dir: Path,
    blind_readiness_path: Path,
    real_user_template_dir: Path,
    real_user_pipeline_path: Path,
    external_proof_dossier_path: Path,
    completion_audit_path: Path,
    interaction_reviewer_bundle_dir: Path | None = None,
    interaction_blind_readiness_path: Path | None = None,
    interaction_reviewer_form_path: Path | None = None,
) -> dict[str, Any]:
    blind_readiness = load_json(blind_readiness_path) if blind_readiness_path.exists() else {}
    interaction_blind_readiness = (
        load_json(interaction_blind_readiness_path)
        if interaction_blind_readiness_path and interaction_blind_readiness_path.exists()
        else {}
    )
    interaction_form = (
        load_json(interaction_reviewer_form_path)
        if interaction_reviewer_form_path and interaction_reviewer_form_path.exists()
        else {}
    )
    pipeline = load_json(real_user_pipeline_path) if real_user_pipeline_path.exists() else {}
    dossier = load_json(external_proof_dossier_path) if external_proof_dossier_path.exists() else {}
    completion = load_json(completion_audit_path) if completion_audit_path.exists() else {}
    reviewer = _reviewer_bundle_check(reviewer_bundle_dir)
    interaction_reviewer = (
        _reviewer_bundle_check(interaction_reviewer_bundle_dir)
        if interaction_reviewer_bundle_dir is not None
        else {}
    )
    real_user_template = _real_user_template_check(real_user_template_dir)
    pipeline_state = _pipeline_check(pipeline)
    dossier_state = _dossier_check(dossier)
    completion_state = _completion_check(completion)
    expected_open_requirements = set(EXTERNAL_OPEN_REQUIREMENTS)
    expected_completion_open_requirements = {
        "blind_human_or_domain_expert_review",
        "real_or_anonymized_user_domain_material",
    }
    if interaction_reviewer:
        expected_open_requirements.add(INTERACTION_OPEN_REQUIREMENT)
        expected_completion_open_requirements.add(INTERACTION_OPEN_REQUIREMENT)
    dossier_gate_state = dossier_state.get("external_gate_state") or {}
    dossier_expected_open_requirements = set(
        dossier_gate_state.get("expected_open_requirements") or expected_open_requirements
    )

    checks = [
        check(
            "blind_review_public_bundle_key_free_and_checksum_clean",
            not reviewer["required_missing"]
            and not reviewer["forbidden_present"]
            and "answer_key.json" in reviewer["manifest_private_excluded"]
            and not reviewer["manifest_checksum_self_present"]
            and bool(reviewer["checksum_results"])
            and all(reviewer["checksum_results"].values()),
            reviewer,
            "The public bundle can be sent to reviewers; the answer key stays private.",
        ),
        check(
            "blind_review_templates_actionable",
            bool(blind_readiness.get("passed"))
            and not reviewer["forbidden_public_keys"]
            and reviewer["template_rows"] >= 8
            and reviewer["template_blank"]
            and {
                "reviewer_id",
                "reviewer_type",
                "domain_expertise",
                "independent",
                "blind_to_answer_key",
                "conflict_of_interest",
            }.issubset(set(reviewer["reviewer_manifest_fields"]))
            and reviewer["instructions_mentions_answer_key_excluded"]
            and reviewer["instructions_mentions_substantive_notes"],
            {
                "blind_readiness_status": blind_readiness.get("status"),
                "blind_readiness_passed": blind_readiness.get("passed"),
                "forbidden_public_keys": reviewer["forbidden_public_keys"],
                "template_rows": reviewer["template_rows"],
                "template_blank": reviewer["template_blank"],
                "reviewer_manifest_fields": reviewer["reviewer_manifest_fields"],
                "instructions_mentions_answer_key_excluded": reviewer["instructions_mentions_answer_key_excluded"],
                "instructions_mentions_substantive_notes": reviewer["instructions_mentions_substantive_notes"],
            },
        ),
        check(
            "user_perspective_interaction_review_ready",
            not interaction_reviewer
            or (
                bool(interaction_blind_readiness.get("passed"))
                and bool(interaction_form.get("passed"))
                and not interaction_reviewer.get("required_missing")
                and not interaction_reviewer.get("forbidden_present")
                and "answer_key.json" in interaction_reviewer.get("manifest_private_excluded", [])
                and not interaction_reviewer.get("manifest_checksum_self_present")
                and bool(interaction_reviewer.get("checksum_results"))
                and all(interaction_reviewer.get("checksum_results", {}).values())
                and not interaction_reviewer.get("forbidden_public_keys")
                and interaction_reviewer.get("instructions_mentions_substantive_notes") is True
                and interaction_reviewer.get("template_rows", 0) >= 7
                and interaction_reviewer.get("template_blank") is True
            ),
            {
                "enabled": bool(interaction_reviewer),
                "interaction_blind_readiness_status": interaction_blind_readiness.get("status"),
                "interaction_blind_readiness_passed": interaction_blind_readiness.get("passed"),
                "interaction_form_status": interaction_form.get("status"),
                "interaction_form_passed": interaction_form.get("passed"),
                "template_rows": interaction_reviewer.get("template_rows") if interaction_reviewer else None,
                "forbidden_public_keys": interaction_reviewer.get("forbidden_public_keys") if interaction_reviewer else [],
                "required_missing": interaction_reviewer.get("required_missing") if interaction_reviewer else [],
                "instructions_mentions_substantive_notes": (
                    interaction_reviewer.get("instructions_mentions_substantive_notes")
                    if interaction_reviewer
                    else None
                ),
            },
            "This supplemental review packet covers the V209 plan/ask/learn/reuse behavior; completed reviewer rows are still required before it becomes evidence.",
        ),
        check(
            "review_track_return_contract_separates_manifests",
            not interaction_reviewer
            or (
                bool(reviewer["template_rows"])
                and bool(interaction_reviewer.get("template_rows"))
            ),
            {
                "standard_review_results_dir": "review_results/",
                "standard_reviewer_manifest": "reviewer_manifest.json",
                "interaction_review_results_dir": "interaction_review_results/",
                "interaction_reviewer_manifest": "interaction_reviewer_manifest.json",
                "fallback_interaction_manifest": "interaction_review_results/reviewer_manifest.json",
                "distinct_reviewer_ids_required": bool(interaction_reviewer),
            },
            "The two external review gates are collected as separate returns; reviewer IDs must be distinct before V220 can admit them.",
        ),
        check(
            "real_user_template_is_intake_ready_scaffold",
            not real_user_template["required_missing"]
            and real_user_template["material_status"] == "real_anonymized"
            and real_user_template["anonymization_attested"] is False
            and real_user_template["eval_consent"] is False
            and real_user_template["has_placeholders"]
            and real_user_template["readme_mentions_minimums"]
            and real_user_template["readme_mentions_audit_command"],
            real_user_template,
            "The template must remain a scaffold; it is not admitted evidence until replaced with real/anonymized material.",
        ),
        check(
            "real_user_pipeline_next_commands_present",
            pipeline_state["goal_complete"] is False
            and set(pipeline_state["missing_commands"]) == set()
            and pipeline_state["status"] in {"real_user_pipeline_not_ready", "real_user_pack_ready_for_proof_run"},
            pipeline_state,
        ),
        check(
            "external_dossier_open_and_consistent",
            dossier_state["passed"] is True
            and dossier_state["goal_complete"] is False
            and dossier_state["external_complete"] is False
            and set(dossier_state["open_requirements"]) == dossier_expected_open_requirements
            and dossier_expected_open_requirements.issubset(expected_open_requirements),
            {
                **dossier_state,
                "expected_open_requirements": sorted(expected_open_requirements),
                "dossier_expected_open_requirements": sorted(dossier_expected_open_requirements),
            },
            "The evidence kit must not claim final proof before the external gates pass.",
        ),
        check(
            "completion_audit_core_ready_external_open",
            completion_state["passed"] is True
            and completion_state["core_synthetic_objective_complete"] is True
            and completion_state["goal_complete"] is False
            and completion_state["external_admission_complete"] is False
            and set(completion_state["external_open_requirements"]) == expected_completion_open_requirements,
            {
                **completion_state,
                "expected_external_open_requirements": sorted(expected_completion_open_requirements),
            },
            "The handoff starts from the current completion audit: core synthetic proof is complete, external admission is still open.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "external_evidence_collection_ready" if passed else "external_evidence_collection_not_ready",
        "passed": passed,
        "goal_complete": False,
        "checks": checks,
        "kit_inputs": {
            "reviewer_bundle_dir": str(reviewer_bundle_dir),
            "blind_readiness": str(blind_readiness_path),
            "real_user_template_dir": str(real_user_template_dir),
            "real_user_pipeline": str(real_user_pipeline_path),
            "external_proof_dossier": str(external_proof_dossier_path),
            "completion_audit": str(completion_audit_path),
            "interaction_reviewer_bundle_dir": str(interaction_reviewer_bundle_dir) if interaction_reviewer_bundle_dir else None,
            "interaction_blind_readiness": str(interaction_blind_readiness_path) if interaction_blind_readiness_path else None,
            "interaction_reviewer_form": str(interaction_reviewer_form_path) if interaction_reviewer_form_path else None,
        },
        "handoff_summary": {
            "reviewer_items": reviewer["template_rows"],
            "reviewer_bundle": str(reviewer_bundle_dir),
            "interaction_reviewer_items": interaction_reviewer.get("template_rows") if interaction_reviewer else 0,
            "interaction_reviewer_bundle": str(interaction_reviewer_bundle_dir) if interaction_reviewer_bundle_dir else "",
            "interaction_reviewer_form_status": interaction_form.get("status"),
            "standard_reviewer_manifest_return": "reviewer_manifest.json",
            "interaction_reviewer_manifest_return": "interaction_reviewer_manifest.json",
            "interaction_reviewer_manifest_fallback": "interaction_review_results/reviewer_manifest.json",
            "distinct_review_track_reviewer_ids_required": bool(interaction_reviewer),
            "real_user_template": str(real_user_template_dir),
            "pipeline_status": pipeline_state["status"],
            "dossier_status": dossier_state["status"],
            "completion_status": completion_state["status"],
            "core_synthetic_objective_complete": completion_state["core_synthetic_objective_complete"],
            "external_admission_complete": completion_state["external_admission_complete"],
            "open_requirements": sorted(expected_open_requirements),
        },
        "next_action": (
            "Send the public reviewer bundles to independent human/domain reviewers and replace the real-user template "
            "with an authorized anonymized domain pack; then rerun the current external return pipeline and this kit."
        ),
        "forbidden_claims": [
            "This kit is completed external proof.",
            "The template pack is real/anonymized evidence.",
            "A reviewer bundle without completed reviewer rows satisfies human review.",
            "The same reviewer manifest or reviewer IDs can satisfy both review gates.",
        ],
    }


def write_field_guide(payload: dict[str, Any], path: Path) -> None:
    summary = payload["handoff_summary"]
    standard_manifest = summary.get("standard_reviewer_manifest_return", "reviewer_manifest.json")
    interaction_manifest = summary.get("interaction_reviewer_manifest_return", "interaction_reviewer_manifest.json")
    interaction_manifest_fallback = summary.get(
        "interaction_reviewer_manifest_fallback",
        "interaction_review_results/reviewer_manifest.json",
    )
    distinct_ids_required = summary.get("distinct_review_track_reviewer_ids_required", bool(summary.get("interaction_reviewer_bundle")))
    lines = [
        "# External Evidence Collection Field Guide",
        "",
        "Purpose: collect the three external returns still missing from the learning-factory proof.",
        "",
        "Current proof state:",
        "",
        f"- Completion audit status: `{summary['completion_status']}`",
        f"- Core synthetic objective complete: `{summary['core_synthetic_objective_complete']}`",
        f"- External admission complete: `{summary['external_admission_complete']}`",
        "",
        "## Send To Human Reviewers",
        "",
        f"- Public reviewer bundle: `{summary['reviewer_bundle']}`",
        "- Send only the public bundle files.",
        "- Do not send `answer_key.json`.",
        "- Require a 30+ character rationale note for every completed review row.",
        "- Put completed result rows under `review_results/`.",
        f"- Put the completed standard reviewer manifest at `{standard_manifest}`.",
        "",
        "## Send Supplemental User-Loop Review",
        "",
        f"- User-perspective reviewer bundle: `{summary.get('interaction_reviewer_bundle')}`",
        f"- User-perspective reviewer form status: `{summary.get('interaction_reviewer_form_status')}`",
        "- This packet reviews whether the system asks, learns user context, and reuses it instead of giving a generic direct answer.",
        "- Do not send its `answer_key.json`.",
        "- Require a 30+ character rationale note for every completed user-loop review row.",
        "- Put completed user-loop result rows under `interaction_review_results/`.",
        f"- Put the completed user-loop reviewer manifest at `{interaction_manifest}` or `{interaction_manifest_fallback}`.",
        f"- Use reviewer IDs distinct from the standard review track: `{distinct_ids_required}`.",
        "",
        "## Send To Domain Owner",
        "",
        f"- Real-user pack scaffold: `{summary['real_user_template']}`",
        "- Replace placeholders with authorized real/anonymized source files, training examples, and frozen held-out tasks.",
        "- Text source files must be substantive: at least 40 words per file, at least 100 total source words, and not near-duplicate copies.",
        "- Keep held-out tasks excluded from training examples and adapter training.",
        "",
        "## After Evidence Returns",
        "",
        "- Run the blind-review consensus audit on completed reviewer rows.",
        "- Run the supplemental user-loop review with its separate manifest and distinct reviewer IDs.",
        "- Run the real-user external proof pipeline on the admitted real/anonymized pack.",
        "- Rerun the V220 external return pipeline, the external proof dossier, the current completion audit, and this kit audit.",
        "",
        "## Current Gate State",
        "",
        f"- Status: `{payload['status']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Pipeline status: `{summary['pipeline_status']}`",
        f"- Dossier status: `{summary['dossier_status']}`",
        f"- Completion status: `{summary['completion_status']}`",
    ]
    path.write_text("\n".join(lines).rstrip() + "\n")


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# External Evidence Collection Kit Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Next action: {payload['next_action']}",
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

    lines.extend(["", "## Kit Inputs", ""])
    for name, value in payload["kit_inputs"].items():
        lines.append(f"- `{name}`: `{value}`")

    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["forbidden_claims"]:
        lines.append(f"- {claim}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--out-dir", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = audit_external_evidence_kit(
        reviewer_bundle_dir=Path(args.reviewer_bundle_dir),
        blind_readiness_path=Path(args.blind_readiness),
        real_user_template_dir=Path(args.real_user_template_dir),
        real_user_pipeline_path=Path(args.real_user_pipeline),
        external_proof_dossier_path=Path(args.external_proof_dossier),
        completion_audit_path=Path(args.completion_audit),
        interaction_reviewer_bundle_dir=Path(args.interaction_reviewer_bundle_dir),
        interaction_blind_readiness_path=Path(args.interaction_blind_readiness),
        interaction_reviewer_form_path=Path(args.interaction_reviewer_form),
    )
    out = out_dir / "external_evidence_collection_kit_audit.json"
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    write_field_guide(payload, out_dir / "FIELD_GUIDE.md")
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(f"wrote {out_dir / 'FIELD_GUIDE.md'}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
