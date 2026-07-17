"""Audit the exact admitted benefit boundary for LoRA/weights.

This is intentionally not a "LoRA wins everywhere" audit. It separates four
facts that reviewers and users can otherwise conflate:

1. adapters were real, replayable, and measured broadly;
2. production used adapter-backed leaves only for same-surface wins;
3. the GDP-style non-tool slice does not support global weights promotion;
4. the positive tool-contract adapter signal remains quarantined from the
   broader GDP-style domain proof.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "layer_contribution": "docs/runs/v143_layer_contribution_decision_audit_20260630.json",
    "gdp_style_layer_coverage": "docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json",
    "weights_routing": "docs/runs/v158_weights_routing_decision_audit_20260630.json",
    "weights_provenance": "docs/runs/v193_weights_selection_provenance_audit_20260630.json",
    "domain_balance": "docs/runs/v226_domain_balance_audit_20260701.json",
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


def _summary(payload: dict[str, Any]) -> dict[str, Any]:
    return payload.get("summary") or {}


def audit_weights_benefit_boundary(
    layer_contribution: dict[str, Any],
    gdp_style_layer_coverage: dict[str, Any],
    weights_routing: dict[str, Any],
    weights_provenance: dict[str, Any],
    domain_balance: dict[str, Any],
    *,
    eps: float = 0.05,
) -> dict[str, Any]:
    layer = _summary(layer_contribution)
    gdp = _summary(gdp_style_layer_coverage)
    routing = _summary(weights_routing)
    provenance = _summary(weights_provenance)
    balance = _summary(domain_balance)

    matrix_cases = layer.get("cases")
    production_adapter_cases = provenance.get("production_adapter_count")
    shadow_adapter_cases = provenance.get("shadow_adapter_count")
    same_surface_wins = provenance.get("same_surface_win_count")
    selected_adapter_cases_non_tool = routing.get("selected_adapter_cases_non_tool")
    selected_adapter_positive_cases = routing.get("selected_adapter_positive_cases")
    non_tool_cases = gdp.get("non_tool_cases")
    tool_contract_cases = gdp.get("tool_contract_cases")
    adapter_only_non_tool_mean_delta = gdp.get("adapter_only_non_tool_mean_delta")
    adapter_selected_non_tool_mean_delta = gdp.get("adapter_selected_non_tool_mean_delta")
    adapter_only_tool_contract_mean_delta = gdp.get("adapter_only_tool_contract_mean_delta")

    production_case_fraction = (
        round(float(production_adapter_cases) / float(matrix_cases), 4)
        if matrix_cases and production_adapter_cases is not None
        else None
    )
    non_tool_case_fraction = (
        round(float(selected_adapter_cases_non_tool) / float(non_tool_cases), 4)
        if non_tool_cases and selected_adapter_cases_non_tool is not None
        else None
    )

    checks = [
        check(
            "input_audits_passed",
            layer_contribution.get("status") == "layer_contribution_decision_verified"
            and layer_contribution.get("passed") is True
            and gdp_style_layer_coverage.get("status") == "gdp_style_layer_coverage_verified"
            and gdp_style_layer_coverage.get("passed") is True
            and weights_routing.get("status") == "weights_routing_decision_verified"
            and weights_routing.get("passed") is True
            and weights_provenance.get("status") == "weights_selection_provenance_verified"
            and weights_provenance.get("passed") is True
            and domain_balance.get("status") == "domain_balance_verified"
            and domain_balance.get("passed") is True,
            {
                "layer_contribution_status": layer_contribution.get("status"),
                "gdp_style_layer_coverage_status": gdp_style_layer_coverage.get("status"),
                "weights_routing_status": weights_routing.get("status"),
                "weights_provenance_status": weights_provenance.get("status"),
                "domain_balance_status": domain_balance.get("status"),
            },
        ),
        check(
            "adapters_are_real_replayable_and_broadly_measured",
            provenance.get("adapter_artifact_hash_count", 0) >= 9
            and provenance.get("adapter_artifact_min_model_bytes", 0) >= provenance.get(
                "required_min_adapter_model_bytes", 1_000_000
            )
            and provenance.get("artifact_issue_count") == 0
            and shadow_adapter_cases == matrix_cases
            and layer.get("shadow_adapter_count") == shadow_adapter_cases,
            {
                "adapter_artifact_hash_count": provenance.get("adapter_artifact_hash_count"),
                "adapter_artifact_min_model_bytes": provenance.get("adapter_artifact_min_model_bytes"),
                "required_min_adapter_model_bytes": provenance.get("required_min_adapter_model_bytes"),
                "artifact_issue_count": provenance.get("artifact_issue_count"),
                "shadow_adapter_count": shadow_adapter_cases,
                "matrix_cases": matrix_cases,
            },
            "This proves the weights lane was exercised and replayable; it does not prove global usefulness.",
        ),
        check(
            "production_adapter_use_is_sparse_and_same_surface_positive",
            production_adapter_cases == selected_adapter_cases_non_tool == selected_adapter_positive_cases
            and production_adapter_cases == same_surface_wins
            and production_adapter_cases == layer.get("adapter_selected_cases")
            and production_adapter_cases == layer.get("production_adapter_count")
            and production_adapter_cases is not None
            and production_adapter_cases > 0
            and production_case_fraction is not None
            and production_case_fraction <= 0.05,
            {
                "production_adapter_count": production_adapter_cases,
                "selected_adapter_cases_non_tool": selected_adapter_cases_non_tool,
                "selected_adapter_positive_cases": selected_adapter_positive_cases,
                "same_surface_win_count": same_surface_wins,
                "matrix_cases": matrix_cases,
                "production_case_fraction": production_case_fraction,
            },
            "Adapters count as production contribution only for same-surface positive wins.",
        ),
        check(
            "gdp_style_non_tool_slice_rejects_global_weight_promotion",
            non_tool_cases == 24
            and selected_adapter_cases_non_tool == balance.get("adapter_selected_non_tool_cases")
            and adapter_only_non_tool_mean_delta is not None
            and float(adapter_only_non_tool_mean_delta) <= eps
            and adapter_selected_non_tool_mean_delta is not None
            and float(adapter_selected_non_tool_mean_delta) <= eps
            and gdp.get("weights_global_promotion") is False
            and routing.get("weights_global_promotion") is False
            and provenance.get("weights_global_promotion") is False
            and balance.get("weights_global_promotion") is False,
            {
                "non_tool_cases": non_tool_cases,
                "selected_adapter_cases_non_tool": selected_adapter_cases_non_tool,
                "non_tool_case_fraction": non_tool_case_fraction,
                "adapter_only_non_tool_mean_delta": adapter_only_non_tool_mean_delta,
                "adapter_selected_non_tool_mean_delta": adapter_selected_non_tool_mean_delta,
                "weights_global_flags": {
                    "gdp_style_layer_coverage": gdp.get("weights_global_promotion"),
                    "weights_routing": routing.get("weights_global_promotion"),
                    "weights_provenance": provenance.get("weights_global_promotion"),
                    "domain_balance": balance.get("weights_global_promotion"),
                },
            },
            "The GDP-style non-tool slice supports selective routing, not global LoRA promotion.",
        ),
        check(
            "tool_contract_weight_signal_is_positive_but_quarantined",
            tool_contract_cases == 72
            and routing.get("tool_contract_cases") == tool_contract_cases
            and balance.get("tool_contract_cases") == tool_contract_cases
            and adapter_only_tool_contract_mean_delta is not None
            and float(adapter_only_tool_contract_mean_delta) > eps
            and routing.get("adapter_only_tool_contract_mean_delta") is not None
            and float(routing.get("adapter_only_tool_contract_mean_delta")) > eps
            and balance.get("non_tool_cases") == non_tool_cases
            and balance.get("non_tool_cases") + balance.get("tool_contract_cases") == balance.get("cases"),
            {
                "tool_contract_cases": tool_contract_cases,
                "adapter_only_tool_contract_mean_delta": adapter_only_tool_contract_mean_delta,
                "non_tool_cases": non_tool_cases,
                "balance_cases": balance.get("cases"),
            },
            "The induced tool-contract signal is useful evidence that weights can learn a narrow guard, not broad GDP-style domain proof.",
        ),
        check(
            "layer_decision_matches_weights_boundary",
            "lora_weights" in (layer.get("admitted_layers") or [])
            and layer.get("adapter_only_mean_delta") is not None
            and layer.get("adapter_tools_mean_delta") is not None
            and layer.get("adapter_selected_mean_delta") is not None
            and float(layer.get("adapter_tools_mean_delta")) <= eps
            and float(layer.get("adapter_selected_mean_delta")) <= eps
            and layer.get("weights_global_promotion") is False,
            {
                "admitted_layers": layer.get("admitted_layers"),
                "adapter_only_mean_delta": layer.get("adapter_only_mean_delta"),
                "adapter_tools_mean_delta": layer.get("adapter_tools_mean_delta"),
                "adapter_selected_mean_delta": layer.get("adapter_selected_mean_delta"),
                "weights_global_promotion": layer.get("weights_global_promotion"),
            },
            "LoRA/weights are admitted as an exercised conditional layer, not as the primary source of selected lift.",
        ),
    ]

    passed = all(item["passed"] for item in checks)
    contribution_boundary = {
        "matrix_cases": matrix_cases,
        "shadow_adapter_measurement_cases": shadow_adapter_cases,
        "production_adapter_cases": production_adapter_cases,
        "production_case_fraction": production_case_fraction,
        "non_tool_cases": non_tool_cases,
        "non_tool_adapter_selected_cases": selected_adapter_cases_non_tool,
        "non_tool_case_fraction": non_tool_case_fraction,
        "same_surface_adapter_wins": same_surface_wins,
        "adapter_only_non_tool_mean_delta": adapter_only_non_tool_mean_delta,
        "adapter_selected_non_tool_mean_delta": adapter_selected_non_tool_mean_delta,
        "adapter_only_tool_contract_mean_delta": adapter_only_tool_contract_mean_delta,
        "weights_global_promotion": False,
    }
    return {
        "status": "weights_benefit_boundary_verified" if passed else "weights_benefit_boundary_failed",
        "passed": passed,
        "goal": False,
        "contribution_boundary": contribution_boundary,
        "allowed_claims": [
            (
                "LoRA/weights were exercised with replayable adapters across the "
                "matrix and contributed 3 production same-surface wins."
            ),
            (
                "The induced tool-contract slice shows a positive adapter-only "
                "signal, but that evidence is kept separate from GDP-style "
                "domain proof."
            ),
            (
                "The current user-facing product claim is selective weights "
                "routing, not global LoRA promotion."
            ),
        ],
        "forbidden_claims": [
            "LoRA/weights are the primary source of the selected 96-case lift.",
            "LoRA/weights are globally promoted.",
            "The model weights alone reliably learned all GDP-style domains.",
            "Tool-contract weight signal is broad GDP-style domain proof.",
        ],
        "checks": checks,
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    boundary = payload["contribution_boundary"]
    lines = [
        "# Weights Benefit Boundary Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal']}`",
        "- Caveat: This isolates the admitted LoRA/weights benefit; it does not add external evidence.",
        "",
        "## Contribution Boundary",
        "",
        f"- Matrix cases: `{boundary['matrix_cases']}`",
        f"- Shadow adapter measurement cases: `{boundary['shadow_adapter_measurement_cases']}`",
        f"- Production adapter cases: `{boundary['production_adapter_cases']}`",
        f"- Production adapter fraction: `{boundary['production_case_fraction']}`",
        f"- Non-tool adapter-selected cases: `{boundary['non_tool_adapter_selected_cases']}`",
        f"- Same-surface adapter wins: `{boundary['same_surface_adapter_wins']}`",
        f"- Non-tool adapter-only mean delta: `{boundary['adapter_only_non_tool_mean_delta']}`",
        f"- Tool-contract adapter-only mean delta: `{boundary['adapter_only_tool_contract_mean_delta']}`",
        f"- Global weights promotion: `{boundary['weights_global_promotion']}`",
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
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")

    lines.extend(["", "## Allowed Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["allowed_claims"])
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    lines.append("")
    path.write_text("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        parser.add_argument(f"--{name.replace('_', '-')}", default=default)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    paths = {name: Path(getattr(args, name)) for name in DEFAULTS}
    payload = audit_weights_benefit_boundary(
        load_json(paths["layer_contribution"]),
        load_json(paths["gdp_style_layer_coverage"]),
        load_json(paths["weights_routing"]),
        load_json(paths["weights_provenance"]),
        load_json(paths["domain_balance"]),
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
