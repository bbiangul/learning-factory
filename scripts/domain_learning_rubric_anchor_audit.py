"""Audit item-specific anchors for non-tool held-out rubric items."""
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
    from scripts.domain_learning_rubric_traceability_audit import (
        DEFAULT_MATRIX,
        heldout_tasks,
        is_tool_contract_domain,
        load_json,
        load_jsonl,
        task_artifacts,
        task_pack_dir,
        validation_check_names,
    )
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_eval_surface_coverage_audit import check_category  # type: ignore
    from domain_learning_matrix_breadth_audit import family, selected_lane  # type: ignore
    from domain_learning_proof_matrix import lane_passed  # type: ignore
    from domain_learning_rubric_traceability_audit import (  # type: ignore
        DEFAULT_MATRIX,
        heldout_tasks,
        is_tool_contract_domain,
        load_json,
        load_jsonl,
        task_artifacts,
        task_pack_dir,
        validation_check_names,
    )


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "both",
    "by",
    "for",
    "from",
    "in",
    "into",
    "of",
    "on",
    "or",
    "the",
    "to",
    "uses",
    "use",
    "using",
    "with",
    "within",
}
ARTIFACT_WORDS = re.compile(r"\b(artifact|docx|pdf|xlsx|workbook)\b", re.IGNORECASE)
STRUCTURE_WORDS = re.compile(
    r"\b(section|sections|table|columns|column|matrix|ledger|schedule|memo|brief|presentation|plan)\b",
    re.IGNORECASE,
)
SOURCE_LABEL_WORDS = re.compile(r"\b(cite|cites|citation|citations|source|handbook|card|guide|notes)\b", re.IGNORECASE)
SAFETY_WORDS = re.compile(r"\b(avoid|avoids|forbid|forbidden|placeholder|placeholders|hype)\b", re.IGNORECASE)
SQL_WORDS = re.compile(r"\b(sql|sqlite|query)\b", re.IGNORECASE)
DECISION_WORDS = re.compile(
    r"\b(json|decision state|ops_state|operational decisions|classifies|denies|reviews|caps|"
    r"approves|applies|clears|partial-applies|sends|accrues|excludes)\b",
    re.IGNORECASE,
)
SPREADSHEET_WORDS = re.compile(
    r"\b(workbook|spreadsheet|xlsx|reconciliation rows|accrual rows|expense rows|cash application rows)\b",
    re.IGNORECASE,
)
FACT_WORDS = re.compile(
    r"\b(fact|facts|number|numbers|target|threshold|rule|cap|definition|date|formula|"
    r"group|groups|return|returns|filter|filters|exclude|excludes|subtract|subtracts|"
    r"calculate|calculates|compute|computes|name|names|specific|exact|required|"
    r"separate|separates|explain|explains|address|addresses|state|states|"
    r"tradeoff|gradient|spine|phasing|risk|risks|decision|decisions|coverage|owner|"
    r"variance|rows|row)\b",
    re.IGNORECASE,
)


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def flatten(value: Any) -> list[str]:
    if isinstance(value, dict):
        out: list[str] = []
        for key, inner in value.items():
            out.append(str(key))
            out.extend(flatten(inner))
        return out
    if isinstance(value, list):
        out = []
        for item in value:
            out.extend(flatten(item))
        return out
    if value is None:
        return []
    return [str(value)]


def tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9]+", text.lower().replace("_", " "))
        if len(token) >= 3 and token not in STOPWORDS
    }


def schema_text(task: dict[str, Any], artifacts: list[str]) -> str:
    fields = [
        "requested_artifacts",
        "required_sections",
        "table_columns",
        "must_include",
        "must_include_any",
        "expected_facts",
        "forbidden_terms",
        "sql_validation",
        "decision_validation",
        "spreadsheet_validation",
    ]
    pieces = list(artifacts)
    for field in fields:
        pieces.extend(flatten(task.get(field)))
    return " ".join(pieces)


def check_text(check_names: list[str]) -> str:
    return " ".join(check_names)


def source_label_values(task: dict[str, Any]) -> list[str]:
    labels = []
    for value in flatten(task.get("must_include")) + flatten(task.get("must_include_any")):
        if "[" in value and "]" in value:
            labels.append(value)
        elif re.search(r"\b(handbook|card|guide|notes)\b", value, re.IGNORECASE):
            labels.append(value)
    return labels


