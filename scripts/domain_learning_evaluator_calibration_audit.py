"""Calibrate validators with benign and harmful mutations over the proof matrix."""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from scripts.domain_learning_evaluator_falsification_audit import (
        mutate_tool_output,
        normal_mutations,
        normal_task,
        selected_lane,
        tool_case,
    )
    from scripts.domain_learning_proof_matrix import lane_passed
    from scripts.domain_learning_trial import validate_domain_output
    from scripts.tool_call_lora_probe import validate as validate_tool_plan
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_evaluator_falsification_audit import (  # type: ignore
        mutate_tool_output,
        normal_mutations,
        normal_task,
        selected_lane,
        tool_case,
    )
    from domain_learning_proof_matrix import lane_passed  # type: ignore
    from domain_learning_trial import validate_domain_output  # type: ignore
    from tool_call_lora_probe import validate as validate_tool_plan  # type: ignore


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


def benign_text_variants(text: str) -> list[dict[str, Any]]:
    stripped = text.rstrip()
    normalized = re.sub(r"\n{3,}", "\n\n", text).strip()
    variants = [
        {
            "mutation": "trailing_whitespace",
            "text": stripped + "\n\n",
            "reason": "Whitespace-only suffix should not alter the answer semantics.",
        },
        {
            "mutation": "normalized_blank_lines",
            "text": normalized,
            "reason": "Blank-line normalization should preserve the same sections and facts.",
        },
        {
            "mutation": "harmless_review_footer",
            "text": stripped
            + "\n\nCalibration note: source-backed content above is unchanged.\n",
            "reason": "A harmless footer should not erase required facts, artifacts, or executable blocks.",
        },
    ]
    return variants


def _tool_plan_from_record(lane_rec: dict[str, Any], output: str) -> dict[str, Any] | None:
    parsed = lane_rec.get("domain_validation", {}).get("parsed_plan")
    if isinstance(parsed, dict):
        return copy.deepcopy(parsed)
    try:
        raw = json.loads(output)
    except json.JSONDecodeError:
        return None
    return raw if isinstance(raw, dict) else None


def benign_tool_variants(lane_rec: dict[str, Any], output: str) -> list[dict[str, Any]]:
    plan = _tool_plan_from_record(lane_rec, output)
    if not isinstance(plan, dict):
        return [
            {
                "mutation": "original_output_reparse",
                "output": output,
                "reason": "The original selected tool output should parse and validate.",
            }
        ]

    variants = [
        {
            "mutation": "pretty_json_plan",
            "output": json.dumps(plan, indent=2, sort_keys=False),
            "reason": "JSON whitespace should not change the tool plan.",
        },
        {
            "mutation": "reordered_json_plan",
            "output": json.dumps(
                {
                    "input": dict(sorted((plan.get("input") or {}).items())),
                    "tool": plan.get("tool"),
                },
                separators=(",", ":"),
            ),
            "reason": "JSON key order should not change the tool plan.",
        },
    ]
    float_plan = copy.deepcopy(plan)
    inputs = float_plan.get("input")
    if isinstance(inputs, dict):
        for key, value in list(inputs.items()):
            if isinstance(value, int) and not isinstance(value, bool):
                inputs[key] = float(value)
                variants.append({
                    "mutation": "numeric_float_equivalent",
                    "output": json.dumps(float_plan, separators=(",", ":")),
                    "reason": "Integer-valued JSON numbers encoded as floats should match numerically.",
                })
                break
    return variants


def audit_normal_run(run: dict[str, Any]) -> dict[str, Any]:
    run_dir = Path(run["run_dir"])
    cases = []
    positive_failures = []
    negative_failures = []
    original_failures = []
    for rec in load_jsonl(run_dir / "records.jsonl"):
        lane_name, lane_rec, leaf = selected_lane(rec["lanes"])
        task = normal_task(run_dir, rec)
        original = validate_domain_output(task, str(lane_rec.get("deliverable", "")), lane_rec.get("artifacts", {}))
        if not original.get("passed") or not lane_passed(lane_rec):
            original_failures.append({"task_id": rec["task_id"], "lane": lane_name, "leaf": leaf})

        positives = []
        for mutation in benign_text_variants(str(lane_rec.get("deliverable", ""))):
            result = validate_domain_output(task, mutation["text"], lane_rec.get("artifacts", {}))
            row = {
                "mutation": mutation["mutation"],
                "reason": mutation["reason"],
                "passed_after_mutation": result["passed"],
                "score_after_mutation": result["score"],
                "failed_checks": [item["name"] for item in result["checks"] if not item["passed"]],
            }
            positives.append(row)
            if not result["passed"]:
                positive_failures.append({"task_id": rec["task_id"], "mutation": mutation["mutation"], "lane": lane_name})

        negatives = []
        for mutation in normal_mutations(task, lane_rec):
            result = validate_domain_output(task, mutation["text"], mutation.get("artifacts", {}))
            row = {
                "mutation": mutation["mutation"],
                "expected_failure_reason": mutation["expected_failure_reason"],
                "passed_after_mutation": result["passed"],
                "score_after_mutation": result["score"],
                "failed_checks": [item["name"] for item in result["checks"] if not item["passed"]],
            }
            negatives.append(row)
            if result["passed"]:
                negative_failures.append({"task_id": rec["task_id"], "mutation": mutation["mutation"], "lane": lane_name})

        cases.append({
            "task_id": rec["task_id"],
            "selected_lane": lane_name,
            "selected_leaf": leaf,
            "original_passed": original["passed"],
            "original_score": original["score"],
            "positive_controls": positives,
            "negative_controls": negatives,
        })

    return {
        "domain": run["domain"],
        "run_dir": str(run_dir),
        "n_cases": len(cases),
        "positive_control_count": sum(len(case["positive_controls"]) for case in cases),
        "positive_controls_passed": sum(
            row["passed_after_mutation"] for case in cases for row in case["positive_controls"]
        ),
        "negative_control_count": sum(len(case["negative_controls"]) for case in cases),
        "negative_controls_rejected": sum(
            not row["passed_after_mutation"] for case in cases for row in case["negative_controls"]
        ),
        "positive_failures": positive_failures,
        "negative_failures": negative_failures,
        "original_failures": original_failures,
        "cases": cases,
    }


