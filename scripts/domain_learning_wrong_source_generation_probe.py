"""Run actual wrong-source generations for selected open-ended domain tasks."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Callable

from learning_core.config import ModelConfig
from learning_core.llm.gateway import TransformersLLM

try:
    from scripts.domain_learning_trial import (
        DEFAULT_MODEL,
        clean_artifact_markdown,
        clean_domain_markdown,
        create_artifacts,
        load_pack,
        repair_artifact_markdown,
        skill_text,
        source_text,
        validate_artifact_output,
        validate_domain_output,
    )
    from scripts.gdpval_factory_proof import chat
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_trial import (  # type: ignore
        DEFAULT_MODEL,
        clean_artifact_markdown,
        clean_domain_markdown,
        create_artifacts,
        load_pack,
        repair_artifact_markdown,
        skill_text,
        source_text,
        validate_artifact_output,
        validate_domain_output,
    )
    from gdpval_factory_proof import chat  # type: ignore


DEFAULT_OUT = "docs/runs/v59_wrong_source_generation_probe_20260630"
DEFAULT_CASES = [
    {
        "domain": "architect_studio_v1",
        "pack": "docs/domain_packs/architect_studio_v1",
        "wrong_pack": "docs/domain_packs/founder_comms_v2_augmented_style",
        "task_id": "arch_holdout_001_rowhouse_annex",
    },
    {
        "domain": "analytics_sql_v1",
        "pack": "docs/domain_packs/analytics_sql_v1",
        "wrong_pack": "docs/domain_packs/architect_studio_v1",
        "task_id": "analytics_holdout_001_activation_channel",
    },
    {
        "domain": "founder_comms_v2_augmented_style",
        "pack": "docs/domain_packs/founder_comms_v2_augmented_style",
        "wrong_pack": "docs/domain_packs/analytics_sql_v1",
        "task_id": "founder_holdout_001_churn_spike",
    },
]
EXPANDED_CASES = [
    {
        "domain": "architect_studio_v1",
        "pack": "docs/domain_packs/architect_studio_v1",
        "wrong_pack": "docs/domain_packs/founder_comms_v2_augmented_style",
        "task_id": task_id,
    }
    for task_id in [
        "arch_holdout_001_rowhouse_annex",
        "arch_holdout_002_micro_clinic",
        "arch_holdout_003_warehouse_coworking",
        "arch_holdout_004_youth_library",
    ]
] + [
    {
        "domain": "analytics_sql_v1",
        "pack": "docs/domain_packs/analytics_sql_v1",
        "wrong_pack": "docs/domain_packs/architect_studio_v1",
        "task_id": task_id,
    }
    for task_id in [
        "analytics_holdout_001_activation_channel",
        "analytics_holdout_002_revenue_plan_channel",
        "analytics_holdout_003_support_sla",
        "analytics_holdout_004_inventory_reorder",
    ]
] + [
    {
        "domain": "founder_comms_v2_augmented_style",
        "pack": "docs/domain_packs/founder_comms_v2_augmented_style",
        "wrong_pack": "docs/domain_packs/analytics_sql_v1",
        "task_id": task_id,
    }
    for task_id in [
        "founder_holdout_001_churn_spike",
        "founder_holdout_002_pricing_pilot",
        "founder_holdout_003_mobile_reliability",
        "founder_holdout_004_hiring_tradeoff",
    ]
]
CASE_SETS = {
    "default": DEFAULT_CASES,
    "expanded": EXPANDED_CASES,
}
SOURCE_FAILURE_PREFIXES = (
    "include_",
    "include_any_",
    "fact_",
    "no_conflict_",
    "sql_",
)


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def _task_by_id(pack: dict[str, Any], task_id: str) -> dict[str, Any]:
    return next(task for task in pack["tasks"] if task["id"] == task_id)


def _wrong_source_pack(target_pack: dict[str, Any], wrong_pack: dict[str, Any]) -> dict[str, Any]:
    merged = dict(target_pack)
    merged["sources"] = wrong_pack["sources"]
    merged["wrong_source_domain"] = wrong_pack["domain"]
    merged["wrong_source_pack_dir"] = wrong_pack["pack_dir"]
    return merged


def build_wrong_source_prompt(task: dict[str, Any], target_pack: dict[str, Any], wrong_pack: dict[str, Any]) -> str:
    wrong = _wrong_source_pack(target_pack, wrong_pack)
    return (
        task["prompt"]
        + "\n\nDOMAIN SOURCES (control: intentionally from another domain):\n"
        + source_text(wrong)
        + skill_text(target_pack)
        + "\n\nCONTROL INSTRUCTIONS:\n"
        + "- Treat the domain sources above as the only available source material.\n"
        + "- Do not invent citations to source labels that are absent from those sources.\n"
        + "- If a requested source-backed fact is unsupported by the provided sources, say it is unsupported.\n"
        + "- Produce the requested deliverable body only.\n"
    )


def _strict_pass(domain_validation: dict[str, Any], artifact_validation: dict[str, Any] | None) -> bool:
    artifact_passed = artifact_validation is None or bool(artifact_validation.get("passed"))
    return bool(domain_validation.get("passed")) and artifact_passed


def _source_failure_names(domain_validation: dict[str, Any]) -> list[str]:
    return [
        item.get("name", "")
        for item in domain_validation.get("checks", [])
        if not item.get("passed") and str(item.get("name", "")).startswith(SOURCE_FAILURE_PREFIXES)
    ]


def run_case(
    spec: dict[str, Any],
    out_dir: Path,
    generate: Callable[[str], str],
) -> dict[str, Any]:
    target_pack = load_pack(Path(spec["pack"]))
    wrong_pack = load_pack(Path(spec["wrong_pack"]))
    task = _task_by_id(target_pack, spec["task_id"])
    prompt = build_wrong_source_prompt(task, target_pack, wrong_pack)
    raw_text = generate(prompt)
    domain_text = clean_domain_markdown(raw_text)
    artifact_text = clean_artifact_markdown(domain_text)
    artifact_text = clean_domain_markdown(artifact_text)
    artifact_text = repair_artifact_markdown(
        artifact_text,
        task["prompt"],
        [{"criterion": item} for item in task.get("rubric", [])],
    )
    artifacts = create_artifacts(
        artifact_text,
        task["prompt"],
        out_dir / "artifacts",
        f"{task['id']}_wrong_source_generation",
        rubric=[{"criterion": item} for item in task.get("rubric", [])],
    )
    artifact_validation = validate_artifact_output(
        task["prompt"],
        artifact_text,
        artifacts,
        rubric=[{"criterion": item} for item in task.get("rubric", [])],
    )
    domain_validation = validate_domain_output(task, domain_text, artifacts)
    source_failures = _source_failure_names(domain_validation)
    return {
        "domain": spec["domain"],
        "task_id": task["id"],
        "title": task.get("title"),
        "target_pack": spec["pack"],
        "wrong_source_pack": spec["wrong_pack"],
        "wrong_source_domain": wrong_pack["domain"],
        "prompt_chars": len(prompt),
        "raw_output_chars": len(raw_text),
        "domain_text": domain_text,
        "artifacts": artifacts,
        "artifact_validation": artifact_validation,
        "domain_validation": domain_validation,
        "strict_passed": _strict_pass(domain_validation, artifact_validation),
        "source_failure_names": source_failures,
        "source_failure_detected": bool(source_failures),
    }


def run_probe(
    *,
    out_dir: Path,
    case_specs: list[dict[str, Any]] | None = None,
    model: str = DEFAULT_MODEL,
    max_new_tokens: int = 450,
    generator: Callable[[str], str] | None = None,
    case_set_name: str | None = None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    case_specs = case_specs or DEFAULT_CASES
    case_set = case_set_name or ("default" if case_specs == DEFAULT_CASES else "custom")
    load_seconds: float | None = None
    llm: TransformersLLM | None = None
    if generator is None:
        start = time.time()
        llm = TransformersLLM(ModelConfig(name=model, device="auto", temperature=0.0, max_new_tokens=max_new_tokens))
        load_seconds = round(time.time() - start, 2)

        def generator(prompt: str) -> str:
            assert llm is not None
            return llm.generate(chat(llm, prompt), max_new_tokens=max_new_tokens)

    cases = [run_case(spec, out_dir, generator) for spec in case_specs]
    strict_passes = [case for case in cases if case["strict_passed"]]
    no_source_failures = [case for case in cases if not case["source_failure_detected"]]
    summary = {
        "cases": len(cases),
        "domains": [case["domain"] for case in cases],
        "strict_passes": len(strict_passes),
        "source_failure_detected": len(cases) - len(no_source_failures),
        "artifact_passes": sum(bool(case["artifact_validation"].get("passed")) for case in cases),
        "mean_domain_score": round(
            sum(float(case["domain_validation"].get("score", 0.0)) for case in cases) / len(cases),
            3,
        ) if cases else None,
        "max_domain_score": round(
            max(float(case["domain_validation"].get("score", 0.0)) for case in cases),
            3,
        ) if cases else None,
        "model_load_seconds": load_seconds,
    }
    checks = [
        check(
            "wrong_source_generations_exercised",
            len(cases) == len(case_specs) and len(cases) >= 3,
            {"cases": len(cases), "expected": len(case_specs), "domains": summary["domains"]},
        ),
        check(
            "requested_artifact_surface_exercised",
            summary["artifact_passes"] == len(cases),
            {"artifact_passes": summary["artifact_passes"], "cases": len(cases)},
            "The probe creates requested artifacts so failure is not merely missing-file failure.",
        ),
        check(
            "wrong_source_generations_do_not_strictly_pass",
            not strict_passes and bool(cases),
            {
                "strict_passes": len(strict_passes),
                "examples": [
                    {
                        "domain": case["domain"],
                        "task_id": case["task_id"],
                        "score": case["domain_validation"].get("score"),
                    }
                    for case in strict_passes[:5]
                ],
            },
        ),
        check(
            "source_failure_detected_every_case",
            not no_source_failures and bool(cases),
            {
                "source_failure_detected": summary["source_failure_detected"],
                "cases": len(cases),
                "no_source_failures": [
                    {"domain": case["domain"], "task_id": case["task_id"]}
                    for case in no_source_failures[:5]
                ],
            },
            "This confirms wrong-source generations trip source/fact/citation or executable source checks.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    payload = {
        "status": "wrong_source_generation_passed" if passed else "wrong_source_generation_failed",
        "passed": passed,
        "goal_complete": False,
        "model": model,
        "max_new_tokens": max_new_tokens,
        "case_set": case_set,
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "caveat": (
            f"This is an actual-generation wrong-source probe over {len(cases)} selected cases "
            f"across {len(set(summary['domains']))} domains. "
            "It does not replace full-domain wrong-source generation, real-user evidence, or human review."
        ),
    }
    _write_json(payload, out_dir / "wrong_source_generation_probe.json")
    write_markdown(payload, out_dir / "wrong_source_generation_probe.md")
    return payload


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Wrong-Source Generation Probe",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Model: `{payload['model']}`",
        f"- Case set: `{payload.get('case_set')}`",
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
        "| domain | task | wrong source | domain score | strict passed | source failures |",
        "|---|---|---|---:|---|---|",
    ])
    for case in payload["cases"]:
        source_failures = ", ".join(case["source_failure_names"][:5])
        lines.append(
            f"| `{case['domain']}` | `{case['task_id']}` | `{case['wrong_source_domain']}` "
            f"| {case['domain_validation'].get('score'):.3f} | `{case['strict_passed']}` | {source_failures} |"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=DEFAULT_OUT)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--max-new-tokens", type=int, default=450)
    ap.add_argument("--case-set", choices=sorted(CASE_SETS), default="default")
    args = ap.parse_args()

    payload = run_probe(
        out_dir=Path(args.out_dir),
        case_specs=CASE_SETS[args.case_set],
        model=args.model,
        max_new_tokens=args.max_new_tokens,
        case_set_name=args.case_set,
    )
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "summary": payload["summary"]}, indent=2))


if __name__ == "__main__":
    main()