def check_prefixes(check_names: list[str], prefixes: tuple[str, ...]) -> list[str]:
    return [name for name in check_names if name.startswith(prefixes)]


def has_artifact_anchor(item: str, artifacts: list[str], check_names: list[str]) -> dict[str, Any] | None:
    item_tokens = tokens(item)
    artifact_matches = [
        artifact
        for artifact in artifacts
        if artifact.lower() in item_tokens or artifact.lower() in item.lower()
    ]
    if not artifact_matches and "artifact" in item.lower() and artifacts:
        artifact_matches = artifacts
    checks = [name for name in check_names if name.startswith("artifact_")]
    if artifact_matches and checks:
        return {"kind": "artifact_type", "artifacts": artifact_matches, "checks": checks[:8]}
    return None


def has_structure_anchor(item: str, task: dict[str, Any], check_names: list[str]) -> dict[str, Any] | None:
    section_checks = check_prefixes(check_names, ("section_",))
    table_checks = check_prefixes(check_names, ("table_columns_",))
    required_sections = task.get("required_sections") or []
    table_columns = task.get("table_columns") or []
    lower = item.lower()
    if any(word in lower for word in ("table", "column", "columns", "matrix", "ledger", "schedule")):
        if table_checks and table_columns:
            return {
                "kind": "structure_table",
                "schema_fields": ["table_columns"],
                "checks": table_checks[:8],
            }
        return None
    if section_checks and required_sections:
        return {
            "kind": "structure_sections",
            "schema_fields": ["required_sections"],
            "checks": section_checks[:8],
        }
    return None


def has_source_label_anchor(item: str, task: dict[str, Any], check_names: list[str]) -> dict[str, Any] | None:
    labels = source_label_values(task)
    include_checks = check_prefixes(check_names, ("include_", "include_any_"))
    source_like_checks = [
        name
        for name in include_checks
        if any(token in name for token in ("handbook", "card", "guide", "notes"))
    ]
    if labels and source_like_checks:
        return {
            "kind": "source_label",
            "schema_values": labels[:8],
            "checks": source_like_checks[:8],
        }
    return None


def has_safety_anchor(task: dict[str, Any], check_names: list[str]) -> dict[str, Any] | None:
    forbidden = task.get("forbidden_terms") or []
    checks = check_prefixes(check_names, ("forbid_",))
    if forbidden and checks:
        return {"kind": "safety_forbidden", "schema_values": forbidden[:8], "checks": checks[:8]}
    return None


def has_sql_anchor(task: dict[str, Any], check_names: list[str]) -> dict[str, Any] | None:
    checks = check_prefixes(check_names, ("sql_",))
    if task.get("sql_validation") and checks:
        return {"kind": "sql_execution", "schema_fields": ["sql_validation"], "checks": checks[:8]}
    return None


def has_decision_anchor(task: dict[str, Any], check_names: list[str]) -> dict[str, Any] | None:
    checks = check_prefixes(check_names, ("decision_",))
    if task.get("decision_validation") and checks:
        return {"kind": "decision_execution", "schema_fields": ["decision_validation"], "checks": checks[:8]}
    return None


def has_spreadsheet_anchor(task: dict[str, Any], check_names: list[str]) -> dict[str, Any] | None:
    checks = check_prefixes(check_names, ("spreadsheet_",))
    if task.get("spreadsheet_validation") and checks:
        return {"kind": "spreadsheet_execution", "schema_fields": ["spreadsheet_validation"], "checks": checks[:8]}
    return None


def term_anchor(item: str, task: dict[str, Any], artifacts: list[str], check_names: list[str]) -> dict[str, Any] | None:
    item_terms = tokens(item)
    evidence_terms = tokens(schema_text(task, artifacts) + " " + check_text(check_names))
    matched = sorted(item_terms & evidence_terms)
    if matched:
        return {"kind": "schema_or_check_terms", "matched_terms": matched[:16]}
    return None


def required_anchor_kinds(item: str, task: dict[str, Any]) -> list[str]:
    required: list[str] = []
    lower = item.lower()
    if ARTIFACT_WORDS.search(lower) and ("artifact" in lower or "provides" in lower or "workbook" in lower):
        required.append("artifact_type")
    if STRUCTURE_WORDS.search(lower):
        required.append("structure")
    if SOURCE_LABEL_WORDS.search(lower):
        required.append("source_label")
    if SAFETY_WORDS.search(lower):
        required.append("safety_forbidden")
    if SQL_WORDS.search(lower):
        required.append("sql_execution")
    if DECISION_WORDS.search(lower) and task.get("decision_validation"):
        required.append("decision_execution")
    if SPREADSHEET_WORDS.search(lower) and task.get("spreadsheet_validation"):
        required.append("spreadsheet_execution")
    if FACT_WORDS.search(lower) or re.search(r"\d", lower):
        required.append("schema_or_check_terms")
    return list(dict.fromkeys(required))


