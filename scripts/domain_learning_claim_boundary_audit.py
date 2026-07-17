"""Audit allowed and forbidden claims for the learning-factory proof.

This converts the proof matrix plus layer-isolation evidence into a product-safe
claim boundary. It does not make the proof stronger by itself; it prevents an
overclaim, and it explicitly marks weights as optional/experimental when the
gate rejects them.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def audit_claims(matrix: dict[str, Any], proof_audit: dict[str, Any], layer_audit: dict[str, Any]) -> dict[str, Any]:
    matrix_agg = matrix["aggregate"]
    layer_agg = layer_audit["aggregate"]
    layer_metrics = layer_agg["layer_metrics"]
    proof_checks_passed = all(item["passed"] for item in proof_audit["checks"])
    proof_status_ok = proof_audit.get("status") == "synthetic_system_proof_verified"
    layer_status_ok = layer_audit.get("status") == "layer_isolation_verified"

    weights_promoted_runs = matrix_agg["weights_promoted_runs"]
    adapter_tools = layer_metrics["adapter_tools_vs_tools"]
    adapter_selected = layer_metrics["adapter_selected_vs_selected"]
    selected_vs_base = layer_metrics["selected_vs_base"]
    selected_vs_full = layer_metrics["selected_vs_full"]
    source_vs_base = layer_metrics["source_rag_vs_base"]
    tools_vs_base = layer_metrics["tools_vs_base"]

    checks = [
        check(
            "synthetic_system_claim_supported",
            proof_status_ok
            and proof_checks_passed
            and layer_status_ok
            and matrix_agg["user_selected_wins_vs_base"] == matrix_agg["n_cases"]
            and matrix_agg["production_clean_cases"] == matrix_agg["n_cases"],
            {
                "proof_status": proof_audit.get("status"),
                "layer_status": layer_audit.get("status"),
                "wins": matrix_agg["user_selected_wins_vs_base"],
                "cases": matrix_agg["n_cases"],
                "production_clean_cases": matrix_agg["production_clean_cases"],
            },
            caveat="Synthetic local validators are not human/expert certification.",
        ),
        check(
            "layer_attribution_claim_supported",
            source_vs_base["positive_cases"] >= 20
            and tools_vs_base["positive_cases"] >= 20
            and selected_vs_full["positive_cases"] > 0,
            {
                "source_rag": source_vs_base,
                "tools_or_structured_execution": tools_vs_base,
                "repair_selection": selected_vs_full,
            },
        ),
        check(
            "weights_optional_product_claim_supported",
            weights_promoted_runs == 0
            and adapter_tools["mean_delta"] <= 0.05
            and adapter_selected["mean_delta"] <= 0.05
            and selected_vs_base["positive_cases"] == matrix_agg["n_cases"],
            {
                "weights_promoted_runs": weights_promoted_runs,
                "adapter_tools_vs_tools": adapter_tools,
                "adapter_selected_vs_selected": adapter_selected,
                "selected_vs_base": selected_vs_base,
            },
            caveat="This supports a product claim that weights are optional/experimental here; it is not a weights-positive result.",
        ),
        check(
            "weights_positive_claim_forbidden",
            weights_promoted_runs == 0,
            {
                "weights_promoted_runs": weights_promoted_runs,
                "adapter_tools_vs_tools_mean_delta": adapter_tools["mean_delta"],
                "adapter_selected_vs_selected_mean_delta": adapter_selected["mean_delta"],
            },
        ),
        check(
            "real_user_claim_forbidden",
            "real_or_anonymized_user_domain_material" in proof_audit.get("open_requirements", []),
            {"open_requirements": proof_audit.get("open_requirements", [])},
        ),
        check(
            "human_expert_claim_forbidden",
            "blind_human_or_expert_review_for_open_ended_quality" in proof_audit.get("open_requirements", []),
            {"open_requirements": proof_audit.get("open_requirements", [])},
        ),
    ]

    allowed_claims = [
        (
            "Synthetic system-level learning proof: the weak local base model is "
            "materially improved by the factory-selected route across the current "
            "held-out GDP-style synthetic matrix."
        ),
        (
            "Layer attribution proof: source/RAG, structured tools/execution, "
            "repair, selection, and LoRA/weights were separately exercised and measured."
        ),
        (
            "Weights are optional and experimental for the current product proof: "
            "the selected production route does not require LoRA promotion."
        ),
    ]
    forbidden_claims = [
        "The current proof uses real/anonymized user material.",
        "The current proof is blind human/expert-reviewed.",
        "LoRA/weights are globally promoted.",
        "The base model weights alone reliably learned the domains.",
    ]
    remaining_open_requirements = [
        item
        for item in proof_audit.get("open_requirements", [])
        if item != "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required"
    ]

    return {
        "status": "claim_boundary_verified" if all(item["passed"] for item in checks) else "claim_boundary_failed",
        "passed": all(item["passed"] for item in checks),
        "product_position": "system_learning_with_weights_optional_experimental",
        "closed_requirement": "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required",
        "remaining_open_requirements": remaining_open_requirements,
        "allowed_claims": allowed_claims,
        "forbidden_claims": forbidden_claims,
        "checks": checks,
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Learning Factory Claim Boundary Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Product position: `{payload['product_position']}`",
        f"- Closed requirement: `{payload['closed_requirement']}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(
            f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |"
        )

    lines.extend(["", "## Allowed Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["allowed_claims"])
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    lines.extend(["", "## Remaining Open Requirements", ""])
    lines.extend(f"- `{item}`" for item in payload["remaining_open_requirements"])
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--proof-audit", required=True)
    ap.add_argument("--layer-audit", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_claims(
        load_json(Path(args.matrix)),
        load_json(Path(args.proof_audit)),
        load_json(Path(args.layer_audit)),
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
