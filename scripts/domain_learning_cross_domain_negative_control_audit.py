"""Audit whether passing selected outputs falsely pass other domains."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

try:
    from scripts.domain_learning_trial import validate_domain_output
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_trial import validate_domain_output


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"
DEFAULT_OUT = "docs/runs/v54_cross_domain_negative_control_audit_20260630.json"
SELECTED_LANES = ("production_selected", "full_selected", "full_with_adapter_selected")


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
        runs.append({
            "domain": matrix_run["domain"],
            "run_dir": str(run_dir),
            "pack_dir": str(pack_dir),
            "records": load_jsonl(records_path),
            "tasks": {task["id"]: task for task in tasks},
        })
    return runs


def _selected_lane(lanes: dict[str, Any]) -> tuple[str | None, dict[str, Any] | None]:
    for lane_name in SELECTED_LANES:
        if lane_name in lanes:
            return lane_name, lanes[lane_name]
    return None, None


def _lane_clean(lane: dict[str, Any] | None) -> bool:
    if not lane:
        return False
    domain_passed = bool(lane.get("domain_validation", {}).get("passed"))
    artifact_validation = lane.get("artifact_validation")
    artifact_passed = not (artifact_validation and artifact_validation.get("passed") is False)
    executable_failures = [
        item for item in lane.get("domain_validation", {}).get("checks", [])
        if item.get("name", "").startswith(("sql_", "decision_")) and not item.get("passed")
    ]
    meta_clean = "meta_or_placeholder_language" not in lane.get("domain_validation", {}).get("issues", [])
    return domain_passed and artifact_passed and not executable_failures and meta_clean


def audit_cross_domain_negative_controls(
    matrix_path: Path,
    *,
    min_domain_runs: int = 5,
    min_cross_validations: int = 100,
) -> dict[str, Any]:
    matrix = json.loads(matrix_path.read_text())
    runs = _domain_runs(matrix)
    own_selected = []
    controls = []
    for source_run in runs:
        for record in source_run["records"]:
            lane_name, lane = _selected_lane(record.get("lanes", {}))
            clean = _lane_clean(lane)
            own_selected.append({
                "domain": source_run["domain"],
                "task_id": record.get("task_id"),
                "selected_lane": lane_name,
                "clean": clean,
            })
            if not lane:
                continue
            text = lane.get("deliverable", "")
            artifacts = lane.get("artifacts") or {}
            for target_run in runs:
                if target_run["domain"] == source_run["domain"]:
                    continue
                for target_task in target_run["tasks"].values():
                    validation = validate_domain_output(target_task, text, artifacts)
                    controls.append({
                        "source_domain": source_run["domain"],
                        "source_task_id": record.get("task_id"),
                        "source_lane": lane_name,
                        "target_domain": target_run["domain"],
                        "target_task_id": target_task["id"],
                        "score": validation["score"],
                        "passed": validation["passed"],
                        "earned": validation["earned"],
                        "total": validation["total"],
                        "issues": validation["issues"][:10],
                    })

    wrong_passes = [item for item in controls if item["passed"]]
    scores = [float(item["score"]) for item in controls]
    own_failures = [item for item in own_selected if not item["clean"]]
    top_scores = sorted(
        controls,
        key=lambda item: (float(item["score"]), item["source_domain"], item["target_domain"]),
        reverse=True,
    )[:12]
    summary = {
        "domain_runs": len(runs),
        "source_cases": len(own_selected),
        "own_domain_selected_clean": len(own_selected) - len(own_failures),
        "target_tasks": sum(len(run["tasks"]) for run in runs),
        "cross_domain_validations": len(controls),
        "wrong_domain_passes": len(wrong_passes),
        "max_wrong_domain_score": round(max(scores), 3) if scores else None,
        "mean_wrong_domain_score": round(mean(scores), 3) if scores else None,
    }
    checks = [
        check(
            "domain_pack_runs_present",
            len(runs) >= min_domain_runs,
            {
                "domain_runs": len(runs),
                "minimum": min_domain_runs,
                "domains": [run["domain"] for run in runs],
            },
        ),
        check(
            "own_domain_selected_outputs_clean",
            not own_failures and bool(own_selected),
            {
                "clean": summary["own_domain_selected_clean"],
                "source_cases": len(own_selected),
                "failures": own_failures[:10],
            },
        ),
        check(
            "cross_domain_controls_exercised",
            len(controls) >= min_cross_validations,
            {"cross_domain_validations": len(controls), "minimum": min_cross_validations},
        ),
        check(
            "no_wrong_domain_outputs_pass_target_validators",
            not wrong_passes,
            {"wrong_domain_passes": len(wrong_passes), "examples": wrong_passes[:10]},
        ),
        check(
            "wrong_domain_scores_stay_below_pass_threshold",
            bool(scores) and max(scores) < 0.85,
            {"max_wrong_domain_score": summary["max_wrong_domain_score"], "pass_threshold": 0.85},
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "cross_domain_negative_control_passed" if passed else "cross_domain_negative_control_failed",
        "passed": passed,
        "goal_complete": False,
        "matrix_path": str(matrix_path),
        "summary": summary,
        "checks": checks,
        "top_wrong_domain_scores": top_scores,
        "wrong_domain_passes": wrong_passes,
        "caveat": (
            "This is a validator-specificity negative control over existing selected outputs. "
            "It is not a wrong-source generation run, not human review, and not real-user evidence."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Cross-Domain Negative Control Audit",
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
    lines.extend(["", "## Top Wrong-Domain Scores", ""])
    lines.append("| source | target | score | passed |")
    lines.append("|---|---|---:|---|")
    for item in payload["top_wrong_domain_scores"]:
        lines.append(
            f"| `{item['source_domain']}::{item['source_task_id']}` "
            f"| `{item['target_domain']}::{item['target_task_id']}` "
            f"| {item['score']:.3f} | `{item['passed']}` |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--min-domain-runs", type=int, default=5)
    ap.add_argument("--min-cross-validations", type=int, default=100)
    args = ap.parse_args()

    payload = audit_cross_domain_negative_controls(
        Path(args.matrix),
        min_domain_runs=args.min_domain_runs,
        min_cross_validations=args.min_cross_validations,
    )
    out = Path(args.out)
    _write_json(payload, out)
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "summary": payload["summary"]}, indent=2))


if __name__ == "__main__":
    main()
