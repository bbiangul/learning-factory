"""Audit breadth of the formal learning-factory proof matrix."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_eval_surface_coverage_audit import check_category
    from scripts.domain_learning_proof_matrix import (
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        lane_passed,
        pick_lane,
    )
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_eval_surface_coverage_audit import check_category  # type: ignore
    from domain_learning_proof_matrix import (  # type: ignore
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        lane_passed,
        pick_lane,
    )


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
LAYER_KEYS = {
    "base": ("base", "base_tool"),
    "source_rag": ("source_grounded", "source_tool"),
    "tools_execution": ("tools_only", "source_tool_induced_guard", "source_tool_repaired"),
    "adapter_only": ("adapter_only", "adapter_tool"),
    "adapter_tools": ("adapter_tools", "adapter_source_tool_induced_guard", "adapter_source_tool"),
    "selection": ("full_selected", "production_selected", "source_tool_induced_guard"),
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


def family(domain: str) -> str:
    if domain.startswith("architect_"):
        return "architecture_design"
    if domain.startswith("analytics_"):
        return "analytics_sql"
    if domain.startswith("member_benefits_"):
        return "benefits_policy"
    if domain.startswith("field_ops_"):
        return "field_ops_ocr"
    if domain.startswith("founder_comms_"):
        return "founder_comms"
    if domain.startswith("finance_recon_"):
        return "finance_reconciliation"
    if domain.startswith("tool_call_lora_probe_"):
        return "induced_tool_contract"
    return domain.split("_v", 1)[0]


def source_modalities(run_dir: Path, domain: str) -> set[str]:
    manifest_path = run_dir / "manifest_snapshot.json"
    if not manifest_path.exists():
        if domain.startswith("tool_call_lora_probe_"):
            return {"synthetic_tool_contract"}
        return {"unknown"}
    manifest = load_json(manifest_path)
    modalities = set()
    for name in manifest.get("source_hashes", {}):
        suffix = Path(name).suffix.lower()
        if suffix == ".md":
            modalities.add("markdown_text")
        elif suffix == ".pdf":
            modalities.add("pdf_source")
        else:
            modalities.add(f"{suffix.lstrip('.') or 'unknown'}_source")
    pack = str(manifest.get("pack", ""))
    if "scanned_pdf" in pack:
        modalities.add("scanned_pdf_ocr")
    if "adversarial" in pack:
        modalities.add("adversarial_ocr")
    return modalities or {"unknown"}


def selected_lane(rec: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    lanes = rec["lanes"]
    if "base_tool" in lanes:
        return pick_lane(lanes, TOOL_USER_LANE_ORDER)
    return pick_lane(lanes, USER_LANE_ORDER)


def case_surfaces(rec: dict[str, Any]) -> dict[str, Any]:
    lane_name, lane_rec = selected_lane(rec)
    validation = lane_rec.get("domain_validation", {})
    categories = {check_category(item.get("name", "")) for item in validation.get("checks", [])}
    artifact_types = set(lane_rec.get("artifact_validation", {}).get("requested_artifacts", []))
    if not artifact_types:
        artifact_types.update(lane_rec.get("artifacts", {}).keys())
    return {
        "task_id": rec.get("task_id"),
        "selected_lane": lane_name,
        "selected_passed": lane_passed(lane_rec),
        "artifact_types": sorted(artifact_types),
        "categories": sorted(categories),
        "has_rubric": bool(rec.get("rubric")),
    }


def layer_presence(matrix_run: dict[str, Any]) -> dict[str, bool]:
    means = matrix_run.get("lane_means", {})
    return {
        layer: any(means.get(name) is not None for name in names)
        for layer, names in LAYER_KEYS.items()
    }


def audit_breadth(matrix: dict[str, Any]) -> dict[str, Any]:
    run_cards = []
    all_cases = []
    for matrix_run in matrix.get("runs", []):
        run_dir = Path(matrix_run["run_dir"])
        records = load_jsonl(run_dir / "records.jsonl")
        cases = [case_surfaces(rec) for rec in records]
        domain = matrix_run["domain"]
        run_card = {
            "domain": domain,
            "family": family(domain),
            "run_dir": str(run_dir),
            "cases": len(cases),
            "source_modalities": sorted(source_modalities(run_dir, domain)),
            "artifact_types": sorted({kind for case in cases for kind in case["artifact_types"]}),
            "surface_categories": sorted({cat for case in cases for cat in case["categories"]}),
            "executable_cases": sum(
                bool({"sql_execution", "decision_execution", "spreadsheet_execution", "tool_contract_execution"} & set(case["categories"]))
                for case in cases
            ),
            "rubric_cases": sum(case["has_rubric"] for case in cases),
            "selected_passed": sum(case["selected_passed"] for case in cases),
            "layer_presence": layer_presence(matrix_run),
        }
        run_cards.append(run_card)
        for case in cases:
            all_cases.append({"domain": domain, "family": run_card["family"], **case})

    matrix_agg = matrix.get("aggregate", {})
    families = sorted({run["family"] for run in run_cards})
    non_tool_families = sorted(fam for fam in families if fam != "induced_tool_contract")
    artifact_types = sorted({kind for run in run_cards for kind in run["artifact_types"]})
    modalities = sorted({item for run in run_cards for item in run["source_modalities"]})
    category_counts = Counter(cat for case in all_cases for cat in case["categories"])
    executable_cases = sum(
        bool({"sql_execution", "decision_execution", "spreadsheet_execution", "tool_contract_execution"} & set(case["categories"]))
        for case in all_cases
    )
    selected_failures = [case for case in all_cases if not case["selected_passed"]]
    layer_counts = {
        layer: sum(run["layer_presence"].get(layer, False) for run in run_cards)
        for layer in LAYER_KEYS
    }
    summary = {
        "runs": len(run_cards),
        "cases": len(all_cases),
        "matrix_runs": matrix_agg.get("n_runs"),
        "matrix_cases": matrix_agg.get("n_cases"),
        "families": families,
        "non_tool_families": non_tool_families,
        "artifact_types": artifact_types,
        "source_modalities": modalities,
        "category_counts": dict(sorted(category_counts.items())),
        "executable_cases": executable_cases,
        "rubric_cases": sum(case["has_rubric"] for case in all_cases),
        "selected_passed": len(all_cases) - len(selected_failures),
        "layer_counts": layer_counts,
    }
    checks = [
        check(
            "breadth_audit_matches_matrix",
            summary["runs"] == matrix_agg.get("n_runs") and summary["cases"] == matrix_agg.get("n_cases"),
            summary,
        ),
        check(
            "domain_family_breadth",
            len(families) >= 6 and len(non_tool_families) >= 5,
            {"families": families, "non_tool_families": non_tool_families},
        ),
        check(
            "artifact_breadth",
            {"docx", "pdf", "xlsx"}.issubset(set(artifact_types)) and summary["rubric_cases"] >= 20,
            {"artifact_types": artifact_types, "rubric_cases": summary["rubric_cases"]},
        ),
        check(
            "source_modality_breadth",
            {"markdown_text", "pdf_source", "scanned_pdf_ocr", "adversarial_ocr", "synthetic_tool_contract"}.issubset(
                set(modalities)
            ),
            {"source_modalities": modalities},
            "This covers local/synthetic source modalities, not real-user sources.",
        ),
        check(
            "executable_surface_breadth",
            executable_cases >= 80
            and category_counts.get("sql_execution", 0) >= 4
            and category_counts.get("decision_execution", 0) >= 8
            and category_counts.get("spreadsheet_execution", 0) >= 4
            and category_counts.get("tool_contract_execution", 0) >= 70,
            {
                "executable_cases": executable_cases,
                "sql_execution": category_counts.get("sql_execution", 0),
                "decision_execution": category_counts.get("decision_execution", 0),
                "spreadsheet_execution": category_counts.get("spreadsheet_execution", 0),
                "tool_contract_execution": category_counts.get("tool_contract_execution", 0),
            },
        ),
        check(
            "learning_layer_breadth",
            all(count == summary["runs"] for count in layer_counts.values()),
            {"layer_counts": layer_counts, "runs": summary["runs"]},
        ),
        check(
            "selected_clean_across_breadth",
            not selected_failures and bool(all_cases),
            {"selected_passed": summary["selected_passed"], "cases": summary["cases"], "failures": selected_failures[:5]},
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "matrix_breadth_verified" if passed else "matrix_breadth_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "caveat": (
            "This verifies breadth of the local/synthetic proof matrix. "
            "It does not replace real/anonymized user material or blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Matrix Breadth Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Families: `{summary['families']}`",
        f"- Artifact types: `{summary['artifact_types']}`",
        f"- Source modalities: `{summary['source_modalities']}`",
        f"- Executable cases: `{summary['executable_cases']}`",
        f"- Rubric cases: `{summary['rubric_cases']}`",
        f"- Selected passed: `{summary['selected_passed']}`",
        f"- Layer counts: `{json.dumps(summary['layer_counts'], sort_keys=True)}`",
        "",
        "## Category Counts",
        "",
    ]
    for category, count in summary["category_counts"].items():
        lines.append(f"- `{category}`: `{count}`")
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
        "## Runs",
        "",
        "| domain | family | cases | artifacts | sources | executable | selected passed |",
        "|---|---|---:|---|---|---:|---:|",
    ])
    for run in payload["runs"]:
        lines.append(
            f"| `{run['domain']}` | `{run['family']}` | {run['cases']} | "
            f"`{run['artifact_types']}` | `{run['source_modalities']}` | "
            f"{run['executable_cases']} | {run['selected_passed']} |"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_breadth(load_json(Path(args.matrix)))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
