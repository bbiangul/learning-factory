"""Audit whether the LoRA/weights lane is admissible evidence.

This is stricter than the contribution audit. It separates three claims:

1. weights were actually exercised with replayable adapter artifacts;
2. weights produced a conditional isolated signal on held-out tool contracts;
3. weights are globally promotion-ready for the GDP-style factory proof.

The current expected result is (1) and (2) yes, (3) no.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "weights_contribution": "docs/runs/v70_weights_contribution_audit_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "tool_lora_aggregate": "docs/runs/v32_tool_call_lora_induced_guard_aggregate_20260630.json",
    "gdp_weight_gates": [
        "docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights/weights_gate.json",
        "docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights/weights_gate.json",
    ],
}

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


def mean_delta(aggregate: dict[str, Any], lane: str, baseline: str) -> float | None:
    means = aggregate.get("mean_scores", {})
    if means.get(lane) is None or means.get(baseline) is None:
        return None
    return round(float(means[lane]) - float(means[baseline]), 3)


def clean_delta(aggregate: dict[str, Any], lane: str, baseline: str) -> int | None:
    clean = aggregate.get("clean_cases", {})
    if lane not in clean or baseline not in clean:
        return None
    return int(clean[lane]) - int(clean[baseline])


def adapter_artifact_summary(adapter_path: Path) -> dict[str, Any]:
    config_path = adapter_path / "adapter_config.json"
    model_path = adapter_path / "adapter_model.safetensors"
    config: dict[str, Any] = {}
    if config_path.exists():
        config = load_json(config_path)
    config_sha256 = sha256_file(config_path)
    model_sha256 = sha256_file(model_path)
    model_bytes = model_path.stat().st_size if model_path.exists() else 0
    return {
        "path": str(adapter_path),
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


def summarize_tool_run(run_dir: Path) -> dict[str, Any]:
    config_path = run_dir / "probe_config.json"
    records_path = run_dir / "records.jsonl"
    config = load_json(config_path) if config_path.exists() else {}
    records = load_jsonl(records_path) if records_path.exists() else []

    lanes = sorted({lane for rec in records for lane in rec.get("lanes", {})})
    required_adapter_lanes = [
        lane
        for lane in ["adapter_tool", "adapter_source_tool"]
        if lane in lanes or not lanes
    ]
    adapter_paths = sorted(
        {
            rec["adapter_path"]
            for rec in records
            if isinstance(rec.get("adapter_path"), str) and rec.get("adapter_path")
        }
    )
    adapter_artifacts = [adapter_artifact_summary(Path(path)) for path in adapter_paths]
    train_ids = set(config.get("train_ids") or [])
    heldout_ids = set(config.get("heldout_ids") or [])
    overlap = sorted(train_ids & heldout_ids)
    lane_counts = {
        lane: sum(1 for rec in records if lane in rec.get("lanes", {}))
        for lane in lanes
    }
    adapter_lane_outputs = {
        lane: sum(
            1
            for rec in records
            if rec.get("lanes", {}).get(lane, {}).get("output")
            and rec.get("lanes", {}).get(lane, {}).get("domain_validation")
        )
        for lane in required_adapter_lanes
    }
    artifacts_complete = bool(adapter_artifacts) and all(
        item["config_exists"]
        and item["model_exists"]
        and item["model_bytes"] >= MIN_ADAPTER_MODEL_BYTES
        and isinstance(item.get("config_sha256"), str)
        and len(item.get("config_sha256", "")) == 64
        and isinstance(item.get("model_sha256"), str)
        and len(item.get("model_sha256", "")) == 64
        and isinstance(item.get("artifact_identity_sha256"), str)
        and len(item.get("artifact_identity_sha256", "")) == 64
        and item["base_model_name_or_path"] == EXPECTED_LORA_BASE_MODEL
        and item["peft_type"] == "LORA"
        and isinstance(item.get("rank"), int)
        and item["rank"] > 0
        and item["target_modules"] > 0
        for item in adapter_artifacts
    )
    return {
        "run_dir": str(run_dir),
        "records_exists": records_path.exists(),
        "config_exists": config_path.exists(),
        "records": len(records),
        "model": config.get("model"),
        "seed": config.get("seed"),
        "rank": config.get("rank"),
        "epochs": config.get("epochs"),
        "lanes": lanes,
        "lane_counts": lane_counts,
        "adapter_lane_outputs": adapter_lane_outputs,
        "adapter_paths": adapter_paths,
        "adapter_artifacts": adapter_artifacts,
        "adapter_artifacts_complete": artifacts_complete,
        "train_count": len(train_ids),
        "heldout_count": len(heldout_ids),
        "split_overlap": overlap,
        "split_clean": bool(train_ids) and bool(heldout_ids) and not overlap,
    }


def summarize_gdp_gate(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"path": str(path), "exists": False}
    gate = load_json(path)
    return {
        "path": str(path),
        "exists": True,
        "n_cases": gate.get("n_cases"),
        "promotion_gate_passed": gate.get("promotion_gate_passed"),
        "adapter_tools_vs_tools": gate.get("adapter_tools_vs_tools"),
        "full_with_adapter_vs_full": gate.get("full_with_adapter_vs_full"),
        "hygiene_gate_passed": gate.get("hygiene_gate_passed"),
        "regression_gate_passed": gate.get("regression_gate_passed"),
        "large_regression_count": gate.get("large_regression_count"),
    }


def audit_weights_lane_admission(
    weights_contribution: dict[str, Any],
    layer_audit: dict[str, Any],
    tool_lora_aggregate: dict[str, Any],
    *,
    gdp_gate_paths: list[Path],
    eps: float = 0.05,
) -> dict[str, Any]:
    layer_agg = layer_audit.get("aggregate", {})
    layer_metrics = layer_agg.get("layer_metrics", {})
    contribution_layers = weights_contribution.get("contribution_layers", {})
    tool_run_dirs = [
        Path(path)
        for path in weights_contribution.get("tool_lora_probe", {}).get("run_dirs", [])
    ]
    if not tool_run_dirs:
        tool_run_dirs = [Path(path) for path in tool_lora_aggregate.get("run_dirs", [])]
    tool_runs = [summarize_tool_run(path) for path in tool_run_dirs]
    adapter_artifact_hashes = sorted({
        artifact["artifact_identity_sha256"]
        for run in tool_runs
        for artifact in run.get("adapter_artifacts", [])
        if artifact.get("artifact_identity_sha256")
    })
    adapter_artifact_model_bytes = [
        int(artifact.get("model_bytes", 0))
        for run in tool_runs
        for artifact in run.get("adapter_artifacts", [])
    ]
    adapter_artifact_min_model_bytes = (
        min(adapter_artifact_model_bytes) if adapter_artifact_model_bytes else 0
    )
    gdp_gates = [summarize_gdp_gate(path) for path in gdp_gate_paths]

    adapter_source_delta = mean_delta(tool_lora_aggregate, "adapter_source_tool", "source_tool")
    adapter_source_clean_delta = clean_delta(tool_lora_aggregate, "adapter_source_tool", "source_tool")
    adapter_guard_delta = mean_delta(
        tool_lora_aggregate,
        "adapter_source_tool_induced_guard",
        "source_tool_induced_guard",
    )
    adapter_guard_clean_delta = clean_delta(
        tool_lora_aggregate,
        "adapter_source_tool_induced_guard",
        "source_tool_induced_guard",
    )

    formal_adapter_complete = (
        layer_agg.get("runs_with_adapter_only") == layer_agg.get("n_runs")
        and layer_agg.get("runs_with_adapter_tools") == layer_agg.get("n_runs")
        and layer_metrics.get("adapter_only_vs_base", {}).get("present_cases") == layer_agg.get("n_cases")
        and layer_metrics.get("adapter_tools_vs_tools", {}).get("present_cases") == layer_agg.get("n_cases")
        and layer_metrics.get("adapter_selected_vs_selected", {}).get("present_cases") == layer_agg.get("n_cases")
    )
    adapter_artifacts_replayable = bool(tool_runs) and all(
        run["records_exists"]
        and run["config_exists"]
        and run["records"] > 0
        and run["adapter_artifacts_complete"]
        and all(count == run["records"] for count in run["adapter_lane_outputs"].values())
        for run in tool_runs
    )
    split_clean = bool(tool_runs) and all(run["split_clean"] for run in tool_runs)
    tool_signal = (
        adapter_source_delta is not None
        and adapter_source_delta > eps
        and (adapter_source_clean_delta or 0) > 0
    )
    guard_saturates = (
        adapter_guard_delta is not None
        and abs(adapter_guard_delta) <= eps
        and (adapter_guard_clean_delta or 0) == 0
    )
    gdp_gates_exist = [gate for gate in gdp_gates if gate.get("exists")]
    gdp_promotion_ready = any(gate.get("promotion_gate_passed") is True for gate in gdp_gates_exist)
    gdp_not_admitted_with_evidence = bool(gdp_gates_exist) and not gdp_promotion_ready
    contribution_not_promoted = (
        weights_contribution.get("passed") is True
        and weights_contribution.get("promotion_decision") == "do_not_globally_promote_lora"
    )

    checks = [
        check(
            "weights_contribution_audit_current_and_conservative",
            contribution_not_promoted,
            {
                "status": weights_contribution.get("status"),
                "passed": weights_contribution.get("passed"),
                "promotion_decision": weights_contribution.get("promotion_decision"),
            },
        ),
        check(
            "formal_matrix_adapter_lanes_complete",
            formal_adapter_complete,
            {
                "runs_with_adapter_only": layer_agg.get("runs_with_adapter_only"),
                "runs_with_adapter_tools": layer_agg.get("runs_with_adapter_tools"),
                "runs": layer_agg.get("n_runs"),
                "cases": layer_agg.get("n_cases"),
                "adapter_only": layer_metrics.get("adapter_only_vs_base"),
                "adapter_tools": layer_metrics.get("adapter_tools_vs_tools"),
                "adapter_selected": layer_metrics.get("adapter_selected_vs_selected"),
            },
        ),
        check(
            "tool_lora_adapter_artifacts_replayable",
            adapter_artifacts_replayable,
            {
                "run_count": len(tool_runs),
                "runs": [
                    {
                        "run_dir": run["run_dir"],
                        "records": run["records"],
                        "adapter_paths": run["adapter_paths"],
                        "adapter_artifacts_complete": run["adapter_artifacts_complete"],
                        "adapter_artifacts": [
                            {
                                "path": artifact["path"],
                                "model_bytes": artifact["model_bytes"],
                                "min_model_bytes": artifact["min_model_bytes"],
                                "base_model_name_or_path": artifact["base_model_name_or_path"],
                                "peft_type": artifact["peft_type"],
                                "rank": artifact["rank"],
                                "target_modules": artifact["target_modules"],
                            }
                            for artifact in run["adapter_artifacts"]
                        ],
                        "adapter_lane_outputs": run["adapter_lane_outputs"],
                    }
                    for run in tool_runs
                ],
                "adapter_artifact_hash_count": len(adapter_artifact_hashes),
                "adapter_artifact_min_model_bytes": adapter_artifact_min_model_bytes,
                "required_min_model_bytes": MIN_ADAPTER_MODEL_BYTES,
            },
            "Replayable means the referenced Gemma 4 E4B-it LoRA adapter files are still present, hash-recorded, and above the anti-stub size floor; it does not mean this audit retrained them.",
        ),
        check(
            "tool_lora_train_heldout_split_clean",
            split_clean,
            {
                "runs": [
                    {
                        "run_dir": run["run_dir"],
                        "train_count": run["train_count"],
                        "heldout_count": run["heldout_count"],
                        "split_overlap": run["split_overlap"],
                    }
                    for run in tool_runs
                ],
            },
        ),
        check(
            "conditional_tool_contract_weight_signal",
            tool_signal,
            {
                "adapter_source_tool_vs_source_tool_mean_delta": adapter_source_delta,
                "adapter_source_tool_vs_source_tool_clean_delta": adapter_source_clean_delta,
                "adapter_source_metric": contribution_layers.get("tool_contract_adapter_source_vs_source"),
                "seed_cases": tool_lora_aggregate.get("n_seed_cases"),
                "runs": tool_lora_aggregate.get("n_runs"),
            },
            "This isolates a narrow weights-with-source/tool-contract behavior, not broad professional-domain mastery.",
        ),
        check(
            "deterministic_guard_saturates_weight_delta",
            guard_saturates,
            {
                "adapter_guard_vs_no_adapter_guard_mean_delta": adapter_guard_delta,
                "adapter_guard_vs_no_adapter_guard_clean_delta": adapter_guard_clean_delta,
                "guard_metric": contribution_layers.get("tool_contract_adapter_guard_vs_no_adapter_guard"),
            },
            "Once the stronger deterministic guard is induced, both adapter and no-adapter routes hit the clean ceiling.",
        ),
        check(
            "gdp_style_weight_promotion_not_admitted",
            gdp_not_admitted_with_evidence,
            {"gates": gdp_gates},
            "The GDP-style weights gates are documented and do not admit global LoRA promotion.",
        ),
        check(
            "global_weight_overclaim_blocked",
            contribution_not_promoted and not gdp_promotion_ready,
            {
                "promotion_decision": weights_contribution.get("promotion_decision"),
                "any_gdp_gate_promoted": gdp_promotion_ready,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    weights_exercised = formal_adapter_complete and adapter_artifacts_replayable and split_clean
    admission_decision = (
        "globally_admit_lora_weights"
        if passed and gdp_promotion_ready
        else "admit_conditional_weights_signal_do_not_globally_promote"
        if passed and weights_exercised and tool_signal
        else "do_not_admit_weights_lane_until_evidence_fixed"
    )
    return {
        "status": (
            "weights_lane_exercised_conditional_not_globally_admitted"
            if admission_decision == "admit_conditional_weights_signal_do_not_globally_promote"
            else "weights_lane_globally_admitted"
            if admission_decision == "globally_admit_lora_weights"
            else "weights_lane_admission_failed"
        ),
        "passed": passed,
        "admission_decision": admission_decision,
        "weights_exercised_with_replayable_adapters": weights_exercised,
        "conditional_weight_signal_admitted": passed and tool_signal,
        "weights_globally_admitted": passed and gdp_promotion_ready,
        "eps": eps,
        "summary": {
            "formal_matrix_runs": layer_agg.get("n_runs"),
            "formal_matrix_cases": layer_agg.get("n_cases"),
            "tool_lora_runs": len(tool_runs),
            "tool_lora_seed_cases": tool_lora_aggregate.get("n_seed_cases"),
            "adapter_source_tool_vs_source_tool_mean_delta": adapter_source_delta,
            "adapter_source_tool_vs_source_tool_clean_delta": adapter_source_clean_delta,
            "guard_saturated_mean_delta": adapter_guard_delta,
            "gdp_weight_gates": len(gdp_gates_exist),
            "gdp_promotion_ready": gdp_promotion_ready,
            "adapter_artifact_hash_count": len(adapter_artifact_hashes),
            "adapter_artifact_identity_sha256": adapter_artifact_hashes,
            "adapter_artifact_min_model_bytes": adapter_artifact_min_model_bytes,
            "required_min_adapter_model_bytes": MIN_ADAPTER_MODEL_BYTES,
        },
        "checks": checks,
        "tool_runs": tool_runs,
        "gdp_gates": gdp_gates,
        "allowed_claims": [
            "LoRA/weights were exercised with persisted adapter artifacts on the audited tool-contract seeds.",
            "A conditional adapter+source tool-contract signal exists before deterministic guards saturate the task.",
            "The current factory proof may treat weights as optional/experimental and measured.",
        ],
        "forbidden_claims": [
            "LoRA/weights are globally promoted for the current GDP-style proof.",
            "Weights-only professional-domain learning is proven reliable.",
            "The learning factory goal is complete without real/anonymized user evidence and blind review.",
        ],
        "next_experiment": (
            "Run a fresh real/anonymized user-domain pack with base, source/RAG, tools, repair, LoRA-only, "
            "LoRA+source/tools, and selected routes; admit weights only if same-surface LoRA controls win "
            "without large regressions under blind review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Weights Lane Admission Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Admission decision: `{payload['admission_decision']}`",
        f"- Replayable adapters: `{payload['weights_exercised_with_replayable_adapters']}`",
        f"- Conditional weight signal admitted: `{payload['conditional_weight_signal_admitted']}`",
        f"- Weights globally admitted: `{payload['weights_globally_admitted']}`",
        "",
        "## Summary",
        "",
        f"- Formal matrix: `{summary['formal_matrix_runs']}` runs, `{summary['formal_matrix_cases']}` cases",
        f"- Tool LoRA: `{summary['tool_lora_runs']}` runs, `{summary['tool_lora_seed_cases']}` seed-cases",
        f"- Adapter+source vs source mean delta: `{summary['adapter_source_tool_vs_source_tool_mean_delta']}`",
        f"- Adapter+source vs source clean delta: `{summary['adapter_source_tool_vs_source_tool_clean_delta']}`",
        f"- Guard-saturated mean delta: `{summary['guard_saturated_mean_delta']}`",
        f"- GDP weights gates inspected: `{summary['gdp_weight_gates']}`",
        f"- GDP promotion ready: `{summary['gdp_promotion_ready']}`",
        f"- Adapter artifact identities hash-recorded: `{summary['adapter_artifact_hash_count']}`",
        f"- Minimum adapter artifact size: `{summary['adapter_artifact_min_model_bytes']}` bytes",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---:|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 360:
            evidence = evidence[:357] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend([
        "",
        "## User Reading",
        "",
        "Weights did run, and there is a real conditional signal in the tool-contract lane. "
        "That signal is not yet the main product proof: stronger source/tool/guard routes erase the adapter delta, "
        "and GDP-style weights gates still block global LoRA promotion.",
        "",
        "## Allowed Claims",
        "",
    ])
    for claim in payload["allowed_claims"]:
        lines.append(f"- {claim}")
    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["forbidden_claims"]:
        lines.append(f"- {claim}")
    lines.extend(["", "## Next Experiment", "", payload["next_experiment"]])
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights-contribution", default=DEFAULTS["weights_contribution"])
    ap.add_argument("--layer-audit", default=DEFAULTS["layer_audit"])
    ap.add_argument("--tool-lora-aggregate", default=DEFAULTS["tool_lora_aggregate"])
    ap.add_argument("--gdp-weight-gate", action="append", dest="gdp_weight_gates")
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    gdp_gate_paths = [
        Path(path)
        for path in (args.gdp_weight_gates or DEFAULTS["gdp_weight_gates"])
    ]
    payload = audit_weights_lane_admission(
        load_json(Path(args.weights_contribution)),
        load_json(Path(args.layer_audit)),
        load_json(Path(args.tool_lora_aggregate)),
        gdp_gate_paths=gdp_gate_paths,
        eps=args.eps,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({
        "passed": payload["passed"],
        "status": payload["status"],
        "admission_decision": payload["admission_decision"],
        "weights_globally_admitted": payload["weights_globally_admitted"],
    }, indent=2))


if __name__ == "__main__":
    main()
