"""Audit semantic intent coverage of GDP-style held-out work samples."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from scripts.domain_learning_matrix_breadth_audit import family, source_modalities
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_matrix_breadth_audit import family, source_modalities  # type: ignore


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"

SPECIFIC_INTENT_PATTERNS: dict[str, tuple[str, ...]] = {
    "arts_annex_programming": (r"arts annex", r"public gallery", r"workshop classroom"),
    "micro_clinic_feasibility": (r"micro-clinic", r"exam rooms", r"clean supply"),
    "warehouse_coworking_conversion": (r"warehouse coworking", r"60 ft by 120 ft", r"maker/prototype"),
    "youth_library_presentation": (r"youth library", r"teen media lab", r"story room"),
    "activation_rate_sql": (r"activation rate", r"created_project"),
    "net_revenue_sql": (r"net revenue by subscription plan", r"refund_amount"),
    "support_sla_sql": (r"sla breach", r"opened_at", r"closed_at"),
    "inventory_reorder_sql": (r"inventory reorder", r"days_of_cover", r"reorder point"),
    "travel_delay_policy": (r"travel delay", r"airline delay", r"weather delay"),
    "device_repair_policy": (r"device repair", r"manufacturing defect", r"water damage"),
    "caregiver_backup_policy": (r"caregiver backup", r"dependent verification", r"requested care"),
    "learning_stipend_policy": (r"learning stipend", r"certification", r"conference travel"),
    "cafe_launch_operations": (r"cafe", r"service-window", r"allergy escalation"),
    "returns_recovery_operations": (r"returns desk", r"returns queue", r"queue recovery"),
    "pick_pack_throughput": (r"pick-pack", r"throughput", r"dock-door"),
    "housekeeping_turnover": (r"housekeeping", r"room-release", r"linen restock"),
    "churn_board_brief": (r"churn spike", r"board memo"),
    "pricing_pilot_brief": (r"discounted enterprise pilot", r"enterprise pilot pricing"),
    "mobile_reliability_update": (r"mobile reliability", r"crash-free", r"offline cache"),
    "hiring_tradeoff_brief": (r"hiring tradeoff", r"next hire", r"pipeline coverage"),
    "ap_three_way_match": (r"three-way match", r"purchase order", r"short_paid"),
    "accrual_cutoff": (r"accrual cutoff", r"june service", r"uninvoiced"),
    "expense_exception": (r"expense exceptions", r"gift_card", r"manager approved"),
    "cash_application": (r"cash application", r"remittance", r"suspense"),
}

WORKFLOW_PATTERNS: dict[str, tuple[str, ...]] = {
    "spatial_programming": (r"program", r"area schedule", r"room", r"material strategy"),
    "feasibility_and_constraints": (r"feasibility", r"constraint matrix", r"phasing", r"risk register"),
    "sql_metric_analysis": (r"sql", r"query", r"activation", r"revenue", r"sla", r"inventory"),
    "policy_adjudication": (r"policy", r"benefits", r"denies?", r"approves?", r"reviews?", r"cap"),
    "operations_planning": (r"staffing", r"queue", r"throughput", r"bottleneck", r"turnover"),
    "executive_communication": (r"lantern brief", r"board", r"customer update", r"tradeoff", r"tone"),
    "finance_reconciliation": (r"reconciliation", r"accrual", r"cash application", r"variance", r"workbook"),
}

REASONING_PATTERNS: dict[str, tuple[str, ...]] = {
    "source_grounding": (r"cite", r"source citation", r"provided sources", r"handbook", r"policy card"),
    "numeric_computation": (r"\d", r"formula", r"calculates?", r"rate", r"variance", r"threshold"),
    "executable_sql": (r"sql", r"sqlite", r"fenced sql"),
    "structured_decision_state": (r"fenced json", r"decision state", r"ops_state"),
    "policy_rule_application": (r"applies?", r"threshold", r"cap", r"denies?", r"reviews?", r"approves?"),
    "operational_bottleneck": (r"bottleneck", r"staffing", r"queue", r"throughput", r"trigger"),
    "stakeholder_tradeoff": (r"tradeoff", r"decision ledger", r"next ask", r"client decisions", r"decisions needed"),
    "artifact_composition": (r"pdf", r"docx", r"word", r"excel", r"xlsx", r"workbook", r"presentation"),
    "risk_and_mitigation": (r"risk", r"mitigation", r"unknown", r"constraint"),
    "style_or_tone_control": (r"style", r"tone", r"blunt kindness", r"hype"),
    "spreadsheet_row_validation": (r"xlsx", r"excel", r"workbook", r"exact required .* rows", r"table"),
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


def is_tool_contract_domain(domain: str) -> bool:
    return domain.startswith("tool_call_lora_probe_")


def task_blob(task: dict[str, Any]) -> str:
    return "\n".join(
        [
            str(task.get("id", "")),
            str(task.get("title", "")),
            str(task.get("prompt", "")),
            "\n".join(str(item) for item in task.get("rubric", [])),
            " ".join(str(item) for item in task.get("requested_artifacts", [])),
        ]
    ).lower()


def detect_patterns(blob: str, patterns: dict[str, tuple[str, ...]]) -> list[str]:
    detected = []
    for label, regexes in patterns.items():
        if any(re.search(regex, blob, flags=re.IGNORECASE) for regex in regexes):
            detected.append(label)
    return sorted(detected)


def artifact_roles(task: dict[str, Any], blob: str) -> list[str]:
    roles = set()
    artifacts = {str(item).lower() for item in task.get("requested_artifacts", [])}
    if "docx" in artifacts:
        roles.add("word_report")
    if "pdf" in artifacts:
        roles.add("pdf_packet")
    if "xlsx" in artifacts:
        roles.add("spreadsheet_workbook")
    if re.search(r"\bsql\b|sqlite", blob):
        roles.add("executable_sql_block")
    if re.search(r"fenced json|decision state|ops_state", blob):
        roles.add("structured_json_state")
    if re.search(r"table|matrix|schedule|ledger", blob):
        roles.add("tabular_decision_artifact")
    if re.search(r"presentation|client presentation", blob):
        roles.add("presentation_packet")
    return sorted(roles)


def case_card(run: dict[str, Any], rec: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
    blob = task_blob(task)
    specific_intents = detect_patterns(blob, SPECIFIC_INTENT_PATTERNS)
    workflow_intents = detect_patterns(blob, WORKFLOW_PATTERNS)
    reasoning_modes = detect_patterns(blob, REASONING_PATTERNS)
    roles = artifact_roles(task, blob)
    semantic_signature = "|".join(
        [
            family(run["domain"]),
            "+".join(specific_intents) or "unclassified",
            "+".join(sorted(str(item) for item in task.get("requested_artifacts", []))),
            "+".join(workflow_intents),
        ]
    )
    return {
        "domain": run["domain"],
        "family": family(run["domain"]),
        "run_dir": run["run_dir"],
        "task_id": task.get("id") or rec.get("task_id"),
        "title": task.get("title"),
        "specific_intents": specific_intents,
        "workflow_intents": workflow_intents,
        "reasoning_modes": reasoning_modes,
        "artifact_roles": roles,
        "semantic_signature": semantic_signature,
        "unclassified": not specific_intents or not workflow_intents,
    }


def duplicate_semantic_signatures(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for case in cases:
        grouped[case["semantic_signature"]].append(case)
    return [
        {
            "semantic_signature": signature,
            "cases": [
                {"domain": case["domain"], "task_id": case["task_id"], "title": case["title"]}
                for case in members
            ],
        }
        for signature, members in sorted(grouped.items())
        if len(members) > 1
    ]


def audit_gdp_style_semantic_coverage(
    matrix: dict[str, Any],
    *,
    min_non_tool_cases: int = 24,
    min_families: int = 6,
    min_case_intents: int = 24,
    min_case_intents_per_family: int = 4,
    min_workflow_intents: int = 6,
    min_reasoning_modes: int = 8,
    min_artifact_roles: int = 5,
) -> dict[str, Any]:
    cases: list[dict[str, Any]] = []
    run_cards = []
    skipped_tool_runs = []
    for run in matrix.get("runs", []):
        domain = run.get("domain", "")
        run_dir = Path(run["run_dir"])
        records = load_jsonl(run_dir / "records.jsonl")
        if is_tool_contract_domain(domain):
            skipped_tool_runs.append({"domain": domain, "cases": len(records), "run_dir": str(run_dir)})
            continue
        manifest = load_json(run_dir / "manifest_snapshot.json")
        pack_dir = Path(manifest["pack"])
        tasks_payload = load_json(pack_dir / "heldout_tasks.json")
        task_by_id = {task["id"]: task for task in tasks_payload.get("tasks", [])}
        run_cases = [
            case_card(run, rec, task_by_id.get(rec.get("task_id"), {"id": rec.get("task_id")}))
            for rec in records
        ]
        cases.extend(run_cases)
        run_cards.append({
            "domain": domain,
            "family": family(domain),
            "run_dir": str(run_dir),
            "pack": str(pack_dir),
            "cases": len(run_cases),
            "source_modalities": sorted(source_modalities(run_dir, domain)),
            "specific_intents": sorted({item for case in run_cases for item in case["specific_intents"]}),
            "workflow_intents": sorted({item for case in run_cases for item in case["workflow_intents"]}),
            "reasoning_modes": sorted({item for case in run_cases for item in case["reasoning_modes"]}),
            "artifact_roles": sorted({item for case in run_cases for item in case["artifact_roles"]}),
        })

    family_intents: dict[str, set[str]] = defaultdict(set)
    family_workflows: dict[str, set[str]] = defaultdict(set)
    family_reasoning_modes: dict[str, set[str]] = defaultdict(set)
    for case in cases:
        family_intents[case["family"]].update(case["specific_intents"])
        family_workflows[case["family"]].update(case["workflow_intents"])
        family_reasoning_modes[case["family"]].update(case["reasoning_modes"])

    semantic_duplicates = duplicate_semantic_signatures(cases)
    unclassified_cases = [
        {"domain": case["domain"], "task_id": case["task_id"], "title": case["title"]}
        for case in cases
        if case["unclassified"]
    ]
    specific_intents = sorted({item for case in cases for item in case["specific_intents"]})
    workflow_intents = sorted({item for case in cases for item in case["workflow_intents"]})
    reasoning_modes = sorted({item for case in cases for item in case["reasoning_modes"]})
    roles = sorted({item for case in cases for item in case["artifact_roles"]})
    matrix_agg = matrix.get("aggregate", {})
    summary = {
        "matrix_runs": matrix_agg.get("n_runs"),
        "matrix_cases": matrix_agg.get("n_cases"),
        "non_tool_runs": len(run_cards),
        "non_tool_cases": len(cases),
        "tool_contract_runs_skipped": len(skipped_tool_runs),
        "tool_contract_cases_skipped": sum(run["cases"] for run in skipped_tool_runs),
        "families": sorted(family_intents),
        "specific_intents": specific_intents,
        "specific_intent_count": len(specific_intents),
        "family_specific_intent_counts": {
            key: len(value) for key, value in sorted(family_intents.items())
        },
        "workflow_intents": workflow_intents,
        "workflow_intent_count": len(workflow_intents),
        "family_workflow_intent_counts": {
            key: len(value) for key, value in sorted(family_workflows.items())
        },
        "reasoning_modes": reasoning_modes,
        "reasoning_mode_count": len(reasoning_modes),
        "family_reasoning_mode_counts": {
            key: len(value) for key, value in sorted(family_reasoning_modes.items())
        },
        "artifact_roles": roles,
        "artifact_role_count": len(roles),
        "unclassified_cases": len(unclassified_cases),
        "duplicate_semantic_signature_groups": len(semantic_duplicates),
    }
    checks = [
        check(
            "semantic_audit_matches_matrix",
            summary["non_tool_cases"] + summary["tool_contract_cases_skipped"] == matrix_agg.get("n_cases")
            and summary["non_tool_runs"] + summary["tool_contract_runs_skipped"] == matrix_agg.get("n_runs"),
            summary,
        ),
        check(
            "specific_case_intents_cover_each_gdp_style_case",
            summary["non_tool_cases"] >= min_non_tool_cases
            and summary["specific_intent_count"] >= min_case_intents
            and summary["unclassified_cases"] == 0,
            {
                "non_tool_cases": summary["non_tool_cases"],
                "specific_intent_count": summary["specific_intent_count"],
                "min_non_tool_cases": min_non_tool_cases,
                "min_case_intents": min_case_intents,
                "unclassified_cases": unclassified_cases[:10],
            },
            "Intent labels are deterministic keyword/facet labels, not human semantic judgments.",
        ),
        check(
            "family_semantic_spread",
            len(family_intents) >= min_families
            and all(len(intents) >= min_case_intents_per_family for intents in family_intents.values()),
            {
                "families": sorted(family_intents),
                "family_specific_intent_counts": summary["family_specific_intent_counts"],
                "min_families": min_families,
                "min_case_intents_per_family": min_case_intents_per_family,
            },
        ),
        check(
            "semantic_signatures_are_not_reused",
            not semantic_duplicates,
            {"duplicate_semantic_signatures": semantic_duplicates[:10]},
            "This catches repeated intent/artifact/workflow shapes; it does not prove real-world task distribution.",
        ),
        check(
            "workflow_and_reasoning_modes_are_mixed",
            summary["workflow_intent_count"] >= min_workflow_intents
            and summary["reasoning_mode_count"] >= min_reasoning_modes,
            {
                "workflow_intents": workflow_intents,
                "workflow_intent_count": summary["workflow_intent_count"],
                "min_workflow_intents": min_workflow_intents,
                "reasoning_modes": reasoning_modes,
                "reasoning_mode_count": summary["reasoning_mode_count"],
                "min_reasoning_modes": min_reasoning_modes,
            },
        ),
        check(
            "artifact_roles_are_mixed",
            summary["artifact_role_count"] >= min_artifact_roles,
            {
                "artifact_roles": roles,
                "artifact_role_count": summary["artifact_role_count"],
                "min_artifact_roles": min_artifact_roles,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "gdp_style_semantic_coverage_verified" if passed else "gdp_style_semantic_coverage_failed",
        "passed": passed,
        "goal_complete": False,
        "criteria": {
            "min_non_tool_cases": min_non_tool_cases,
            "min_families": min_families,
            "min_case_intents": min_case_intents,
            "min_case_intents_per_family": min_case_intents_per_family,
            "min_workflow_intents": min_workflow_intents,
            "min_reasoning_modes": min_reasoning_modes,
            "min_artifact_roles": min_artifact_roles,
        },
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "cases": [
            {
                key: case[key]
                for key in (
                    "domain",
                    "family",
                    "task_id",
                    "title",
                    "specific_intents",
                    "workflow_intents",
                    "reasoning_modes",
                    "artifact_roles",
                    "semantic_signature",
                )
            }
            for case in cases
        ],
        "skipped_tool_contract_runs": skipped_tool_runs,
        "caveat": (
            "This is a deterministic semantic-facet coverage audit over local/synthetic GDP-style held-out cases. "
            "It strengthens the anti-template and task-variety claim but does not replace real/anonymized user material or blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# GDP-Style Semantic Coverage Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Summary",
        "",
        f"- Non-tool cases: `{summary['non_tool_cases']}`",
        f"- Specific intents: `{summary['specific_intent_count']}`",
        f"- Workflow intents: `{summary['workflow_intent_count']}`",
        f"- Reasoning modes: `{summary['reasoning_mode_count']}`",
        f"- Artifact roles: `{summary['artifact_role_count']}`",
        f"- Unclassified cases: `{summary['unclassified_cases']}`",
        f"- Duplicate semantic signature groups: `{summary['duplicate_semantic_signature_groups']}`",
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
    lines.extend(["", "## Intent Families", ""])
    for family_name, count in summary["family_specific_intent_counts"].items():
        lines.append(f"- `{family_name}`: `{count}` specific intents")
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-non-tool-cases", type=int, default=24)
    ap.add_argument("--min-families", type=int, default=6)
    ap.add_argument("--min-case-intents", type=int, default=24)
    ap.add_argument("--min-case-intents-per-family", type=int, default=4)
    ap.add_argument("--min-workflow-intents", type=int, default=6)
    ap.add_argument("--min-reasoning-modes", type=int, default=8)
    ap.add_argument("--min-artifact-roles", type=int, default=5)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_gdp_style_semantic_coverage(
        load_json(Path(args.matrix)),
        min_non_tool_cases=args.min_non_tool_cases,
        min_families=args.min_families,
        min_case_intents=args.min_case_intents,
        min_case_intents_per_family=args.min_case_intents_per_family,
        min_workflow_intents=args.min_workflow_intents,
        min_reasoning_modes=args.min_reasoning_modes,
        min_artifact_roles=args.min_artifact_roles,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "summary": payload["summary"]}, indent=2))


if __name__ == "__main__":
    main()
