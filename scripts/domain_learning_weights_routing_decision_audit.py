"""Audit user-facing routing decisions for the LoRA/weights lane.

The weights story is intentionally not "LoRA wins everywhere." This audit
checks the more useful factory behavior: adapters are measured everywhere, used
only when the adapter-backed leaf beats its same-surface non-adapter
counterpart, and otherwise blocked from global promotion.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from domain_learning_proof_matrix import trace_selected_source  # noqa: E402


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "gdp_style_layer_coverage": "docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json",
    "weights_lane_admission": "docs/runs/v99_weights_lane_admission_audit_20260630.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def is_tool_contract_domain(domain: str) -> bool:
    return (domain or "").startswith("tool_call_lora_probe_")


def is_adapter_lane(lane: str) -> bool:
    return lane.startswith("full_with_adapter") or lane.startswith("adapter_")


def non_adapter_counterpart(lane: str) -> str | None:
    if lane.startswith("full_with_adapter_"):
        return "full_" + lane.removeprefix("full_with_adapter_")
    if lane == "full_with_adapter":
        return "full"
    if lane == "adapter_source_tool_induced_guard":
        return "source_tool_induced_guard"
    if lane == "adapter_source_tool":
        return "source_tool"
    if lane == "adapter_tool":
        return "base_tool"
    return None


def lane_score(lane: dict[str, Any]) -> float | None:
    validation = lane.get("domain_validation") or {}
    value = validation.get("score")
    return float(value) if value is not None else None


def lane_passed(lane: dict[str, Any]) -> bool:
    validation = lane.get("domain_validation") or {}
    artifact_validation = lane.get("artifact_validation") or {}
    return bool(validation.get("passed")) and artifact_validation.get("passed", True) is not False


def selected_adapter_cases(run: dict[str, Any]) -> int:
    return sum(
        int(count)
        for lane, count in (run.get("selected_from_counts") or {}).items()
        if is_adapter_lane(lane)
    )


def _adapter_selection_records(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    records = []
    for run in matrix.get("runs", []):
        run_dir = Path(run["run_dir"])
        records_path = run_dir / "records.jsonl"
        if not records_path.exists():
            records.append({
                "domain": run.get("domain"),
                "run_dir": str(run_dir),
                "missing_records": True,
            })
            continue
        for rec in load_jsonl(records_path):
            lanes = rec.get("lanes") or {}
            production = lanes.get("production_selected")
            if not production:
                continue
            selected = trace_selected_source(lanes, "production_selected", production)
            if not is_adapter_lane(selected):
                continue
            counterpart = non_adapter_counterpart(selected)
            selected_lane = lanes.get(selected) or {}
            counterpart_lane = lanes.get(counterpart or "") or {}
            selected_score = lane_score(selected_lane)
            counterpart_score = lane_score(counterpart_lane)
            delta = (
                round(selected_score - counterpart_score, 3)
                if selected_score is not None and counterpart_score is not None
                else None
            )
            records.append({
                "domain": rec.get("domain") or run.get("domain"),
                "task_id": rec.get("task_id"),
                "run_dir": str(run_dir),
                "selected_leaf": selected,
                "counterpart": counterpart,
                "selected_score": selected_score,
                "counterpart_score": counterpart_score,
                "delta_vs_counterpart": delta,
                "selected_passed": lane_passed(selected_lane),
                "counterpart_present": bool(counterpart_lane),
                "is_tool_contract": is_tool_contract_domain(rec.get("domain") or run.get("domain", "")),
            })
    return records


def _run_weights_summary(run: dict[str, Any]) -> dict[str, Any]:
    deltas = run.get("layer_deltas") or {}
    return {
        "domain": run.get("domain"),
        "cases": run.get("n_cases"),
        "is_tool_contract": is_tool_contract_domain(run.get("domain", "")),
        "adapter_only_vs_base": deltas.get("adapter_only_vs_base"),
        "adapter_tools_vs_tools": deltas.get("adapter_tools_vs_tools"),
        "adapter_selected_vs_selected": deltas.get("full_adapter_selected_vs_full_selected"),
        "adapter_selected_cases": selected_adapter_cases(run),
        "selected_from_counts": run.get("selected_from_counts") or {},
        "weights_gate_passed": (run.get("gate") or {}).get("weights_gate_passed"),
    }


def audit_weights_routing_decision(
    matrix: dict[str, Any],
    layer_audit: dict[str, Any],
    gdp_style_layer_coverage: dict[str, Any],
    weights_lane_admission: dict[str, Any],
    *,
    eps: float = 0.05,
) -> dict[str, Any]:
    runs = [_run_weights_summary(run) for run in matrix.get("runs", [])]
    non_tool_runs = [run for run in runs if not run["is_tool_contract"]]
    tool_contract_runs = [run for run in runs if run["is_tool_contract"]]
    adapter_records = _adapter_selection_records(matrix)
    non_tool_adapter_records = [rec for rec in adapter_records if not rec.get("is_tool_contract")]
    tool_contract_adapter_records = [rec for rec in adapter_records if rec.get("is_tool_contract")]
    gdp_summary = gdp_style_layer_coverage.get("summary", {})
    layer_agg = layer_audit.get("aggregate", {})

    selected_adapter_cases_non_tool = sum(run["adapter_selected_cases"] for run in non_tool_runs)
    selected_adapter_cases_tool_contract = sum(run["adapter_selected_cases"] for run in tool_contract_runs)
    selected_adapter_positive = [
        rec
        for rec in non_tool_adapter_records
        if rec.get("counterpart_present")
        and rec.get("selected_passed")
        and rec.get("delta_vs_counterpart") is not None
        and rec.get("delta_vs_counterpart") > 0
    ]
    selected_adapter_bad = [
        rec
        for rec in non_tool_adapter_records
        if not (
            rec.get("counterpart_present")
            and rec.get("selected_passed")
            and rec.get("delta_vs_counterpart") is not None
            and rec.get("delta_vs_counterpart") > 0
        )
    ]
    selected_domains = sorted({rec["domain"] for rec in non_tool_adapter_records})
    positive_same_surface_domains = sorted({rec["domain"] for rec in selected_adapter_positive})
    neutral_or_regressive_domains = sorted({
        run["domain"]
        for run in non_tool_runs
        if run["adapter_selected_cases"] == 0
        and (run.get("adapter_selected_vs_selected") is None or run.get("adapter_selected_vs_selected") <= eps)
    })
    tool_contract_adapter_only_deltas = [
        run.get("adapter_only_vs_base")
        for run in tool_contract_runs
        if run.get("adapter_only_vs_base") is not None
    ]

    checks = [
        check(
            "input_audits_passed",
            bool(layer_audit.get("passed"))
            and bool(gdp_style_layer_coverage.get("passed"))
            and bool(weights_lane_admission.get("passed")),
            {
                "layer_status": layer_audit.get("status"),
                "gdp_style_layer_coverage_status": gdp_style_layer_coverage.get("status"),
                "weights_lane_status": weights_lane_admission.get("status"),
            },
        ),
        check(
            "adapter_lanes_measured_everywhere",
            layer_agg.get("runs_with_adapter_only") == layer_agg.get("n_runs")
            and layer_agg.get("runs_with_adapter_tools") == layer_agg.get("n_runs")
            and gdp_summary.get("non_tool_cases") == 24
            and gdp_summary.get("tool_contract_cases") == 72,
            {
                "runs_with_adapter_only": layer_agg.get("runs_with_adapter_only"),
                "runs_with_adapter_tools": layer_agg.get("runs_with_adapter_tools"),
                "runs": layer_agg.get("n_runs"),
                "gdp_style_layer_summary": gdp_summary,
            },
        ),
        check(
            "non_tool_weights_not_globally_promoted",
            gdp_summary.get("weights_global_promotion") is False
            and weights_lane_admission.get("weights_globally_admitted") is False
            and gdp_summary.get("adapter_only_non_tool_mean_delta") is not None
            and float(gdp_summary.get("adapter_only_non_tool_mean_delta")) <= eps
            and gdp_summary.get("adapter_selected_non_tool_mean_delta") is not None
            and float(gdp_summary.get("adapter_selected_non_tool_mean_delta")) <= eps,
            {
                "adapter_only_non_tool_mean_delta": gdp_summary.get("adapter_only_non_tool_mean_delta"),
                "adapter_selected_non_tool_mean_delta": gdp_summary.get("adapter_selected_non_tool_mean_delta"),
                "weights_global_promotion": gdp_summary.get("weights_global_promotion"),
                "weights_lane_global_promotion": weights_lane_admission.get("weights_globally_admitted"),
            },
            "The GDP-style non-tool slice does not support global LoRA promotion.",
        ),
        check(
            "selected_adapter_cases_are_same_surface_wins",
            selected_adapter_cases_non_tool == len(non_tool_adapter_records) == len(selected_adapter_positive)
            and not selected_adapter_bad
            and selected_adapter_cases_non_tool >= 3,
            {
                "selected_adapter_cases_non_tool": selected_adapter_cases_non_tool,
                "selected_adapter_records": non_tool_adapter_records,
                "bad_records": selected_adapter_bad,
            },
            "Adapter-backed outputs count only when their selected leaf beats the matching non-adapter leaf.",
        ),
        check(
            "tool_contract_weight_signal_separated_from_production_route",
            selected_adapter_cases_tool_contract == 0
            and len(tool_contract_runs) == 3
            and len(tool_contract_adapter_only_deltas) == 3
            and sum(tool_contract_adapter_only_deltas) / len(tool_contract_adapter_only_deltas) > eps
            and gdp_summary.get("adapter_only_tool_contract_mean_delta") is not None
            and float(gdp_summary.get("adapter_only_tool_contract_mean_delta")) > eps,
            {
                "tool_contract_runs": tool_contract_runs,
                "tool_contract_adapter_records": tool_contract_adapter_records,
                "adapter_only_tool_contract_mean_delta": gdp_summary.get("adapter_only_tool_contract_mean_delta"),
            },
            "Tool-contract weights show behavioral movement, but final production selection still uses the stronger guarded non-adapter route.",
        ),
        check(
            "user_routing_explanation_has_domains",
            positive_same_surface_domains == selected_domains
            and selected_domains == ["analytics_sql_v1", "founder_comms_v2_augmented_style"]
            and len(neutral_or_regressive_domains) >= 4,
            {
                "positive_same_surface_domains": positive_same_surface_domains,
                "neutral_or_regressive_domains": neutral_or_regressive_domains,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    summary = {
        "runs": len(runs),
        "non_tool_runs": len(non_tool_runs),
        "tool_contract_runs": len(tool_contract_runs),
        "non_tool_cases": gdp_summary.get("non_tool_cases"),
        "tool_contract_cases": gdp_summary.get("tool_contract_cases"),
        "selected_adapter_cases_non_tool": selected_adapter_cases_non_tool,
        "selected_adapter_positive_cases": len(selected_adapter_positive),
        "selected_adapter_domains": selected_domains,
        "neutral_or_regressive_non_tool_domains": neutral_or_regressive_domains,
        "adapter_only_non_tool_mean_delta": gdp_summary.get("adapter_only_non_tool_mean_delta"),
        "adapter_selected_non_tool_mean_delta": gdp_summary.get("adapter_selected_non_tool_mean_delta"),
        "adapter_only_tool_contract_mean_delta": gdp_summary.get("adapter_only_tool_contract_mean_delta"),
        "weights_global_promotion": False,
        "routing_decision": "use_weights_selectively_when_same_surface_adapter_leaf_wins",
    }
    return {
        "status": "weights_routing_decision_verified" if passed else "weights_routing_decision_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "non_tool_run_summaries": non_tool_runs,
        "tool_contract_run_summaries": tool_contract_runs,
        "selected_adapter_records": non_tool_adapter_records,
        "safe_claim": (
            "Weights are measured everywhere, globally rejected on the GDP-style slice, "
            "and used selectively only for GDP-style cases where the adapter-backed leaf "
            "beats the same-surface non-adapter leaf."
        ),
        "forbidden_claims": [
            "LoRA/weights are globally promoted for GDP-style cases.",
            "The tool-contract seed slice is the same as the GDP-style non-tool slice.",
            "Weights-only learning is the primary driver of the current factory lift.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Weights Routing Decision Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Routing decision: `{summary['routing_decision']}`",
        f"- Non-tool cases: `{summary['non_tool_cases']}`",
        f"- Tool-contract cases: `{summary['tool_contract_cases']}`",
        f"- Selected adapter cases on GDP-style non-tool slice: `{summary['selected_adapter_cases_non_tool']}`",
        f"- Selected adapter positive same-surface cases: `{summary['selected_adapter_positive_cases']}`",
        f"- Selected adapter domains: `{', '.join(summary['selected_adapter_domains'])}`",
        f"- Adapter-only non-tool mean delta: `{summary['adapter_only_non_tool_mean_delta']}`",
        f"- Adapter-selected non-tool mean delta: `{summary['adapter_selected_non_tool_mean_delta']}`",
        f"- Adapter-only tool-contract mean delta: `{summary['adapter_only_tool_contract_mean_delta']}`",
        f"- Weights global promotion: `{summary['weights_global_promotion']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Selected Adapter Records", ""])
    for rec in payload["selected_adapter_records"]:
        lines.append(
            f"- `{rec['domain']}::{rec['task_id']}` `{rec['selected_leaf']}` "
            f"vs `{rec['counterpart']}` delta `{rec['delta_vs_counterpart']}`"
        )
    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["forbidden_claims"]:
        lines.append(f"- {claim}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        parser.add_argument(f"--{name.replace('_', '-')}", default=default)
    parser.add_argument("--out", default="docs/runs/v158_weights_routing_decision_audit_20260630.json")
    args = parser.parse_args()
    paths = {name: Path(getattr(args, name)) for name in DEFAULTS}
    payload = audit_weights_routing_decision(*(load_json(paths[name]) for name in DEFAULTS))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()

