"""Audit whether a real/anonymized user pack proof can be admitted."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _resolve_existing(path_text: str, base_dir: Path) -> Path:
    path = Path(path_text)
    if path.exists():
        return path
    candidate = base_dir / path
    if candidate.exists():
        return candidate
    return path


def _norm_path(path_text: str) -> str:
    return str(Path(path_text).as_posix()).rstrip("/")


def _manifest_for_run(run_dir: Path) -> dict[str, Any] | None:
    manifest_path = run_dir / "manifest_snapshot.json"
    if not manifest_path.exists():
        return None
    return json.loads(manifest_path.read_text())


def _expected_case_count(pack_intake: dict[str, Any], min_heldout_cases: int) -> int:
    criteria = pack_intake.get("criteria", {})
    return max(int(criteria.get("min_heldout_tasks", 0) or 0), min_heldout_cases)


def _matrix_pack_linkage(matrix: dict[str, Any] | None, pack_dir: str, *, base_dir: Path) -> dict[str, Any]:
    if matrix is None:
        return {
            "runs": [],
            "missing_manifests": [],
            "pack_mismatches": [],
            "passed": False,
            "reason": "missing_matrix",
        }
    expected = _norm_path(pack_dir)
    runs = []
    missing_manifests = []
    pack_mismatches = []
    for run in matrix.get("runs", []):
        run_dir = _resolve_existing(str(run.get("run_dir", "")), base_dir)
        manifest = _manifest_for_run(run_dir)
        if manifest is None:
            missing_manifests.append(str(run.get("run_dir", "")))
            continue
        actual_pack = _norm_path(str(manifest.get("pack", "")))
        row = {
            "run_dir": str(run.get("run_dir", "")),
            "manifest_pack": actual_pack,
            "expected_pack": expected,
        }
        runs.append(row)
        if actual_pack != expected:
            pack_mismatches.append(row)
    return {
        "runs": runs,
        "missing_manifests": missing_manifests,
        "pack_mismatches": pack_mismatches,
        "passed": bool(runs) and not missing_manifests and not pack_mismatches,
    }


def _layer_coverage(matrix: dict[str, Any] | None) -> dict[str, Any]:
    if matrix is None:
        return {"passed": False, "runs": 0}
    required = ["base", "source_grounded", "tools_only", "adapter_only", "adapter_tools", "full"]
    missing_by_run = {}
    for run in matrix.get("runs", []):
        lane_means = run.get("lane_means", {})
        missing = [lane for lane in required if lane not in lane_means]
        if missing:
            missing_by_run[str(run.get("run_dir", run.get("domain", "")))] = missing
    return {
        "required_lanes": required,
        "missing_by_run": missing_by_run,
        "runs": len(matrix.get("runs", [])),
        "passed": bool(matrix.get("runs")) and not missing_by_run,
    }


def audit_real_user_proof_admission(
    pack_intake: dict[str, Any],
    matrix: dict[str, Any] | None = None,
    proof_audit: dict[str, Any] | None = None,
    *,
    base_dir: Path = Path("."),
    min_heldout_cases: int = 16,
    min_delta: float = 0.20,
    max_base_mean: float = 0.60,
) -> dict[str, Any]:
    pack_dir = str(pack_intake.get("pack_dir", ""))
    expected_cases = _expected_case_count(pack_intake, min_heldout_cases)
    agg = matrix.get("aggregate", {}) if matrix else {}
    linkage = _matrix_pack_linkage(matrix, pack_dir, base_dir=base_dir)
    layer_coverage = _layer_coverage(matrix)
    proof_passed = bool(proof_audit and proof_audit.get("passed"))

    checks = [
        check(
            "real_user_pack_intake_passed",
            bool(pack_intake.get("goal_requirement_satisfied")),
            {
                "pack_intake_status": pack_intake.get("status"),
                "goal_requirement_satisfied": pack_intake.get("goal_requirement_satisfied"),
                "pack_dir": pack_dir,
            },
            "A template or synthetic pack cannot be admitted as real/anonymized user evidence.",
        ),
        check(
            "proof_artifacts_present",
            matrix is not None and proof_audit is not None,
            {"matrix_present": matrix is not None, "proof_audit_present": proof_audit is not None},
        ),
        check(
            "proof_audit_passed",
            proof_passed,
            {
                "proof_status": proof_audit.get("status") if proof_audit else None,
                "proof_passed": proof_passed,
            },
        ),
        check(
            "proof_runs_use_intake_pack",
            linkage["passed"],
            linkage,
            "Every admitted run must have a manifest_snapshot.json whose pack equals the pack that passed intake.",
        ),
        check(
            "heldout_case_count_sufficient",
            int(agg.get("n_cases", 0) or 0) >= expected_cases,
            {
                "matrix_cases": agg.get("n_cases"),
                "minimum": expected_cases,
                "intake_min_heldout_tasks": pack_intake.get("criteria", {}).get("min_heldout_tasks"),
            },
        ),
        check(
            "base_is_deliberately_weak",
            agg.get("base_mean") is not None and float(agg.get("base_mean")) <= max_base_mean,
            {"base_mean": agg.get("base_mean"), "maximum": max_base_mean},
        ),
        check(
            "factory_materially_stronger",
            agg.get("user_selected_delta_vs_base") is not None
            and float(agg.get("user_selected_delta_vs_base")) >= min_delta
            and agg.get("user_selected_wins_vs_base") == agg.get("n_cases"),
            {
                "delta": agg.get("user_selected_delta_vs_base"),
                "minimum_delta": min_delta,
                "wins": agg.get("user_selected_wins_vs_base"),
                "cases": agg.get("n_cases"),
            },
        ),
        check(
            "production_clean_all_cases",
            agg.get("n_cases") is not None
            and agg.get("n_runs") is not None
            and agg.get("production_clean_cases") == agg.get("n_cases")
            and agg.get("production_clean_runs") == agg.get("n_runs"),
            {
                "production_clean_cases": agg.get("production_clean_cases"),
                "cases": agg.get("n_cases"),
                "production_clean_runs": agg.get("production_clean_runs"),
                "runs": agg.get("n_runs"),
            },
        ),
        check(
            "layer_isolation_lanes_present",
            layer_coverage["passed"],
            layer_coverage,
            "The admitted proof must still isolate source/RAG, tools, and LoRA/weights lanes.",
        ),
    ]

    passed = all(item["passed"] for item in checks)
    if passed:
        status = "real_user_proof_admitted"
        next_action = "Use this admitted proof as the real/anonymized user evidence in the external-validity status audit."
    elif pack_intake.get("goal_requirement_satisfied") and matrix is None:
        status = "real_user_pack_ready_for_proof"
        next_action = "Run the admitted pack through the domain proof matrix and proof audit."
    else:
        status = "real_user_proof_not_ready"
        next_action = "Pass V39 intake, then run the exact same pack through proof matrix and proof audit."

    return {
        "status": status,
        "passed": passed,
        "goal_requirement_satisfied": passed,
        "checks": checks,
        "criteria": {
            "min_heldout_cases": min_heldout_cases,
            "min_delta": min_delta,
            "max_base_mean": max_base_mean,
        },
        "pack_dir": pack_dir,
        "next_action": next_action,
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Real User Proof Admission Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal requirement satisfied: `{payload['goal_requirement_satisfied']}`",
        f"- Pack: `{payload['pack_dir']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack-intake", required=True)
    ap.add_argument("--matrix")
    ap.add_argument("--proof-audit")
    ap.add_argument("--min-heldout-cases", type=int, default=16)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    matrix = load_json(Path(args.matrix)) if args.matrix else None
    proof_audit = load_json(Path(args.proof_audit)) if args.proof_audit else None
    payload = audit_real_user_proof_admission(
        load_json(Path(args.pack_intake)),
        matrix,
        proof_audit,
        min_heldout_cases=args.min_heldout_cases,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