def audit_item_anchor(item: str, task: dict[str, Any], artifacts: list[str], check_names: list[str]) -> dict[str, Any]:
    required = required_anchor_kinds(item, task)
    anchors: list[dict[str, Any]] = []
    if "artifact_type" in required:
        anchor = has_artifact_anchor(item, artifacts, check_names)
        if anchor:
            anchors.append(anchor)
    if "structure" in required:
        anchor = has_structure_anchor(item, task, check_names)
        if anchor:
            anchors.append(anchor)
    if "source_label" in required:
        anchor = has_source_label_anchor(item, task, check_names)
        if anchor:
            anchors.append(anchor)
    if "safety_forbidden" in required:
        anchor = has_safety_anchor(task, check_names)
        if anchor:
            anchors.append(anchor)
    if "sql_execution" in required:
        anchor = has_sql_anchor(task, check_names)
        if anchor:
            anchors.append(anchor)
    if "decision_execution" in required:
        anchor = has_decision_anchor(task, check_names)
        if anchor:
            anchors.append(anchor)
    if "spreadsheet_execution" in required:
        anchor = has_spreadsheet_anchor(task, check_names)
        if anchor:
            anchors.append(anchor)
    if "schema_or_check_terms" in required or not required:
        anchor = term_anchor(item, task, artifacts, check_names)
        if anchor:
            anchors.append(anchor)
    kinds = {anchor["kind"] for anchor in anchors}
    missing = []
    for kind in required:
        if kind == "structure":
            ok = bool(kinds & {"structure_sections", "structure_table"})
        else:
            ok = kind in kinds
        if not ok:
            missing.append(kind)
    anchored = bool(anchors) and not missing
    return {
        "rubric_item": item,
        "required_anchor_kinds": required,
        "anchor_kinds": sorted(kinds),
        "anchored": anchored,
        "missing_anchor_kinds": missing,
        "anchors": anchors,
    }