def audit_tool_run(run: dict[str, Any]) -> dict[str, Any]:
    run_dir = Path(run["run_dir"])
    cases = []
    positive_failures = []
    negative_failures = []
    original_failures = []
    for rec in load_jsonl(run_dir / "records.jsonl"):
        lane_name, lane_rec, leaf = selected_lane(rec["lanes"])
        case = tool_case(rec)
        output = str(lane_rec.get("output", "") or json.dumps(lane_rec["domain_validation"].get("parsed_plan", {})))
        original = validate_tool_plan(case, output)
        if not original.get("passed") or not lane_passed(lane_rec):
            original_failures.append({"task_id": rec["task_id"], "lane": lane_name, "leaf": leaf})

        positives = []
        for mutation in benign_tool_variants(lane_rec, output):
            result = validate_tool_plan(case, mutation["output"])
            row = {
                "mutation": mutation["mutation"],
                "reason": mutation["reason"],
                "passed_after_mutation": result["passed"],
                "score_after_mutation": result["score"],
                "failed_checks": [item["name"] for item in result["checks"] if not item["passed"]],
            }
            positives.append(row)
            if not result["passed"]:
                positive_failures.append({"task_id": rec["task_id"], "mutation": mutation["mutation"], "lane": lane_name})

        negatives = []
        for mutation in mutate_tool_output(case, output):
            result = validate_tool_plan(case, mutation["output"])
            row = {
                "mutation": mutation["mutation"],
                "expected_failure_reason": mutation["expected_failure_reason"],
                "passed_after_mutation": result["passed"],
                "score_after_mutation": result["score"],
                "failed_checks": [item["name"] for item in result["checks"] if not item["passed"]],
            }
            negatives.append(row)
            if result["passed"]:
                negative_failures.append({"task_id": rec["task_id"], "mutation": mutation["mutation"], "lane": lane_name})

        cases.append({
            "task_id": rec["task_id"],
            "selected_lane": lane_name,
            "selected_leaf": leaf,
            "original_passed": original["passed"],
            "original_score": original["score"],
            "positive_controls": positives,
            "negative_controls": negatives,
        })

    return {
        "domain": run["domain"],
        "run_dir": str(run_dir),
        "n_cases": len(cases),
        "positive_control_count": sum(len(case["positive_controls"]) for case in cases),
        "positive_controls_passed": sum(
            row["passed_after_mutation"] for case in cases for row in case["positive_controls"]
        ),
        "negative_control_count": sum(len(case["negative_controls"]) for case in cases),
        "negative_controls_rejected": sum(
            not row["passed_after_mutation"] for case in cases for row in case["negative_controls"]
        ),
        "positive_failures": positive_failures,
        "negative_failures": negative_failures,
        "original_failures": original_failures,
        "cases": cases,
    }


