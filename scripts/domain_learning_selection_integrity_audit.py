"""Audit that selected proof-matrix lanes resolve to real generated candidates."""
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
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_proof_matrix import (  # type: ignore
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        lane_passed,
        pick_lane,
    )


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
SELECTION_SOURCE_LANES = {
    "full_selected": (
        "full",
        "full_repaired",
        "full_constrained_repaired",
        "full_sql_tool",
        "full_decision_tool",
        "full_extracted_decision_tool",
    ),
    "full_with_adapter_selected": (
        "full_with_adapter",
        "full_with_adapter_repaired",
        "full_with_adapter_constrained_repaired",
        "full_with_adapter_sql_tool",
        "full_with_adapter_decision_tool",
        "full_with_adapter_extracted_decision_tool",
    ),
    "production_selected": (
        "full_selected",
        "full_with_adapter_selected",
        "full_constrained_repaired",
        "full_with_adapter_constrained_repaired",
        "full",
        "full_repaired",
        "full_with_adapter",
        "full_with_adapter_repaired",
    ),
}
SELECTION_ALIASES = set(SELECTION_SOURCE_LANES)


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


def _score(lane: dict[str, Any] | None) -> float | None:
    if not lane:
        return None
    value = (lane.get("domain_validation") or {}).get("score")
    return float(value) if value is not None else None


def _validation_passed(lane: dict[str, Any] | None) -> bool | None:
    if not lane:
        return None
    value = (lane.get("domain_validation") or {}).get("passed")
    return bool(value) if value is not None else None


def _selection_order(lanes: dict[str, Any]) -> tuple[str, ...]:
    return TOOL_USER_LANE_ORDER if "base_tool" in lanes else USER_LANE_ORDER


def _resolve_selection_chain(lanes: dict[str, Any], selected_lane: str) -> dict[str, Any]:
    chain: list[str] = []
    issues: list[dict[str, Any]] = []
    seen: set[str] = set()
    current = selected_lane
    selected_leaf_hint: str | None = None

    while True:
        if current in seen:
            issues.append({"kind": "selection_cycle", "lane": current, "chain": chain + [current]})
            return {
                "chain": chain + [current],
                "terminal_leaf": None,
                "selected_leaf_hint": selected_leaf_hint,
                "issues": issues,
            }
        seen.add(current)
        chain.append(current)
        lane = lanes.get(current)
        if lane is None:
            issues.append({"kind": "dangling_selection_reference", "lane": current, "chain": chain})
            return {
                "chain": chain,
                "terminal_leaf": None,
                "selected_leaf_hint": selected_leaf_hint,
                "issues": issues,
            }

        selected_leaf_hint = selected_leaf_hint or lane.get("selected_leaf_from")
        selected_from = lane.get("selected_from")
        if selected_from and selected_from != current:
            current = str(selected_from)
            continue
        terminal = selected_leaf_hint or current
        if terminal not in lanes:
            issues.append({"kind": "missing_selected_leaf", "lane": terminal, "chain": chain})
            terminal = None
        return {
            "chain": chain,
            "terminal_leaf": terminal,
            "selected_leaf_hint": selected_leaf_hint,
            "issues": issues,
        }


def _artifact_payload(lane: dict[str, Any] | None) -> dict[str, Any]:
    if not lane:
        return {}
    return lane.get("artifacts") or {}


def _wrapper_mismatches(lanes: dict[str, Any], *, domain: str, task_id: str) -> list[dict[str, Any]]:
    mismatches: list[dict[str, Any]] = []
    for alias, allowed_sources in SELECTION_SOURCE_LANES.items():
        lane = lanes.get(alias)
        if not lane:
            continue
        selected_from = lane.get("selected_from")
        if selected_from not in allowed_sources:
            mismatches.append({
                "kind": "selection_alias_unapproved_source",
                "domain": domain,
                "task_id": task_id,
                "alias": alias,
                "selected_from": selected_from,
                "allowed_sources": list(allowed_sources),
            })
            continue
        source = lanes.get(str(selected_from))
        if not source:
            mismatches.append({
                "kind": "selection_alias_missing_source",
                "domain": domain,
                "task_id": task_id,
                "alias": alias,
                "selected_from": selected_from,
            })
            continue

        fields = {
            "score": (_score(lane), _score(source)),
            "passed": (_validation_passed(lane), _validation_passed(source)),
            "artifacts": (_artifact_payload(lane), _artifact_payload(source)),
        }
        for field, (selected_value, source_value) in fields.items():
            if selected_value != source_value:
                mismatches.append({
                    "kind": "selection_wrapper_field_mismatch",
                    "domain": domain,
                    "task_id": task_id,
                    "alias": alias,
                    "selected_from": selected_from,
                    "field": field,
                    "selected_value": selected_value,
                    "source_value": source_value,
                })

        source_chain = _resolve_selection_chain(lanes, str(selected_from))
        selected_leaf_from = lane.get("selected_leaf_from")
        if selected_leaf_from and source_chain["terminal_leaf"] and selected_leaf_from != source_chain["terminal_leaf"]:
            mismatches.append({
                "kind": "selection_leaf_hint_mismatch",
                "domain": domain,
                "task_id": task_id,
                "alias": alias,
                "selected_from": selected_from,
                "selected_leaf_from": selected_leaf_from,
                "resolved_source_leaf": source_chain["terminal_leaf"],
            })
    return mismatches


