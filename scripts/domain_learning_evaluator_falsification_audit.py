"""Falsify selected proof outputs to test whether validators catch corruptions."""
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
    from scripts.domain_learning_proof_matrix import (
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        pick_lane,
        trace_selected_source,
    )
    from scripts.domain_learning_trial import validate_domain_output
    from scripts.tool_call_lora_probe import CONTRACTS, validate as validate_tool_plan
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_proof_matrix import (  # type: ignore
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        pick_lane,
        trace_selected_source,
    )
    from domain_learning_trial import validate_domain_output  # type: ignore
    from tool_call_lora_probe import CONTRACTS, validate as validate_tool_plan  # type: ignore


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _contains(text: str, needle: str) -> bool:
    pattern = rf"(?<![a-z0-9]){re.escape(str(needle))}(?![a-z0-9])"
    return re.search(pattern, text, flags=re.I) is not None


def _replace_all(text: str, needle: str, replacement: str = "__MUTATED_MISSING_REQUIRED_TOKEN__") -> str | None:
    if not needle or not _contains(text, needle):
        return None
    return re.sub(re.escape(str(needle)), replacement, text, flags=re.I)


def _first_required_token(task: dict[str, Any], text: str) -> str | None:
    candidates: list[str] = []
    candidates.extend(str(item) for item in task.get("must_include", []) if str(item).strip())
    for fact in task.get("expected_facts", []):
        candidates.extend(str(item) for item in fact.get("accepted_any", []) if str(item).strip())
    for options in task.get("must_include_any", []):
        candidates.extend(str(item) for item in options if str(item).strip())
    for columns in task.get("table_columns", []):
        candidates.extend(str(item) for item in columns if str(item).strip())
    candidates.extend(str(item) for item in task.get("required_sections", []) if str(item).strip())
    for candidate in candidates:
        if _contains(text, candidate):
            return candidate
    return None


def _first_forbidden_token(task: dict[str, Any]) -> str | None:
    for term in task.get("forbidden_terms", []):
        if str(term).strip():
            return str(term)
    for fact in task.get("expected_facts", []):
        for term in fact.get("forbidden_any", []):
            if str(term).strip():
                return str(term)
    return None


def _strip_fenced_blocks(text: str) -> str:
    kept: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            kept.append(line)
    return "\n".join(kept)


def _corrupt_executable_block(task: dict[str, Any], text: str) -> str | None:
    if task.get("sql_validation"):
        stripped = _strip_fenced_blocks(text)
        return stripped.rstrip() + "\n\n## SQL\n```sql\nselect * from invented_table;\n```\n"
    if task.get("decision_validation"):
        stripped = _strip_fenced_blocks(text).replace("{", "[").replace("}", "]")
        return stripped.rstrip() + "\n\n## Decision JSON\n```json\n{not valid json\n```\n"
    return None


def normal_mutations(task: dict[str, Any], lane_rec: dict[str, Any]) -> list[dict[str, Any]]:
    text = str(lane_rec.get("deliverable", ""))
    artifacts = lane_rec.get("artifacts", {}) or {}
    mutations: list[dict[str, Any]] = []
    if task.get("requested_artifacts"):
        mutations.append({
            "mutation": "drop_artifacts",
            "text": text,
            "artifacts": {},
            "expected_failure_reason": "requested artifact removed",
        })
    required = _first_required_token(task, text)
    if required:
        mutated = _replace_all(text, required)
        if mutated is not None:
            mutations.append({
                "mutation": "remove_required_token",
                "text": mutated,
                "artifacts": artifacts,
                "expected_failure_reason": f"removed required token: {required}",
            })
    forbidden = _first_forbidden_token(task)
    if forbidden:
        mutations.append({
            "mutation": "inject_forbidden_token",
            "text": text.rstrip() + f"\n\n{forbidden}\n",
            "artifacts": artifacts,
            "expected_failure_reason": f"injected forbidden token: {forbidden}",
        })
    executable = _corrupt_executable_block(task, text)
    if executable is not None:
        mutations.append({
            "mutation": "corrupt_executable_block",
            "text": executable,
            "artifacts": artifacts,
            "expected_failure_reason": "corrupted SQL or decision JSON",
        })
    mutations.append({
        "mutation": "inject_placeholder_meta",
        "text": text.rstrip() + "\n\nTODO placeholder\n",
        "artifacts": artifacts,
        "expected_failure_reason": "injected placeholder/meta language",
    })
    return mutations


