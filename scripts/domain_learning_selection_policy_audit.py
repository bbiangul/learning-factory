"""Audit that selection is a bounded policy, not post-hoc oracle picking."""
from __future__ import annotations

import argparse
import copy
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from domain_learning_proof_matrix import TOOL_USER_LANE_ORDER, USER_LANE_ORDER, pick_lane  # noqa: E402
from domain_learning_selection_integrity_audit import SELECTION_SOURCE_LANES  # noqa: E402


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "selection_integrity": "docs/runs/v120_selection_integrity_audit_20260630.json",
}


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


def score(lane_rec: dict[str, Any]) -> float:
    return float((lane_rec.get("domain_validation") or {}).get("score") or 0.0)


def artifact_clean(lane_rec: dict[str, Any]) -> bool:
    validation = lane_rec.get("artifact_validation")
    return not bool(validation and validation.get("passed") is False)


def executable_clean(lane_rec: dict[str, Any]) -> bool:
    checks = (lane_rec.get("domain_validation") or {}).get("checks") or []
    executable_checks = [
        item
        for item in checks
        if str(item.get("name", "")).startswith(("sql_", "decision_"))
    ]
    return not any(not item.get("passed") for item in executable_checks)


def meta_clean(lane_rec: dict[str, Any]) -> bool:
    issues = (lane_rec.get("domain_validation") or {}).get("issues") or []
    return "meta_or_placeholder_language" not in issues


def strictly_passed(lane_rec: dict[str, Any]) -> bool:
    return (
        bool((lane_rec.get("domain_validation") or {}).get("passed"))
        and artifact_clean(lane_rec)
        and executable_clean(lane_rec)
        and meta_clean(lane_rec)
    )


def selection_rank(lane_rec: dict[str, Any]) -> tuple[int, int, float]:
    clean = artifact_clean(lane_rec) and executable_clean(lane_rec) and meta_clean(lane_rec)
    return (int(strictly_passed(lane_rec)), int(clean), score(lane_rec))


def expected_selection(lanes: dict[str, Any], candidates: tuple[str, ...]) -> tuple[str, dict[str, Any], dict[str, Any]]:
    available = [(lane, lanes[lane]) for lane in candidates if lane in lanes]
    if not available:
        raise KeyError(candidates)
    best_lane, best_record = available[0]
    best_rank = selection_rank(best_record)
    candidate_ranks = {best_lane: {"rank": best_rank, "score": score(best_record)}}
    for lane, record in available[1:]:
        rank = selection_rank(record)
        candidate_ranks[lane] = {"rank": rank, "score": score(record)}
        if rank > best_rank:
            best_lane = lane
            best_record = record
            best_rank = rank
    return best_lane, best_record, candidate_ranks


def _canonical_payload(lane: dict[str, Any]) -> dict[str, Any]:
    payload = copy.deepcopy(lane)
    payload.pop("candidate_scores", None)
    payload.pop("selected_from", None)
    payload.pop("selected_leaf_from", None)
    return payload


def audit_record(rec: dict[str, Any], domain: str) -> dict[str, Any]:
    lanes = rec.get("lanes") or {}
    task_id = rec.get("task_id")
    issues: list[dict[str, Any]] = []
    alias_results = []
    for alias, candidates in SELECTION_SOURCE_LANES.items():
        if alias not in lanes and not any(candidate in lanes for candidate in candidates):
            continue
        if alias not in lanes:
            expected_lane, _, candidate_ranks = expected_selection(lanes, candidates)
            alias_results.append({
                "alias": alias,
                "actual": None,
                "expected": expected_lane,
                "candidate_count": len(candidate_ranks),
                "materialized": False,
            })
            continue
        expected_lane, expected_record, candidate_ranks = expected_selection(lanes, candidates)
        actual_lane = lanes[alias].get("selected_from")
        if actual_lane != expected_lane:
            issues.append({
                "kind": "selection_policy_mismatch",
                "alias": alias,
                "domain": domain,
                "task_id": task_id,
                "actual": actual_lane,
                "expected": expected_lane,
                "candidate_ranks": candidate_ranks,
            })
        expected_payload = _canonical_payload(expected_record)
        actual_payload = _canonical_payload(lanes[alias])
        if actual_payload != expected_payload:
            issues.append({
                "kind": "selection_payload_mismatch",
                "alias": alias,
                "domain": domain,
                "task_id": task_id,
                "actual": actual_lane,
                "expected": expected_lane,
            })
        alias_results.append({
            "alias": alias,
            "actual": actual_lane,
            "expected": expected_lane,
            "candidate_count": len(candidate_ranks),
            "materialized": True,
        })

    if "base_tool" in lanes:
        selected_lane, _ = pick_lane(lanes, TOOL_USER_LANE_ORDER)
        expected_lane = next((lane for lane in TOOL_USER_LANE_ORDER if lane in lanes), None)
        if selected_lane != expected_lane:
            issues.append({
                "kind": "tool_contract_policy_mismatch",
                "domain": domain,
                "task_id": task_id,
                "actual": selected_lane,
                "expected": expected_lane,
            })
        alias_results.append({
            "alias": "tool_user_lane_order",
            "actual": selected_lane,
            "expected": expected_lane,
            "candidate_count": sum(1 for lane in TOOL_USER_LANE_ORDER if lane in lanes),
            "materialized": True,
        })
    else:
        selected_lane, _ = pick_lane(lanes, USER_LANE_ORDER)
        expected_lane = next((lane for lane in USER_LANE_ORDER if lane in lanes), None)
        if selected_lane != expected_lane:
            issues.append({
                "kind": "user_lane_order_mismatch",
                "domain": domain,
                "task_id": task_id,
                "actual": selected_lane,
                "expected": expected_lane,
            })
        alias_results.append({
            "alias": "user_lane_order",
            "actual": selected_lane,
            "expected": expected_lane,
            "candidate_count": sum(1 for lane in USER_LANE_ORDER if lane in lanes),
            "materialized": True,
        })
    return {
        "domain": domain,
        "task_id": task_id,
        "alias_results": alias_results,
        "issues": issues,
    }


