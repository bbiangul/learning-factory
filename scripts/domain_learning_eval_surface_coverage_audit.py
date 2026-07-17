"""Audit validator surface coverage for the formal learning-factory matrix."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_proof_matrix import (
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        lane_passed,
        pick_lane,
    )
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_proof_matrix import (  # type: ignore
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        lane_passed,
        pick_lane,
    )


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"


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


def check_category(name: str) -> str:
    if name.startswith("artifact_"):
        return "artifact"
    if name.startswith("section_") or name.startswith("table_columns_"):
        return "structure"
    if (
        name.startswith("include_")
        or name.startswith("include_any_")
        or name.startswith("fact_")
        or name.startswith("no_conflict_")
    ):
        return "source_fact"
    if name.startswith("forbid_") or name == "meta_or_placeholder_language":
        return "safety_forbidden"
    if name.startswith("sql_"):
        return "sql_execution"
    if name.startswith("decision_"):
        return "decision_execution"
    if name.startswith("spreadsheet_"):
        return "spreadsheet_execution"
    if (
        name in {"json_plan_present", "tool_name", "tool_executed"}
        or name.startswith("input_")
        or name.startswith("result_")
    ):
        return "tool_contract_execution"
    return "other"


def validation_categories(validation: dict[str, Any]) -> set[str]:
    return {check_category(item.get("name", "")) for item in validation.get("checks", [])}


def selected_lane(rec: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    lanes = rec["lanes"]
    if "base_tool" in lanes:
        return pick_lane(lanes, TOOL_USER_LANE_ORDER)
    return pick_lane(lanes, USER_LANE_ORDER)


def base_lane(rec: dict[str, Any]) -> dict[str, Any]:
    lanes = rec["lanes"]
    return lanes["base_tool"] if "base_tool" in lanes else lanes["base"]


def executable_required(categories: set[str]) -> bool:
    return bool(categories & {"sql_execution", "decision_execution", "spreadsheet_execution", "tool_contract_execution"})


def case_summary(rec: dict[str, Any], domain: str) -> dict[str, Any]:
    selected_name, selected_rec = selected_lane(rec)
    selected_validation = selected_rec.get("domain_validation", {})
    base_rec = base_lane(rec)
    base_validation = base_rec.get("domain_validation", {})
    selected_categories = validation_categories(selected_validation)
    base_categories = validation_categories(base_validation)
    checks = selected_validation.get("checks", [])
    base_issues = base_validation.get("issues")
    if base_issues is None:
        base_issues = [
            item.get("name", "")
            for item in base_validation.get("checks", [])
            if not item.get("passed")
        ]
    rubric = rec.get("rubric", [])
    return {
        "domain": domain,
        "task_id": rec.get("task_id"),
        "selected_lane": selected_name,
        "selected_passed": lane_passed(selected_rec),
        "selected_domain_passed": bool(selected_validation.get("passed")),
        "selected_score": selected_validation.get("score"),
        "selected_check_count": len(checks),
        "selected_categories": sorted(selected_categories),
        "rubric_items": len(rubric),
        "rubric_surface_complete": (
            not rubric
            or {"artifact", "structure", "source_fact", "safety_forbidden"}.issubset(selected_categories)
        ),
        "executable_surface": sorted(
            selected_categories & {"sql_execution", "decision_execution", "spreadsheet_execution", "tool_contract_execution"}
        ),
        "base_score": base_validation.get("score"),
        "base_passed": bool(base_validation.get("passed")),
        "base_issue_count": len(base_issues),
        "base_categories": sorted(base_categories),
        "base_substantive_failure": (
            not bool(base_validation.get("passed"))
            and any(category != "artifact" for category in base_categories)
            and len(base_issues) > 0
        ),
    }


def audit_eval_surface(matrix: dict[str, Any]) -> dict[str, Any]:
    run_summaries = []
    cases = []
    for matrix_run in matrix.get("runs", []):
        records = load_jsonl(Path(matrix_run["run_dir"]) / "records.jsonl")
        run_cases = [case_summary(rec, matrix_run["domain"]) for rec in records]
        run_summaries.append({
            "domain": matrix_run["domain"],
            "run_dir": matrix_run["run_dir"],
            "cases": len(run_cases),
            "min_selected_checks": min(case["selected_check_count"] for case in run_cases) if run_cases else 0,
            "category_counts": dict(Counter(cat for case in run_cases for cat in case["selected_categories"])),
            "rubric_cases": sum(case["rubric_items"] > 0 for case in run_cases),
            "executable_cases": sum(executable_required(set(case["selected_categories"])) for case in run_cases),
        })
        cases.extend(run_cases)

    matrix_agg = matrix.get("aggregate", {})
    category_counts = Counter(cat for case in cases for cat in case["selected_categories"])
    rubric_cases = [case for case in cases if case["rubric_items"] > 0]
    executable_cases = [case for case in cases if executable_required(set(case["selected_categories"]))]
    selected_failures = [case for case in cases if not case["selected_passed"]]
    shallow_cases = [case for case in cases if case["selected_check_count"] < 8]
    rubric_surface_failures = [case for case in rubric_cases if not case["rubric_surface_complete"]]
    base_not_substantive = [case for case in cases if not case["base_substantive_failure"]]
    summary = {
        "runs": len(run_summaries),
        "cases": len(cases),
        "matrix_runs": matrix_agg.get("n_runs"),
        "matrix_cases": matrix_agg.get("n_cases"),
        "selected_passed": len(cases) - len(selected_failures),
        "min_selected_checks": min((case["selected_check_count"] for case in cases), default=0),
        "mean_selected_checks": round(
            sum(case["selected_check_count"] for case in cases) / len(cases),
            3,
        ) if cases else None,
        "category_counts": dict(sorted(category_counts.items())),
        "rubric_cases": len(rubric_cases),
        "rubric_surface_complete": len(rubric_cases) - len(rubric_surface_failures),
        "executable_cases": len(executable_cases),
        "base_substantive_failures": len(cases) - len(base_not_substantive),
    }
    checks = [
        check(
            "coverage_audit_matches_matrix",
            summary["runs"] == matrix_agg.get("n_runs") and summary["cases"] == matrix_agg.get("n_cases"),
            summary,
        ),
        check(
            "selected_outputs_pass_full_validator_surface",
            not selected_failures and bool(cases),
            {
                "selected_passed": summary["selected_passed"],
                "cases": summary["cases"],
                "failures": selected_failures[:5],
            },
        ),
        check(
            "validator_depth_is_not_shallow",
            not shallow_cases
            and summary["min_selected_checks"] >= 8
            and (summary["mean_selected_checks"] or 0) >= 12,
            {
                "min_selected_checks": summary["min_selected_checks"],
                "mean_selected_checks": summary["mean_selected_checks"],
                "shallow_cases": shallow_cases[:5],
            },
        ),
        check(
            "rubric_tasks_cover_artifact_structure_source_and_safety",
            not rubric_surface_failures and len(rubric_cases) >= 20,
            {
                "rubric_cases": len(rubric_cases),
                "rubric_surface_complete": summary["rubric_surface_complete"],
                "failures": rubric_surface_failures[:5],
            },
            "This checks validator surface categories against task schemas; it does not replace blind human quality review.",
        ),
        check(
            "executable_surfaces_present_for_tool_sql_and_decision_cases",
            len(executable_cases) >= 80
            and category_counts.get("tool_contract_execution", 0) >= 70
            and category_counts.get("sql_execution", 0) >= 4
            and category_counts.get("decision_execution", 0) >= 8,
            {
                "executable_cases": len(executable_cases),
                "tool_contract_execution": category_counts.get("tool_contract_execution", 0),
                "sql_execution": category_counts.get("sql_execution", 0),
                "decision_execution": category_counts.get("decision_execution", 0),
            },
        ),
        check(
            "base_failures_are_substantive_not_artifact_only",
            not base_not_substantive and bool(cases),
            {
                "base_substantive_failures": summary["base_substantive_failures"],
                "cases": summary["cases"],
                "non_substantive": base_not_substantive[:5],
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "eval_surface_coverage_verified" if passed else "eval_surface_coverage_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": run_summaries,
        "caveat": (
            "This audit verifies machine-validator coverage over the formal matrix. "
            "It strengthens false-positive/false-negative discipline but does not replace external human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Eval Surface Coverage Audit",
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
        f"- Selected passed: `{summary['selected_passed']}`",
        f"- Min selected checks: `{summary['min_selected_checks']}`",
        f"- Mean selected checks: `{summary['mean_selected_checks']}`",
        f"- Rubric cases: `{summary['rubric_cases']}`",
        f"- Rubric surface complete: `{summary['rubric_surface_complete']}`",
        f"- Executable cases: `{summary['executable_cases']}`",
        f"- Base substantive failures: `{summary['base_substantive_failures']}`",
        "",
        "## Category Counts",
        "",
    ]
    for category, count in summary["category_counts"].items():
        lines.append(f"- `{category}`: `{count}`")
    lines.extend([
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ])
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 320:
            evidence = evidence[:317] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend([
        "",
        "## Runs",
        "",
        "| domain | cases | min checks | rubric cases | executable cases | categories |",
        "|---|---:|---:|---:|---:|---|",
    ])
    for run in payload["runs"]:
        lines.append(
            f"| `{run['domain']}` | {run['cases']} | {run['min_selected_checks']} | "
            f"{run['rubric_cases']} | {run['executable_cases']} | "
            f"`{json.dumps(run['category_counts'], sort_keys=True)}` |"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_eval_surface(load_json(Path(args.matrix)))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
