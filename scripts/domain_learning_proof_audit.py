"""Audit a domain-learning proof matrix against the learning-factory goal."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


PRODUCTION_LEAF_LANES = {
    "full_constrained_repaired",
    "full_with_adapter_constrained_repaired",
    "full_decision_tool",
    "full_with_adapter_decision_tool",
    "full_sql_tool",
    "full_with_adapter_sql_tool",
    "full_extracted_decision_tool",
    "full_with_adapter_extracted_decision_tool",
    "source_tool_induced_guard",
    "adapter_source_tool_induced_guard",
    "source_tool_numeric_guard",
    "adapter_source_tool_numeric_guard",
}


def domain_family(domain: str) -> str:
    return re.sub(r"_seed\d+$", "", domain)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def training_text(pack_dir: Path) -> str:
    path = pack_dir / "training_examples.jsonl"
    parts = []
    for row in load_jsonl(path):
        parts.append(json.dumps(row, sort_keys=True))
    return "\n".join(parts).lower()


def heldout_tasks(pack_dir: Path) -> list[dict[str, Any]]:
    return json.loads((pack_dir / "heldout_tasks.json").read_text())["tasks"]


def task_has_gdp_style_surface(task: dict[str, Any]) -> bool:
    return bool(task.get("requested_artifacts")) and bool(
        task.get("required_sections")
        or task.get("table_columns")
        or task.get("sql_validation")
        or task.get("decision_validation")
        or task.get("expected_facts")
        or task.get("must_include")
    )


def audit_heldout_split(pack_dir: Path, records: list[dict[str, Any]]) -> dict[str, Any]:
    tasks = heldout_tasks(pack_dir)
    heldout_by_id = {task["id"]: task for task in tasks}
    train_text = training_text(pack_dir)
    leaks: list[dict[str, str]] = []
    unknown_record_tasks = []
    missing_record_tasks = []

    for rec in records:
        task_id = rec["task_id"]
        task = heldout_by_id.get(task_id)
        if task is None:
            unknown_record_tasks.append(task_id)
            continue
        probes = {
            "task_id": task_id,
            "title": task.get("title", ""),
            "prompt": task.get("prompt", ""),
        }
        for probe_name, value in probes.items():
            value = str(value).strip()
            if value and value.lower() in train_text:
                leaks.append({"task_id": task_id, "field": probe_name, "value": value[:160]})

    record_ids = {rec["task_id"] for rec in records}
    duplicate_record_tasks = sorted(
        task_id
        for task_id in record_ids
        if sum(1 for rec in records if rec["task_id"] == task_id) > 1
    )
    missing_record_tasks = [task_id for task_id in heldout_by_id if task_id not in record_ids]
    gdp_style_failures = [
        task["id"]
        for task in tasks
        if task["id"] in record_ids and not task_has_gdp_style_surface(task)
    ]

    return {
        "pack_dir": str(pack_dir),
        "heldout_tasks": len(tasks),
        "record_tasks": len(records),
        "unknown_record_tasks": unknown_record_tasks,
        "missing_record_tasks": missing_record_tasks,
        "duplicate_record_tasks": duplicate_record_tasks,
        "training_leaks": leaks,
        "gdp_style_surface_failures": gdp_style_failures,
        "passed": (
            not unknown_record_tasks
            and not missing_record_tasks
            and not duplicate_record_tasks
            and not leaks
            and not gdp_style_failures
        ),
    }


def audit_tool_contract_split(run_dir: Path, records: list[dict[str, Any]]) -> dict[str, Any]:
    config_path = run_dir / "probe_config.json"
    if not config_path.exists():
        return {
            "run_dir": str(run_dir),
            "passed": False,
            "reason": "missing_probe_config",
        }
    config = json.loads(config_path.read_text())
    train_ids = set(config.get("train_ids", []))
    heldout_ids = set(config.get("heldout_ids", []))
    record_ids = {rec["task_id"] for rec in records}
    overlap = sorted(train_ids & heldout_ids)
    unknown_record_tasks = sorted(record_ids - heldout_ids)
    missing_record_tasks = sorted(heldout_ids - record_ids)
    duplicate_record_tasks = sorted(
        task_id
        for task_id in record_ids
        if sum(1 for rec in records if rec["task_id"] == task_id) > 1
    )
    gdp_style_surface_failures = [
        rec["task_id"]
        for rec in records
        if not rec.get("prompt")
        or not rec.get("expected_input")
        or not rec.get("expected_result")
        or "base_tool" not in rec.get("lanes", {})
    ]
    return {
        "run_dir": str(run_dir),
        "train_tasks": len(train_ids),
        "heldout_tasks": len(heldout_ids),
        "record_tasks": len(record_ids),
        "train_heldout_overlap": overlap,
        "unknown_record_tasks": unknown_record_tasks,
        "missing_record_tasks": missing_record_tasks,
        "duplicate_record_tasks": duplicate_record_tasks,
        "gdp_style_surface_failures": gdp_style_surface_failures,
        "passed": (
            not overlap
            and not unknown_record_tasks
            and not missing_record_tasks
            and not duplicate_record_tasks
            and not gdp_style_surface_failures
        ),
    }


def add_check(checks: list[dict[str, Any]], name: str, passed: bool, evidence: Any, caveat: str = "") -> None:
    checks.append({
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    })


def audit_matrix(matrix: dict[str, Any], pack_root: Path) -> dict[str, Any]:
    agg = matrix["aggregate"]
    runs = matrix["runs"]
    checks: list[dict[str, Any]] = []
    unique_domains = sorted({domain_family(str(run["domain"])) for run in runs})

    add_check(
        checks,
        "coverage_5_domains_20_cases",
        len(unique_domains) >= 5 and agg["n_cases"] >= 20,
        {"n_runs": agg["n_runs"], "n_cases": agg["n_cases"], "unique_domain_families": unique_domains},
    )
    add_check(
        checks,
        "base_is_weaker_than_factory",
        agg["base_mean"] <= 0.60
        and agg["user_selected_delta_vs_base"] >= 0.20
        and agg["user_selected_wins_vs_base"] == agg["n_cases"],
        {
            "base_mean": agg["base_mean"],
            "user_selected_mean": agg["user_selected_mean"],
            "delta": agg["user_selected_delta_vs_base"],
            "wins": agg["user_selected_wins_vs_base"],
            "cases": agg["n_cases"],
        },
    )
    add_check(
        checks,
        "production_clean_all_current_synthetic_cases",
        agg["production_clean_runs"] == agg["n_runs"]
        and agg["production_clean_cases"] == agg["n_cases"],
        {
            "production_clean_runs": agg["production_clean_runs"],
            "n_runs": agg["n_runs"],
            "production_clean_cases": agg["production_clean_cases"],
            "n_cases": agg["n_cases"],
        },
        caveat="Local validator-clean does not equal human/expert-certified quality.",
    )
    add_check(
        checks,
        "weights_exercised_but_not_promoted",
        agg["weights_promoted_runs"] == 0
        and all("adapter_only" in run["lane_means"] for run in runs)
        and all("adapter_tools" in run["lane_means"] for run in runs),
        {
            "weights_promoted_runs": agg["weights_promoted_runs"],
            "runs_with_adapter_only": sum("adapter_only" in run["lane_means"] for run in runs),
            "runs_with_adapter_tools": sum("adapter_tools" in run["lane_means"] for run in runs),
        },
        caveat="This proves measured rejection, not weights-positive learning.",
    )
    add_check(
        checks,
        "source_rag_layer_exercised",
        sum("source_grounded" in run["lane_means"] for run in runs) >= 4,
        {
            "runs_with_source_grounded": sum("source_grounded" in run["lane_means"] for run in runs),
            "n_runs": agg["n_runs"],
        },
    )
    add_check(
        checks,
        "tools_layer_exercised",
        all("tools_only" in run["lane_means"] for run in runs),
        {"runs_with_tools_only": sum("tools_only" in run["lane_means"] for run in runs)},
    )
    selected_leaf_sources = {
        source
        for run in runs
        for source in run.get("selected_from_counts", {})
    }
    add_check(
        checks,
        "repair_selection_layers_drive_production_route",
        bool(selected_leaf_sources)
        and selected_leaf_sources.issubset(PRODUCTION_LEAF_LANES),
        {"selected_leaf_sources": sorted(selected_leaf_sources)},
    )

    split_audits = []
    for run in runs:
        run_dir = Path(run["run_dir"])
        records = load_jsonl(run_dir / "records.jsonl")
        pack_dir = pack_root / run["domain"]
        if pack_dir.exists():
            split_audits.append(audit_heldout_split(pack_dir, records))
        elif records and "base_tool" in records[0].get("lanes", {}):
            split_audits.append(audit_tool_contract_split(run_dir, records))
        else:
            split_audits.append({
                "run_dir": str(run_dir),
                "pack_dir": str(pack_dir),
                "passed": False,
                "reason": "missing_pack_dir",
            })
    add_check(
        checks,
        "heldout_split_hygiene",
        all(item["passed"] for item in split_audits),
        split_audits,
        caveat="Exact prompt/title/task-id leakage check; it does not prove absence of all semantic overlap.",
    )

    gate_failures = {
        run["domain"]: run["gate"]
        for run in runs
        if (
            run["gate"].get("production_artifact_failure_tasks", run["gate"].get("artifact_failure_tasks"))
            or run["gate"].get("production_executable_failure_tasks", run["gate"].get("executable_failure_tasks"))
            or run["gate"].get("production_strict_failure_tasks")
            or run["gate"].get("production_meta_failure_tasks", run["gate"].get("meta_failure_tasks"))
            or not run["gate"].get("production_quality_gate_passed")
        )
    }
    add_check(
        checks,
        "no_production_gate_failure_counts",
        not gate_failures,
        gate_failures,
    )

    passed = all(check["passed"] for check in checks)
    return {
        "passed": passed,
        "status": "synthetic_system_proof_verified" if passed else "proof_audit_failed",
        "completion_assessment": (
            "Goal is still not fully complete because the proof remains synthetic, "
            "not blind human/expert-reviewed, and not weights-positive."
        ),
        "checks": checks,
        "open_requirements": [
            "real_or_anonymized_user_domain_material",
            "blind_human_or_expert_review_for_open_ended_quality",
            "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required",
        ],
    }


def write_markdown(audit: dict[str, Any], path: Path) -> None:
    lines = [
        "# Learning Factory Proof Audit",
        "",
        f"- Status: `{audit['status']}`",
        f"- Passed checks: `{sum(check['passed'] for check in audit['checks'])}/{len(audit['checks'])}`",
        f"- Completion assessment: {audit['completion_assessment']}",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for check in audit["checks"]:
        evidence = json.dumps(check["evidence"], sort_keys=True)
        if len(evidence) > 240:
            evidence = evidence[:237] + "..."
        lines.append(
            f"| `{check['name']}` | `{check['passed']}` | `{evidence}` | {check.get('caveat') or ''} |"
        )
    lines.extend(["", "## Open Requirements", ""])
    for item in audit["open_requirements"]:
        lines.append(f"- `{item}`")
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("matrix")
    ap.add_argument("--pack-root", default="docs/domain_packs")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    matrix = json.loads(Path(args.matrix).read_text())
    audit = audit_matrix(matrix, Path(args.pack_root))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(audit, indent=2) + "\n")
    write_markdown(audit, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": audit["passed"], "status": audit["status"]}, indent=2))


if __name__ == "__main__":
    main()
