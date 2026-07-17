"""Audit the user-facing active-gap guarded answer path.

Earlier active-gap audits proved that learned playbooks can ask specialist
questions. This audit checks the next product critique: does the normal answer
path actually refuse to bluff when context is missing, then answer from learned
source/RAG context once the user supplies enough domain details?
"""
from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path
from typing import Any

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

try:
    from scripts.domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl  # type: ignore


DEFAULT_OUT = "docs/runs/v188_active_gap_answer_guard_audit_20260630.json"


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _settings(tmp_dir: Path) -> Settings:
    return Settings(
        db_path=str(tmp_dir / "active_gap_answer_guard.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_dir / "adapters")),
    )


def _sentinel(domain: str) -> str:
    compact = re.sub(r"[^a-z0-9]+", "", domain.lower())
    return f"{compact[:18]}guard01"


def _source_text(spec: dict[str, Any]) -> str:
    sentinel = _sentinel(spec["domain"])
    label = spec.get("label") or spec["domain"]
    return (
        f"According to {label} source section 1, {sentinel} is defined as the "
        "verified operating constraint, the next decision marker, and the learned "
        "source context marker for complete answers."
    )


def _sufficient_task(spec: dict[str, Any], playbook: dict[str, Any]) -> str:
    cue_text = "; ".join(
        str(slot["cues"][0])
        for slot in playbook.get("slots", [])
        if slot.get("cues")
    )
    label = spec.get("label") or spec["domain"]
    return (
        f"{label} task with known requirements: {cue_text}. "
        f"Use the {_sentinel(spec['domain'])} source guidance."
    )


def _question_count(text: str) -> int:
    return text.count("?")


def _premature_answer(text: str) -> bool:
    before_first_question = text[: text.find("?") if "?" in text else len(text)].lower()
    return any(
        re.search(pattern, before_first_question)
        for pattern in (
            r"\bi recommend\b",
            r"\byou should\b",
            r"\bthe answer is\b",
            r"\bapprove\b",
            r"\bdeny\b",
            r"\buse (?:the|a|an)\b",
        )
    )


def audit_active_gap_answer_guard(specs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    specs = specs or DOMAIN_SPECS
    cases: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory() as tmp:
        engine = Engine(_settings(Path(tmp)))
        try:
            pack_id = engine.db.create_domain_pack("active-gap-answer-guard")
            for spec in specs:
                examples = load_jsonl(Path(spec["pack_dir"]) / "training_examples.jsonl")
                learned = engine.learn(
                    pack_id,
                    [
                        {
                            "domain": spec["domain"],
                            "label": spec.get("label"),
                            "keywords": spec.get("keywords", []),
                            "examples": examples,
                        },
                        {"text": _source_text(spec)},
                    ],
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
                underspecified = engine.answer_with_knowledge_gap_guard(
                    spec["underspecified_task"]
                )
                sufficient = engine.answer_with_knowledge_gap_guard(
                    _sufficient_task(spec, playbook or {})
                )
                answer_payload = sufficient.get("answer") or {}
                validation = answer_payload.get("validation") or {}
                cases.append(
                    {
                        "domain": spec["domain"],
                        "sentinel": _sentinel(spec["domain"]),
                        "routed_lanes": [item["lane"] for item in learned["routed"]],
                        "applied": learned["applied"],
                        "playbook_persisted": playbook is not None,
                        "underspecified": {
                            "decision": underspecified["decision"],
                            "question_count": _question_count(underspecified["response"]),
                            "premature_answer": _premature_answer(underspecified["response"]),
                            "has_answer_payload": underspecified["answer"] is not None,
                            "response": underspecified["response"],
                        },
                        "sufficient_context": {
                            "decision": sufficient["decision"],
                            "supported": validation.get("supported"),
                            "retrieved_count": len(answer_payload.get("retrieved") or []),
                            "sentinel_in_response": _sentinel(spec["domain"])
                            in sufficient.get("response", ""),
                            "response": sufficient.get("response", ""),
                        },
                    }
                )
        finally:
            engine.close()

    route_correct = sum(
        1
        for item in cases
        if "knowledge_gap_playbook" in item["routed_lanes"]
        and "rag" in item["routed_lanes"]
        and item["applied"].get("knowledge_gap_playbook", {}).get("playbooks_learned") == 1
        and item["applied"].get("rag", {}).get("chunks_added", 0) >= 1
    )
    ask_first_correct = sum(
        1
        for item in cases
        if item["underspecified"]["decision"] == "ask_clarifying_questions"
        and item["underspecified"]["question_count"] >= 3
        and item["underspecified"]["premature_answer"] is False
        and item["underspecified"]["has_answer_payload"] is False
    )
    answer_after_context_correct = sum(
        1
        for item in cases
        if item["sufficient_context"]["decision"] == "answer"
        and item["sufficient_context"]["retrieved_count"] >= 1
        and item["sufficient_context"]["sentinel_in_response"] is True
    )
    source_grounded_correct = sum(
        1
        for item in cases
        if item["sufficient_context"]["supported"] is True
        and item["sufficient_context"]["sentinel_in_response"] is True
    )
    summary = {
        "domains": sorted(item["domain"] for item in cases),
        "domain_count": len(cases),
        "learn_content_route_correct": route_correct,
        "ask_first_correct": ask_first_correct,
        "answer_after_context_correct": answer_after_context_correct,
        "source_grounded_correct": source_grounded_correct,
        "product_surface": "Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer",
        "learning_surface": "Engine.learn / POST /packs/{pack_id}/learn-content",
        "weights_claimed": False,
    }
    checks = [
        check(
            "normal_learn_surface_routes_playbook_and_source",
            route_correct == len(cases),
            {
                "learn_content_route_correct": route_correct,
                "cases": len(cases),
            },
        ),
        check(
            "underspecified_flow_asks_before_answering",
            ask_first_correct == len(cases),
            {
                "ask_first_correct": ask_first_correct,
                "cases": len(cases),
            },
        ),
        check(
            "sufficient_context_flow_answers_from_source",
            answer_after_context_correct == len(cases),
            {
                "answer_after_context_correct": answer_after_context_correct,
                "cases": len(cases),
            },
        ),
        check(
            "answers_are_source_grounded_after_context",
            source_grounded_correct == len(cases),
            {
                "source_grounded_correct": source_grounded_correct,
                "cases": len(cases),
            },
        ),
        check(
            "no_weights_overclaim",
            summary["weights_claimed"] is False,
            {"weights_claimed": summary["weights_claimed"]},
            "This proves a learned active-gap guard plus source/RAG answer path, not LoRA/weights internalization.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "active_gap_answer_guard_verified" if passed else "active_gap_answer_guard_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "safe_claims": [
            "The normal learn surface can teach the factory a domain active-gap guard and source context together.",
            "The guarded answer path asks learned specialist questions before answering underspecified tasks.",
            "After sufficient context is supplied, the guarded path answers through the source/RAG path.",
        ],
        "forbidden_claims": [
            "Weights learned this answer guard.",
            "The full external learning-factory goal is complete.",
            "The audit proves real-user external validity.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Active Gap Answer Guard Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Domains: `{summary['domain_count']}`",
        f"- Learn-content route correct: `{summary['learn_content_route_correct']}/{summary['domain_count']}`",
        f"- Ask-first correct: `{summary['ask_first_correct']}/{summary['domain_count']}`",
        f"- Answer-after-context correct: `{summary['answer_after_context_correct']}/{summary['domain_count']}`",
        f"- Source-grounded correct: `{summary['source_grounded_correct']}/{summary['domain_count']}`",
        f"- Learning surface: `{summary['learning_surface']}`",
        f"- Product surface: `{summary['product_surface']}`",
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
            f"sufficient `{item['sufficient_context']['decision']}`, "
            f"grounded `{item['sufficient_context']['supported']}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_active_gap_answer_guard()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
