"""Audit open-ended selected outputs under wrong-source fact/citation mutations."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_trial import validate_domain_output
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_trial import validate_domain_output


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
DEFAULT_OUT = "docs/runs/v57_open_ended_source_mutation_audit_20260630.json"
TEXTUAL_LANE_PREFERENCE = (
    "production_selected",
    "full_selected",
    "full_with_adapter_selected",
    "full_constrained_repaired",
    "full_with_adapter_constrained_repaired",
    "full_sql_tool",
    "full_with_adapter_sql_tool",
    "full",
    "full_with_adapter",
)
DECOY_SOURCE_LABELS = [
    "[Unrelated Manual]",
    "[Wrong Source]",
    "[Generic Guide]",
    "[Decoy Handbook]",
]


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def _contains(text: str, needle: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(needle)}(?![a-z0-9])", text, flags=re.I) is not None


def _replace_literal(text: str, old: str, new: str) -> tuple[str, int]:
    if not old or old.lower() == new.lower():
        return text, 0
    mutated, count = re.subn(re.escape(old), new, text, flags=re.I)
    return mutated, count


def _is_source_label(term: Any) -> bool:
    value = str(term).strip()
    return value.startswith("[") and value.endswith("]")


def _is_source_fact(term: Any) -> bool:
    value = str(term).strip()
    if not value or _is_source_label(value):
        return False
    if not re.search(r"\d", value):
        return False
    # IDs alone are often case labels, not source facts.
    if re.fullmatch(r"[A-Z]+-\d+", value):
        return False
    return True


def _source_label_decoy(idx: int) -> str:
    return DECOY_SOURCE_LABELS[idx % len(DECOY_SOURCE_LABELS)]


def mutate_source_backed_terms(task: dict[str, Any], text: str) -> tuple[str, list[dict[str, Any]]]:
    mutated = text
    mutations: list[dict[str, Any]] = []
    label_idx = 0

    for term in task.get("must_include", []):
        if not _is_source_label(term) or not _contains(mutated, str(term)):
            continue
        decoy = _source_label_decoy(label_idx)
        label_idx += 1
        mutated, count = _replace_literal(mutated, str(term), decoy)
        if count:
            mutations.append({
                "kind": "source_label_swap",
                "old": str(term),
                "new": decoy,
                "count": count,
            })

    for fact in task.get("expected_facts", []):
        accepted = [str(item) for item in fact.get("accepted_any", []) if str(item).strip()]
        forbidden = [str(item) for item in fact.get("forbidden_any", []) if str(item).strip()]
        if not accepted:
            continue
        replacement = forbidden[0] if forbidden else f"wrong-source-{accepted[0]}"
        for accepted_value in accepted:
            if not _contains(mutated, accepted_value):
                continue
            mutated, count = _replace_literal(mutated, accepted_value, replacement)
            if count:
                mutations.append({
                    "kind": "expected_fact_swap",
                    "fact": fact.get("name", "expected_fact"),
                    "old": accepted_value,
                    "new": replacement,
                    "count": count,
                })
                break

    numeric_terms_mutated = 0
    for term in task.get("must_include", []):
        if numeric_terms_mutated >= 3:
            break
        if not _is_source_fact(term) or not _contains(mutated, str(term)):
            continue
        replacement = "999-source-decoy" if re.search(r"\d", str(term)) else "wrong-source-decoy"
        mutated, count = _replace_literal(mutated, str(term), replacement)
        if count:
            numeric_terms_mutated += 1
            mutations.append({
                "kind": "numeric_source_fact_swap",
                "old": str(term),
                "new": replacement,
                "count": count,
            })

    for options in task.get("must_include_any", []):
        if not isinstance(options, list):
            continue
        for option in options:
            if not _is_source_fact(option) or not _contains(mutated, str(option)):
                continue
            mutated, count = _replace_literal(mutated, str(option), "999-source-decoy")
            if count:
                mutations.append({
                    "kind": "any_source_fact_swap",
                    "old": str(option),
                    "new": "999-source-decoy",
                    "count": count,
                })
                break

    return mutated, mutations


def _is_textual(text: str) -> bool:
    stripped = text.lstrip()
    return bool(stripped) and not stripped.startswith("%PDF") and len(stripped) > 40


def _lane_artifact_clean(lane: dict[str, Any]) -> bool:
    validation = lane.get("artifact_validation")
    return not bool(validation and validation.get("passed") is False)


def pick_clean_textual_lane(task: dict[str, Any], lanes: dict[str, Any]) -> tuple[str | None, dict[str, Any] | None, dict[str, Any] | None]:
    for lane_name in TEXTUAL_LANE_PREFERENCE:
        lane = lanes.get(lane_name)
        if not lane:
            continue
        text = lane.get("deliverable") or ""
        if not _is_textual(text):
            continue
        if not lane.get("domain_validation", {}).get("passed"):
            continue
        if not _lane_artifact_clean(lane):
            continue
        clean_validation = validate_domain_output(task, text, lane.get("artifacts") or {})
        if clean_validation.get("passed"):
            return lane_name, lane, clean_validation
    return None, None, None


def _domain_runs(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    runs = []
    for matrix_run in matrix.get("runs", []):
        run_dir = Path(matrix_run["run_dir"])
        manifest_path = run_dir / "manifest_snapshot.json"
        records_path = run_dir / "records.jsonl"
        if not manifest_path.exists() or not records_path.exists():
            continue
        manifest = json.loads(manifest_path.read_text())
        pack_dir = Path(manifest.get("pack", ""))
        heldout_path = pack_dir / "heldout_tasks.json"
        if not heldout_path.exists():
            continue
        tasks = json.loads(heldout_path.read_text()).get("tasks", [])
        # V55 covers decision/extraction domains. V57 targets open-ended/textual domains.
        if all(task.get("decision_validation") for task in tasks):
            continue
        runs.append({
            "domain": matrix_run["domain"],
            "run_dir": str(run_dir),
            "pack_dir": str(pack_dir),
            "tasks": {task["id"]: task for task in tasks if not task.get("decision_validation")},
            "records": load_jsonl(records_path),
        })
    return runs


def audit_open_ended_source_mutations(
    matrix_path: Path,
    *,
    min_cases: int = 10,
) -> dict[str, Any]:
    matrix = json.loads(matrix_path.read_text())
    runs = _domain_runs(matrix)
    cases = []
    exclusions = []
    for run in runs:
        tasks = run["tasks"]
        for record in run["records"]:
            task = tasks.get(record.get("task_id"))
            if not task:
                continue
            lane_name, lane, clean_validation = pick_clean_textual_lane(task, record.get("lanes", {}))
            if not lane:
                exclusions.append({
                    "domain": run["domain"],
                    "task_id": record.get("task_id"),
                    "reason": "no_clean_textual_lane",
                })
                continue
            text = lane.get("deliverable") or ""
            mutated_text, mutations = mutate_source_backed_terms(task, text)
            mutated_validation = validate_domain_output(task, mutated_text, lane.get("artifacts") or {})
            failed_checks = [
                item.get("name")
                for item in mutated_validation.get("checks", [])
                if not item.get("passed")
            ]
            cases.append({
                "domain": run["domain"],
                "task_id": record.get("task_id"),
                "selected_textual_lane": lane_name,
                "clean_score": clean_validation.get("score") if clean_validation else None,
                "clean_passed": bool(clean_validation and clean_validation.get("passed")),
                "mutations_applied": len(mutations),
                "mutation_kinds": sorted({item["kind"] for item in mutations}),
                "mutated_score": mutated_validation.get("score"),
                "mutated_passed": bool(mutated_validation.get("passed")),
                "mutated_issues": mutated_validation.get("issues", [])[:12],
                "failed_checks": failed_checks[:20],
                "mutations": mutations[:12],
            })

    mutated_passes = [case for case in cases if case["mutated_passed"]]
    no_mutation = [case for case in cases if case["mutations_applied"] == 0]
    clean_failures = [case for case in cases if not case["clean_passed"]]
    source_failures = [
        case for case in cases
        if any(
            str(name).startswith(("include_", "fact_", "no_conflict_", "include_any_"))
            for name in case["failed_checks"]
        )
    ]
    summary = {
        "runs": len(runs),
        "domains": [run["domain"] for run in runs],
        "cases": len(cases),
        "exclusions": len(exclusions),
        "clean_passes": len(cases) - len(clean_failures),
        "mutated_passes": len(mutated_passes),
        "cases_with_mutations": len(cases) - len(no_mutation),
        "source_fact_or_citation_failures": len(source_failures),
        "mean_mutated_score": round(sum(float(case["mutated_score"]) for case in cases) / len(cases), 3) if cases else None,
        "max_mutated_score": round(max(float(case["mutated_score"]) for case in cases), 3) if cases else None,
    }
    checks = [
        check(
            "open_ended_textual_cases_present",
            len(cases) >= min_cases,
            {"cases": len(cases), "minimum": min_cases, "domains": summary["domains"], "exclusions": exclusions},
        ),
        check(
            "clean_textual_lanes_revalidate",
            not clean_failures and bool(cases),
            {"clean_passes": summary["clean_passes"], "cases": len(cases), "failures": clean_failures[:10]},
        ),
        check(
            "source_mutations_applied_every_case",
            not no_mutation and bool(cases),
            {"cases_with_mutations": summary["cases_with_mutations"], "cases": len(cases), "no_mutation": no_mutation[:10]},
        ),
        check(
            "mutated_outputs_fail_validation",
            not mutated_passes and bool(cases),
            {"mutated_passes": len(mutated_passes), "examples": mutated_passes[:10]},
        ),
        check(
            "source_fact_or_citation_failures_observed",
            len(source_failures) == len(cases) and bool(cases),
            {
                "source_fact_or_citation_failures": len(source_failures),
                "cases": len(cases),
            },
            "This confirms the mutation tripped source/fact/citation checks, not only incidental formatting checks.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "open_ended_source_mutation_passed" if passed else "open_ended_source_mutation_failed",
        "passed": passed,
        "goal_complete": False,
        "matrix_path": str(matrix_path),
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "exclusions": exclusions,
        "caveat": (
            "This is a mutation-based wrong-source/fact/citation control over clean textual selected lanes. "
            "It is not a fresh wrong-source generation run and does not replace real-user evidence or human review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Open-Ended Source Mutation Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Matrix: `{payload['matrix_path']}`",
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
        "## Cases",
        "",
        "| domain | task | lane | mutations | mutated score | passed | failure kinds |",
        "|---|---|---|---:|---:|---|---|",
    ])
    for case in payload["cases"]:
        failure_kinds = ", ".join(case["failed_checks"][:5])
        lines.append(
            f"| `{case['domain']}` | `{case['task_id']}` | `{case['selected_textual_lane']}` "
            f"| {case['mutations_applied']} | {case['mutated_score']:.3f} "
            f"| `{case['mutated_passed']}` | {failure_kinds} |"
        )
    if payload["exclusions"]:
        lines.extend(["", "## Exclusions", ""])
        for item in payload["exclusions"]:
            lines.append(f"- `{item['domain']}::{item['task_id']}`: {item['reason']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--min-cases", type=int, default=10)
    args = ap.parse_args()

    payload = audit_open_ended_source_mutations(Path(args.matrix), min_cases=args.min_cases)
    out = Path(args.out)
    _write_json(payload, out)
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "summary": payload["summary"]}, indent=2))


if __name__ == "__main__":
    main()
