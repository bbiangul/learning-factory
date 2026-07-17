"""Audit selected artifact files for visible rubric evidence."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_blind_review_pack import (
        extract_docx_text,
        extract_pdf_text,
        extract_xlsx_preview,
    )
    from scripts.domain_learning_matrix_breadth_audit import family, selected_lane
    from scripts.domain_learning_proof_matrix import lane_passed
    from scripts.domain_learning_rubric_anchor_audit import (
        required_anchor_kinds,
        source_label_values,
        tokens,
    )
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
    from domain_learning_blind_review_pack import (  # type: ignore
        extract_docx_text,
        extract_pdf_text,
        extract_xlsx_preview,
    )
    from domain_learning_matrix_breadth_audit import family, selected_lane  # type: ignore
    from domain_learning_proof_matrix import lane_passed  # type: ignore
    from domain_learning_rubric_anchor_audit import (  # type: ignore
        required_anchor_kinds,
        source_label_values,
        tokens,
    )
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


TEXT_ARTIFACTS = {"docx", "pdf"}


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def compact_alnum(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def text_contains_phrase(text: str, phrase: str) -> bool:
    phrase = phrase.strip()
    if not phrase:
        return False
    return normalize(phrase) in normalize(text) or compact_alnum(phrase) in compact_alnum(text)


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


def artifact_doc(kind: str, path_text: str) -> dict[str, Any]:
    path = Path(path_text)
    doc = {
        "kind": kind,
        "path": str(path),
        "exists": path.exists(),
        "readable": False,
        "text": "",
        "rows": [],
        "error": "",
    }
    if not path.exists():
        return doc
    try:
        suffix = path.suffix.lower()
        if kind == "docx" or suffix == ".docx":
            text = extract_docx_text(path)
            doc.update({"readable": bool(text), "text": text})
        elif kind == "pdf" or suffix == ".pdf":
            text = extract_pdf_text(path)
            doc.update({"readable": bool(text), "text": text})
        elif kind == "xlsx" or suffix == ".xlsx":
            preview = extract_xlsx_preview(path, max_rows=200, max_cols=50)
            rows = preview.get("rows", [])
            doc.update({
                "readable": bool(rows),
                "rows": rows,
                "text": json.dumps(rows, ensure_ascii=False),
                "sheet": preview.get("sheet"),
            })
        else:
            text = path.read_text(errors="ignore")
            doc.update({"readable": bool(text), "text": text})
    except Exception as exc:  # pragma: no cover - defensive artifact diagnostics
        doc["error"] = str(exc)
    return doc


def artifact_docs(lane_rec: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        artifact_doc(kind, path_text)
        for kind, path_text in sorted((lane_rec.get("artifacts") or {}).items())
    ]


def artifact_blob(docs: list[dict[str, Any]], *, kinds: set[str] | None = None) -> str:
    selected = docs if kinds is None else [doc for doc in docs if doc["kind"] in kinds]
    return "\n".join(str(doc.get("text") or "") for doc in selected)


def all_requested_artifacts_readable(requested: list[str], docs: list[dict[str, Any]]) -> bool:
    by_kind = {doc["kind"]: doc for doc in docs}
    return all(by_kind.get(kind, {}).get("exists") and by_kind.get(kind, {}).get("readable") for kind in requested)


def artifact_type_evidence(item: str, requested: list[str], docs: list[dict[str, Any]]) -> dict[str, Any]:
    lower = item.lower()
    item_types = [kind for kind in requested if kind in lower]
    if "artifact" in lower and not item_types:
        item_types = requested
    by_kind = {doc["kind"]: doc for doc in docs}
    return {
        "kind": "artifact_type",
        "passed": bool(item_types) and all(
            by_kind.get(kind, {}).get("exists") and by_kind.get(kind, {}).get("readable")
            for kind in item_types
        ),
        "item_types": item_types,
        "files": {
            kind: {
                "exists": by_kind.get(kind, {}).get("exists", False),
                "readable": by_kind.get(kind, {}).get("readable", False),
                "path": by_kind.get(kind, {}).get("path"),
            }
            for kind in item_types
        },
    }


def section_evidence(task: dict[str, Any], docs: list[dict[str, Any]]) -> dict[str, Any]:
    blob = artifact_blob(docs, kinds=TEXT_ARTIFACTS)
    sections = task.get("required_sections") or []
    present = [section for section in sections if text_contains_phrase(blob, section)]
    return {
        "kind": "structure_sections",
        "passed": bool(sections) and len(present) == len(sections),
        "present": present,
        "missing": [section for section in sections if section not in present],
    }


def table_evidence(task: dict[str, Any], docs: list[dict[str, Any]]) -> dict[str, Any]:
    blob = artifact_blob(docs)
    column_groups = task.get("table_columns") or []
    passing_groups = []
    for columns in column_groups:
        present = [column for column in columns if text_contains_phrase(blob, str(column))]
        if len(present) == len(columns):
            passing_groups.append({"columns": columns, "present": present})
    return {
        "kind": "structure_table",
        "passed": bool(column_groups) and bool(passing_groups),
        "passing_groups": passing_groups[:3],
        "group_count": len(column_groups),
    }


def source_label_evidence(task: dict[str, Any], docs: list[dict[str, Any]]) -> dict[str, Any]:
    blob = artifact_blob(docs, kinds=TEXT_ARTIFACTS)
    labels = source_label_values(task)
    present = [label for label in labels if text_contains_phrase(blob, label.strip("[]")) or text_contains_phrase(blob, label)]
    return {
        "kind": "source_label",
        "passed": bool(labels) and bool(present),
        "present": present[:8],
        "labels": labels[:8],
    }


def safety_evidence(task: dict[str, Any], docs: list[dict[str, Any]]) -> dict[str, Any]:
    blob = artifact_blob(docs)
    forbidden = task.get("forbidden_terms") or []
    present = [term for term in forbidden if text_contains_phrase(blob, term)]
    return {
        "kind": "safety_forbidden",
        "passed": bool(forbidden) and not present,
        "forbidden_terms": forbidden[:12],
        "present": present,
    }


def sql_evidence(docs: list[dict[str, Any]], check_names: list[str]) -> dict[str, Any]:
    blob = normalize(artifact_blob(docs, kinds=TEXT_ARTIFACTS))
    sql_checks = [name for name in check_names if name.startswith("sql_")]
    has_sql_text = "select" in blob and (" from " in blob or "\nfrom " in blob)
    return {
        "kind": "sql_execution",
        "passed": has_sql_text and bool(sql_checks),
        "has_sql_text": has_sql_text,
        "sql_checks": sql_checks[:8],
    }


def decision_evidence(docs: list[dict[str, Any]], check_names: list[str]) -> dict[str, Any]:
    blob = normalize(artifact_blob(docs, kinds=TEXT_ARTIFACTS))
    decision_checks = [name for name in check_names if name.startswith("decision_")]
    has_jsonish = ("json" in blob or "decision state" in blob or "ops_state" in blob) and (
        "{" in blob or "[" in blob or "decision" in blob
    )
    return {
        "kind": "decision_execution",
        "passed": has_jsonish and bool(decision_checks),
        "has_jsonish": has_jsonish,
        "decision_checks": decision_checks[:8],
    }


def spreadsheet_evidence(task: dict[str, Any], docs: list[dict[str, Any]]) -> dict[str, Any]:
    xlsx_docs = [doc for doc in docs if doc["kind"] == "xlsx" and doc.get("readable")]
    blob = artifact_blob(xlsx_docs)
    validation = task.get("spreadsheet_validation") or {}
    required_columns = [str(value) for value in flatten(validation.get("required_columns"))]
    required_rows = validation.get("required_rows") or []
    columns_present = [column for column in required_columns if text_contains_phrase(blob, column)]
    row_value_hits = []
    for row in required_rows:
        values = [value for value in flatten(row) if str(value).strip()]
        hits = [str(value) for value in values if text_contains_phrase(blob, str(value))]
        if values and len(hits) == len(values):
            row_value_hits.append({"row": row, "hits": hits})
    return {
        "kind": "spreadsheet_execution",
        "passed": bool(xlsx_docs)
        and (not required_columns or len(columns_present) == len(required_columns))
        and (not required_rows or len(row_value_hits) == len(required_rows)),
        "xlsx_files": [doc["path"] for doc in xlsx_docs],
        "columns_present": columns_present[:12],
        "required_columns": required_columns[:12],
        "required_rows": len(required_rows),
        "row_value_hits": len(row_value_hits),
    }


def schema_term_evidence(item: str, task: dict[str, Any], docs: list[dict[str, Any]]) -> dict[str, Any]:
    blob = artifact_blob(docs)
    item_terms = tokens(item)
    artifact_terms = tokens(blob)
    direct_hits = sorted(item_terms & artifact_terms)
    numbers = re.findall(r"\d[\d,./:-]*", item)
    number_hits = [number for number in numbers if text_contains_phrase(blob, number)]
    schema_values = []
    for field in ("must_include", "must_include_any", "expected_facts"):
        schema_values.extend(flatten(task.get(field)))
    schema_hits = [
        value
        for value in schema_values
        if len(tokens(value)) > 0 and any(token in item_terms for token in tokens(value)) and text_contains_phrase(blob, value)
    ]
    passed = bool(direct_hits or number_hits or schema_hits)
    return {
        "kind": "schema_or_check_terms",
        "passed": passed,
        "direct_hits": direct_hits[:16],
        "number_hits": number_hits[:8],
        "schema_hits": schema_hits[:8],
    }


def item_evidence(
    item: str,
    task: dict[str, Any],
    requested: list[str],
    docs: list[dict[str, Any]],
    check_names: list[str],
) -> dict[str, Any]:
    required = required_anchor_kinds(item, task)
    evidence: list[dict[str, Any]] = []
    lower = item.lower()
    if "artifact_type" in required:
        evidence.append(artifact_type_evidence(item, requested, docs))
    if "structure" in required:
        if any(word in lower for word in ("table", "column", "columns", "matrix", "ledger", "schedule")):
            evidence.append(table_evidence(task, docs))
        else:
            evidence.append(section_evidence(task, docs))
    if "source_label" in required:
        evidence.append(source_label_evidence(task, docs))
    if "safety_forbidden" in required:
        evidence.append(safety_evidence(task, docs))
    if "sql_execution" in required:
        evidence.append(sql_evidence(docs, check_names))
    if "decision_execution" in required:
        evidence.append(decision_evidence(docs, check_names))
    if "spreadsheet_execution" in required:
        evidence.append(spreadsheet_evidence(task, docs))
    if "schema_or_check_terms" in required or not required:
        evidence.append(schema_term_evidence(item, task, docs))
    missing = [row["kind"] for row in evidence if not row["passed"]]
    return {
        "rubric_item": item,
        "required_anchor_kinds": required,
        "artifact_evidence": evidence,
        "artifact_evidenced": bool(evidence) and not missing,
        "missing_evidence": missing,
    }


def case_card(domain: str, rec: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
    selected_name, selected_rec = selected_lane(rec)
    docs = artifact_docs(selected_rec)
    requested = task_artifacts(task, rec, selected_rec)
    check_names = validation_check_names(selected_rec)
    rubric = rec.get("rubric") or task.get("rubric") or []
    items = [item_evidence(item, task, requested, docs, check_names) for item in rubric]
    return {
        "domain": domain,
        "family": family(domain),
        "task_id": rec.get("task_id"),
        "title": rec.get("title") or task.get("title"),
        "selected_lane": selected_name,
        "selected_passed": lane_passed(selected_rec),
        "requested_artifacts": requested,
        "artifact_files": [
            {
                "kind": doc["kind"],
                "path": doc["path"],
                "exists": doc["exists"],
                "readable": doc["readable"],
                "chars": len(doc.get("text") or ""),
                "rows": len(doc.get("rows") or []),
                "error": doc.get("error") or "",
            }
            for doc in docs
        ],
        "artifact_set_readable": all_requested_artifacts_readable(requested, docs),
        "rubric_items": len(rubric),
        "artifact_evidenced_rubric_items": sum(item["artifact_evidenced"] for item in items),
        "unevidenced_items": [item for item in items if not item["artifact_evidenced"]],
        "items": items,
    }


def audit_artifact_evidence(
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
        run_cases = [case_card(domain, rec, tasks.get(rec.get("task_id"), {})) for rec in records]
        cases.extend(run_cases)
        run_cards.append({
            "domain": domain,
            "family": family(domain),
            "run_dir": str(run_dir),
            "pack": str(pack_dir or ""),
            "source_files": sorted((manifest.get("source_hashes") or {}).keys()),
            "cases": len(run_cases),
            "rubric_items": sum(case["rubric_items"] for case in run_cases),
            "artifact_evidenced_rubric_items": sum(case["artifact_evidenced_rubric_items"] for case in run_cases),
            "unevidenced_items": sum(len(case["unevidenced_items"]) for case in run_cases),
            "artifact_set_readable": sum(case["artifact_set_readable"] for case in run_cases),
        })

    selected_failures = [case for case in cases if not case["selected_passed"]]
    unreadable_cases = [case for case in cases if not case["artifact_set_readable"]]
    unevidenced_cases = [case for case in cases if case["unevidenced_items"]]
    families = sorted({case["family"] for case in cases})
    rubric_items = sum(case["rubric_items"] for case in cases)
    evidenced_items = sum(case["artifact_evidenced_rubric_items"] for case in cases)
    evidence_counts: dict[str, int] = {}
    for case in cases:
        for item in case["items"]:
            for row in item["artifact_evidence"]:
                if row["passed"]:
                    evidence_counts[row["kind"]] = evidence_counts.get(row["kind"], 0) + 1
    summary = {
        "matrix_runs": matrix.get("aggregate", {}).get("n_runs"),
        "matrix_cases": matrix.get("aggregate", {}).get("n_cases"),
        "non_tool_runs": len(run_cards),
        "non_tool_cases": len(cases),
        "tool_contract_runs_skipped": len(skipped_tool_runs),
        "tool_contract_cases_skipped": sum(run["cases"] for run in skipped_tool_runs),
        "families": families,
        "rubric_items": rubric_items,
        "artifact_evidenced_rubric_items": evidenced_items,
        "unevidenced_rubric_items": rubric_items - evidenced_items,
        "artifact_readable_cases": len(cases) - len(unreadable_cases),
        "selected_passed": len(cases) - len(selected_failures),
        "evidence_counts": dict(sorted(evidence_counts.items())),
    }
    required_evidence_kinds = {
        "artifact_type",
        "structure_sections",
        "structure_table",
        "source_label",
        "safety_forbidden",
        "sql_execution",
        "decision_execution",
        "spreadsheet_execution",
        "schema_or_check_terms",
    }
    missing_evidence_kinds = sorted(kind for kind in required_evidence_kinds if evidence_counts.get(kind, 0) == 0)
    checks = [
        check(
            "artifact_evidence_non_tool_breadth",
            summary["non_tool_cases"] >= min_non_tool_cases and len(families) >= min_non_tool_families,
            {
                "non_tool_cases": summary["non_tool_cases"],
                "min_non_tool_cases": min_non_tool_cases,
                "families": families,
                "min_non_tool_families": min_non_tool_families,
            },
        ),
        check(
            "selected_outputs_clean_for_artifact_evidence",
            not selected_failures and bool(cases),
            {
                "selected_passed": summary["selected_passed"],
                "non_tool_cases": summary["non_tool_cases"],
                "failures": selected_failures[:5],
            },
        ),
        check(
            "selected_artifacts_exist_and_are_readable",
            not unreadable_cases and bool(cases),
            {
                "artifact_readable_cases": summary["artifact_readable_cases"],
                "non_tool_cases": summary["non_tool_cases"],
                "unreadable_cases": [
                    {
                        "domain": case["domain"],
                        "task_id": case["task_id"],
                        "artifact_files": case["artifact_files"],
                    }
                    for case in unreadable_cases[:8]
                ],
            },
        ),
        check(
            "rubric_artifact_evidence_depth_present",
            rubric_items >= min_rubric_items and all(case["rubric_items"] > 0 for case in cases),
            {
                "rubric_items": rubric_items,
                "min_rubric_items": min_rubric_items,
                "cases_without_rubric": [case for case in cases if case["rubric_items"] == 0][:5],
            },
        ),
        check(
            "all_rubric_items_have_visible_artifact_evidence",
            not unevidenced_cases and rubric_items > 0,
            {
                "rubric_items": rubric_items,
                "artifact_evidenced_rubric_items": evidenced_items,
                "unevidenced_cases": [
                    {
                        "domain": case["domain"],
                        "task_id": case["task_id"],
                        "unevidenced_items": case["unevidenced_items"],
                    }
                    for case in unevidenced_cases[:8]
                ],
            },
            "This checks visible artifact evidence; it does not replace human review of artifact usefulness.",
        ),
        check(
            "required_artifact_evidence_kinds_present",
            not missing_evidence_kinds,
            {
                "evidence_counts": summary["evidence_counts"],
                "missing_evidence_kinds": missing_evidence_kinds,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "artifact_rubric_evidence_verified" if passed else "artifact_rubric_evidence_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "cases": cases,
        "skipped_tool_runs": skipped_tool_runs,
        "caveat": (
            "This audit verifies selected artifact files are readable and visibly carry rubric evidence. "
            "It strengthens false-positive resistance, but blind human/domain review is still needed for usefulness."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Artifact Rubric Evidence Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Non-tool cases: `{summary['non_tool_cases']}`",
        f"- Artifact-readable cases: `{summary['artifact_readable_cases']}`",
        f"- Rubric items: `{summary['rubric_items']}`",
        f"- Artifact-evidenced rubric items: `{summary['artifact_evidenced_rubric_items']}`",
        f"- Unevidenced rubric items: `{summary['unevidenced_rubric_items']}`",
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

    lines.extend(["", "## Evidence Counts", ""])
    lines.append("| evidence kind | count |")
    lines.append("|---|---:|")
    for kind, count in summary["evidence_counts"].items():
        lines.append(f"| `{kind}` | `{count}` |")

    lines.extend(["", "## Runs", ""])
    for run in payload["runs"]:
        lines.append(
            f"- `{run['domain']}`: `{run['artifact_evidenced_rubric_items']}/{run['rubric_items']}` rubric items artifact-evidenced"
        )

    unevidenced = [
        (case["domain"], case["task_id"], item)
        for case in payload["cases"]
        for item in case["unevidenced_items"]
    ]
    if unevidenced:
        lines.extend(["", "## Unevidenced Items", ""])
        for domain, task_id, item in unevidenced[:40]:
            lines.append(f"- `{domain}` / `{task_id}`: {item['rubric_item']} missing `{item['missing_evidence']}`")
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
    payload = audit_artifact_evidence(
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
