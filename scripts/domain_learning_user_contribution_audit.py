"""Build a user-facing, per-domain contribution audit from layer evidence."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULTS = {
    "matrix": "docs/runs/v69_domain_learning_proof_matrix_20260630.json",
    "layer_audit": "docs/runs/v70_layer_isolation_audit_20260630.json",
    "weights_contribution": "docs/runs/v70_weights_contribution_audit_20260630.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def metric(metrics: dict[str, Any], name: str) -> dict[str, Any]:
    return metrics.get(name, {})


def mean_delta(metrics: dict[str, Any], name: str) -> float | None:
    value = metric(metrics, name).get("mean_delta")
    return float(value) if value is not None else None


def _positive_over_negative(item: dict[str, Any]) -> bool:
    return int(item.get("positive_cases", 0)) > int(item.get("negative_cases", 0))


def classify_metric(item: dict[str, Any], *, eps: float) -> str:
    delta = item.get("mean_delta")
    if delta is None:
        return "missing"
    delta = float(delta)
    if delta > eps and _positive_over_negative(item):
        return "material_positive"
    if delta < -eps:
        return "negative"
    if int(item.get("positive_cases", 0)) > 0 and int(item.get("negative_cases", 0)) > 0:
        return "mixed"
    return "neutral"


def classify_weights(run: dict[str, Any], *, eps: float) -> str:
    metrics = run.get("metrics", {})
    adapter_selected = metric(metrics, "adapter_selected_vs_selected")
    adapter_tools = metric(metrics, "adapter_tools_vs_tools")
    adapter_only = metric(metrics, "adapter_only_vs_base")
    if classify_metric(adapter_selected, eps=eps) == "material_positive":
        return "locally_selected_but_not_global"
    if classify_metric(adapter_tools, eps=eps) == "material_positive":
        return "conditional_same_surface_signal"
    if classify_metric(adapter_only, eps=eps) == "material_positive":
        return "weights_only_signal"
    if any(classify_metric(item, eps=eps) == "negative" for item in [adapter_selected, adapter_tools, adapter_only]):
        return "regression_or_noise"
    return "neutral_or_mixed"


def selected_adapter_cases(selected_sources: dict[str, int]) -> int:
    return sum(
        count
        for name, count in selected_sources.items()
        if name.startswith("full_with_adapter") or name.startswith("adapter_")
    )


def selected_tool_cases(selected_sources: dict[str, int]) -> int:
    return sum(
        count
        for name, count in selected_sources.items()
        if "tool" in name or "guard" in name
    )


def selected_repair_cases(selected_sources: dict[str, int]) -> int:
    return sum(
        count
        for name, count in selected_sources.items()
        if any(marker in name for marker in ["repaired", "constrained", "tool", "guard"])
    )


def domain_card(run: dict[str, Any], *, eps: float) -> dict[str, Any]:
    metrics = run.get("metrics", {})
    selected_sources = run.get("selected_sources", {})
    n_cases = int(run.get("n_cases", 0))
    adapter_cases = selected_adapter_cases(selected_sources)
    tool_cases = selected_tool_cases(selected_sources)
    repair_cases = selected_repair_cases(selected_sources)
    weights_label = classify_weights(run, eps=eps)
    return {
        "domain": run.get("domain"),
        "cases": n_cases,
        "source_rag": {
            "mean_delta": mean_delta(metrics, "source_rag_vs_base"),
            "classification": classify_metric(metric(metrics, "source_rag_vs_base"), eps=eps),
        },
        "tools_execution": {
            "mean_delta": mean_delta(metrics, "tools_vs_base"),
            "classification": classify_metric(metric(metrics, "tools_vs_base"), eps=eps),
            "selected_cases": tool_cases,
        },
        "repair_selection": {
            "mean_delta": mean_delta(metrics, "selected_vs_full"),
            "classification": classify_metric(metric(metrics, "selected_vs_full"), eps=eps),
            "selected_cases": repair_cases,
        },
        "weights_lora": {
            "adapter_only_delta": mean_delta(metrics, "adapter_only_vs_base"),
            "adapter_tools_delta": mean_delta(metrics, "adapter_tools_vs_tools"),
            "adapter_selected_delta": mean_delta(metrics, "adapter_selected_vs_selected"),
            "classification": weights_label,
            "selected_cases": adapter_cases,
        },
        "selected_sources": selected_sources,
        "user_reading": user_reading(run, weights_label, tool_cases, repair_cases),
    }


def user_reading(run: dict[str, Any], weights_label: str, tool_cases: int, repair_cases: int) -> str:
    domain = run.get("domain")
    if weights_label in {"locally_selected_but_not_global", "conditional_same_surface_signal"}:
        weights = "weights helped locally but stayed behind the same strict selector"
    elif weights_label == "weights_only_signal":
        weights = "weights changed behavior before stronger factory controls"
    elif weights_label == "regression_or_noise":
        weights = "weights were noisy or regressive"
    else:
        weights = "weights were neutral or mixed"
    tool_text = "tools/execution were selected" if tool_cases else "tools were measured but not the lead route"
    repair_text = "repair/selection carried the user-safe route" if repair_cases else "selection stayed close to the full lane"
    return f"{domain}: source grounding plus {tool_text}; {repair_text}; {weights}."


def audit_user_contribution(
    matrix: dict[str, Any],
    layer_audit: dict[str, Any],
    weights_contribution: dict[str, Any],
    *,
    eps: float = 0.05,
) -> dict[str, Any]:
    matrix_agg = matrix.get("aggregate", {})
    layer_agg = layer_audit.get("aggregate", {})
    layer_metrics = layer_agg.get("layer_metrics", {})
    cards = [domain_card(run, eps=eps) for run in layer_audit.get("runs", [])]
    card_cases = sum(card["cases"] for card in cards)
    adapter_selected_total = sum(card["weights_lora"]["selected_cases"] for card in cards)
    tool_selected_total = sum(card["tools_execution"]["selected_cases"] for card in cards)
    repair_selected_total = sum(card["repair_selection"]["selected_cases"] for card in cards)

    checks = [
        check(
            "input_audits_passed",
            bool(layer_audit.get("passed")) and bool(weights_contribution.get("passed")),
            {
                "layer_status": layer_audit.get("status"),
                "weights_status": weights_contribution.get("status"),
            },
        ),
        check(
            "user_view_covers_matrix",
            len(cards) == matrix_agg.get("n_runs")
            and card_cases == matrix_agg.get("n_cases")
            and layer_agg.get("n_cases") == matrix_agg.get("n_cases"),
            {
                "cards": len(cards),
                "matrix_runs": matrix_agg.get("n_runs"),
                "card_cases": card_cases,
                "matrix_cases": matrix_agg.get("n_cases"),
                "layer_cases": layer_agg.get("n_cases"),
            },
        ),
        check(
            "weak_base_and_factory_lift_visible",
            matrix_agg.get("base_mean") is not None
            and float(matrix_agg.get("base_mean")) <= 0.60
            and matrix_agg.get("user_selected_delta_vs_base") is not None
            and float(matrix_agg.get("user_selected_delta_vs_base")) >= 0.20
            and matrix_agg.get("user_selected_wins_vs_base") == matrix_agg.get("n_cases"),
            {
                "base_mean": matrix_agg.get("base_mean"),
                "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
                "selected_wins_vs_base": matrix_agg.get("user_selected_wins_vs_base"),
                "cases": matrix_agg.get("n_cases"),
            },
        ),
        check(
            "source_rag_materially_contributes",
            mean_delta(layer_metrics, "source_rag_vs_base") is not None
            and mean_delta(layer_metrics, "source_rag_vs_base") >= 0.20
            and _positive_over_negative(metric(layer_metrics, "source_rag_vs_base")),
            metric(layer_metrics, "source_rag_vs_base"),
        ),
        check(
            "tools_execution_materially_contributes",
            mean_delta(layer_metrics, "tools_vs_base") is not None
            and mean_delta(layer_metrics, "tools_vs_base") >= 0.20
            and _positive_over_negative(metric(layer_metrics, "tools_vs_base"))
            and tool_selected_total > 0,
            {
                "tools_vs_base": metric(layer_metrics, "tools_vs_base"),
                "tool_selected_cases": tool_selected_total,
            },
        ),
        check(
            "repair_selection_materially_contributes",
            mean_delta(layer_metrics, "selected_vs_full") is not None
            and mean_delta(layer_metrics, "selected_vs_full") > eps
            and int(metric(layer_metrics, "selected_vs_full").get("positive_cases", 0)) > 0
            and int(metric(layer_metrics, "selected_vs_full").get("negative_cases", 0)) == 0
            and repair_selected_total == matrix_agg.get("n_cases"),
            {
                "selected_vs_full": metric(layer_metrics, "selected_vs_full"),
                "repair_or_selection_selected_cases": repair_selected_total,
            },
        ),
        check(
            "weights_isolated_without_global_promotion",
            weights_contribution.get("promotion_decision") == "do_not_globally_promote_lora"
            and int(matrix_agg.get("weights_promoted_runs", 0)) == 0
            and metric(layer_metrics, "adapter_only_vs_base").get("present_cases") == matrix_agg.get("n_cases")
            and metric(layer_metrics, "adapter_tools_vs_tools").get("present_cases") == matrix_agg.get("n_cases")
            and mean_delta(layer_metrics, "adapter_selected_vs_selected") is not None
            and mean_delta(layer_metrics, "adapter_selected_vs_selected") <= eps,
            {
                "promotion_decision": weights_contribution.get("promotion_decision"),
                "weights_promoted_runs": matrix_agg.get("weights_promoted_runs"),
                "adapter_only_vs_base": metric(layer_metrics, "adapter_only_vs_base"),
                "adapter_tools_vs_tools": metric(layer_metrics, "adapter_tools_vs_tools"),
                "adapter_selected_vs_selected": metric(layer_metrics, "adapter_selected_vs_selected"),
                "adapter_selected_cases": adapter_selected_total,
            },
            "Weights can show local or conditional signal, but this audit preserves the no-global-promotion boundary.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "user_contribution_view_verified" if passed else "user_contribution_view_failed",
        "passed": passed,
        "goal_complete": False,
        "eps": eps,
        "summary": {
            "runs": matrix_agg.get("n_runs"),
            "cases": matrix_agg.get("n_cases"),
            "base_mean": matrix_agg.get("base_mean"),
            "selected_mean": matrix_agg.get("user_selected_mean"),
            "selected_delta_vs_base": matrix_agg.get("user_selected_delta_vs_base"),
            "source_rag_mean_delta": mean_delta(layer_metrics, "source_rag_vs_base"),
            "tools_mean_delta": mean_delta(layer_metrics, "tools_vs_base"),
            "repair_selection_mean_delta": mean_delta(layer_metrics, "selected_vs_full"),
            "adapter_only_mean_delta": mean_delta(layer_metrics, "adapter_only_vs_base"),
            "adapter_tools_mean_delta": mean_delta(layer_metrics, "adapter_tools_vs_tools"),
            "adapter_selected_mean_delta": mean_delta(layer_metrics, "adapter_selected_vs_selected"),
            "tool_selected_cases": tool_selected_total,
            "repair_or_selection_selected_cases": repair_selected_total,
            "adapter_selected_cases": adapter_selected_total,
        },
        "domain_cards": cards,
        "checks": checks,
        "safe_claim": (
            "From the user's point of view, the verified lift comes primarily from source grounding, "
            "tools/execution, repair, and strict selection. LoRA/weights were exercised and measured, "
            "but remain optional and not globally promoted."
        ),
        "forbidden_claims": [
            "LoRA/weights are globally promoted.",
            "Weights-only learning explains the production proof.",
            "The full learning-factory goal is complete without external evidence.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# User Contribution Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Safe claim: {payload['safe_claim']}",
        "",
        "## Summary",
        "",
        f"- Runs: `{summary['runs']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Base mean: `{summary['base_mean']}`",
        f"- Selected mean: `{summary['selected_mean']}`",
        f"- Selected delta vs base: `{summary['selected_delta_vs_base']}`",
        f"- Source/RAG mean delta: `{summary['source_rag_mean_delta']}`",
        f"- Tools/execution mean delta: `{summary['tools_mean_delta']}`",
        f"- Repair/selection mean delta: `{summary['repair_selection_mean_delta']}`",
        f"- Adapter-only mean delta: `{summary['adapter_only_mean_delta']}`",
        f"- Adapter+tools mean delta: `{summary['adapter_tools_mean_delta']}`",
        f"- Adapter-selected mean delta: `{summary['adapter_selected_mean_delta']}`",
        f"- Tool-selected cases: `{summary['tool_selected_cases']}`",
        f"- Repair/selection-selected cases: `{summary['repair_or_selection_selected_cases']}`",
        f"- Adapter-selected cases: `{summary['adapter_selected_cases']}`",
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
    lines.extend([
        "",
        "## Domain Cards",
        "",
        "| domain | cases | source delta | tools delta | repair/selection delta | adapter-only delta | adapter+tools delta | adapter-selected delta | reading |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ])
    for card in payload["domain_cards"]:
        weights = card["weights_lora"]
        lines.append(
            f"| `{card['domain']}` | {card['cases']} | {card['source_rag']['mean_delta']} | "
            f"{card['tools_execution']['mean_delta']} | {card['repair_selection']['mean_delta']} | "
            f"{weights['adapter_only_delta']} | {weights['adapter_tools_delta']} | "
            f"{weights['adapter_selected_delta']} | {card['user_reading']} |"
        )
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    for name, default in DEFAULTS.items():
        ap.add_argument(f"--{name.replace('_', '-')}", default=default)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_user_contribution(
        load_json(Path(args.matrix)),
        load_json(Path(args.layer_audit)),
        load_json(Path(args.weights_contribution)),
        eps=args.eps,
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
