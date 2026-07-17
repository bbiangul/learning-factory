"""Audit that layer-isolation metrics are paired, complete, and reproducible."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_layer_isolation_audit import audit_matrix
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_layer_isolation_audit import audit_matrix  # type: ignore


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
DEFAULT_LAYER_AUDIT = "docs/runs/v70_layer_isolation_audit_20260630.json"
PROOF_CRITICAL_METRICS = (
    "source_rag_vs_base",
    "tools_vs_base",
    "adapter_only_vs_base",
    "adapter_tools_vs_tools",
    "repair_vs_full",
    "selected_vs_base",
    "selected_vs_full",
    "adapter_selected_vs_selected",
)
METRIC_FIELDS = ("present_cases", "positive_cases", "negative_cases", "zeroish_cases", "mean_delta")


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _metric_signature(payload: dict[str, Any]) -> dict[str, Any]:
    metrics = (payload.get("aggregate") or {}).get("layer_metrics") or {}
    return {
        name: {
            field: (metrics.get(name) or {}).get(field)
            for field in METRIC_FIELDS
        }
        for name in sorted(metrics)
    }


def _run_signature(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "domain": run.get("domain"),
            "n_cases": run.get("n_cases"),
            "selected_wins_vs_base": run.get("selected_wins_vs_base"),
            "selected_clean_cases": run.get("selected_clean_cases"),
            "selected_sources": run.get("selected_sources"),
            "adapter_selected_sources": run.get("adapter_selected_sources"),
            "repair_sources": run.get("repair_sources"),
            "tool_selected_cases": run.get("tool_selected_cases"),
            "repair_or_selection_selected_cases": run.get("repair_or_selection_selected_cases"),
            "repair_candidate_cases": run.get("repair_candidate_cases"),
            "metrics": {
                name: {
                    field: (run.get("metrics") or {}).get(name, {}).get(field)
                    for field in METRIC_FIELDS
                }
                for name in sorted(run.get("metrics") or {})
            },
        }
        for run in payload.get("runs", [])
    ]


def _aggregate_signature(payload: dict[str, Any]) -> dict[str, Any]:
    aggregate = payload.get("aggregate") or {}
    return {
        "n_runs": aggregate.get("n_runs"),
        "n_cases": aggregate.get("n_cases"),
        "selected_wins_vs_base": aggregate.get("selected_wins_vs_base"),
        "selected_clean_cases": aggregate.get("selected_clean_cases"),
        "selected_sources": aggregate.get("selected_sources"),
        "repair_sources": aggregate.get("repair_sources"),
        "tool_selected_cases": aggregate.get("tool_selected_cases"),
        "repair_or_selection_selected_cases": aggregate.get("repair_or_selection_selected_cases"),
        "repair_candidate_cases": aggregate.get("repair_candidate_cases"),
        "weights_promoted_runs": aggregate.get("weights_promoted_runs"),
        "runs_with_adapter_only": aggregate.get("runs_with_adapter_only"),
        "runs_with_adapter_tools": aggregate.get("runs_with_adapter_tools"),
        "layer_metrics": _metric_signature(payload),
    }


def _diff_dict(expected: Any, actual: Any, path: str = "") -> list[dict[str, Any]]:
    if isinstance(expected, dict) and isinstance(actual, dict):
        diffs: list[dict[str, Any]] = []
        for key in sorted(set(expected) | set(actual)):
            next_path = f"{path}.{key}" if path else str(key)
            if key not in expected:
                diffs.append({"path": next_path, "expected": None, "actual": actual[key]})
            elif key not in actual:
                diffs.append({"path": next_path, "expected": expected[key], "actual": None})
            else:
                diffs.extend(_diff_dict(expected[key], actual[key], next_path))
        return diffs
    if isinstance(expected, list) and isinstance(actual, list):
        diffs = []
        if len(expected) != len(actual):
            diffs.append({"path": f"{path}.length", "expected": len(expected), "actual": len(actual)})
        for idx, (expected_item, actual_item) in enumerate(zip(expected, actual)):
            diffs.extend(_diff_dict(expected_item, actual_item, f"{path}[{idx}]"))
        return diffs
    if expected != actual:
        return [{"path": path, "expected": expected, "actual": actual}]
    return []


def audit_layer_metric_integrity(matrix: dict[str, Any], layer_audit: dict[str, Any]) -> dict[str, Any]:
    recomputed = audit_matrix(matrix)
    matrix_agg = matrix.get("aggregate") or {}
    recomputed_agg = recomputed.get("aggregate") or {}
    layer_agg = layer_audit.get("aggregate") or {}
    metric_signature = _metric_signature(layer_audit)
    aggregate_diffs = _diff_dict(_aggregate_signature(recomputed), _aggregate_signature(layer_audit))
    run_diffs = _diff_dict(_run_signature(recomputed), _run_signature(layer_audit))
    denominator_issues = [
        {
            "metric": name,
            "present_cases": (metric_signature.get(name) or {}).get("present_cases"),
            "expected_cases": matrix_agg.get("n_cases"),
        }
        for name in PROOF_CRITICAL_METRICS
        if (metric_signature.get(name) or {}).get("present_cases") != matrix_agg.get("n_cases")
    ]
    missing_metrics = [name for name in PROOF_CRITICAL_METRICS if name not in metric_signature]
    recomputed_checks_failed = [
        item.get("name")
        for item in recomputed.get("checks", [])
        if not item.get("passed")
    ]

    checks = [
        check(
            "layer_audit_passed_before_integrity_check",
            bool(layer_audit.get("passed")),
            {"status": layer_audit.get("status"), "passed": layer_audit.get("passed")},
        ),
        check(
            "raw_recompute_layer_audit_passes",
            bool(recomputed.get("passed")),
            {"status": recomputed.get("status"), "failed_checks": recomputed_checks_failed},
        ),
        check(
            "recomputed_aggregate_matches_recorded_layer_audit",
            not aggregate_diffs,
            {"diff_count": len(aggregate_diffs), "diffs": aggregate_diffs[:20]},
            "Guards against stale or hand-edited aggregate metrics.",
        ),
        check(
            "recomputed_runs_match_recorded_layer_audit",
            not run_diffs,
            {"diff_count": len(run_diffs), "diffs": run_diffs[:20]},
            "Guards against stale or hand-edited per-run metrics.",
        ),
        check(
            "proof_critical_metrics_have_complete_paired_denominators",
            not missing_metrics and not denominator_issues,
            {
                "missing_metrics": missing_metrics,
                "denominator_issues": denominator_issues,
                "required_metrics": list(PROOF_CRITICAL_METRICS),
                "expected_cases": matrix_agg.get("n_cases"),
            },
            "Skill-only is intentionally excluded because tool-contract seed runs do not have a skill-only lane.",
        ),
        check(
            "matrix_and_layer_case_counts_match",
            matrix_agg.get("n_runs") == layer_agg.get("n_runs") == recomputed_agg.get("n_runs")
            and matrix_agg.get("n_cases") == layer_agg.get("n_cases") == recomputed_agg.get("n_cases"),
            {
                "matrix_runs": matrix_agg.get("n_runs"),
                "layer_runs": layer_agg.get("n_runs"),
                "recomputed_runs": recomputed_agg.get("n_runs"),
                "matrix_cases": matrix_agg.get("n_cases"),
                "layer_cases": layer_agg.get("n_cases"),
                "recomputed_cases": recomputed_agg.get("n_cases"),
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "layer_metric_integrity_verified" if passed else "layer_metric_integrity_failed",
        "passed": passed,
        "summary": {
            "runs": layer_agg.get("n_runs"),
            "cases": layer_agg.get("n_cases"),
            "proof_critical_metrics": {
                name: metric_signature.get(name)
                for name in PROOF_CRITICAL_METRICS
            },
            "aggregate_diff_count": len(aggregate_diffs),
            "run_diff_count": len(run_diffs),
            "denominator_issues": denominator_issues,
        },
        "checks": checks,
        "safe_claim": (
            "Layer-isolation metrics are reproducible from raw records and proof-critical layer deltas "
            "use complete paired denominators over the same matrix cases."
        )
        if passed
        else "Layer metric integrity failed; do not use the layer-attribution claim until the listed issues are fixed.",
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Layer Metric Integrity Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Safe claim: {payload['safe_claim']}",
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Aggregate diff count: `{summary['aggregate_diff_count']}`",
        f"- Run diff count: `{summary['run_diff_count']}`",
        f"- Denominator issues: `{json.dumps(summary['denominator_issues'], sort_keys=True)}`",
        "",
        "## Proof-Critical Metrics",
        "",
        "| metric | present | positive | negative | zeroish | mean delta |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, metric in summary["proof_critical_metrics"].items():
        metric = metric or {}
        lines.append(
            f"| `{name}` | {metric.get('present_cases')} | {metric.get('positive_cases')} | "
            f"{metric.get('negative_cases')} | {metric.get('zeroish_cases')} | {metric.get('mean_delta')} |"
        )
    lines.extend(["", "## Checks", "", "| check | passed | evidence | caveat |", "|---|---|---|---|"])
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 300:
            evidence = evidence[:297] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--layer-audit", default=DEFAULT_LAYER_AUDIT)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = audit_layer_metric_integrity(load_json(Path(args.matrix)), load_json(Path(args.layer_audit)))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"status": payload["status"], "passed": payload["passed"]}, indent=2))


if __name__ == "__main__":
    main()
