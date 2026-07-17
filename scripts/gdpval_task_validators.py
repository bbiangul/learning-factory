"""Task-specific validators for GDPval runs.

These checks complement artifact validation and LLM judging. They target cases
where a judge can over-credit shape while missing machine-checkable defects.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any


DEFAULT_LANES = [
    "base",
    "tools_only",
    "skill_only",
    "adapter_only",
    "adapter_tools",
    "retrieval_only",
    "adapter_retrieval",
    "full",
    "full_with_adapter",
]


def _rubric_text(rubric: list[dict[str, Any]] | None) -> str:
    return "\n".join(str(item.get("criterion", "")) for item in rubric or [])


def needs_overpassql_validation(prompt: str, rubric: list[dict[str, Any]] | None) -> bool:
    haystack = f"{prompt}\n{_rubric_text(rubric)}".lower()
    return "overpassql" in haystack or "openstreetmap" in haystack or "open street map" in haystack


def extract_overpassql(text: str) -> str:
    fenced = re.findall(r"```(?:overpassql|ql|overpass|)[ \t]*\n(.*?)```", text, flags=re.I | re.S)
    if fenced:
        return max(fenced, key=len).strip()
    start = re.search(r"\[(?:out|timeout):", text, flags=re.I)
    if start:
        return text[start.start():].strip()
    return text.strip()


def _timeout_values(query: str) -> list[int]:
    return [int(m.group(1)) for m in re.finditer(r"\[timeout:(\d+)\]", query, flags=re.I)]


def _has_balanced_brackets(query: str) -> bool:
    pairs = {"(": ")", "[": "]", "{": "}"}
    closers = {v: k for k, v in pairs.items()}
    stack: list[str] = []
    for ch in query:
        if ch in pairs:
            stack.append(ch)
        elif ch in closers:
            if not stack or stack[-1] != closers[ch]:
                return False
            stack.pop()
    return not stack


def validate_overpassql(text: str) -> dict[str, Any]:
    query = extract_overpassql(text)
    lower = query.lower()
    issues: list[str] = []

    if not re.search(r"\[out:json\]", query, flags=re.I):
        issues.append("missing_valid_out_json_header")
    timeouts = _timeout_values(query)
    if not timeouts:
        issues.append("missing_timeout")
    elif max(timeouts) < 120:
        issues.append("timeout_below_120")

    has_network_ref = (
        re.search(r'\["network"\s*=\s*"US:I"\]', query, flags=re.I)
        and re.search(r'\["ref"\s*=\s*"40"\]', query, flags=re.I)
    )
    has_interstate_ref = re.search(r'\["(ref|name)"\s*[=~]\s*"I-40"\]', query, flags=re.I)
    if not (has_network_ref or has_interstate_ref):
        issues.append("missing_i40_safe_selector")
    if not re.search(r"\brelation\s*\[", query, flags=re.I):
        issues.append("missing_relation_selector")
    if not re.search(r"\bway\s*(?:\(|\[)", query, flags=re.I):
        issues.append("missing_way_selector")
    if not re.search(r"(?:[>;]\s*;|node\s*\(|node\s*\[)", query, flags=re.I):
        issues.append("missing_node_expansion_or_node_selector")
    if not re.search(r"\bout\s+(?:body|geom|skel|meta|tags|center)", lower):
        issues.append("missing_output_statement")

    corruption_patterns = {
        "malformed_out_header": r"\[out:json[};]",
        "placeholder_marker": r"###|%\(#|{{_,|{{bbox:",
        "corrupted_i40": r"I-4['-]0|I-['#]+40|I-4\\'",
        "corrupted_selector": r"\[\[|~~:|:\._|->\|",
    }
    for issue, pattern in corruption_patterns.items():
        if re.search(pattern, query, flags=re.I):
            issues.append(issue)

    if not _has_balanced_brackets(query):
        issues.append("unbalanced_brackets")

    return {
        "validator": "overpassql_static_v1",
        "passed": not issues,
        "issues": sorted(set(issues)),
        "query_chars": len(query),
    }


def validate_record_lanes(record: dict[str, Any], lanes: list[str]) -> dict[str, Any]:
    validators: dict[str, Any] = {}
    if needs_overpassql_validation(record.get("prompt", ""), record.get("rubric")):
        lane_results = {}
        for lane in lanes:
            lane_rec = record.get("lanes", {}).get(lane)
            if not lane_rec:
                continue
            lane_results[lane] = validate_overpassql(lane_rec.get("deliverable", ""))
        validators["overpassql"] = lane_results
    return validators


def validate_records(records: list[dict[str, Any]], lanes: list[str]) -> list[dict[str, Any]]:
    rows = []
    for record in records:
        validators = validate_record_lanes(record, lanes)
        if not validators:
            continue
        rows.append({
            "occupation": record.get("occupation"),
            "held_out_task_id": record.get("held_out_task_id"),
            "validators": validators,
        })
    return rows


def write_summary(rows: list[dict[str, Any]], out_dir: Path, records_path: Path) -> None:
    out_json = out_dir / "task_validation_summary.json"
    out_json.write_text(json.dumps({
        "records": str(records_path),
        "validated_tasks": len(rows),
        "rows": rows,
    }, indent=2))

    lines = [
        "# GDPval Task-Specific Validation",
        "",
        f"Records: `{records_path}`",
        f"Validated tasks: `{len(rows)}`",
        "",
    ]
    if not rows:
        lines.append("No task-specific validators applied.")
    for row in rows:
        lines.extend([
            f"## {row['occupation']} `{row['held_out_task_id']}`",
            "",
        ])
        for name, lane_results in row["validators"].items():
            lines.extend([
                f"Validator: `{name}`",
                "",
                "| lane | passed | issues |",
                "|---|---:|---|",
            ])
            for lane, result in lane_results.items():
                issues = ", ".join(result["issues"]) if result["issues"] else "-"
                lines.append(f"| `{lane}` | {str(result['passed']).lower()} | {issues} |")
            lines.append("")
    (out_dir / "task_validation_summary.md").write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("records", help="GDPval records.jsonl")
    ap.add_argument("--lanes", nargs="*", default=DEFAULT_LANES)
    args = ap.parse_args()

    records_path = Path(args.records)
    records = [json.loads(line) for line in records_path.read_text().splitlines() if line.strip()]
    rows = validate_records(records, args.lanes)
    write_summary(rows, records_path.parent, records_path)
    print(f"wrote {records_path.parent / 'task_validation_summary.md'}")


if __name__ == "__main__":
    main()
