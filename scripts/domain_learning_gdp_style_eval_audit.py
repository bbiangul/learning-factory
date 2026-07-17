"""Audit whether the domain-learning matrix uses GDP-style held-out eval cases."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_eval_surface_coverage_audit import validation_categories
    from scripts.domain_learning_matrix_breadth_audit import family, selected_lane, source_modalities
    from scripts.domain_learning_proof_matrix import lane_passed
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_eval_surface_coverage_audit import validation_categories  # type: ignore
    from domain_learning_matrix_breadth_audit import family, selected_lane, source_modalities  # type: ignore
    from domain_learning_proof_matrix import lane_passed  # type: ignore


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
CORE_SURFACE_CATEGORIES = {"artifact", "structure", "source_fact", "safety_forbidden"}
EXECUTABLE_CATEGORIES = {"sql_execution", "decision_execution", "spreadsheet_execution"}
ACTION_VERBS = re.compile(r"\b(prepare|create|write|draft|produce|build|return|include)\b", re.IGNORECASE)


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


def is_tool_contract_domain(domain: str) -> bool:
    return domain.startswith("tool_call_lora_probe_")


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9_'-]+", text or "")


def task_has_source_label(task: dict[str, Any], manifest: dict[str, Any]) -> bool:
    task_blob = json.dumps(task, sort_keys=True)
    return bool(manifest.get("source_hashes")) and (
        ("[" in task_blob and "]" in task_blob)
        or "cite" in task_blob.lower()
        or "use the" in task_blob.lower()
    )


def task_has_numeric_or_case_facts(task: dict[str, Any]) -> bool:
    task_blob = json.dumps(task, sort_keys=True)
    return bool(re.search(r"\d", task_blob)) or any(
        task.get(name)
        for name in ("expected_facts", "decision_validation", "spreadsheet_validation", "sql_validation")
    )


def task_has_structured_eval_hooks(task: dict[str, Any]) -> bool:
    return any(
        task.get(name)
        for name in (
            "required_sections",
            "table_columns",
            "expected_facts",
            "decision_validation",
            "spreadsheet_validation",
            "sql_validation",
        )
    )


def training_blob(pack_dir: Path) -> str:
    path = pack_dir / "training_examples.jsonl"
    return path.read_text(errors="ignore") if path.exists() else ""


def heldout_tasks(pack_dir: Path) -> dict[str, dict[str, Any]]:
    path = pack_dir / "heldout_tasks.json"
    if not path.exists():
        return {}
    payload = load_json(path)
    return {task.get("id"): task for task in payload.get("tasks", []) if task.get("id")}


def no_exact_training_overlap(task: dict[str, Any], train_text: str) -> bool:
    prompt = (task.get("prompt") or "").strip()
    task_id = (task.get("id") or "").strip()
    return bool(prompt) and prompt not in train_text and bool(task_id) and task_id not in train_text


def base_lane(rec: dict[str, Any]) -> dict[str, Any]:
    return rec["lanes"]["base_tool"] if "base_tool" in rec["lanes"] else rec["lanes"]["base"]


def requested_artifacts(task: dict[str, Any], rec: dict[str, Any], selected_rec: dict[str, Any]) -> set[str]:
    artifacts = set(task.get("requested_artifacts") or [])
    artifacts.update(selected_rec.get("artifact_validation", {}).get("requested_artifacts", []) or [])
    artifacts.update(selected_rec.get("artifacts", {}).keys())
    artifacts.update(rec.get("requested_artifacts") or [])
    return artifacts


def case_card(
    *,
    domain: str,
    rec: dict[str, Any],
    task: dict[str, Any],
    manifest: dict[str, Any],
    pack_dir: Path,
    train_text: str,
    min_prompt_words: int,
    min_rubric_items: int,
    min_selected_check_count: int,
    max_base_score: float,
) -> dict[str, Any]:
    selected_name, selected_rec = selected_lane(rec)
    selected_validation = selected_rec.get("domain_validation", {})
    selected_categories = validation_categories(selected_validation)
    executable_categories = sorted(selected_categories & EXECUTABLE_CATEGORIES)
    base_validation = base_lane(rec).get("domain_validation", {})
    rubric = rec.get("rubric") or task.get("rubric") or []
    prompt = rec.get("prompt") or task.get("prompt") or ""
    artifacts = requested_artifacts(task, rec, selected_rec)
    selection_policy = f"{manifest.get('selection_policy', '')} {load_json(pack_dir / 'heldout_tasks.json').get('selection_policy', '') if (pack_dir / 'heldout_tasks.json').exists() else ''}".lower()
    leakage = manifest.get("leakage_policy", {})
    criteria = {
        "task_schema_present": bool(task),
        "frozen_heldout_policy": "held-out" in selection_policy
        and "frozen" in selection_policy
        and leakage.get("train_on_heldout_prompts") is False,
        "no_exact_training_overlap": no_exact_training_overlap(task, train_text),
        "professional_workflow_prompt": len(words(prompt)) >= min_prompt_words and bool(ACTION_VERBS.search(prompt)),
        "requested_user_artifact": bool(artifacts),
        "source_grounded": task_has_source_label(task, manifest),
        "rubric_depth": len(rubric) >= min_rubric_items,
        "structured_eval_hooks": task_has_structured_eval_hooks(task),
        "domain_specific_facts": task_has_numeric_or_case_facts(task),
        "negative_constraints": bool(task.get("forbidden_terms")),
        "selected_validator_surface": CORE_SURFACE_CATEGORIES.issubset(selected_categories)
        and len(selected_validation.get("checks", [])) >= min_selected_check_count,
        "selected_passed": lane_passed(selected_rec),
        "base_is_deliberately_weak": not bool(base_validation.get("passed"))
        and (base_validation.get("score") is None or base_validation.get("score") <= max_base_score),
    }
    return {
        "domain": domain,
        "family": family(domain),
        "task_id": rec.get("task_id"),
        "title": rec.get("title"),
        "selected_lane": selected_name,
        "prompt_words": len(words(prompt)),
        "rubric_items": len(rubric),
        "artifact_types": sorted(artifacts),
        "selected_check_count": len(selected_validation.get("checks", [])),
        "selected_categories": sorted(selected_categories),
        "executable_categories": executable_categories,
        "base_score": base_validation.get("score"),
        "base_passed": bool(base_validation.get("passed")),
        "criteria": criteria,
        "gdp_style_ready": all(criteria.values()),
    }


def audit_gdp_style_eval_cases(
    matrix: dict[str, Any],
    *,
    min_non_tool_cases: int = 24,
    min_non_tool_families: int = 6,
    min_open_ended_cases: int = 8,
    min_executable_cases: int = 16,
    min_artifact_types: int = 3,
    min_prompt_words: int = 40,
    min_rubric_items: int = 5,
    min_selected_check_count: int = 8,
    max_base_score: float = 0.60,
) -> dict[str, Any]:
    run_cards = []
    cases = []
    skipped_tool_runs = []
    for matrix_run in matrix.get("runs", []):
        domain = matrix_run.get("domain", "")
        run_dir = Path(matrix_run["run_dir"])
        records = load_jsonl(run_dir / "records.jsonl")
        if is_tool_contract_domain(domain):
            skipped_tool_runs.append({"domain": domain, "cases": len(records), "run_dir": str(run_dir)})
            continue

        manifest_path = run_dir / "manifest_snapshot.json"
        manifest = load_json(manifest_path) if manifest_path.exists() else {}
        pack_dir = Path(manifest.get("pack", ""))
        tasks = heldout_tasks(pack_dir)
        train_text = training_blob(pack_dir)
        run_cases = [
            case_card(
                domain=domain,
                rec=rec,
                task=tasks.get(rec.get("task_id"), {}),
                manifest=manifest,
                pack_dir=pack_dir,
                train_text=train_text,
                min_prompt_words=min_prompt_words,
                min_rubric_items=min_rubric_items,
                min_selected_check_count=min_selected_check_count,
                max_base_score=max_base_score,
            )
            for rec in records
        ]
        run_cards.append({
            "domain": domain,
            "family": family(domain),
            "run_dir": str(run_dir),
            "pack": str(pack_dir),
            "cases": len(run_cases),
            "source_modalities": sorted(source_modalities(run_dir, domain)),
            "gdp_style_ready": sum(case["gdp_style_ready"] for case in run_cases),
            "artifact_types": sorted({kind for case in run_cases for kind in case["artifact_types"]}),
            "executable_cases": sum(bool(case["executable_categories"]) for case in run_cases),
        })
        cases.extend(run_cases)

    matrix_agg = matrix.get("aggregate", {})
    failures = [case for case in cases if not case["gdp_style_ready"]]
    families = sorted({case["family"] for case in cases})
    artifact_types = sorted({kind for case in cases for kind in case["artifact_types"]})
    executable_cases = [case for case in cases if case["executable_categories"]]
    open_ended_cases = [case for case in cases if not case["executable_categories"]]
    criteria_counts = Counter(
        name
        for case in cases
        for name, passed in case["criteria"].items()
        if passed
    )
    summary = {
        "matrix_runs": matrix_agg.get("n_runs"),
        "matrix_cases": matrix_agg.get("n_cases"),
        "non_tool_runs": len(run_cards),
        "non_tool_cases": len(cases),
        "tool_contract_runs_skipped": len(skipped_tool_runs),
        "tool_contract_cases_skipped": sum(run["cases"] for run in skipped_tool_runs),
        "families": families,
        "artifact_types": artifact_types,
        "source_modalities": sorted({modality for run in run_cards for modality in run["source_modalities"]}),
        "gdp_style_ready_cases": len(cases) - len(failures),
        "open_ended_cases": len(open_ended_cases),
        "executable_cases": len(executable_cases),
        "min_prompt_words": min((case["prompt_words"] for case in cases), default=0),
        "min_rubric_items": min((case["rubric_items"] for case in cases), default=0),
        "max_base_score": max((case["base_score"] or 0 for case in cases), default=0),
        "criteria_counts": dict(sorted(criteria_counts.items())),
    }
    checks = [
        check(
            "non_tool_case_breadth_is_gdp_style_sized",
            summary["non_tool_cases"] >= min_non_tool_cases and len(families) >= min_non_tool_families,
            {
                "non_tool_cases": summary["non_tool_cases"],
                "min_non_tool_cases": min_non_tool_cases,
                "families": families,
                "min_non_tool_families": min_non_tool_families,
            },
        ),
        check(
            "case_level_gdp_style_criteria_pass",
            not failures and bool(cases),
            {
                "ready_cases": summary["gdp_style_ready_cases"],
                "cases": summary["non_tool_cases"],
                "failures": [
                    {
                        "domain": case["domain"],
                        "task_id": case["task_id"],
                        "failed_criteria": [
                            name for name, passed in case["criteria"].items() if not passed
                        ],
                    }
                    for case in failures[:10]
                ],
            },
        ),
        check(
            "mixed_open_ended_and_executable_work",
            len(open_ended_cases) >= min_open_ended_cases and len(executable_cases) >= min_executable_cases,
            {
                "open_ended_cases": len(open_ended_cases),
                "min_open_ended_cases": min_open_ended_cases,
                "executable_cases": len(executable_cases),
                "min_executable_cases": min_executable_cases,
                "executable_category_counts": dict(
                    Counter(cat for case in executable_cases for cat in case["executable_categories"])
                ),
            },
        ),
        check(
            "artifact_and_source_breadth_match_work_sample_claim",
            len(artifact_types) >= min_artifact_types and bool(summary["source_modalities"]),
            {
                "artifact_types": artifact_types,
                "min_artifact_types": min_artifact_types,
                "source_modalities": summary["source_modalities"],
            },
        ),
        check(
            "weak_base_and_clean_selected_are_visible_per_case",
            all(case["criteria"]["base_is_deliberately_weak"] and case["criteria"]["selected_passed"] for case in cases),
            {
                "max_base_score": summary["max_base_score"],
                "max_allowed_base_score": max_base_score,
                "selected_ready_cases": sum(case["criteria"]["selected_passed"] for case in cases),
                "cases": len(cases),
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "gdp_style_eval_cases_verified" if passed else "gdp_style_eval_cases_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "cases": cases,
        "skipped_tool_contract_runs": skipped_tool_runs,
        "caveat": (
            "This verifies GDP-style structure of local/synthetic held-out domain work samples. "
            "It does not replace external GDPval, real-user material, or blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# GDP-Style Eval Case Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Summary",
        "",
        f"- Non-tool runs: {summary['non_tool_runs']}",
        f"- Non-tool cases: {summary['non_tool_cases']}",
        f"- GDP-style ready cases: {summary['gdp_style_ready_cases']}",
        f"- Families: {', '.join(summary['families'])}",
        f"- Artifact types: {', '.join(summary['artifact_types'])}",
        f"- Source modalities: {', '.join(summary['source_modalities'])}",
        f"- Open-ended cases: {summary['open_ended_cases']}",
        f"- Executable cases: {summary['executable_cases']}",
        f"- Tool-contract runs skipped as supporting probes: {summary['tool_contract_runs_skipped']}",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 320:
            evidence = evidence[:317] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Case Failures", ""])
    failures = [case for case in payload["cases"] if not case["gdp_style_ready"]]
    if not failures:
        lines.append("- None.")
    else:
        for case in failures:
            failed = [name for name, passed in case["criteria"].items() if not passed]
            lines.append(f"- `{case['domain']}::{case['task_id']}` failed: {', '.join(failed)}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-non-tool-cases", type=int, default=24)
    ap.add_argument("--min-non-tool-families", type=int, default=6)
    ap.add_argument("--min-open-ended-cases", type=int, default=8)
    ap.add_argument("--min-executable-cases", type=int, default=16)
    ap.add_argument("--min-artifact-types", type=int, default=3)
    ap.add_argument("--min-prompt-words", type=int, default=40)
    ap.add_argument("--min-rubric-items", type=int, default=5)
    ap.add_argument("--min-selected-check-count", type=int, default=8)
    ap.add_argument("--max-base-score", type=float, default=0.60)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_gdp_style_eval_cases(
        load_json(Path(args.matrix)),
        min_non_tool_cases=args.min_non_tool_cases,
        min_non_tool_families=args.min_non_tool_families,
        min_open_ended_cases=args.min_open_ended_cases,
        min_executable_cases=args.min_executable_cases,
        min_artifact_types=args.min_artifact_types,
        min_prompt_words=args.min_prompt_words,
        min_rubric_items=args.min_rubric_items,
        min_selected_check_count=args.min_selected_check_count,
        max_base_score=args.max_base_score,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
