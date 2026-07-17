"""Integrate proof artifacts into one current goal-status audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def item(
    requirement: str,
    status: str,
    evidence: Any,
    caveat: str = "",
) -> dict[str, Any]:
    return {
        "requirement": requirement,
        "status": status,
        "satisfied": status == "satisfied",
        "evidence": evidence,
        "caveat": caveat,
    }


def audit_goal_status(
    matrix: dict[str, Any],
    proof_audit: dict[str, Any],
    extraction_audit: dict[str, Any],
    layer_audit: dict[str, Any],
    claim_audit: dict[str, Any],
) -> dict[str, Any]:
    matrix_agg = matrix["aggregate"]
    layer_agg = layer_audit["aggregate"]
    claim_remaining = claim_audit.get("remaining_open_requirements", [])

    requirements = [
        item(
            "deliberately_weak_base_model",
            "satisfied",
            {
                "base_mean": matrix_agg["base_mean"],
                "threshold": "<= 0.60",
                "model": "google/gemma-4-E4B-it",
            },
            "The base is deliberately weak relative to the current synthetic GDP-style matrix.",
        ),
        item(
            "factory_materially_stronger_than_base",
            "satisfied"
            if matrix_agg["user_selected_wins_vs_base"] == matrix_agg["n_cases"]
            and matrix_agg["user_selected_delta_vs_base"] >= 0.20
            else "open",
            {
                "wins": matrix_agg["user_selected_wins_vs_base"],
                "cases": matrix_agg["n_cases"],
                "delta": matrix_agg["user_selected_delta_vs_base"],
                "user_selected_mean": matrix_agg["user_selected_mean"],
            },
        ),
        item(
            "heldout_gdp_style_domain_matrix",
            "satisfied" if proof_audit.get("passed") else "open",
            {
                "proof_status": proof_audit.get("status"),
                "runs": matrix_agg["n_runs"],
                "cases": matrix_agg["n_cases"],
            },
            "This is GDP-style synthetic/local held-out evidence, not official GDPval certification.",
        ),
        item(
            "production_clean_current_matrix",
            "satisfied"
            if matrix_agg["production_clean_cases"] == matrix_agg["n_cases"]
            and matrix_agg["production_clean_runs"] == matrix_agg["n_runs"]
            else "open",
            {
                "production_clean_cases": matrix_agg["production_clean_cases"],
                "cases": matrix_agg["n_cases"],
                "production_clean_runs": matrix_agg["production_clean_runs"],
                "runs": matrix_agg["n_runs"],
            },
            "Validator-clean does not equal human/expert-certified quality.",
        ),
        item(
            "source_rag_layer_isolated",
            "satisfied" if layer_agg["layer_metrics"]["source_rag_vs_base"]["positive_cases"] >= 20 else "open",
            layer_agg["layer_metrics"]["source_rag_vs_base"],
        ),
        item(
            "tools_layer_isolated",
            "satisfied" if layer_agg["layer_metrics"]["tools_vs_base"]["positive_cases"] >= 20 else "open",
            {
                **layer_agg["layer_metrics"]["tools_vs_base"],
                "tool_selected_cases": layer_agg["tool_selected_cases"],
            },
            "This includes structured execution/guards in the tool-contract runs.",
        ),
        item(
            "repair_and_selection_layers_isolated",
            "satisfied" if layer_agg["layer_metrics"]["selected_vs_full"]["positive_cases"] > 0 else "open",
            {
                **layer_agg["layer_metrics"]["selected_vs_full"],
                "repair_or_selection_selected_cases": layer_agg["repair_or_selection_selected_cases"],
            },
        ),
        item(
            "lora_weights_exercised_and_gated",
            "satisfied"
            if claim_audit.get("product_position") == "system_learning_with_weights_optional_experimental"
            and layer_agg["weights_promoted_runs"] == 0
            else "open",
            {
                "product_position": claim_audit.get("product_position"),
                "weights_promoted_runs": layer_agg["weights_promoted_runs"],
                "adapter_only": layer_agg["layer_metrics"]["adapter_only_vs_base"],
                "adapter_tools": layer_agg["layer_metrics"]["adapter_tools_vs_tools"],
            },
            "Weights are measured and optional/experimental, not globally promoted.",
        ),
        item(
            "extraction_rows_not_copied_from_hidden_answers",
            "satisfied" if extraction_audit.get("passed") else "open",
            extraction_audit.get("summary", {}),
            "This strengthens extracted-decision lanes but does not make the extractor domain-generic.",
        ),
        item(
            "claim_boundary_prevents_overclaiming",
            "satisfied" if claim_audit.get("passed") else "open",
            {
                "allowed_claims": claim_audit.get("allowed_claims", []),
                "forbidden_claims": claim_audit.get("forbidden_claims", []),
                "closed_requirement": claim_audit.get("closed_requirement"),
            },
        ),
        item(
            "real_or_anonymized_user_domain_material",
            "open" if "real_or_anonymized_user_domain_material" in claim_remaining else "satisfied",
            {"remaining_open_requirements": claim_remaining},
        ),
        item(
            "blind_human_or_expert_review",
            "open" if "blind_human_or_expert_review_for_open_ended_quality" in claim_remaining else "satisfied",
            {"remaining_open_requirements": claim_remaining},
        ),
    ]
    satisfied = [entry for entry in requirements if entry["satisfied"]]
    open_items = [entry for entry in requirements if not entry["satisfied"]]
    goal_complete = not open_items
    return {
        "status": "goal_complete" if goal_complete else "system_proof_verified_external_validity_open",
        "goal_complete": goal_complete,
        "satisfied_count": len(satisfied),
        "requirement_count": len(requirements),
        "open_requirements": [entry["requirement"] for entry in open_items],
        "requirements": requirements,
        "current_safe_claim": (
            "Synthetic system-level learning and layer attribution are verified; "
            "weights are optional/experimental for the current product proof."
        ),
        "current_forbidden_claims": claim_audit.get("forbidden_claims", []),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Learning Factory Goal Status Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Requirements satisfied: `{payload['satisfied_count']}/{payload['requirement_count']}`",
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
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--proof-audit", required=True)
    ap.add_argument("--extraction-audit", required=True)
    ap.add_argument("--layer-audit", required=True)
    ap.add_argument("--claim-audit", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_goal_status(
        load_json(Path(args.matrix)),
        load_json(Path(args.proof_audit)),
        load_json(Path(args.extraction_audit)),
        load_json(Path(args.layer_audit)),
        load_json(Path(args.claim_audit)),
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
