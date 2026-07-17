"""Audit that the proof matrix is reproducible from raw run records."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_proof_matrix import aggregate, summarize_run
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_proof_matrix import aggregate, summarize_run  # type: ignore


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
PROOF_CRITICAL_AGGREGATE_FIELDS = (
    "n_runs",
    "n_cases",
    "base_mean",
    "user_selected_mean",
    "user_selected_delta_vs_base",
    "user_selected_wins_vs_base",
    "production_clean_runs",
    "production_clean_cases",
    "production_clean_delta_vs_base",
    "weights_promoted_runs",
)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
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


def _input_issues(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    issues = []
    for idx, run in enumerate(matrix.get("runs", [])):
        run_dir = Path(run.get("run_dir", ""))
        if not run_dir.exists():
            issues.append({"run_index": idx, "run_dir": str(run_dir), "issue": "run_dir_missing"})
        elif not (run_dir / "records.jsonl").exists():
            issues.append({"run_index": idx, "run_dir": str(run_dir), "issue": "records_jsonl_missing"})
    return issues


def _recompute_matrix(matrix: dict[str, Any]) -> dict[str, Any]:
    runs = [summarize_run(Path(run["run_dir"])) for run in matrix.get("runs", [])]
    return {"aggregate": aggregate(runs), "runs": runs}


def _proof_critical_issues(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    aggregate_payload = matrix.get("aggregate") or {}
    runs = matrix.get("runs") or []
    issues = []
    if aggregate_payload.get("n_runs") != len(runs):
        issues.append({
            "field": "n_runs",
            "value": aggregate_payload.get("n_runs"),
            "expected": len(runs),
        })
    total_cases = sum(run.get("n_cases", 0) for run in runs)
    if aggregate_payload.get("n_cases") != total_cases:
        issues.append({
            "field": "n_cases",
            "value": aggregate_payload.get("n_cases"),
            "expected": total_cases,
        })
    if aggregate_payload.get("base_mean") is None or float(aggregate_payload.get("base_mean")) > 0.60:
        issues.append({"field": "base_mean", "value": aggregate_payload.get("base_mean"), "expected": "<= 0.60"})
    if aggregate_payload.get("user_selected_delta_vs_base") is None or float(aggregate_payload.get("user_selected_delta_vs_base")) < 0.20:
        issues.append({
            "field": "user_selected_delta_vs_base",
            "value": aggregate_payload.get("user_selected_delta_vs_base"),
            "expected": ">= 0.20",
        })
    if aggregate_payload.get("user_selected_wins_vs_base") != aggregate_payload.get("n_cases"):
        issues.append({
            "field": "user_selected_wins_vs_base",
            "value": aggregate_payload.get("user_selected_wins_vs_base"),
            "expected": aggregate_payload.get("n_cases"),
        })
    if aggregate_payload.get("production_clean_runs") != aggregate_payload.get("n_runs"):
        issues.append({
            "field": "production_clean_runs",
            "value": aggregate_payload.get("production_clean_runs"),
            "expected": aggregate_payload.get("n_runs"),
        })
    if aggregate_payload.get("production_clean_cases") != aggregate_payload.get("n_cases"):
        issues.append({
            "field": "production_clean_cases",
            "value": aggregate_payload.get("production_clean_cases"),
            "expected": aggregate_payload.get("n_cases"),
        })
    if aggregate_payload.get("weights_promoted_runs") != 0:
        issues.append({"field": "weights_promoted_runs", "value": aggregate_payload.get("weights_promoted_runs"), "expected": 0})
    for run in runs:
        domain = run.get("domain")
        gate = run.get("gate") or {}
        if run.get("user_selected_wins_vs_base") != run.get("n_cases"):
            issues.append({
                "domain": domain,
                "field": "user_selected_wins_vs_base",
                "value": run.get("user_selected_wins_vs_base"),
                "expected": run.get("n_cases"),
            })
        if gate.get("production_quality_gate_passed") is not True:
            issues.append({
                "domain": domain,
                "field": "production_quality_gate_passed",
                "value": gate.get("production_quality_gate_passed"),
                "expected": True,
            })
        if gate.get("weights_gate_passed") is not False:
            issues.append({
                "domain": domain,
                "field": "weights_gate_passed",
                "value": gate.get("weights_gate_passed"),
                "expected": False,
            })
    return issues


def audit_matrix_integrity(matrix: dict[str, Any]) -> dict[str, Any]:
    input_issues = _input_issues(matrix)
    recomputed = _recompute_matrix(matrix) if not input_issues else {"aggregate": {}, "runs": []}
    aggregate_diffs = _diff_dict(matrix.get("aggregate", {}), recomputed.get("aggregate", {})) if not input_issues else []
    run_diffs = _diff_dict(matrix.get("runs", []), recomputed.get("runs", [])) if not input_issues else []
    proof_critical_issues = _proof_critical_issues(matrix)
    aggregate_payload = matrix.get("aggregate") or {}
    checks = [
        check(
            "matrix_run_inputs_exist",
            not input_issues,
            {"issues": input_issues, "runs": len(matrix.get("runs", []))},
        ),
        check(
            "recomputed_aggregate_matches_recorded_matrix",
            not aggregate_diffs and not input_issues,
            {"diff_count": len(aggregate_diffs), "diffs": aggregate_diffs[:20]},
            "Guards against stale or hand-edited top-level matrix totals.",
        ),
        check(
            "recomputed_runs_match_recorded_matrix",
            not run_diffs and not input_issues,
            {"diff_count": len(run_diffs), "diffs": run_diffs[:20]},
            "Guards against stale or hand-edited per-run matrix summaries.",
        ),
        check(
            "proof_critical_matrix_claims_hold",
            not proof_critical_issues,
            {"issues": proof_critical_issues},
            "Checks the weak-base, material-lift, production-clean, and no-global-weights-promotion claims.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "matrix_integrity_verified" if passed else "matrix_integrity_failed",
        "passed": passed,
        "summary": {
            "runs": aggregate_payload.get("n_runs"),
            "cases": aggregate_payload.get("n_cases"),
            "proof_critical_aggregate": {
                field: aggregate_payload.get(field)
                for field in PROOF_CRITICAL_AGGREGATE_FIELDS
            },
            "aggregate_diff_count": len(aggregate_diffs),
            "run_diff_count": len(run_diffs),
            "input_issues": input_issues,
            "proof_critical_issues": proof_critical_issues,
        },
        "checks": checks,
        "safe_claim": (
            "The formal proof matrix is reproducible from raw run records and its weak-base, "
            "material-lift, production-clean, and weights-gating claims hold at aggregate and run level."
        )
        if passed
        else "Matrix integrity failed; do not use the top-level proof matrix claims until the listed issues are fixed.",
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Proof Matrix Integrity Audit",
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
        f"- Input issues: `{json.dumps(summary['input_issues'], sort_keys=True)}`",
        f"- Proof-critical issues: `{json.dumps(summary['proof_critical_issues'], sort_keys=True)}`",
        "",
        "## Proof-Critical Aggregate",
        "",
        "| field | value |",
        "|---|---:|",
    ]
    for field, value in summary["proof_critical_aggregate"].items():
        lines.append(f"| `{field}` | `{value}` |")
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
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = audit_matrix_integrity(load_json(Path(args.matrix)))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"status": payload["status"], "passed": payload["passed"]}, indent=2))


if __name__ == "__main__":
    main()
