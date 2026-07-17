"""Audit that the normal learn-content surface can learn active-gap playbooks."""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

try:
    from scripts.domain_learning_playbook_activation_audit import _sufficient_task
    from scripts.domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_playbook_activation_audit import _sufficient_task  # type: ignore
    from domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl  # type: ignore


DEFAULT_OUT = "docs/runs/v183_unified_learning_surface_audit_20260630.json"


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _settings(tmp_dir: Path) -> Settings:
    return Settings(
        db_path=str(tmp_dir / "unified_surface.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_dir / "adapters")),
    )


def audit_unified_learning_surface(specs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    specs = specs or DOMAIN_SPECS
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        engine = Engine(_settings(Path(tmp)))
        try:
            pack_id = engine.db.create_domain_pack("unified-gap-learning")
            for index, spec in enumerate(specs, start=1):
                examples = load_jsonl(Path(spec["pack_dir"]) / "training_examples.jsonl")
                learned = engine.learn(
                    pack_id,
                    [{
                        "domain": spec["domain"],
                        "label": spec.get("label"),
                        "keywords": spec.get("keywords", []),
                        "examples": examples,
                    }],
                    auto_train=False,
                )
                playbook = next(
                    (
                        payload
                        for payload in engine.db.list_knowledge_gap_playbooks()
                        if payload["domain"] == spec["domain"]
                    ),
                    None,
                )
                underspecified = engine.diagnose_knowledge_gap(spec["underspecified_task"])
                sufficient_task = (
                    _sufficient_task(playbook)
                    if playbook
                    else f"{spec.get('label', spec['domain'])} task with known requirements: required sections; table schema fields columns"
                )
                sufficient = engine.diagnose_knowledge_gap(sufficient_task)
                cases.append(
                    {
                        "domain": spec["domain"],
                        "expected_registered_min": index,
                        "routed_lanes": [item["lane"] for item in learned["routed"]],
                        "applied": learned["applied"].get("knowledge_gap_playbook", {}),
                        "playbook_persisted": playbook is not None,
                        "induced_slots": len((playbook or {}).get("slots", [])),
                        "underspecified": {
                            "domain": underspecified["assessment"]["domain"],
                            "decision": underspecified["assessment"]["decision"],
                            "question_count": underspecified["assessment"]["question_count"],
                            "learned_playbooks": underspecified["learned_playbooks"],
                        },
                        "sufficient_context": {
                            "domain": sufficient["assessment"]["domain"],
                            "decision": sufficient["assessment"]["decision"],
                            "question_count": sufficient["assessment"]["question_count"],
                            "learned_playbooks": sufficient["learned_playbooks"],
                        },
                    }
                )
        finally:
            engine.close()

    route_correct = sum(
        1
        for item in cases
        if "knowledge_gap_playbook" in item["routed_lanes"]
        and item["applied"].get("playbooks_learned") == 1
        and item["applied"].get("registered_playbooks", 0) >= item["expected_registered_min"]
    )
    underspecified_correct = sum(
        1
        for item in cases
        if item["underspecified"]["domain"] == item["domain"]
        and item["underspecified"]["decision"] == "ask_clarifying_questions"
        and item["underspecified"]["question_count"] >= 3
    )
    sufficient_correct = sum(
        1
        for item in cases
        if item["sufficient_context"]["domain"] == item["domain"]
        and item["sufficient_context"]["decision"] == "answer"
        and item["sufficient_context"]["question_count"] == 0
    )
    summary = {
        "domains": sorted(item["domain"] for item in cases),
        "domain_count": len(cases),
        "learn_content_route_correct": route_correct,
        "underspecified_correct": underspecified_correct,
        "sufficient_context_correct": sufficient_correct,
        "min_induced_slots": min((item["induced_slots"] for item in cases), default=0),
        "product_surface": "Engine.learn / POST /packs/{pack_id}/learn-content",
        "activation_surface": "Engine.diagnose_knowledge_gap / POST /knowledge-gap",
        "weights_claimed": False,
    }
    checks = [
        check(
            "learn_content_routes_examples_to_playbook_learning",
            route_correct == len(cases),
            {
                "learn_content_route_correct": route_correct,
                "cases": len(cases),
            },
        ),
        check(
            "learn_content_playbooks_activate_in_diagnosis",
            underspecified_correct == len(cases),
            {
                "underspecified_correct": underspecified_correct,
                "cases": len(cases),
            },
        ),
        check(
            "learn_content_playbooks_do_not_overask_when_slots_present",
            sufficient_correct == len(cases),
            {
                "sufficient_context_correct": sufficient_correct,
                "cases": len(cases),
            },
        ),
        check(
            "learn_content_induced_playbooks_are_domain_rich",
            summary["min_induced_slots"] >= 4,
            {"min_induced_slots": summary["min_induced_slots"]},
        ),
        check(
            "no_weights_overclaim",
            summary["weights_claimed"] is False,
            {"weights_claimed": summary["weights_claimed"]},
            "This proves unified product-surface policy learning, not LoRA/weights internalization.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "unified_learning_surface_verified" if passed else "unified_learning_surface_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "safe_claims": [
            "The normal learn-content surface can learn active-gap question playbooks from domain examples.",
            "After learning through the normal surface, the ordinary knowledge-gap path asks learned specialist questions.",
        ],
        "forbidden_claims": [
            "Weights learned the question policy.",
            "The full external learning-factory goal is complete.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Unified Learning Surface Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Domains: `{summary['domain_count']}`",
        f"- Learn-content route correct: `{summary['learn_content_route_correct']}/{summary['domain_count']}`",
        f"- Underspecified correct: `{summary['underspecified_correct']}/{summary['domain_count']}`",
        f"- Sufficient-context correct: `{summary['sufficient_context_correct']}/{summary['domain_count']}`",
        f"- Product surface: `{summary['product_surface']}`",
        f"- Activation surface: `{summary['activation_surface']}`",
        f"- Weights claimed: `{summary['weights_claimed']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Cases", ""])
    for item in payload["cases"]:
        lines.append(
            f"- `{item['domain']}`: routed `{','.join(item['routed_lanes'])}`, "
            f"underspecified `{item['underspecified']['decision']}`, "
            f"sufficient `{item['sufficient_context']['decision']}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_unified_learning_surface()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
