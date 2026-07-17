"""Audit per-domain balance so aggregate gains cannot hide weak slices."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_matrix_breadth_audit import family, selected_lane
    from scripts.domain_learning_proof_matrix import lane_passed, trace_selected_source
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_matrix_breadth_audit import family, selected_lane  # type: ignore
    from domain_learning_proof_matrix import lane_passed, trace_selected_source  # type: ignore


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "gdp_style_layer_coverage": "docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json",
    "weights_routing_decision": "docs/runs/v158_weights_routing_decision_audit_20260630.json",
    "weights_selection_provenance": "docs/runs/v193_weights_selection_provenance_audit_20260630.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 3) if values else None


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _score(lane_rec: dict[str, Any] | None) -> float | None:
    if not lane_rec:
        return None
    value = lane_rec.get("domain_validation", {}).get("score")
    return float(value) if value is not None else None


def _route_family(source: str) -> str:
    if "sql_tool" in source:
        return "sql_tool"
    if "extracted_decision_tool" in source:
        return "extracted_decision_tool"
    if "decision_tool" in source:
        return "decision_tool"
    if "induced_guard" in source or "numeric_guard" in source:
        return "source_guard_tool"
    if "constrained_repaired" in source:
        return "constrained_repair"
    if "repaired" in source:
        return "repair"
    if "source" in source:
        return "source_grounded"
    if "adapter" in source:
        return "adapter"
    return source


def _base_lane(lanes: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    if "base_tool" in lanes:
        return "base_tool", lanes["base_tool"]
    return "base", lanes["base"]


def _full_score(lanes: dict[str, Any], selected: dict[str, Any]) -> float | None:
    for name in (
        "full",
        "source_tool_repaired",
        "source_tool",
    ):
        if name in lanes:
            return _score(lanes[name])
    selected_from = selected.get("selected_from")
    if selected_from and selected_from in lanes:
        return _score(lanes[selected_from])
    return None


def _run_card(matrix_run: dict[str, Any]) -> dict[str, Any]:
    domain = matrix_run["domain"]
    run_dir = Path(matrix_run["run_dir"])
    records = load_jsonl(run_dir / "records.jsonl")
    fam = family(domain)
    tool_contract = fam == "induced_tool_contract"

    base_scores: list[float] = []
    selected_scores: list[float] = []
    source_scores: list[float] = []
    full_scores: list[float] = []
    selected_deltas: list[float] = []
    source_deltas: list[float] = []
    selected_full_deltas: list[float] = []
    selected_sources: Counter[str] = Counter()
    route_families: Counter[str] = Counter()
    selected_wins = 0
    selected_passes = 0
    tool_selected_cases = 0
    adapter_selected_cases = 0
    missing_source = 0
    missing_full = 0

    for rec in records:
        lanes = rec["lanes"]
        base_name, base_rec = _base_lane(lanes)
        sel_name, sel_rec = selected_lane(rec)
        selected_source = trace_selected_source(lanes, sel_name, sel_rec)
        route = _route_family(selected_source)
        base_score = _score(base_rec)
        selected_score = _score(sel_rec)
        source_lane = lanes.get("source_tool" if base_name == "base_tool" else "source_grounded")
        source_score = _score(source_lane)
        full_score = _full_score(lanes, sel_rec)

        selected_sources[selected_source] += 1
        route_families[route] += 1
        selected_passes += int(lane_passed(sel_rec))
        tool_selected_cases += int("tool" in selected_source or route.endswith("_tool"))
        adapter_selected_cases += int("adapter" in selected_source)

        if base_score is not None:
            base_scores.append(base_score)
        if selected_score is not None:
            selected_scores.append(selected_score)
        if source_score is not None:
            source_scores.append(source_score)
        else:
            missing_source += 1
        if full_score is not None:
            full_scores.append(full_score)
        else:
            missing_full += 1

        if base_score is not None and selected_score is not None:
            delta = round(selected_score - base_score, 3)
            selected_deltas.append(delta)
            selected_wins += int(selected_score > base_score)
        if base_score is not None and source_score is not None:
            source_deltas.append(round(source_score - base_score, 3))
        if full_score is not None and selected_score is not None:
            selected_full_deltas.append(round(selected_score - full_score, 3))

    return {
        "domain": domain,
        "family": fam,
        "run_dir": str(run_dir),
        "tool_contract": tool_contract,
        "cases": len(records),
        "base_mean": mean(base_scores),
        "selected_mean": mean(selected_scores),
        "source_mean": mean(source_scores),
        "full_mean": mean(full_scores),
        "selected_delta_vs_base": mean(selected_deltas),
        "min_selected_delta_vs_base": min(selected_deltas) if selected_deltas else None,
        "source_delta_vs_base": mean(source_deltas),
        "selected_delta_vs_full": mean(selected_full_deltas),
        "min_selected_delta_vs_full": min(selected_full_deltas) if selected_full_deltas else None,
        "selected_wins_vs_base": selected_wins,
        "selected_passes": selected_passes,
        "selected_sources": dict(sorted(selected_sources.items())),
        "route_families": dict(sorted(route_families.items())),
        "tool_selected_cases": tool_selected_cases,
        "adapter_selected_cases": adapter_selected_cases,
        "missing_source_scores": missing_source,
        "missing_full_scores": missing_full,
    }


def audit_domain_balance(
    matrix: dict[str, Any],
    gdp_style_layer_coverage: dict[str, Any],
    weights_routing_decision: dict[str, Any],
    weights_selection_provenance: dict[str, Any],
    *,
    min_non_tool_domains: int = 6,
    min_cases_per_non_tool_domain: int = 4,
    min_domain_delta: float = 0.20,
    min_case_delta: float = 0.20,
    max_domain_base_mean: float = 0.60,
    min_domain_selected_mean: float = 0.95,
    min_source_delta: float = 0.10,
    min_selected_full_delta: float = 0.15,
    min_tool_selected_non_tool_domains: int = 4,
    min_route_families: int = 4,
    min_tool_contract_runs: int = 3,
    min_tool_contract_cases: int = 72,
    max_adapter_selected_non_tool_domains: int = 2,
    max_adapter_selected_non_tool_cases: int = 3,
) -> dict[str, Any]:
    run_cards = [_run_card(run) for run in matrix.get("runs", [])]
    non_tool = [run for run in run_cards if not run["tool_contract"]]
    tool_contract = [run for run in run_cards if run["tool_contract"]]
    layer_summary = gdp_style_layer_coverage.get("summary") or {}
    routing_summary = weights_routing_decision.get("summary") or {}
    provenance_summary = weights_selection_provenance.get("summary") or {}
    matrix_agg = matrix.get("aggregate") or {}

    families = sorted({run["family"] for run in non_tool})
    source_positive_domains = [
        run["domain"]
        for run in non_tool
        if run["source_delta_vs_base"] is not None and run["source_delta_vs_base"] >= min_source_delta
    ]
    repair_selection_positive_domains = [
        run["domain"]
        for run in non_tool
        if run["selected_delta_vs_full"] is not None and run["selected_delta_vs_full"] >= min_selected_full_delta
    ]
    tool_selected_domains = [run["domain"] for run in non_tool if run["tool_selected_cases"] > 0]
    adapter_selected_domains = [run["domain"] for run in non_tool if run["adapter_selected_cases"] > 0]
    non_tool_route_families = sorted({route for run in non_tool for route in run["route_families"]})

    non_tool_cases = sum(run["cases"] for run in non_tool)
    tool_contract_cases = sum(run["cases"] for run in tool_contract)
    selected_wins = sum(run["selected_wins_vs_base"] for run in non_tool)
    selected_passes = sum(run["selected_passes"] for run in non_tool)
    tool_selected_cases = sum(run["tool_selected_cases"] for run in non_tool)
    adapter_selected_cases = sum(run["adapter_selected_cases"] for run in non_tool)
    min_domain_delta_actual = min(
        (run["selected_delta_vs_base"] for run in non_tool if run["selected_delta_vs_base"] is not None),
        default=None,
    )
    min_case_delta_actual = min(
        (run["min_selected_delta_vs_base"] for run in non_tool if run["min_selected_delta_vs_base"] is not None),
        default=None,
    )
    min_source_delta_actual = min(
        (run["source_delta_vs_base"] for run in non_tool if run["source_delta_vs_base"] is not None),
        default=None,
    )
    min_selected_full_delta_actual = min(
        (run["selected_delta_vs_full"] for run in non_tool if run["selected_delta_vs_full"] is not None),
        default=None,
    )
    max_base_mean_actual = max(
        (run["base_mean"] for run in non_tool if run["base_mean"] is not None),
        default=None,
    )
    min_selected_mean_actual = min(
        (run["selected_mean"] for run in non_tool if run["selected_mean"] is not None),
        default=None,
    )

    summary = {
        "matrix_runs": matrix_agg.get("n_runs"),
        "matrix_cases": matrix_agg.get("n_cases"),
        "runs": len(run_cards),
        "cases": sum(run["cases"] for run in run_cards),
        "non_tool_runs": len(non_tool),
        "non_tool_cases": non_tool_cases,
        "tool_contract_runs": len(tool_contract),
        "tool_contract_cases": tool_contract_cases,
        "families": families,
        "selected_wins_vs_base_non_tool": selected_wins,
        "selected_passes_non_tool": selected_passes,
        "min_domain_delta_vs_base": min_domain_delta_actual,
        "min_case_delta_vs_base": min_case_delta_actual,
        "max_domain_base_mean": max_base_mean_actual,
        "min_domain_selected_mean": min_selected_mean_actual,
        "source_positive_domains": len(source_positive_domains),
        "min_source_delta_vs_base": min_source_delta_actual,
        "repair_selection_positive_domains": len(repair_selection_positive_domains),
        "min_selected_delta_vs_full": min_selected_full_delta_actual,
        "tool_selected_non_tool_domains": len(tool_selected_domains),
        "tool_selected_non_tool_cases": tool_selected_cases,
        "non_tool_route_families": non_tool_route_families,
        "adapter_selected_non_tool_domains": len(adapter_selected_domains),
        "adapter_selected_non_tool_cases": adapter_selected_cases,
        "weights_global_promotion": bool(
            layer_summary.get("weights_global_promotion")
            or routing_summary.get("weights_global_promotion")
            or provenance_summary.get("weights_global_promotion")
        ),
    }

    checks = [
        check(
            "domain_balance_matches_matrix",
            summary["runs"] == matrix_agg.get("n_runs")
            and summary["cases"] == matrix_agg.get("n_cases"),
            summary,
        ),
        check(
            "non_tool_domain_lift_is_broad",
            summary["non_tool_runs"] >= min_non_tool_domains
            and len(families) >= min_non_tool_domains
            and all(run["cases"] >= min_cases_per_non_tool_domain for run in non_tool)
            and selected_wins == non_tool_cases
            and selected_passes == non_tool_cases
            and max_base_mean_actual is not None
            and max_base_mean_actual <= max_domain_base_mean
            and min_selected_mean_actual is not None
            and min_selected_mean_actual >= min_domain_selected_mean
            and min_domain_delta_actual is not None
            and min_domain_delta_actual >= min_domain_delta
            and min_case_delta_actual is not None
            and min_case_delta_actual >= min_case_delta,
            {
                "families": families,
                "non_tool_runs": summary["non_tool_runs"],
                "non_tool_cases": non_tool_cases,
                "selected_wins_vs_base": selected_wins,
                "selected_passes": selected_passes,
                "max_domain_base_mean": max_base_mean_actual,
                "min_domain_selected_mean": min_selected_mean_actual,
                "min_domain_delta_vs_base": min_domain_delta_actual,
                "min_case_delta_vs_base": min_case_delta_actual,
            },
            "This is per-domain balance over local/synthetic GDP-style cases, not external representativeness.",
        ),
        check(
            "source_rag_lift_is_broad_across_non_tool_domains",
            len(source_positive_domains) == len(non_tool)
            and min_source_delta_actual is not None
            and min_source_delta_actual >= min_source_delta
            and all(run["missing_source_scores"] == 0 for run in non_tool),
            {
                "source_positive_domains": source_positive_domains,
                "min_source_delta_vs_base": min_source_delta_actual,
                "threshold": min_source_delta,
            },
        ),
        check(
            "repair_selection_lift_is_broad_across_non_tool_domains",
            len(repair_selection_positive_domains) == len(non_tool)
            and min_selected_full_delta_actual is not None
            and min_selected_full_delta_actual >= min_selected_full_delta
            and all(run["missing_full_scores"] == 0 for run in non_tool),
            {
                "repair_selection_positive_domains": repair_selection_positive_domains,
                "min_selected_delta_vs_full": min_selected_full_delta_actual,
                "threshold": min_selected_full_delta,
            },
            "This checks the selected/repair path beats the unrepaired full baseline per domain; selection policy integrity remains audited separately.",
        ),
        check(
            "tool_contract_cases_are_accounted_separately",
            summary["tool_contract_runs"] >= min_tool_contract_runs
            and tool_contract_cases >= min_tool_contract_cases
            and non_tool_cases + tool_contract_cases == summary["cases"],
            {
                "non_tool_cases": non_tool_cases,
                "tool_contract_runs": summary["tool_contract_runs"],
                "tool_contract_run_threshold": min_tool_contract_runs,
                "tool_contract_cases": tool_contract_cases,
                "tool_contract_case_threshold": min_tool_contract_cases,
            },
            "Tool-contract probes may support weights/tool evidence, but they are not counted as GDP-style non-tool domain balance.",
        ),
        check(
            "selected_route_breadth_is_not_one_trick",
            len(tool_selected_domains) >= min_tool_selected_non_tool_domains
            and len(non_tool_route_families) >= min_route_families,
            {
                "tool_selected_domains": tool_selected_domains,
                "tool_selected_non_tool_cases": tool_selected_cases,
                "route_families": non_tool_route_families,
                "min_tool_selected_non_tool_domains": min_tool_selected_non_tool_domains,
                "min_route_families": min_route_families,
            },
            "Some domains legitimately use constrained repair rather than tools; this check requires route breadth, not tools everywhere.",
        ),
        check(
            "weights_signal_is_bounded_not_global",
            bool(weights_routing_decision.get("passed"))
            and bool(weights_selection_provenance.get("passed"))
            and routing_summary.get("selected_adapter_cases_non_tool") == adapter_selected_cases
            and routing_summary.get("selected_adapter_positive_cases") == adapter_selected_cases
            and provenance_summary.get("production_adapter_count") == adapter_selected_cases
            and adapter_selected_cases > 0
            and adapter_selected_cases <= max_adapter_selected_non_tool_cases
            and len(adapter_selected_domains) <= max_adapter_selected_non_tool_domains
            and layer_summary.get("adapter_only_non_tool_mean_delta") is not None
            and float(layer_summary.get("adapter_only_non_tool_mean_delta")) <= 0.05
            and layer_summary.get("adapter_only_tool_contract_mean_delta") is not None
            and float(layer_summary.get("adapter_only_tool_contract_mean_delta")) > 0.05
            and summary["weights_global_promotion"] is False,
            {
                "adapter_selected_domains": adapter_selected_domains,
                "adapter_selected_non_tool_cases": adapter_selected_cases,
                "routing_summary": routing_summary,
                "provenance_summary": provenance_summary,
                "gdp_layer_summary": layer_summary,
                "weights_global_promotion": summary["weights_global_promotion"],
            },
            "LoRA/weights are exercised and selectively routed; this check blocks treating them as the global source of the gain.",
        ),
        check(
            "gdp_layer_coverage_matches_domain_balance",
            bool(gdp_style_layer_coverage.get("passed"))
            and layer_summary.get("non_tool_cases") == non_tool_cases
            and layer_summary.get("tool_contract_cases") == tool_contract_cases
            and layer_summary.get("non_tool_tool_selected_cases") == tool_selected_cases
            and layer_summary.get("non_tool_adapter_selected_cases") == adapter_selected_cases
            and layer_summary.get("weights_global_promotion") is False,
            {
                "domain_balance_non_tool_cases": non_tool_cases,
                "domain_balance_tool_contract_cases": tool_contract_cases,
                "domain_balance_tool_selected_cases": tool_selected_cases,
                "domain_balance_adapter_selected_cases": adapter_selected_cases,
                "gdp_layer_summary": layer_summary,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "domain_balance_verified" if passed else "domain_balance_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "caveat": (
            "This verifies no aggregate masking inside the current local/synthetic matrix. "
            "It does not replace real/anonymized user material or blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Domain Balance Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Non-tool runs/cases: `{summary['non_tool_runs']}/{summary['non_tool_cases']}`",
        f"- Tool-contract runs/cases: `{summary['tool_contract_runs']}/{summary['tool_contract_cases']}`",
        f"- Families: `{summary['families']}`",
        f"- Selected wins vs base, non-tool: `{summary['selected_wins_vs_base_non_tool']}`",
        f"- Minimum domain delta vs base: `{summary['min_domain_delta_vs_base']}`",
        f"- Minimum case delta vs base: `{summary['min_case_delta_vs_base']}`",
        f"- Minimum source delta vs base: `{summary['min_source_delta_vs_base']}`",
        f"- Minimum selected delta vs full: `{summary['min_selected_delta_vs_full']}`",
        f"- Tool-selected non-tool domains/cases: `{summary['tool_selected_non_tool_domains']}/{summary['tool_selected_non_tool_cases']}`",
        f"- Route families: `{summary['non_tool_route_families']}`",
        f"- Adapter-selected non-tool domains/cases: `{summary['adapter_selected_non_tool_domains']}/{summary['adapter_selected_non_tool_cases']}`",
        f"- Weights global promotion: `{summary['weights_global_promotion']}`",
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
    lines.extend([
        "",
        "## Runs",
        "",
        "| domain | family | cases | base | selected | delta | min case delta | source delta | selected-full delta | selected source counts |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ])
    for run in payload["runs"]:
        lines.append(
            f"| `{run['domain']}` | `{run['family']}` | {run['cases']} | "
            f"`{run['base_mean']}` | `{run['selected_mean']}` | `{run['selected_delta_vs_base']}` | "
            f"`{run['min_selected_delta_vs_base']}` | `{run['source_delta_vs_base']}` | "
            f"`{run['selected_delta_vs_full']}` | `{run['selected_sources']}` |"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payloads = {name: load_json(Path(getattr(args, name))) for name in DEFAULTS}
    payload = audit_domain_balance(**payloads)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
