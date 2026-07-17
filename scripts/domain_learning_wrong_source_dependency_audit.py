"""Audit whether extracted decision routes depend on the correct source pack."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_extraction_provenance_audit import (
        strip_answer_fields,
        validation_payload,
    )
    from scripts.domain_learning_trial import (
        compute_decision_rows,
        extract_decision_tool_from_policy,
        load_pack,
        run_decision_validation,
    )
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_extraction_provenance_audit import (  # type: ignore
        strip_answer_fields,
        validation_payload,
    )
    from domain_learning_trial import (  # type: ignore
        compute_decision_rows,
        extract_decision_tool_from_policy,
        load_pack,
        run_decision_validation,
    )


DEFAULT_PACKS = [
    "docs/domain_packs/member_benefits_v4_noisy_manual",
    "docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources",
]
DEFAULT_OUT = "docs/runs/v55_wrong_source_dependency_audit_20260630.json"


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def _empty_source_pack(pack: dict[str, Any]) -> dict[str, Any]:
    empty = copy.deepcopy(pack)
    empty["sources"] = []
    empty["pack_dir"] = f"{pack.get('pack_dir', pack.get('domain', 'pack'))}::empty_sources"
    return empty


def _evaluate_task_with_source(
    task: dict[str, Any],
    source_pack: dict[str, Any],
    *,
    control: str,
) -> dict[str, Any]:
    stripped = strip_answer_fields(task)
    result_key = (task.get("decision_validation") or {}).get("result_key", "decisions")
    try:
        extracted_tool = extract_decision_tool_from_policy(stripped, source_pack)
        evaluation_task = copy.deepcopy(stripped)
        if extracted_tool:
            evaluation_task["decision_tool"] = extracted_tool
        evaluation_task["decision_validation"] = copy.deepcopy(task.get("decision_validation", {}))
        rows = compute_decision_rows(evaluation_task) if extracted_tool else []
        checks = (
            run_decision_validation(evaluation_task, validation_payload(result_key, rows))
            if extracted_tool
            else []
        )
        failed_checks = [item for item in checks if not item.get("passed")]
        validation_passed = bool(checks) and not failed_checks
        return {
            "task_id": task.get("id"),
            "title": task.get("title"),
            "source_domain": source_pack.get("domain"),
            "source_pack_dir": source_pack.get("pack_dir"),
            "control": control,
            "extracted_tool_present": bool(extracted_tool),
            "row_count": len(rows),
            "validation_passed": validation_passed,
            "validation_checks_passed": sum(1 for item in checks if item.get("passed")),
            "validation_checks_total": len(checks),
            "failed_checks": failed_checks[:10],
            "error": "",
        }
    except Exception as exc:  # noqa: BLE001 - wrong-source extraction may fail loudly.
        return {
            "task_id": task.get("id"),
            "title": task.get("title"),
            "source_domain": source_pack.get("domain"),
            "source_pack_dir": source_pack.get("pack_dir"),
            "control": control,
            "extracted_tool_present": False,
            "row_count": 0,
            "validation_passed": False,
            "validation_checks_passed": 0,
            "validation_checks_total": 0,
            "failed_checks": [],
            "error": f"{type(exc).__name__}: {str(exc)[:240]}",
        }


def audit_wrong_source_dependency(
    pack_dirs: list[Path],
    *,
    min_tasks: int = 8,
    min_wrong_source_controls: int = 16,
) -> dict[str, Any]:
    packs = [load_pack(pack_dir) for pack_dir in pack_dirs]
    correct_results = []
    wrong_source_results = []
    for source_pack in packs:
        tasks = [task for task in source_pack.get("tasks", []) if task.get("decision_validation")]
        for task in tasks:
            correct_results.append(
                _evaluate_task_with_source(task, source_pack, control="correct_source")
            )
            wrong_source_results.append(
                _evaluate_task_with_source(task, _empty_source_pack(source_pack), control="empty_sources")
            )
            for wrong_pack in packs:
                if wrong_pack.get("domain") == source_pack.get("domain"):
                    continue
                wrong_source_results.append(
                    _evaluate_task_with_source(task, wrong_pack, control="cross_pack_wrong_source")
                )

    correct_failures = [item for item in correct_results if not item["validation_passed"]]
    wrong_passes = [item for item in wrong_source_results if item["validation_passed"]]
    empty_passes = [
        item for item in wrong_source_results
        if item["control"] == "empty_sources" and item["validation_passed"]
    ]
    cross_pack_passes = [
        item for item in wrong_source_results
        if item["control"] == "cross_pack_wrong_source" and item["validation_passed"]
    ]
    summary = {
        "packs": len(packs),
        "domains": [pack.get("domain") for pack in packs],
        "decision_tasks": len(correct_results),
        "correct_source_passes": len(correct_results) - len(correct_failures),
        "wrong_source_controls": len(wrong_source_results),
        "wrong_source_validation_passes": len(wrong_passes),
        "empty_source_controls": sum(item["control"] == "empty_sources" for item in wrong_source_results),
        "empty_source_passes": len(empty_passes),
        "cross_pack_wrong_source_controls": sum(item["control"] == "cross_pack_wrong_source" for item in wrong_source_results),
        "cross_pack_wrong_source_passes": len(cross_pack_passes),
    }
    checks = [
        check(
            "decision_tasks_present",
            len(correct_results) >= min_tasks,
            {"decision_tasks": len(correct_results), "minimum": min_tasks},
        ),
        check(
            "correct_sources_pass_all_decision_tasks",
            not correct_failures and bool(correct_results),
            {
                "correct_source_passes": summary["correct_source_passes"],
                "decision_tasks": len(correct_results),
                "failures": correct_failures[:10],
            },
        ),
        check(
            "wrong_source_controls_exercised",
            len(wrong_source_results) >= min_wrong_source_controls,
            {"wrong_source_controls": len(wrong_source_results), "minimum": min_wrong_source_controls},
        ),
        check(
            "empty_source_controls_fail",
            not empty_passes,
            {"empty_source_passes": len(empty_passes), "examples": empty_passes[:10]},
        ),
        check(
            "cross_pack_wrong_source_controls_fail",
            not cross_pack_passes,
            {"cross_pack_wrong_source_passes": len(cross_pack_passes), "examples": cross_pack_passes[:10]},
        ),
        check(
            "no_wrong_source_validation_passes",
            not wrong_passes,
            {"wrong_source_validation_passes": len(wrong_passes), "examples": wrong_passes[:10]},
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "wrong_source_dependency_passed" if passed else "wrong_source_dependency_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "correct_source_results": correct_results,
        "wrong_source_results": wrong_source_results,
        "caveat": (
            "This tests extraction dependency for the current machine-checkable decision domains. "
            "It is not a full wrong-source generation run for every open-ended artifact domain, "
            "not human review, and not real-user evidence."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Wrong-Source Dependency Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Summary",
        "",
    ]
    for key, value in payload["summary"].items():
        lines.append(f"- {key}: `{value}`")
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
        "## Wrong-Source Controls",
        "",
        "| task | control | wrong source | extracted | rows | validation passed | error |",
        "|---|---|---|---:|---:|---|---|",
    ])
    for item in payload["wrong_source_results"]:
        error = item["error"].replace("|", "/") if item.get("error") else ""
        lines.append(
            f"| `{item['task_id']}` | `{item['control']}` | `{item.get('source_domain')}` "
            f"| `{item['extracted_tool_present']}` | {item['row_count']} "
            f"| `{item['validation_passed']}` | {error} |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pack_dirs", nargs="*", default=DEFAULT_PACKS)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--min-tasks", type=int, default=8)
    ap.add_argument("--min-wrong-source-controls", type=int, default=16)
    args = ap.parse_args()

    payload = audit_wrong_source_dependency(
        [Path(pack_dir) for pack_dir in args.pack_dirs],
        min_tasks=args.min_tasks,
        min_wrong_source_controls=args.min_wrong_source_controls,
    )
    out = Path(args.out)
    _write_json(payload, out)
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "summary": payload["summary"]}, indent=2))


if __name__ == "__main__":
    main()
