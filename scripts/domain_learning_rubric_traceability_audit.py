"""Audit rubric-item traceability to validators and task-schema hooks."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_eval_surface_coverage_audit import check_category
    from scripts.domain_learning_matrix_breadth_audit import family, selected_lane
    from scripts.domain_learning_proof_matrix import lane_passed
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_eval_surface_coverage_audit import check_category  # type: ignore
    from domain_learning_matrix_breadth_audit import family, selected_lane  # type: ignore
    from domain_learning_proof_matrix import lane_passed  # type: ignore


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
CORE_TRACE_CATEGORIES = {
    "artifact",
    "structure",
    "source_fact",
    "safety_forbidden",
    "sql_execution",
    "decision_execution",
    "spreadsheet_execution",
}
ARTIFACT_WORDS = re.compile(r"\b(artifact|docx|pdf|xlsx)\b", re.IGNORECASE)
STRUCTURE_WORDS = re.compile(
    r"\b(section|sections|table|columns|column|matrix|ledger|schedule|memo|brief|presentation|plan)\b",
    re.IGNORECASE,
)
SAFETY_WORDS = re.compile(
    r"\b(avoid|avoids|forbid|forbidden|placeholder|placeholders|hype|limit|limits|no more than)\b",
    re.IGNORECASE,
)
SOURCE_FACT_WORDS = re.compile(
    r"\b("
    r"reference|references|cite|cites|citation|citations|source|handbook|card|guide|notes|"
    r"fact|facts|number|numbers|specific|target|threshold|rule|cap|definition|date|formula|"
    r"use|uses|applies|apply|classifies|calculate|calculates|compute|computes|return|returns|"
    r"group|groups|filter|filters|exclude|excludes|subtract|subtracts|accrue|accrues|deny|denies|"
    r"review|reviews|approve|approves|clear|clears|send|sends|separate|separates|explain|explains|"
    r"address|addresses|state|states|name|names|exact|required|specific|risk|risks|decision|decisions|"
    r"tradeoff|privacy|operations|supervision|acoustic|material|phasing|route|gradient|spine|"
    r"bottleneck|trigger|triggers|owner|coverage|variance|rows|row"
    r")\b",
    re.IGNORECASE,
)
SQL_WORDS = re.compile(r"\b(sql|sqlite|query)\b", re.IGNORECASE)
DECISION_WORDS = re.compile(
    r"\b(json|decision state|ops_state|operational decisions|classifies|denies|reviews|caps|"
    r"approves|applies|clears|partial-applies|sends|accrues|excludes)\b",
    re.IGNORECASE,
)
SPREADSHEET_WORDS = re.compile(r"\b(workbook|spreadsheet|reconciliation rows|accrual rows|expense rows|cash application rows)\b", re.IGNORECASE)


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
    return domain.startswith("tool_call_lora_probe_")


def heldout_tasks(pack_dir: Path) -> dict[str, dict[str, Any]]:
    path = pack_dir / "heldout_tasks.json"
    if not path.exists():
        return {}
    payload = load_json(path)
    return {task.get("id"): task for task in payload.get("tasks", []) if task.get("id")}


def task_pack_dir(run_dir: Path) -> tuple[dict[str, Any], Path | None]:
    manifest_path = run_dir / "manifest_snapshot.json"
    if not manifest_path.exists():
        return {}, None
    manifest = load_json(manifest_path)
    pack = manifest.get("pack")
    return manifest, Path(pack) if pack else None


def validation_check_names(lane_rec: dict[str, Any]) -> list[str]:
    return [
        item.get("name", "")
        for item in lane_rec.get("domain_validation", {}).get("checks", [])
        if item.get("name")
    ]


def task_artifacts(task: dict[str, Any], rec: dict[str, Any], lane_rec: dict[str, Any]) -> list[str]:
    artifacts = set(task.get("requested_artifacts") or [])
    artifacts.update(rec.get("requested_artifacts") or [])
    artifacts.update(lane_rec.get("artifact_validation", {}).get("requested_artifacts", []) or [])
    artifacts.update(lane_rec.get("artifacts", {}).keys())
    return sorted(artifacts)


def schema_evidence_by_category(task: dict[str, Any], artifacts: list[str]) -> dict[str, dict[str, Any]]:
    return {
        "artifact": {
            "schema_fields": ["requested_artifacts"] if artifacts else [],
            "schema_values": {"requested_artifacts": artifacts},
        },
        "structure": {
            "schema_fields": [
                name
                for name in ("required_sections", "table_columns")
                if task.get(name)
            ],
            "schema_values": {
                name: task.get(name)
                for name in ("required_sections", "table_columns")
                if task.get(name)
            },
        },
        "source_fact": {
            "schema_fields": [
                name
                for name in ("must_include", "must_include_any", "expected_facts")
                if task.get(name)
            ],
            "schema_values": {
                name: task.get(name)
                for name in ("must_include", "must_include_any", "expected_facts")
                if task.get(name)
            },
        },
        "safety_forbidden": {
            "schema_fields": ["forbidden_terms"] if task.get("forbidden_terms") else [],
            "schema_values": {"forbidden_terms": task.get("forbidden_terms", [])} if task.get("forbidden_terms") else {},
        },
        "sql_execution": {
            "schema_fields": ["sql_validation"] if task.get("sql_validation") else [],
            "schema_values": {"sql_validation_present": bool(task.get("sql_validation"))},
        },
        "decision_execution": {
            "schema_fields": ["decision_validation"] if task.get("decision_validation") else [],
            "schema_values": {"decision_validation_present": bool(task.get("decision_validation"))},
        },
        "spreadsheet_execution": {
            "schema_fields": ["spreadsheet_validation"] if task.get("spreadsheet_validation") else [],
            "schema_values": {"spreadsheet_validation_present": bool(task.get("spreadsheet_validation"))},
        },
    }


def validator_evidence_by_category(check_names: list[str]) -> dict[str, dict[str, Any]]:
    grouped: dict[str, list[str]] = {}
    for name in check_names:
        grouped.setdefault(check_category(name), []).append(name)
    return {
        category: {
            "check_count": len(names),
            "check_names": names[:12],
        }
        for category, names in grouped.items()
        if names
    }


def expected_categories_for_rubric_item(item: str, task: dict[str, Any]) -> set[str]:
    text = item.lower()
    expected: set[str] = set()
    if ARTIFACT_WORDS.search(text) and ("artifact" in text or "provides" in text or "deliverable" in text):
        expected.add("artifact")
    if STRUCTURE_WORDS.search(text):
        expected.add("structure")
    if SAFETY_WORDS.search(text):
        expected.add("safety_forbidden")
    if SQL_WORDS.search(text):
        expected.add("sql_execution")
    if DECISION_WORDS.search(text) and task.get("decision_validation"):
        expected.add("decision_execution")
    if SPREADSHEET_WORDS.search(text) and task.get("spreadsheet_validation"):
        expected.add("spreadsheet_execution")
    if SOURCE_FACT_WORDS.search(text) or re.search(r"\d", text):
        expected.add("source_fact")

    # Exact executable rows often appear as domain prose rather than the word "JSON".
    if task.get("decision_validation") and any(
        token in text
        for token in (
            "denies",
            "reviews",
            "caps",
            "classifies",
            "applies",
            "approves",
            "clears",
            "partial-applies",
            "sends",
            "accrues",
            "excludes",
        )
    ):
        expected.add("decision_execution")
    if task.get("spreadsheet_validation") and ("required" in text and "rows" in text):
        expected.add("spreadsheet_execution")

    if not expected:
        # Qualitative rubric text still needs at least one concrete hook. In this
        # corpus those hooks are task facts or required sections, not free-form taste.
        if task.get("must_include") or task.get("expected_facts") or task.get("must_include_any"):
            expected.add("source_fact")
        elif task.get("required_sections") or task.get("table_columns"):
            expected.add("structure")
    return expected


def category_has_evidence(category: str, validator_evidence: dict[str, Any], schema_evidence: dict[str, Any]) -> bool:
    validator = validator_evidence.get(category, {})
    schema = schema_evidence.get(category, {})
    return bool(validator.get("check_count")) and bool(schema.get("schema_fields") or category == "artifact")


def trace_rubric_item(
    *,
    item: str,
    task: dict[str, Any],
    validator_evidence: dict[str, Any],
    schema_evidence: dict[str, Any],
) -> dict[str, Any]:
    expected = expected_categories_for_rubric_item(item, task)
    category_traces = {}
    missing_categories = []
    for category in sorted(expected):
        validator = validator_evidence.get(category, {})
        schema = schema_evidence.get(category, {})
        has_evidence = category_has_evidence(category, validator_evidence, schema_evidence)
        if not has_evidence:
            missing_categories.append(category)
        category_traces[category] = {
            "has_evidence": has_evidence,
            "validator_check_count": validator.get("check_count", 0),
            "validator_check_names": validator.get("check_names", []),
            "schema_fields": schema.get("schema_fields", []),
        }
    return {
        "rubric_item": item,
        "expected_categories": sorted(expected),
        "traceable": bool(expected) and not missing_categories,
        "missing_categories": missing_categories,
        "category_traces": category_traces,
    }


def case_card(domain: str, rec: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
    selected_name, selected_rec = selected_lane(rec)
    check_names = validation_check_names(selected_rec)
    artifacts = task_artifacts(task, rec, selected_rec)
    validator_evidence = validator_evidence_by_category(check_names)
    schema_evidence = schema_evidence_by_category(task, artifacts)
    rubric = rec.get("rubric") or task.get("rubric") or []
    traces = [
        trace_rubric_item(
            item=item,
            task=task,
            validator_evidence=validator_evidence,
            schema_evidence=schema_evidence,
        )
        for item in rubric
    ]
    return {
        "domain": domain,
        "family": family(domain),
        "task_id": rec.get("task_id"),
        "title": rec.get("title") or task.get("title"),
        "selected_lane": selected_name,
        "selected_passed": lane_passed(selected_rec),
        "selected_check_count": len(check_names),
        "selected_categories": sorted({check_category(name) for name in check_names}),
        "rubric_items": len(rubric),
        "traceable_rubric_items": sum(item["traceable"] for item in traces),
        "untraced_items": [item for item in traces if not item["traceable"]],
        "traces": traces,
    }


def audit_rubric_traceability(
    matrix: dict[str, Any],
    *,
    min_non_tool_cases: int = 24,
    min_non_tool_families: int = 6,
    min_rubric_items: int = 120,
    required_categories: set[str] | None = None,
) -> dict[str, Any]:
    required_categories = required_categories or CORE_TRACE_CATEGORIES
    cases = []
    run_cards = []
    skipped_tool_runs = []
    for matrix_run in matrix.get("runs", []):
        domain = matrix_run.get("domain", "")
        run_dir = Path(matrix_run["run_dir"])
        records = load_jsonl(run_dir / "records.jsonl")
        if is_tool_contract_domain(domain):
            skipped_tool_runs.append({"domain": domain, "cases": len(records), "run_dir": str(run_dir)})
            continue

        manifest, pack_dir = task_pack_dir(run_dir)
        tasks = heldout_tasks(pack_dir) if pack_dir else {}
        run_cases = [
            case_card(domain, rec, tasks.get(rec.get("task_id"), {}))
            for rec in records
        ]
        cases.extend(run_cases)
        run_cards.append({
            "domain": domain,
            "family": family(domain),
            "run_dir": str(run_dir),
            "pack": str(pack_dir or ""),
            "source_files": sorted((manifest.get("source_hashes") or {}).keys()),
            "cases": len(run_cases),
            "rubric_items": sum(case["rubric_items"] for case in run_cases),
            "traceable_rubric_items": sum(case["traceable_rubric_items"] for case in run_cases),
            "untraced_items": sum(len(case["untraced_items"]) for case in run_cases),
        })

    category_expected = Counter(
        category
        for case in cases
        for trace in case["traces"]
        for category in trace["expected_categories"]
    )
    category_evidenced = Counter(
        category
        for case in cases
        for trace in case["traces"]
        for category, detail in trace["category_traces"].items()
        if detail["has_evidence"]
    )
    untraced_cases = [case for case in cases if case["untraced_items"]]
    selected_failures = [case for case in cases if not case["selected_passed"]]
    families = sorted({case["family"] for case in cases})
    rubric_items = sum(case["rubric_items"] for case in cases)
    traceable_items = sum(case["traceable_rubric_items"] for case in cases)
    summary = {
        "matrix_runs": matrix.get("aggregate", {}).get("n_runs"),
        "matrix_cases": matrix.get("aggregate", {}).get("n_cases"),
        "non_tool_runs": len(run_cards),
        "non_tool_cases": len(cases),
        "tool_contract_runs_skipped": len(skipped_tool_runs),
        "tool_contract_cases_skipped": sum(run["cases"] for run in skipped_tool_runs),
        "families": families,
        "rubric_items": rubric_items,
        "traceable_rubric_items": traceable_items,
        "untraced_rubric_items": rubric_items - traceable_items,
        "selected_passed": len(cases) - len(selected_failures),
        "category_expected_counts": dict(sorted(category_expected.items())),
        "category_evidenced_counts": dict(sorted(category_evidenced.items())),
    }
    category_gaps = {
        category: {
            "expected": category_expected.get(category, 0),
            "evidenced": category_evidenced.get(category, 0),
        }
        for category in sorted(required_categories)
        if category_expected.get(category, 0) == 0
        or category_evidenced.get(category, 0) != category_expected.get(category, 0)
    }
    checks = [
        check(
            "rubric_traceability_non_tool_breadth",
            summary["non_tool_cases"] >= min_non_tool_cases and len(families) >= min_non_tool_families,
            {
                "non_tool_cases": summary["non_tool_cases"],
                "min_non_tool_cases": min_non_tool_cases,
                "families": families,
                "min_non_tool_families": min_non_tool_families,
            },
        ),
        check(
            "selected_outputs_clean_for_traceability",
            not selected_failures and bool(cases),
            {
                "selected_passed": summary["selected_passed"],
                "non_tool_cases": summary["non_tool_cases"],
                "failures": selected_failures[:5],
            },
        ),
        check(
            "rubric_item_depth_present",
            rubric_items >= min_rubric_items and all(case["rubric_items"] > 0 for case in cases),
            {
                "rubric_items": rubric_items,
                "min_rubric_items": min_rubric_items,
                "cases_without_rubric": [case for case in cases if case["rubric_items"] == 0][:5],
            },
        ),
        check(
            "all_rubric_items_have_validator_or_schema_trace",
            not untraced_cases and rubric_items > 0,
            {
                "rubric_items": rubric_items,
                "traceable_rubric_items": traceable_items,
                "untraced_cases": [
                    {
                        "domain": case["domain"],
                        "task_id": case["task_id"],
                        "untraced_items": case["untraced_items"],
                    }
                    for case in untraced_cases[:8]
                ],
            },
            "This is rubric-to-machine-hook traceability; it is not a substitute for blind human quality judgment.",
        ),
        check(
            "required_trace_categories_fully_evidenced",
            not category_gaps,
            {
                "required_categories": sorted(required_categories),
                "category_expected_counts": summary["category_expected_counts"],
                "category_evidenced_counts": summary["category_evidenced_counts"],
                "category_gaps": category_gaps,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "rubric_traceability_verified" if passed else "rubric_traceability_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "cases": cases,
        "skipped_tool_runs": skipped_tool_runs,
        "caveat": (
            "This audit traces each non-tool held-out rubric item to validator categories and task-schema hooks. "
            "It reduces false-positive risk from uncovered rubric promises, but qualitative quality still needs blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Rubric Traceability Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Non-tool cases: `{summary['non_tool_cases']}`",
        f"- Rubric items: `{summary['rubric_items']}`",
        f"- Traceable rubric items: `{summary['traceable_rubric_items']}`",
        f"- Untraced rubric items: `{summary['untraced_rubric_items']}`",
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

    lines.extend(["", "## Category Counts", ""])
    lines.append("| category | expected | evidenced |")
    lines.append("|---|---:|---:|")
    expected = summary["category_expected_counts"]
    evidenced = summary["category_evidenced_counts"]
    for category in sorted(set(expected) | set(evidenced)):
        lines.append(f"| `{category}` | `{expected.get(category, 0)}` | `{evidenced.get(category, 0)}` |")

    lines.extend(["", "## Runs", ""])
    for run in payload["runs"]:
        lines.append(
            f"- `{run['domain']}`: `{run['traceable_rubric_items']}/{run['rubric_items']}` rubric items traced"
        )

    untraced = [
        (case["domain"], case["task_id"], item)
        for case in payload["cases"]
        for item in case["untraced_items"]
    ]
    if untraced:
        lines.extend(["", "## Untraced Items", ""])
        for domain, task_id, item in untraced[:40]:
            lines.append(f"- `{domain}` / `{task_id}`: {item['rubric_item']} missing `{item['missing_categories']}`")
    lines.extend(["", "## Caveat", "", payload["caveat"]])
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-non-tool-cases", type=int, default=24)
    ap.add_argument("--min-non-tool-families", type=int, default=6)
    ap.add_argument("--min-rubric-items", type=int, default=120)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_rubric_traceability(
        load_json(Path(args.matrix)),
        min_non_tool_cases=args.min_non_tool_cases,
        min_non_tool_families=args.min_non_tool_families,
        min_rubric_items=args.min_rubric_items,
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
