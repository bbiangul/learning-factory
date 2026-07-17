"""Audit per-domain layer attribution for the GDP-style proof slice.

V231 gives the user a non-additive whole-matrix contribution budget. This audit
checks the next critique: that the budget might still hide aggregate masking.
It reports the six GDP-style non-tool domains separately and keeps the
tool-contract/LoRA evidence bounded.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "domain_balance": "docs/runs/v226_domain_balance_audit_20260701.json",
    "gdp_style_layer_coverage": "docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json",
    "contribution_budget": "docs/runs/v231_contribution_budget_audit_20260701.json",
}

TOOL_CONTRACT_PREFIX = "tool_call_lora_probe"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _round(value: Any) -> float | None:
    if value is None:
        return None
    return round(float(value), 3)


def _is_tool_contract(run: dict[str, Any]) -> bool:
    return str(run.get("domain", "")).startswith(TOOL_CONTRACT_PREFIX)


def _count_selected_cases(run: dict[str, Any], needle: str) -> int:
    selected_counts = run.get("selected_from_counts") or {}
    return sum(
        int(count)
        for name, count in selected_counts.items()
        if needle in str(name)
    )


def _count_adapter_selected_cases(run: dict[str, Any]) -> int:
    selected_counts = run.get("selected_from_counts") or {}
    return sum(
        int(count)
        for name, count in selected_counts.items()
        if "adapter" in str(name)
    )


def _domain_row(run: dict[str, Any]) -> dict[str, Any]:
    means = run.get("lane_means") or {}
    deltas = run.get("layer_deltas") or {}
    return {
        "domain": run.get("domain"),
        "cases": run.get("n_cases"),
        "base_mean": _round(means.get("base")),
        "selected_mean": _round(run.get("user_selected_mean")),
        "selected_delta_vs_base": _round(run.get("user_selected_delta_vs_base")),
        "source_rag_delta": _round(deltas.get("source_vs_base")),
        "tools_delta": _round(deltas.get("tools_vs_base")),
        "full_system_delta": _round(deltas.get("full_vs_base")),
        "finishing_delta_vs_full": _round(deltas.get("user_selected_vs_full")),
        "adapter_only_delta": _round(deltas.get("adapter_only_vs_base")),
        "adapter_tools_delta": _round(deltas.get("adapter_tools_vs_tools")),
        "adapter_selected_delta": _round(deltas.get("full_adapter_selected_vs_full_selected")),
        "tool_selected_cases": _count_selected_cases(run, "tool"),
        "adapter_selected_cases": _count_adapter_selected_cases(run),
        "selected_from_counts": run.get("selected_from_counts") or {},
    }


def _summary_values(rows: list[dict[str, Any]]) -> dict[str, Any]:
    source_deltas = [row["source_rag_delta"] for row in rows if row["source_rag_delta"] is not None]
    finishing_deltas = [
        row["finishing_delta_vs_full"]
        for row in rows
        if row["finishing_delta_vs_full"] is not None
    ]
    tool_deltas = [row["tools_delta"] for row in rows if row["tools_delta"] is not None]
    adapter_selected_deltas = [
        row["adapter_selected_delta"]
        for row in rows
        if row["adapter_selected_delta"] is not None
    ]
    return {
        "domains": len(rows),
        "cases": sum(int(row.get("cases") or 0) for row in rows),
        "min_selected_delta_vs_base": min(row["selected_delta_vs_base"] for row in rows),
        "min_source_rag_delta": min(source_deltas),
        "min_finishing_delta_vs_full": min(finishing_deltas),
        "tool_positive_domains": sum(1 for item in tool_deltas if item > 0),
        "tool_selected_domains": sum(1 for row in rows if row["tool_selected_cases"] > 0),
        "tool_selected_cases": sum(row["tool_selected_cases"] for row in rows),
        "adapter_selected_domains": sum(1 for row in rows if row["adapter_selected_cases"] > 0),
        "adapter_selected_cases": sum(row["adapter_selected_cases"] for row in rows),
        "max_adapter_selected_delta": max(adapter_selected_deltas),
    }


def audit_domain_layer_budget(
    matrix: dict[str, Any],
    domain_balance: dict[str, Any],
    gdp_style_layer_coverage: dict[str, Any],
    contribution_budget: dict[str, Any],
) -> dict[str, Any]:
    runs = matrix.get("runs") or []
    matrix_aggregate = matrix.get("aggregate") or {}
    non_tool_runs = [run for run in runs if not _is_tool_contract(run)]
    tool_contract_runs = [run for run in runs if _is_tool_contract(run)]
    rows = [_domain_row(run) for run in non_tool_runs]
    summary = _summary_values(rows) if rows else {}
    balance_summary = domain_balance.get("summary") or {}
    layer_summary = gdp_style_layer_coverage.get("summary") or {}
    contribution = contribution_budget.get("budget") or {}
    contribution_whole = contribution.get("whole_matrix") or {}
    contribution_weights = contribution.get("weights") or {}

    checks = [
        check(
            "input_audits_passed",
            bool(domain_balance.get("passed"))
            and domain_balance.get("status") == "domain_balance_verified"
            and bool(gdp_style_layer_coverage.get("passed"))
            and gdp_style_layer_coverage.get("status") == "gdp_style_layer_coverage_verified"
            and bool(contribution_budget.get("passed"))
            and contribution_budget.get("status") == "contribution_budget_verified",
            {
                "domain_balance_status": domain_balance.get("status"),
                "gdp_style_layer_coverage_status": gdp_style_layer_coverage.get("status"),
                "contribution_budget_status": contribution_budget.get("status"),
            },
        ),
        check(
            "non_tool_domain_rows_complete",
            summary.get("domains") == 6
            and summary.get("cases") == 24
            and len(tool_contract_runs) == 3
            and sum(int(run.get("n_cases") or 0) for run in tool_contract_runs) == 72
            and matrix_aggregate.get("n_cases") == 96
            and all(row["cases"] == 4 for row in rows),
            {
                "summary": summary,
                "tool_contract_runs": len(tool_contract_runs),
                "tool_contract_cases": sum(int(run.get("n_cases") or 0) for run in tool_contract_runs),
                "matrix_cases": matrix_aggregate.get("n_cases"),
            },
            "The per-domain budget covers the six GDP-style non-tool domains and keeps tool-contract seed runs separate.",
        ),
        check(
            "per_domain_lift_not_aggregate_masked",
            all(row["selected_delta_vs_base"] is not None and row["selected_delta_vs_base"] >= 0.20 for row in rows)
            and all(row["selected_mean"] is not None and row["selected_mean"] >= 0.95 for row in rows)
            and balance_summary.get("selected_wins_vs_base_non_tool") == 24
            and balance_summary.get("min_domain_delta_vs_base") == summary.get("min_selected_delta_vs_base"),
            {
                "domain_rows": rows,
                "domain_balance": balance_summary,
            },
            "Every GDP-style non-tool domain must independently show material selected lift.",
        ),
        check(
            "source_and_finishing_positive_in_every_domain",
            all(row["source_rag_delta"] is not None and row["source_rag_delta"] > 0 for row in rows)
            and all(row["finishing_delta_vs_full"] is not None and row["finishing_delta_vs_full"] > 0 for row in rows)
            and balance_summary.get("source_positive_domains") == summary.get("domains")
            and balance_summary.get("repair_selection_positive_domains") == summary.get("domains"),
            {
                "min_source_rag_delta": summary.get("min_source_rag_delta"),
                "min_finishing_delta_vs_full": summary.get("min_finishing_delta_vs_full"),
                "domain_rows": rows,
                "domain_balance": balance_summary,
            },
            "This is per-domain evidence for source/RAG plus downstream repair/selection lift, not additive causal attribution.",
        ),
        check(
            "tools_are_domain_specific_not_overclaimed",
            summary.get("tool_selected_domains", 0) >= 4
            and summary.get("tool_selected_cases") == balance_summary.get("tool_selected_non_tool_cases")
            and summary.get("tool_positive_domains", 0) >= 4
            and layer_summary.get("non_tool_tool_selected_cases") == summary.get("tool_selected_cases"),
            {
                "tool_selected_domains": summary.get("tool_selected_domains"),
                "tool_selected_cases": summary.get("tool_selected_cases"),
                "tool_positive_domains": summary.get("tool_positive_domains"),
                "domain_rows": rows,
                "gdp_style_layer_summary": layer_summary,
            },
            "Tools are broad but still route/domain specific; the audit does not claim every domain required tools equally.",
        ),
        check(
            "weights_are_sparse_not_domain_driver",
            summary.get("adapter_selected_domains") == balance_summary.get("adapter_selected_non_tool_domains")
            and summary.get("adapter_selected_cases") == balance_summary.get("adapter_selected_non_tool_cases")
            and summary.get("adapter_selected_cases") <= 3
            and contribution_weights.get("production_adapter_cases") == summary.get("adapter_selected_cases")
            and contribution_weights.get("weights_global_promotion") is False
            and balance_summary.get("weights_global_promotion") is False,
            {
                "adapter_selected_domains": summary.get("adapter_selected_domains"),
                "adapter_selected_cases": summary.get("adapter_selected_cases"),
                "max_adapter_selected_delta": summary.get("max_adapter_selected_delta"),
                "contribution_weights": contribution_weights,
                "domain_rows": rows,
            },
            "Weights are allowed as sparse selected wins; they cannot be described as the driver across all domains.",
        ),
        check(
            "non_additive_budget_consistent",
            contribution.get("budget_type") == "non_additive_layer_evidence_budget"
            and contribution.get("cases") == matrix_aggregate.get("n_cases")
            and contribution.get("selected_delta_vs_base") == matrix_aggregate.get("user_selected_delta_vs_base")
            and contribution_whole.get("non_additive_ratio_sum") is not None
            and float(contribution_whole.get("non_additive_ratio_sum")) > 1.0,
            {
                "contribution_budget": contribution,
                "matrix_aggregate": matrix_aggregate,
            },
            "Domain rows are a budget view over overlapping contrasts; they are not a causal Shapley split.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "domain_layer_budget_verified" if passed else "domain_layer_budget_failed",
        "passed": passed,
        "goal": False,
        "summary": summary,
        "domain_budgets": rows,
        "tool_contract_boundary": {
            "runs": len(tool_contract_runs),
            "cases": sum(int(run.get("n_cases") or 0) for run in tool_contract_runs),
            "domains": [run.get("domain") for run in tool_contract_runs],
        },
        "allowed_claims": [
            "Each GDP-style non-tool domain independently shows selected lift over base.",
            "Source/RAG and downstream finishing lift are visible in every GDP-style non-tool domain.",
            "Tools are important but route/domain specific; they are not claimed as equally required in every domain.",
            "LoRA/weights remain sparse conditional evidence, not a cross-domain driver.",
        ],
        "forbidden_claims": [
            "The per-domain layer budget is an additive causal decomposition.",
            "Tool-contract seed cases are GDP-style domain-balance evidence.",
            "LoRA/weights drove every GDP-style domain.",
            "A single easy domain explains the 96-case selected lift.",
        ],
        "checks": checks,
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Domain Layer Budget Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal']}`",
        "- Caveat: Per-domain layer budgets are non-additive measured contrasts, not causal Shapley attribution.",
        "",
        "## Summary",
        "",
        f"- Domains: `{summary.get('domains')}`",
        f"- Cases: `{summary.get('cases')}`",
        f"- Minimum selected delta vs base: `{summary.get('min_selected_delta_vs_base')}`",
        f"- Minimum source/RAG delta: `{summary.get('min_source_rag_delta')}`",
        f"- Minimum finishing delta vs full: `{summary.get('min_finishing_delta_vs_full')}`",
        f"- Tool-selected domains: `{summary.get('tool_selected_domains')}`",
        f"- Tool-selected cases: `{summary.get('tool_selected_cases')}`",
        f"- Adapter-selected domains: `{summary.get('adapter_selected_domains')}`",
        f"- Adapter-selected cases: `{summary.get('adapter_selected_cases')}`",
        "",
        "## Domain Budgets",
        "",
        "| domain | cases | base | selected | selected delta | source/RAG | tools | finishing | adapter selected cases |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["domain_budgets"]:
        lines.append(
            "| {domain} | {cases} | {base_mean} | {selected_mean} | {selected_delta_vs_base} | "
            "{source_rag_delta} | {tools_delta} | {finishing_delta_vs_full} | {adapter_selected_cases} |".format(
                **row
            )
        )
    lines.extend(["", "## Checks", "", "| check | passed | evidence | caveat |", "|---|---|---|---|"])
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
    payload = audit_domain_layer_budget(
        load_json(paths["matrix"]),
        load_json(paths["domain_balance"]),
        load_json(paths["gdp_style_layer_coverage"]),
        load_json(paths["contribution_budget"]),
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