def case_card(domain: str, rec: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
    selected_name, selected_rec = selected_lane(rec)
    check_names = validation_check_names(selected_rec)
    artifacts = task_artifacts(task, rec, selected_rec)
    rubric = rec.get("rubric") or task.get("rubric") or []
    item_anchors = [
        audit_item_anchor(item, task, artifacts, check_names)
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
        "anchored_rubric_items": sum(item["anchored"] for item in item_anchors),
        "unanchored_items": [item for item in item_anchors if not item["anchored"]],
        "item_anchors": item_anchors,
    }


def audit_rubric_anchors(
    matrix: dict[str, Any],
    *,
    min_non_tool_cases: int = 24,
    min_non_tool_families: int = 6,
    min_rubric_items: int = 120,
) -> dict[str, Any]:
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
            "anchored_rubric_items": sum(case["anchored_rubric_items"] for case in run_cases),
            "unanchored_items": sum(len(case["unanchored_items"]) for case in run_cases),
        })

    unanchored_cases = [case for case in cases if case["unanchored_items"]]
    selected_failures = [case for case in cases if not case["selected_passed"]]
    families = sorted({case["family"] for case in cases})
    rubric_items = sum(case["rubric_items"] for case in cases)
    anchored_items = sum(case["anchored_rubric_items"] for case in cases)
    anchor_counts = Counter(
        kind
        for case in cases
        for item in case["item_anchors"]
        for kind in item["anchor_kinds"]
    )
    required_counts = Counter(
        kind
        for case in cases
        for item in case["item_anchors"]
        for kind in item["required_anchor_kinds"]
    )
    summary = {
        "matrix_runs": matrix.get("aggregate", {}).get("n_runs"),
        "matrix_cases": matrix.get("aggregate", {}).get("n_cases"),
        "non_tool_runs": len(run_cards),
        "non_tool_cases": len(cases),
        "tool_contract_runs_skipped": len(skipped_tool_runs),
        "tool_contract_cases_skipped": sum(run["cases"] for run in skipped_tool_runs),
        "families": families,
        "rubric_items": rubric_items,
        "anchored_rubric_items": anchored_items,
        "unanchored_rubric_items": rubric_items - anchored_items,
        "selected_passed": len(cases) - len(selected_failures),
        "anchor_counts": dict(sorted(anchor_counts.items())),
        "required_anchor_counts": dict(sorted(required_counts.items())),
    }
    required_kinds = {
        "artifact_type",
        "structure",
        "source_label",
        "safety_forbidden",
        "sql_execution",
        "decision_execution",
        "spreadsheet_execution",
        "schema_or_check_terms",
    }
    missing_required_kind_counts = {
        kind: {
            "required": required_counts.get(kind, 0),
            "available": (
                anchor_counts.get(kind, 0)
                if kind != "structure"
                else anchor_counts.get("structure_sections", 0) + anchor_counts.get("structure_table", 0)
            ),
        }
        for kind in sorted(required_kinds)
        if required_counts.get(kind, 0) == 0
    }
    checks = [
        check(
            "rubric_anchor_non_tool_breadth",
            summary["non_tool_cases"] >= min_non_tool_cases and len(families) >= min_non_tool_families,
            {
                "non_tool_cases": summary["non_tool_cases"],
                "min_non_tool_cases": min_non_tool_cases,
                "families": families,
                "min_non_tool_families": min_non_tool_families,
            },
        ),
        check(
            "selected_outputs_clean_for_anchor_audit",
            not selected_failures and bool(cases),
            {
                "selected_passed": summary["selected_passed"],
                "non_tool_cases": summary["non_tool_cases"],
                "failures": selected_failures[:5],
            },
        ),
        check(
            "rubric_anchor_depth_present",
            rubric_items >= min_rubric_items and all(case["rubric_items"] > 0 for case in cases),
            {
                "rubric_items": rubric_items,
                "min_rubric_items": min_rubric_items,
                "cases_without_rubric": [case for case in cases if case["rubric_items"] == 0][:5],
            },
        ),
        check(
            "all_rubric_items_have_item_specific_anchor",
            not unanchored_cases and rubric_items > 0,
            {
                "rubric_items": rubric_items,
                "anchored_rubric_items": anchored_items,
                "unanchored_cases": [
                    {
                        "domain": case["domain"],
                        "task_id": case["task_id"],
                        "unanchored_items": case["unanchored_items"],
                    }
                    for case in unanchored_cases[:8]
                ],
            },
            "This checks machine-readable anchors for rubric promises; it still does not judge qualitative usefulness.",
        ),
        check(
            "required_anchor_kinds_present",
            not missing_required_kind_counts,
            {
                "required_anchor_counts": summary["required_anchor_counts"],
                "anchor_counts": summary["anchor_counts"],
                "missing_required_kind_counts": missing_required_kind_counts,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "rubric_item_anchors_verified" if passed else "rubric_item_anchors_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "cases": cases,
        "skipped_tool_runs": skipped_tool_runs,
        "caveat": (
            "This audit verifies item-specific machine anchors for rubric items. "
            "It is stricter than category traceability, but qualitative quality still requires blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Rubric Item Anchor Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Non-tool cases: `{summary['non_tool_cases']}`",
        f"- Rubric items: `{summary['rubric_items']}`",
        f"- Anchored rubric items: `{summary['anchored_rubric_items']}`",
        f"- Unanchored rubric items: `{summary['unanchored_rubric_items']}`",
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

    lines.extend(["", "## Anchor Counts", ""])
    lines.append("| anchor kind | count |")
    lines.append("|---|---:|")
    for kind, count in summary["anchor_counts"].items():
        lines.append(f"| `{kind}` | `{count}` |")

    lines.extend(["", "## Runs", ""])
    for run in payload["runs"]:
        lines.append(
            f"- `{run['domain']}`: `{run['anchored_rubric_items']}/{run['rubric_items']}` rubric items anchored"
        )

    unanchored = [
        (case["domain"], case["task_id"], item)
        for case in payload["cases"]
        for item in case["unanchored_items"]
    ]
    if unanchored:
        lines.extend(["", "## Unanchored Items", ""])
        for domain, task_id, item in unanchored[:40]:
            lines.append(
                f"- `{domain}` / `{task_id}`: {item['rubric_item']} missing `{item['missing_anchor_kinds']}`"
            )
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
    payload = audit_rubric_anchors(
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