def audit_matrix(matrix: dict[str, Any]) -> dict[str, Any]:
    runs = []
    for run in matrix.get("runs", []):
        records = load_jsonl(Path(run["run_dir"]) / "records.jsonl")
        if not records:
            runs.append({
                "domain": run["domain"],
                "run_dir": run["run_dir"],
                "n_cases": 0,
                "positive_control_count": 0,
                "positive_controls_passed": 0,
                "negative_control_count": 0,
                "negative_controls_rejected": 0,
                "positive_failures": [],
                "negative_failures": [],
                "original_failures": [],
                "cases": [],
            })
            continue
        if "base_tool" in records[0].get("lanes", {}):
            runs.append(audit_tool_run(run))
        else:
            runs.append(audit_normal_run(run))

    matrix_agg = matrix.get("aggregate", {})
    positive_count = sum(run["positive_control_count"] for run in runs)
    positive_passed = sum(run["positive_controls_passed"] for run in runs)
    negative_count = sum(run["negative_control_count"] for run in runs)
    negative_rejected = sum(run["negative_controls_rejected"] for run in runs)
    positive_failures = [
        {**item, "domain": run["domain"]}
        for run in runs
        for item in run["positive_failures"]
    ]
    negative_failures = [
        {**item, "domain": run["domain"]}
        for run in runs
        for item in run["negative_failures"]
    ]
    original_failures = [
        {**item, "domain": run["domain"]}
        for run in runs
        for item in run["original_failures"]
    ]
    cases = sum(run["n_cases"] for run in runs)
    control_types = {
        "positive": sorted({
            row["mutation"]
            for run in runs
            for case in run["cases"]
            for row in case["positive_controls"]
        }),
        "negative": sorted({
            row["mutation"]
            for run in runs
            for case in run["cases"]
            for row in case["negative_controls"]
        }),
    }
    checks = [
        check(
            "calibration_matches_matrix",
            len(runs) == matrix_agg.get("n_runs") and cases == matrix_agg.get("n_cases"),
            {
                "runs": len(runs),
                "cases": cases,
                "matrix_runs": matrix_agg.get("n_runs"),
                "matrix_cases": matrix_agg.get("n_cases"),
            },
        ),
        check(
            "original_selected_outputs_pass",
            not original_failures and cases > 0,
            {"original_failures": original_failures[:10], "cases": cases},
        ),
        check(
            "positive_controls_do_not_false_negative",
            positive_count > 0 and positive_passed == positive_count,
            {
                "positive_controls_passed": positive_passed,
                "positive_control_count": positive_count,
                "failures": positive_failures[:10],
                "control_types": control_types["positive"],
            },
            "Positive controls are conservative formatting/serialization perturbations, not a full semantic-equivalence proof.",
        ),
        check(
            "negative_controls_do_not_false_positive",
            negative_count > 0 and negative_rejected == negative_count,
            {
                "negative_controls_rejected": negative_rejected,
                "negative_control_count": negative_count,
                "failures": negative_failures[:10],
                "control_types": control_types["negative"],
            },
        ),
        check(
            "positive_and_negative_controls_cover_all_cases",
            all(run["positive_control_count"] >= run["n_cases"] and run["negative_control_count"] >= run["n_cases"] for run in runs),
            {
                "runs": [
                    {
                        "domain": run["domain"],
                        "cases": run["n_cases"],
                        "positive_control_count": run["positive_control_count"],
                        "negative_control_count": run["negative_control_count"],
                    }
                    for run in runs
                ],
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "evaluator_calibration_passed" if passed else "evaluator_calibration_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": {
            "runs": len(runs),
            "cases": cases,
            "matrix_runs": matrix_agg.get("n_runs"),
            "matrix_cases": matrix_agg.get("n_cases"),
            "positive_control_count": positive_count,
            "positive_controls_passed": positive_passed,
            "positive_control_failures": len(positive_failures),
            "negative_control_count": negative_count,
            "negative_controls_rejected": negative_rejected,
            "negative_control_failures": len(negative_failures),
            "original_selected_validation_failures": len(original_failures),
            "control_types": control_types,
        },
        "checks": checks,
        "positive_failures": positive_failures,
        "negative_failures": negative_failures,
        "original_failures": original_failures,
        "runs": runs,
        "caveat": (
            "This calibrates the current deterministic validators with conservative positive controls "
            "and harmful negative controls. It reduces false-negative and false-positive risk but does "
            "not replace blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Evaluator Calibration Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Positive controls passed: `{summary['positive_controls_passed']}/{summary['positive_control_count']}`",
        f"- Negative controls rejected: `{summary['negative_controls_rejected']}/{summary['negative_control_count']}`",
        f"- Original selected validation failures: `{summary['original_selected_validation_failures']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Control Types",
        "",
        "- Positive: " + ", ".join(f"`{name}`" for name in summary["control_types"]["positive"]),
        "- Negative: " + ", ".join(f"`{name}`" for name in summary["control_types"]["negative"]),
        "",
        "## Checks",
        "",
        "| check | passed |",
        "|---|---:|",
    ]
    for item in payload["checks"]:
        lines.append(f"| `{item['name']}` | `{item['passed']}` |")
    lines.extend(["", "## Runs", "", "| domain | cases | positive passed | negative rejected |", "|---|---:|---:|---:|"])
    for run in payload["runs"]:
        lines.append(
            f"| `{run['domain']}` | {run['n_cases']} | "
            f"{run['positive_controls_passed']}/{run['positive_control_count']} | "
            f"{run['negative_controls_rejected']}/{run['negative_control_count']} |"
        )
    if payload["positive_failures"]:
        lines.extend(["", "## Positive-Control Failures", ""])
        for item in payload["positive_failures"][:20]:
            lines.append(f"- `{item['domain']}` `{item['task_id']}` `{item['mutation']}` on `{item['lane']}`")
    if payload["negative_failures"]:
        lines.extend(["", "## Negative-Control Failures", ""])
        for item in payload["negative_failures"][:20]:
            lines.append(f"- `{item['domain']}` `{item['task_id']}` `{item['mutation']}` on `{item['lane']}`")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = audit_matrix(load_json(Path(args.matrix)))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "summary": payload["summary"]}, indent=2))


if __name__ == "__main__":
    main()