def audit_record(rec: dict[str, Any], *, domain: str) -> dict[str, Any]:
    lanes = rec.get("lanes", {})
    task_id = str(rec.get("task_id", ""))
    order = _selection_order(lanes)
    issues: list[dict[str, Any]] = []
    try:
        selected_lane, selected_rec = pick_lane(lanes, order)
    except KeyError:
        selected_lane = None
        selected_rec = None
        issues.append({
            "kind": "missing_selected_lane",
            "domain": domain,
            "task_id": task_id,
            "order": list(order),
            "available_lanes": sorted(lanes),
        })
    chain = (
        _resolve_selection_chain(lanes, selected_lane)
        if selected_lane
        else {"chain": [], "terminal_leaf": None, "selected_leaf_hint": None, "issues": []}
    )
    issues.extend(
        {
            **issue,
            "domain": domain,
            "task_id": task_id,
            "selected_lane": selected_lane,
        }
        for issue in chain["issues"]
    )
    issues.extend(_wrapper_mismatches(lanes, domain=domain, task_id=task_id))

    terminal_leaf = chain["terminal_leaf"]
    if selected_lane in SELECTION_ALIASES and terminal_leaf in SELECTION_ALIASES:
        issues.append({
            "kind": "selection_terminal_is_still_alias",
            "domain": domain,
            "task_id": task_id,
            "selected_lane": selected_lane,
            "terminal_leaf": terminal_leaf,
            "chain": chain["chain"],
        })
    selected_score = _score(selected_rec)
    leaf_score = _score(lanes.get(str(terminal_leaf))) if terminal_leaf else None
    if terminal_leaf and selected_score != leaf_score:
        issues.append({
            "kind": "selected_score_does_not_match_leaf",
            "domain": domain,
            "task_id": task_id,
            "selected_lane": selected_lane,
            "terminal_leaf": terminal_leaf,
            "selected_score": selected_score,
            "leaf_score": leaf_score,
        })

    return {
        "domain": domain,
        "task_id": task_id,
        "selected_lane": selected_lane,
        "selected_chain": chain["chain"],
        "terminal_leaf": terminal_leaf,
        "selected_passed": lane_passed(selected_rec) if selected_rec else False,
        "selected_score": selected_score,
        "leaf_score": leaf_score,
        "issues": issues,
    }


