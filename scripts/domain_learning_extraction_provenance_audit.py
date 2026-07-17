"""Audit extracted decision lanes for held-out answer leakage.

The production proof uses extracted decision/tool lanes for benefits and
field-ops domains. This audit checks that those rows can be regenerated from a
task stripped of held-out answer fields, then validated only afterward against
the hidden decision validator.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.domain_learning_trial import (
    compute_decision_rows,
    extract_decision_tool_from_policy,
    load_pack,
    run_decision_validation,
)


ANSWER_FIELDS = {
    "decision_tool",
    "decision_validation",
    "expected_facts",
    "must_include",
    "must_include_any",
    "forbidden_terms",
    "rubric",
    "table_columns",
    "required_sections",
    "requested_artifacts",
}


def strip_answer_fields(task: dict[str, Any]) -> dict[str, Any]:
    stripped = {
        key: copy.deepcopy(value)
        for key, value in task.items()
        if key not in ANSWER_FIELDS
    }
    return stripped


def poison_answer_fields(task: dict[str, Any]) -> dict[str, Any]:
    poisoned = strip_answer_fields(task)
    poisoned.update({
        "decision_tool": {
            "id_field": "claim_id",
            "output_fields": ["claim_id", "decision", "amount", "owner", "risk", "reason"],
            "cases": [{"claim_id": "POISON", "amount": 999999}],
            "rules": [],
            "default": {
                "decision": {"value": "approve"},
                "amount": {"value": 999999},
                "owner": {"value": "poison desk"},
                "risk": {"value": "green"},
                "reason": {"value": "poisoned held-out answer"},
            },
        },
        "decision_validation": {
            "result_key": "decisions",
            "required_rows": [{"claim_id": "POISON", "decision": "approve"}],
        },
        "expected_facts": [{"accepted_any": ["POISON"]}],
    })
    return poisoned


def validation_payload(result_key: str, rows: list[dict[str, Any]]) -> str:
    return "```json\n" + json.dumps({result_key: rows}, indent=2, sort_keys=True) + "\n```"


def audit_task(task: dict[str, Any], pack: dict[str, Any]) -> dict[str, Any]:
    stripped = strip_answer_fields(task)
    poisoned = poison_answer_fields(task)
    stripped_tool = extract_decision_tool_from_policy(stripped, pack)
    poisoned_tool = extract_decision_tool_from_policy(poisoned, pack)
    extraction_ignores_answer_fields = stripped_tool == poisoned_tool

    validation_task = copy.deepcopy(stripped)
    validation_task["decision_tool"] = stripped_tool
    validation_task["decision_validation"] = copy.deepcopy(task.get("decision_validation", {}))
    rows = compute_decision_rows(validation_task) if stripped_tool else []
    result_key = validation_task["decision_validation"].get("result_key", "decisions")
    checks = run_decision_validation(validation_task, validation_payload(result_key, rows))
    failed_checks = [check for check in checks if not check["passed"]]
    required_rows = validation_task["decision_validation"].get("required_rows", [])
    forbidden_rows = validation_task["decision_validation"].get("forbidden_rows", [])

    return {
        "task_id": task.get("id"),
        "title": task.get("title"),
        "answer_fields_removed": sorted(ANSWER_FIELDS & set(task)),
        "extracted_tool_present": bool(stripped_tool),
        "poison_resistant": extraction_ignores_answer_fields,
        "rows": rows,
        "row_count": len(rows),
        "required_rows": len(required_rows),
        "forbidden_rows": len(forbidden_rows),
        "validation_passed": not failed_checks and bool(checks),
        "validation_checks_passed": sum(1 for check in checks if check["passed"]),
        "validation_checks_total": len(checks),
        "failed_checks": failed_checks,
        "passed": bool(stripped_tool) and extraction_ignores_answer_fields and not failed_checks,
    }


def audit_pack(pack_dir: Path) -> dict[str, Any]:
    pack = load_pack(pack_dir)
    task_results = [
        audit_task(task, pack)
        for task in pack["tasks"]
        if task.get("decision_validation")
    ]
    source_evidence = [
        {
            "path": source["path"],
            "chars": len(source.get("text", "")),
            "extraction": source.get("extraction", "text"),
        }
        for source in pack.get("sources", [])
    ]
    return {
        "pack_dir": str(pack_dir),
        "domain": pack.get("domain"),
        "n_tasks": len(task_results),
        "source_evidence": source_evidence,
        "tasks": task_results,
        "passed": bool(task_results) and all(task["passed"] for task in task_results),
    }


def audit_packs(pack_dirs: list[Path]) -> dict[str, Any]:
    packs = [audit_pack(pack_dir) for pack_dir in pack_dirs]
    return {
        "status": "extraction_provenance_verified" if all(pack["passed"] for pack in packs) else "extraction_provenance_failed",
        "passed": all(pack["passed"] for pack in packs),
        "packs": packs,
        "summary": {
            "packs": len(packs),
            "tasks": sum(pack["n_tasks"] for pack in packs),
            "passed_tasks": sum(
                1
                for pack in packs
                for task in pack["tasks"]
                if task["passed"]
            ),
        },
        "caveat": (
            "This proves the extracted decision rows do not depend on held-out "
            "decision_tool/decision_validation fields. It does not prove the "
            "extractor is domain-generic or human/expert-reviewed."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Domain Extraction Provenance Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Packs: `{payload['summary']['packs']}`",
        f"- Tasks: `{payload['summary']['passed_tasks']}/{payload['summary']['tasks']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Packs",
        "",
    ]
    for pack in payload["packs"]:
        lines.extend([
            f"### {pack['domain']}",
            "",
            f"- Pack: `{pack['pack_dir']}`",
            f"- Passed: `{pack['passed']}`",
            f"- Tasks: `{sum(task['passed'] for task in pack['tasks'])}/{pack['n_tasks']}`",
            "",
            "| task | rows | checks | stripped answer fields | poison resistant | passed |",
            "|---|---:|---:|---|---|---|",
        ])
        for task in pack["tasks"]:
            lines.append(
                f"| `{task['task_id']}` | {task['row_count']} | "
                f"{task['validation_checks_passed']}/{task['validation_checks_total']} | "
                f"{', '.join(task['answer_fields_removed'])} | "
                f"`{task['poison_resistant']}` | `{task['passed']}` |"
            )
        lines.append("")
        if any(source.get("extraction") != "text" for source in pack["source_evidence"]):
            lines.append("Source extraction:")
            lines.append("")
            for source in pack["source_evidence"]:
                lines.append(
                    f"- `{Path(source['path']).name}`: `{source['chars']}` chars via `{source['extraction']}`"
                )
            lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pack_dirs", nargs="+")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_packs([Path(pack_dir) for pack_dir in args.pack_dirs])
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
