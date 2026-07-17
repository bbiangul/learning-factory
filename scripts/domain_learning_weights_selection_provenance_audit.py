"""Audit provenance for production vs shadow LoRA/weights selection.

The layer proof deliberately measures two different things:

- the production-selected route, which is what the user receives;
- the adapter-selected shadow route, which asks what would have happened if the
  same selector were constrained to adapter-backed leaves.

This audit prevents those from being conflated. It recomputes both count tables
from raw records, verifies the checked-in proof matrix matches those raw counts,
and verifies the small number of production adapter selections have replayable
adapter artifacts and same-surface non-adapter comparisons.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_proof_matrix import (
        ADAPTER_USER_LANE_ORDER,
        TOOL_ADAPTER_USER_LANE_ORDER,
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        pick_lane,
        trace_selected_source,
    )
    from scripts.domain_learning_weights_routing_decision_audit import (
        _adapter_selection_records,
        is_adapter_lane,
    )
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_proof_matrix import (  # type: ignore
        ADAPTER_USER_LANE_ORDER,
        TOOL_ADAPTER_USER_LANE_ORDER,
        TOOL_USER_LANE_ORDER,
        USER_LANE_ORDER,
        pick_lane,
        trace_selected_source,
    )
    from domain_learning_weights_routing_decision_audit import (  # type: ignore
        _adapter_selection_records,
        is_adapter_lane,
    )


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "weights_routing_decision": "docs/runs/v158_weights_routing_decision_audit_20260630.json",
}
DEFAULT_OUT = "docs/runs/v193_weights_selection_provenance_audit_20260630.json"
EXPECTED_LORA_BASE_MODEL = "google/gemma-4-E4B-it"
MIN_ADAPTER_MODEL_BYTES = 1_000_000


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def sha256_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _adapter_artifact(path: str | None) -> dict[str, Any]:
    if not path:
        return {
            "path": path,
            "exists": False,
            "config_exists": False,
            "model_exists": False,
            "model_bytes": 0,
        }
    adapter_path = Path(path)
    model_path = adapter_path / "adapter_model.safetensors"
    config_path = adapter_path / "adapter_config.json"
    config = load_json(config_path) if config_path.exists() else {}
    config_sha256 = sha256_file(config_path)
    model_sha256 = sha256_file(model_path)
    model_bytes = model_path.stat().st_size if model_path.exists() else 0
    return {
        "path": str(adapter_path),
        "exists": adapter_path.exists(),
        "config_exists": config_path.exists(),
        "model_exists": model_path.exists(),
        "model_bytes": model_bytes,
        "min_model_bytes": MIN_ADAPTER_MODEL_BYTES,
        "meets_min_model_bytes": model_bytes >= MIN_ADAPTER_MODEL_BYTES,
        "config_sha256": config_sha256,
        "model_sha256": model_sha256,
        "artifact_identity_sha256": (
            hashlib.sha256(f"{config_sha256}:{model_sha256}".encode("utf-8")).hexdigest()
            if config_sha256 and model_sha256
            else None
        ),
        "base_model_name_or_path": config.get("base_model_name_or_path"),
        "peft_type": config.get("peft_type"),
        "rank": config.get("r"),
        "target_modules": len(config.get("target_modules") or []),
    }


def _is_tool_contract_record(rec: dict[str, Any]) -> bool:
    return "base_tool" in (rec.get("lanes") or {})


def _production_leaf(rec: dict[str, Any]) -> str:
    lanes = rec.get("lanes") or {}
    if _is_tool_contract_record(rec):
        selected, _lane = pick_lane(lanes, TOOL_USER_LANE_ORDER)
        return selected
    selected, lane_rec = pick_lane(lanes, USER_LANE_ORDER)
    return trace_selected_source(lanes, selected, lane_rec)


def _shadow_adapter_leaf(rec: dict[str, Any]) -> str | None:
    lanes = rec.get("lanes") or {}
    choices = TOOL_ADAPTER_USER_LANE_ORDER if _is_tool_contract_record(rec) else ADAPTER_USER_LANE_ORDER
    if not any(lane in lanes for lane in choices):
        return None
    selected, lane_rec = pick_lane(lanes, choices)
    if _is_tool_contract_record(rec):
        return selected
    return trace_selected_source(lanes, selected, lane_rec)


def _recompute_run(run: dict[str, Any]) -> dict[str, Any]:
    run_dir = Path(run["run_dir"])
    records_path = run_dir / "records.jsonl"
    if not records_path.exists():
        return {
            "domain": run.get("domain"),
            "run_dir": str(run_dir),
            "records_path": str(records_path),
            "records_missing": True,
        }
    records = load_jsonl(records_path)
    production_counts: Counter[str] = Counter()
    shadow_counts: Counter[str] = Counter()
    adapter_artifacts: dict[str, dict[str, Any]] = {}
    production_adapter_records = []
    shadow_only_adapter_records = []

    for rec in records:
        production = _production_leaf(rec)
        shadow = _shadow_adapter_leaf(rec)
        production_counts[production] += 1
        if shadow:
            shadow_counts[shadow] += 1
        if shadow or is_adapter_lane(production):
            artifact = _adapter_artifact(rec.get("adapter_path"))
            adapter_artifacts[artifact["path"] or ""] = artifact
        if is_adapter_lane(production):
            production_adapter_records.append({
                "domain": rec.get("domain") or run.get("domain"),
                "task_id": rec.get("task_id"),
                "production_leaf": production,
                "shadow_adapter_leaf": shadow,
                "adapter_path": rec.get("adapter_path"),
            })
        elif shadow and is_adapter_lane(shadow):
            shadow_only_adapter_records.append({
                "domain": rec.get("domain") or run.get("domain"),
                "task_id": rec.get("task_id"),
                "production_leaf": production,
                "shadow_adapter_leaf": shadow,
                "adapter_path": rec.get("adapter_path"),
            })

    expected_production = dict(run.get("selected_from_counts") or {})
    expected_shadow = dict(run.get("adapter_selected_from_counts") or {})
    return {
        "domain": run.get("domain"),
        "run_dir": str(run_dir),
        "records": len(records),
        "records_missing": False,
        "matrix_selected_from_counts": expected_production,
        "raw_selected_from_counts": dict(sorted(production_counts.items())),
        "matrix_adapter_selected_from_counts": expected_shadow,
        "raw_adapter_selected_from_counts": dict(sorted(shadow_counts.items())),
        "production_counts_match": expected_production == dict(sorted(production_counts.items())),
        "shadow_counts_match": expected_shadow == dict(sorted(shadow_counts.items())),
        "production_adapter_records": production_adapter_records,
        "shadow_only_adapter_records": shadow_only_adapter_records,
        "adapter_artifacts": sorted(adapter_artifacts.values(), key=lambda item: str(item["path"])),
    }


def _production_adapter_count(runs: list[dict[str, Any]]) -> int:
    return sum(
        count
        for run in runs
        for lane, count in (run.get("raw_selected_from_counts") or {}).items()
        if is_adapter_lane(lane)
    )


def _shadow_adapter_count(runs: list[dict[str, Any]]) -> int:
    return sum(
        count
        for run in runs
        for lane, count in (run.get("raw_adapter_selected_from_counts") or {}).items()
        if is_adapter_lane(lane)
    )


def audit_weights_selection_provenance(
    matrix: dict[str, Any],
    weights_routing_decision: dict[str, Any],
) -> dict[str, Any]:
    runs = [_recompute_run(run) for run in matrix.get("runs", [])]
    production_adapter_count = _production_adapter_count(runs)
    shadow_adapter_count = _shadow_adapter_count(runs)
    adapter_selection_records = _adapter_selection_records(matrix)
    non_tool_adapter_records = [
        rec for rec in adapter_selection_records if not rec.get("is_tool_contract")
    ]
    same_surface_bad = [
        rec
        for rec in non_tool_adapter_records
        if not (
            rec.get("counterpart_present")
            and rec.get("selected_passed")
            and rec.get("delta_vs_counterpart") is not None
            and rec.get("delta_vs_counterpart") > 0
        )
    ]
    artifact_issues = [
        {
            "domain": run["domain"],
            "artifact": artifact,
        }
        for run in runs
        for artifact in run.get("adapter_artifacts", [])
        if not (
            artifact.get("exists")
            and artifact.get("config_exists")
            and artifact.get("model_exists")
            and artifact.get("model_bytes", 0) >= MIN_ADAPTER_MODEL_BYTES
            and isinstance(artifact.get("config_sha256"), str)
            and len(artifact.get("config_sha256", "")) == 64
            and isinstance(artifact.get("model_sha256"), str)
            and len(artifact.get("model_sha256", "")) == 64
            and isinstance(artifact.get("artifact_identity_sha256"), str)
            and len(artifact.get("artifact_identity_sha256", "")) == 64
            and artifact.get("base_model_name_or_path") == EXPECTED_LORA_BASE_MODEL
            and artifact.get("peft_type") == "LORA"
            and isinstance(artifact.get("rank"), int)
            and artifact.get("rank", 0) > 0
            and artifact.get("target_modules", 0) > 0
        )
    ]
    adapter_artifact_model_bytes = [
        int(artifact.get("model_bytes", 0))
        for run in runs
        for artifact in run.get("adapter_artifacts", [])
    ]
    adapter_artifact_min_model_bytes = (
        min(adapter_artifact_model_bytes) if adapter_artifact_model_bytes else 0
    )
    adapter_artifact_hashes = sorted({
        artifact["artifact_identity_sha256"]
        for run in runs
        for artifact in run.get("adapter_artifacts", [])
        if artifact.get("artifact_identity_sha256")
    })
    count_mismatches = [
        {
            "domain": run.get("domain"),
            "run_dir": run.get("run_dir"),
            "production_counts_match": run.get("production_counts_match"),
            "shadow_counts_match": run.get("shadow_counts_match"),
            "matrix_selected_from_counts": run.get("matrix_selected_from_counts"),
            "raw_selected_from_counts": run.get("raw_selected_from_counts"),
            "matrix_adapter_selected_from_counts": run.get("matrix_adapter_selected_from_counts"),
            "raw_adapter_selected_from_counts": run.get("raw_adapter_selected_from_counts"),
        }
        for run in runs
        if run.get("records_missing")
        or not run.get("production_counts_match")
        or not run.get("shadow_counts_match")
    ]
    routing_summary = weights_routing_decision.get("summary", {})
    checks = [
        check(
            "raw_records_available_for_all_matrix_runs",
            all(not run.get("records_missing") and run.get("records", 0) > 0 for run in runs),
            {
                "runs": len(runs),
                "missing": [run for run in runs if run.get("records_missing")],
            },
        ),
        check(
            "matrix_counts_recompute_from_raw_records",
            not count_mismatches,
            {"mismatches": count_mismatches},
        ),
        check(
            "production_and_shadow_adapter_counts_not_conflated",
            production_adapter_count == len(non_tool_adapter_records) == routing_summary.get("selected_adapter_cases_non_tool")
            and production_adapter_count < shadow_adapter_count
            and shadow_adapter_count == matrix.get("aggregate", {}).get("n_cases"),
            {
                "production_adapter_count": production_adapter_count,
                "shadow_adapter_count": shadow_adapter_count,
                "matrix_cases": matrix.get("aggregate", {}).get("n_cases"),
                "routing_selected_adapter_cases_non_tool": routing_summary.get("selected_adapter_cases_non_tool"),
            },
            "Production adapter use is the small selected subset; shadow adapter selection is a counterfactual measurement across all cases.",
        ),
        check(
            "production_adapter_records_have_same_surface_wins",
            not same_surface_bad and production_adapter_count > 0,
            {
                "production_adapter_records": non_tool_adapter_records,
                "bad_records": same_surface_bad,
            },
        ),
        check(
            "adapter_selected_records_have_replayable_artifacts",
            not artifact_issues,
            {
                "artifact_issues": artifact_issues,
                "adapter_artifact_hash_count": len(adapter_artifact_hashes),
                "adapter_artifact_min_model_bytes": adapter_artifact_min_model_bytes,
                "required_min_model_bytes": MIN_ADAPTER_MODEL_BYTES,
            },
        ),
        check(
            "weights_not_globally_promoted",
            routing_summary.get("weights_global_promotion") is False
            and routing_summary.get("routing_decision") == "use_weights_selectively_when_same_surface_adapter_leaf_wins",
            {
                "weights_global_promotion": routing_summary.get("weights_global_promotion"),
                "routing_decision": routing_summary.get("routing_decision"),
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    summary = {
        "runs": len(runs),
        "cases": matrix.get("aggregate", {}).get("n_cases"),
        "production_adapter_count": production_adapter_count,
        "shadow_adapter_count": shadow_adapter_count,
        "same_surface_win_count": len(non_tool_adapter_records) - len(same_surface_bad),
        "count_mismatch_count": len(count_mismatches),
        "artifact_issue_count": len(artifact_issues),
        "adapter_artifact_hash_count": len(adapter_artifact_hashes),
        "adapter_artifact_identity_sha256": adapter_artifact_hashes,
        "adapter_artifact_min_model_bytes": adapter_artifact_min_model_bytes,
        "required_min_adapter_model_bytes": MIN_ADAPTER_MODEL_BYTES,
        "weights_global_promotion": False,
    }
    return {
        "status": "weights_selection_provenance_verified" if passed else "weights_selection_provenance_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "runs": runs,
        "safe_claims": [
            "Production-selected adapter use is recomputed from raw records and is smaller than the shadow adapter-selection measurement.",
            "Selected adapter-backed production leaves have same-surface non-adapter comparisons and replayable adapter artifacts.",
        ],
        "forbidden_claims": [
            "All shadow adapter-selected cases were production-selected.",
            "LoRA/weights are globally promoted.",
            "The external learning-factory goal is complete.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Weights Selection Provenance Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Production adapter count: `{summary['production_adapter_count']}`",
        f"- Shadow adapter count: `{summary['shadow_adapter_count']}`",
        f"- Same-surface win count: `{summary['same_surface_win_count']}`",
        f"- Count mismatches: `{summary['count_mismatch_count']}`",
        f"- Artifact issues: `{summary['artifact_issue_count']}`",
        f"- Adapter artifact identities hash-recorded: `{summary['adapter_artifact_hash_count']}`",
        f"- Minimum adapter artifact size: `{summary['adapter_artifact_min_model_bytes']}` bytes",
        f"- Weights globally promoted: `{summary['weights_global_promotion']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Runs", ""])
    for run in payload["runs"]:
        lines.append(
            f"- `{run.get('domain')}`: production `{run.get('raw_selected_from_counts')}`, "
            f"shadow `{run.get('raw_adapter_selected_from_counts')}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        parser.add_argument(f"--{name.replace('_', '-')}", default=default)
    parser.add_argument("--out", default=DEFAULT_OUT)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out = Path(args.out)
    payload = audit_weights_selection_provenance(
        load_json(Path(args.matrix)),
        load_json(Path(args.weights_routing_decision)),
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