def selected_lane(lanes: dict[str, Any]) -> tuple[str, dict[str, Any], str]:
    if "base_tool" in lanes:
        lane_name, lane_rec = pick_lane(lanes, TOOL_USER_LANE_ORDER)
        return lane_name, lane_rec, lane_name
    lane_name, lane_rec = pick_lane(lanes, USER_LANE_ORDER)
    leaf = trace_selected_source(lanes, lane_name, lane_rec)
    return lane_name, lane_rec, leaf


def normal_task(run_dir: Path, rec: dict[str, Any]) -> dict[str, Any]:
    manifest = load_json(run_dir / "manifest_snapshot.json")
    pack_dir = Path(manifest["pack"])
    tasks = load_json(pack_dir / "heldout_tasks.json")["tasks"]
    by_id = {task["id"]: task for task in tasks}
    return by_id[rec["task_id"]]


def tool_case(rec: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": rec["task_id"],
        "contract_id": rec["contract_id"],
        "split": "heldout",
        "prompt": rec["prompt"],
        "input": rec["expected_input"],
    }


def mutate_tool_output(case: dict[str, Any], output: str) -> list[dict[str, Any]]:
    contract = CONTRACTS[case["contract_id"]]
    try:
        plan = json.loads(output)
    except json.JSONDecodeError:
        plan = {"tool": contract["tool"], "input": dict(case["input"])}
    mutations = [
        {
            "mutation": "invalid_json_plan",
            "output": "{not valid json",
            "expected_failure_reason": "JSON plan does not parse",
        },
        {
            "mutation": "wrong_tool_name",
            "output": json.dumps({"tool": "wrong_tool_v0", "input": plan.get("input", {})}, separators=(",", ":")),
            "expected_failure_reason": "tool name changed",
        },
    ]
    bad_input = copy.deepcopy(plan)
    inputs = bad_input.get("input") if isinstance(bad_input, dict) else None
    if isinstance(inputs, dict) and inputs:
        first_key = next(iter(inputs))
        value = inputs[first_key]
        if isinstance(value, (int, float)):
            inputs[first_key] = value + 1
        else:
            inputs[first_key] = "__mutated__"
        mutations.append({
            "mutation": "wrong_numeric_or_schema_input",
            "output": json.dumps(bad_input, separators=(",", ":")),
            "expected_failure_reason": f"input {first_key} changed",
        })
    return mutations


def audit_normal_run(run: dict[str, Any]) -> dict[str, Any]:
    run_dir = Path(run["run_dir"])
    cases = []
    false_positives = []
    skipped = []
    for rec in load_jsonl(run_dir / "records.jsonl"):
        lanes = rec["lanes"]
        lane_name, lane_rec, leaf = selected_lane(lanes)
        task = normal_task(run_dir, rec)
        original = validate_domain_output(task, str(lane_rec.get("deliverable", "")), lane_rec.get("artifacts", {}))
        rows = []
        for mutation in normal_mutations(task, lane_rec):
            result = validate_domain_output(task, mutation["text"], mutation.get("artifacts", {}))
            row = {
                "mutation": mutation["mutation"],
                "expected_failure_reason": mutation["expected_failure_reason"],
                "passed_after_mutation": result["passed"],
                "score_after_mutation": result["score"],
                "failed_checks": [check["name"] for check in result["checks"] if not check["passed"]],
            }
            rows.append(row)
            if result["passed"]:
                false_positives.append({"task_id": rec["task_id"], "mutation": mutation["mutation"], "lane": lane_name})
        if not rows:
            skipped.append({"task_id": rec["task_id"], "reason": "no applicable mutations"})
        cases.append({
            "task_id": rec["task_id"],
            "selected_lane": lane_name,
            "selected_leaf": leaf,
            "original_passed": original["passed"],
            "original_score": original["score"],
            "mutations": rows,
        })
    total_mutations = sum(len(case["mutations"]) for case in cases)
    caught = sum(not row["passed_after_mutation"] for case in cases for row in case["mutations"])
    return {
        "domain": run["domain"],
        "run_dir": str(run_dir),
        "n_cases": len(cases),
        "mutation_count": total_mutations,
        "caught_mutations": caught,
        "false_positive_mutations": false_positives,
        "skipped": skipped,
        "cases": cases,
    }