def audit_selection_integrity(matrix: dict[str, Any]) -> dict[str, Any]:
    run_summaries = []
    all_records = []
    missing_record_files = []
    for run in matrix.get("runs", []):
        run_dir = Path(run.get("run_dir", ""))
        records_path = run_dir / "records.jsonl"
        if not records_path.exists():
            missing_record_files.append(str(records_path))
            continue
        records = [audit_record(rec, domain=run.get("domain", run_dir.name)) for rec in load_jsonl(records_path)]
        all_records.extend(records)
        run_summaries.append({
            "domain": run.get("domain", run_dir.name),
            "run_dir": str(run_dir),
            "records": len(records),
            "selected_lanes": dict(Counter(item["selected_lane"] for item in records)),
            "terminal_leaves": dict(Counter(item["terminal_leaf"] for item in records)),
            "issues": [issue for item in records for issue in item["issues"]],
        })

    all_issues = [issue for item in all_records for issue in item["issues"]]
    issue_counts = dict(Counter(issue["kind"] for issue in all_issues))
    matrix_agg = matrix.get("aggregate", {})
    checks = [
        check(
            "all_record_files_present",
            not missing_record_files,
            {"missing_record_files": missing_record_files},
        ),
        check(
            "selected_lanes_cover_matrix_cases",
            len(all_records) == matrix_agg.get("n_cases"),
            {
                "audited_records": len(all_records),
                "matrix_cases": matrix_agg.get("n_cases"),
                "runs": len(run_summaries),
                "matrix_runs": matrix_agg.get("n_runs"),
            },
        ),
        check(
            "selection_references_resolve_without_cycles",
            not any(kind in issue_counts for kind in ("dangling_selection_reference", "selection_cycle", "missing_selected_leaf")),
            {"issue_counts": issue_counts},
        ),
        check(
            "selection_aliases_use_allowed_candidate_sources",
            issue_counts.get("selection_alias_unapproved_source", 0) == 0
            and issue_counts.get("selection_alias_missing_source", 0) == 0,
            {"issue_counts": issue_counts},
        ),
        check(
            "selection_wrappers_match_referenced_lanes",
            issue_counts.get("selection_wrapper_field_mismatch", 0) == 0
            and issue_counts.get("selection_leaf_hint_mismatch", 0) == 0
            and issue_counts.get("selected_score_does_not_match_leaf", 0) == 0,
            {"issue_counts": issue_counts},
        ),
        check(
            "selected_terminal_leaf_is_generated_lane",
            bool(all_records)
            and issue_counts.get("selection_terminal_is_still_alias", 0) == 0
            and all(item["terminal_leaf"] for item in all_records),
            {
                "terminal_leaf_count": sum(bool(item["terminal_leaf"]) for item in all_records),
                "records": len(all_records),
                "issue_counts": issue_counts,
            },
        ),
        check(
            "selected_outputs_remain_clean_and_stronger",
            sum(item["selected_passed"] for item in all_records) == matrix_agg.get("production_clean_cases")
            and matrix_agg.get("user_selected_wins_vs_base") == matrix_agg.get("n_cases")
            and matrix_agg.get("user_selected_delta_vs_base") is not None
            and float(matrix_agg.get("user_selected_delta_vs_base")) >= 0.20,
            {
                "selected_passed_records": sum(item["selected_passed"] for item in all_records),
                "production_clean_cases": matrix_agg.get("production_clean_cases"),
                "selected_wins_vs_base": matrix_agg.get("user_selected_wins_vs_base"),
                "matrix_cases": matrix_agg.get("n_cases"),
                "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "selection_integrity_verified" if passed else "selection_integrity_failed",
        "passed": passed,
        "summary": {
            "runs": len(run_summaries),
            "records": len(all_records),
            "matrix_runs": matrix_agg.get("n_runs"),
            "matrix_cases": matrix_agg.get("n_cases"),
            "selected_lanes": dict(Counter(item["selected_lane"] for item in all_records)),
            "terminal_leaves": dict(Counter(item["terminal_leaf"] for item in all_records)),
            "issue_counts": issue_counts,
        },
        "checks": checks,
        "runs": run_summaries,
        "issues": all_issues[:200],
        "safe_claim": (
            "Selected proof-matrix outputs resolve through transparent selection wrappers "
            "to generated candidate lanes in the same record; no dangling, cyclic, or "
            "unapproved selection references were admitted."
        )
        if passed
        else "Selection integrity failed; do not use the selected-route proof until the listed issues are fixed.",
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Selection Integrity Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Safe claim: {payload['safe_claim']}",
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}/{summary['matrix_runs']}`",
        f"- Records: `{summary['records']}/{summary['matrix_cases']}`",
        f"- Selected lanes: `{json.dumps(summary['selected_lanes'], sort_keys=True)}`",
        f"- Terminal leaves: `{json.dumps(summary['terminal_leaves'], sort_keys=True)}`",
        f"- Issue counts: `{json.dumps(summary['issue_counts'], sort_keys=True)}`",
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
    if payload["issues"]:
        lines.extend(["", "## Issues", ""])
        for issue in payload["issues"][:20]:
            lines.append(f"- `{issue.get('kind')}`: `{json.dumps(issue, sort_keys=True)}`")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = audit_selection_integrity(load_json(Path(args.matrix)))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"status": payload["status"], "passed": payload["passed"]}, indent=2))


if __name__ == "__main__":
    main()