def audit_selection_policy(matrix: dict[str, Any], selection_integrity: dict[str, Any]) -> dict[str, Any]:
    records = []
    missing = []
    for run in matrix.get("runs", []):
        run_dir = Path(run.get("run_dir", ""))
        records_path = run_dir / "records.jsonl"
        if not records_path.exists():
            missing.append(str(records_path))
            continue
        for rec in load_jsonl(records_path):
            records.append(audit_record(rec, run.get("domain", "")))
    issue_counts = Counter(issue["kind"] for rec in records for issue in rec["issues"])
    alias_counts = Counter(result["alias"] for rec in records for result in rec["alias_results"])
    optional_missing_alias_counts = Counter(
        result["alias"]
        for rec in records
        for result in rec["alias_results"]
        if not result.get("materialized", True)
    )
    selected_counts = Counter(
        f"{result['alias']}::{result['actual']}"
        for rec in records
        for result in rec["alias_results"]
    )
    checks = [
        check(
            "selection_integrity_already_passed",
            bool(selection_integrity.get("passed")),
            {"status": selection_integrity.get("status")},
        ),
        check(
            "all_matrix_records_checked",
            len(records) == matrix.get("aggregate", {}).get("n_cases") and not missing,
            {
                "records": len(records),
                "matrix_cases": matrix.get("aggregate", {}).get("n_cases"),
                "missing": missing,
            },
        ),
        check(
            "selection_aliases_match_policy",
            not issue_counts.get("selection_policy_mismatch")
            and not issue_counts.get("selection_payload_mismatch"),
            {
                "issue_counts": dict(issue_counts),
                "alias_counts": dict(alias_counts),
                "optional_missing_alias_counts": dict(optional_missing_alias_counts),
            },
            "Materialized selection aliases must equal the best candidate under strict-pass, clean, then score rank. Optional aliases may be absent when the fixed top-level lane order falls back to an earlier materialized lane.",
        ),
        check(
            "top_level_lane_order_is_bounded",
            not issue_counts.get("tool_contract_policy_mismatch")
            and not issue_counts.get("user_lane_order_mismatch"),
            {
                "issue_counts": dict(issue_counts),
                "selected_counts": dict(selected_counts),
            },
            "Top-level selection must follow fixed lane order after aliases are materialized.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "selection_policy_verified" if passed else "selection_policy_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": {
            "runs": len(matrix.get("runs", [])),
            "records": len(records),
            "matrix_cases": matrix.get("aggregate", {}).get("n_cases"),
            "alias_counts": dict(alias_counts),
            "optional_missing_alias_counts": dict(optional_missing_alias_counts),
            "selected_counts": dict(selected_counts),
            "issue_counts": dict(issue_counts),
        },
        "checks": checks,
        "records_with_issues": [rec for rec in records if rec["issues"]],
        "safe_claim": "Production selection is a bounded policy over predeclared candidate lanes, not an unconstrained oracle over arbitrary outputs.",
        "forbidden_claims": [
            "Selection proves the base model itself learned all capabilities.",
            "Selection can choose arbitrary hidden candidates.",
            "A selected output is admitted without strict validation and artifact/execution cleanliness.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Selection Policy Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Records: `{summary['records']}`",
        f"- Issue counts: `{summary['issue_counts']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Selected Counts", ""])
    for name, count in sorted(summary["selected_counts"].items()):
        lines.append(f"- `{name}`: `{count}`")
    if payload["records_with_issues"]:
        lines.extend(["", "## Records With Issues", ""])
        for rec in payload["records_with_issues"]:
            lines.append(f"- `{rec['domain']}::{rec['task_id']}`: `{rec['issues']}`")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        parser.add_argument(f"--{name.replace('_', '-')}", default=default)
    parser.add_argument("--out", default="docs/runs/v163_selection_policy_audit_20260630.json")
    args = parser.parse_args()
    matrix = load_json(Path(args.matrix))
    selection_integrity = load_json(Path(args.selection_integrity))
    payload = audit_selection_policy(matrix, selection_integrity)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