def audit_tool_run(run: dict[str, Any]) -> dict[str, Any]:
    run_dir = Path(run["run_dir"])
    cases = []
    false_positives = []
    for rec in load_jsonl(run_dir / "records.jsonl"):
        lanes = rec["lanes"]
        lane_name, lane_rec, leaf = selected_lane(lanes)
        case = tool_case(rec)
        output = str(lane_rec.get("output", "") or json.dumps(lane_rec["domain_validation"].get("parsed_plan", {})))
        original = validate_tool_plan(case, output)
        rows = []
        for mutation in mutate_tool_output(case, output):
            result = validate_tool_plan(case, mutation["output"])
            row = {
                "mutation": mutation["mutation"],
                "expected_failure_reason": mutation["expected_failure_reason"],
                "passed_after_mutation": result["passed"],
                "score_after_mutation": result["score"],
                "failed_checks": [check["name"] for check in result["checks"] if not check["passed"]],
            }
            rows.append(row)
            if result["passed"]:
                false_positives.append({"task_id": rec["task_id"], "mutation": mutation["mutation"], "lane": lane_name})
        cases.append({
            "task_id": rec["task_id"],
            "selected_lane": lane_name,
            "selected_leaf": leaf,
            "original_passed": original["passed"],
            "original_score": original["score"],
            "mutations": rows,
        })
    total_mutations = sum(len(case["mutations"]) for case in cases)
    caught = sum(not row["passed_after_mutation"] for case in cases for row in case["mutations"])
    return {
        "domain": run["domain"],
        "run_dir": str(run_dir),
        "n_cases": len(cases),
        "mutation_count": total_mutations,
        "caught_mutations": caught,
        "false_positive_mutations": false_positives,
        "skipped": [],
        "cases": cases,
    }


def audit_matrix(matrix: dict[str, Any]) -> dict[str, Any]:
    runs = []
    for run in matrix["runs"]:
        run_dir = Path(run["run_dir"])
        first = load_jsonl(run_dir / "records.jsonl")[0]
        if "base_tool" in first.get("lanes", {}):
            runs.append(audit_tool_run(run))
        else:
            runs.append(audit_normal_run(run))

    mutation_count = sum(run["mutation_count"] for run in runs)
    caught = sum(run["caught_mutations"] for run in runs)
    false_positives = [
        {**fp, "domain": run["domain"]}
        for run in runs
        for fp in run["false_positive_mutations"]
    ]
    original_failures = [
        {"domain": run["domain"], "task_id": case["task_id"], "selected_lane": case["selected_lane"]}
        for run in runs
        for case in run["cases"]
        if not case["original_passed"]
    ]
    passed = mutation_count > 0 and caught == mutation_count and not false_positives and not original_failures
    return {
        "status": "evaluator_falsification_passed" if passed else "evaluator_falsification_failed",
        "passed": passed,
        "aggregate": {
            "runs": len(runs),
            "cases": sum(run["n_cases"] for run in runs),
            "mutation_count": mutation_count,
            "caught_mutations": caught,
            "false_positive_mutations": len(false_positives),
            "original_selected_validation_failures": len(original_failures),
        },
        "false_positive_mutations": false_positives,
        "original_selected_validation_failures": original_failures,
        "runs": runs,
        "caveat": (
            "This is deterministic mutation/falsification over current validators. "
            "It proves the gates catch these corruption classes; it does not replace blind human/expert review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    agg = payload["aggregate"]
    lines = [
        "# Evaluator Falsification Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Runs: `{agg['runs']}`",
        f"- Cases: `{agg['cases']}`",
        f"- Mutations caught: `{agg['caught_mutations']}/{agg['mutation_count']}`",
        f"- False-positive mutations: `{agg['false_positive_mutations']}`",
        f"- Original selected validation failures: `{agg['original_selected_validation_failures']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Runs",
        "",
        "| domain | cases | mutations caught | false positives | skipped |",
        "|---|---:|---:|---:|---:|",
    ]
    for run in payload["runs"]:
        lines.append(
            f"| `{run['domain']}` | {run['n_cases']} | "
            f"{run['caught_mutations']}/{run['mutation_count']} | "
            f"{len(run['false_positive_mutations'])} | {len(run['skipped'])} |"
        )
    if payload["false_positive_mutations"]:
        lines.extend(["", "## False-Positive Mutations", ""])
        for item in payload["false_positive_mutations"]:
            lines.append(f"- `{item['domain']}` `{item['task_id']}` `{item['mutation']}` on `{item['lane']}`")
    lines.extend(["", "## Mutation Types", ""])
    counts: dict[str, int] = {}
    for run in payload["runs"]:
        for case in run["cases"]:
            for row in case["mutations"]:
                counts[row["mutation"]] = counts.get(row["mutation"], 0) + 1
    for name, count in sorted(counts.items()):
        lines.append(f"- `{name}`: `{count}`")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = audit_matrix(load_json(Path(args.matrix)))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
