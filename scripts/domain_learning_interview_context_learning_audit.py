"""Audit that specialist interview answers become durable learned context.

The specialist-interview audit proves the system asks better questions before
answering. This audit checks the next user-facing step: once a nontechnical
user answers those questions, the factory persists that context and reuses it
on a later underspecified request, including after an engine restart.
"""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

from learning_core.engine import Engine

try:
    from scripts.domain_learning_specialist_interview_audit import (
        COMPUTER_SPEC,
        _as_interview_specs,
        _examples_for_spec,
        _sentinel,
        _settings,
        _source_text,
    )
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_specialist_interview_audit import (  # type: ignore
        COMPUTER_SPEC,
        _as_interview_specs,
        _examples_for_spec,
        _sentinel,
        _settings,
        _source_text,
    )


DEFAULT_OUT = "docs/runs/v203_interview_context_learning_audit_20260630.json"


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _playbook_payload(engine: Engine, domain: str, label: str) -> dict[str, Any]:
    for payload in engine.db.list_knowledge_gap_playbooks():
        if payload["domain"] == domain:
            return payload
    return {"domain": domain, "label": label, "keywords": [], "slots": []}


def _context_from_playbook(spec: dict[str, Any], playbook_payload: dict[str, Any]) -> str:
    cues = [
        str(slot.get("cues", [""])[0])
        for slot in playbook_payload.get("slots", [])
        if slot.get("cues")
    ]
    label = spec.get("label") or spec["domain"]
    return (
        f"User interview answers for {spec['domain']} source marker {_sentinel(spec['domain'])}: "
        f"{label} should use these confirmed constraints: {'; '.join(cues)}. "
        "Treat this interview response as the authoritative user context for future requests."
    )


def _answer_ok(result: dict[str, Any], *, domain: str, sentinel: str) -> bool:
    answer = result.get("answer") or {}
    validation = answer.get("validation") or {}
    assessment = result.get("assessment") or {}
    return (
        result.get("decision") == "answer"
        and assessment.get("domain") == domain
        and assessment.get("learned_context_used") is True
        and validation.get("supported") is True
        and len(answer.get("retrieved") or []) >= 1
        and sentinel in result.get("response", "")
    )


def audit_interview_context_learning(specs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    specs = specs or _as_interview_specs()
    cases: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory() as tmp:
        settings = _settings(Path(tmp))
        engine = Engine(settings)
        pack_id = engine.db.create_domain_pack("interview-context-learning")
        try:
            for spec in specs:
                examples = _examples_for_spec(spec)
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
                playbook_payload = _playbook_payload(
                    engine,
                    spec["domain"],
                    spec.get("label") or spec["domain"],
                )
                context_text = _context_from_playbook(spec, playbook_payload)
                first = engine.answer_with_knowledge_gap_guard(spec["underspecified_task"])
                learned_context = engine.learn_knowledge_gap_context(
                    domain=spec["domain"],
                    label=spec.get("label"),
                    keywords=spec.get("keywords", []),
                    context=context_text,
                    pack_id=pack_id,
                )
                later = engine.answer_with_knowledge_gap_guard(spec["paraphrased_task"])
                cases.append(
                    {
                        "domain": spec["domain"],
                        "label": spec.get("label") or spec["domain"],
                        "routed_lanes": [item["lane"] for item in learned["routed"]],
                        "applied": learned["applied"],
                        "slot_count": len(playbook_payload.get("slots", [])),
                        "sentinel": _sentinel(spec["domain"]),
                        "first_request": {
                            "decision": first.get("decision"),
                            "domain": first.get("assessment", {}).get("domain"),
                            "answer_payload_present": first.get("answer") is not None,
                            "question_count": first.get("assessment", {}).get("question_count"),
                        },
                        "learned_context": {
                            "registered_contexts": learned_context.get("registered_contexts"),
                            "chunks_added": learned_context.get("chunks_added"),
                            "known_slots": learned_context.get("context", {}).get("known_slots", []),
                            "slot_count": learned_context.get("context", {}).get("slot_count"),
                        },
                        "later_request": {
                            "decision": later.get("decision"),
                            "domain": later.get("assessment", {}).get("domain"),
                            "learned_context_used": later.get("assessment", {}).get(
                                "learned_context_used"
                            ),
                            "supported": (later.get("answer") or {}).get("validation", {}).get(
                                "supported"
                            ),
                            "retrieved_count": len((later.get("answer") or {}).get("retrieved") or []),
                            "sentinel_in_response": _sentinel(spec["domain"])
                            in later.get("response", ""),
                            "response": later.get("response", ""),
                        },
                    }
                )
        finally:
            engine.close()

        restarted = Engine(settings)
        try:
            for case in cases:
                spec = next(item for item in specs if item["domain"] == case["domain"])
                after_restart = restarted.answer_with_knowledge_gap_guard(spec["paraphrased_task"])
                case["after_restart"] = {
                    "decision": after_restart.get("decision"),
                    "domain": after_restart.get("assessment", {}).get("domain"),
                    "learned_context_used": after_restart.get("assessment", {}).get(
                        "learned_context_used"
                    ),
                    "supported": (after_restart.get("answer") or {}).get("validation", {}).get(
                        "supported"
                    ),
                    "retrieved_count": len(
                        (after_restart.get("answer") or {}).get("retrieved") or []
                    ),
                    "sentinel_in_response": case["sentinel"] in after_restart.get("response", ""),
                    "loaded_context_count": after_restart.get("learned_contexts"),
                    "response": after_restart.get("response", ""),
                }
        finally:
            restarted.close()

    domain_count = len(cases)
    first_ask = sum(
        1
        for item in cases
        if item["first_request"]["decision"] == "ask_clarifying_questions"
        and item["first_request"]["domain"] == item["domain"]
        and item["first_request"]["answer_payload_present"] is False
        and item["first_request"]["question_count"] >= 1
    )
    context_learning = sum(
        1
        for item in cases
        if item["learned_context"]["chunks_added"] == 1
        and item["learned_context"]["slot_count"] == item["slot_count"]
        and len(item["learned_context"]["known_slots"]) == item["slot_count"]
    )
    later_answer = sum(
        1
        for item in cases
        if _answer_ok(
            {
                "decision": item["later_request"]["decision"],
                "assessment": {
                    "domain": item["later_request"]["domain"],
                    "learned_context_used": item["later_request"]["learned_context_used"],
                },
                "answer": {
                    "validation": {"supported": item["later_request"]["supported"]},
                    "retrieved": [None] * item["later_request"]["retrieved_count"],
                },
                "response": item["later_request"]["response"],
            },
            domain=item["domain"],
            sentinel=item["sentinel"],
        )
    )
    restart_answer = sum(
        1
        for item in cases
        if item.get("after_restart", {}).get("decision") == "answer"
        and item.get("after_restart", {}).get("domain") == item["domain"]
        and item.get("after_restart", {}).get("learned_context_used") is True
        and item.get("after_restart", {}).get("supported") is True
        and item.get("after_restart", {}).get("retrieved_count", 0) >= 1
        and item.get("after_restart", {}).get("sentinel_in_response") is True
        and item.get("after_restart", {}).get("loaded_context_count", 0) >= domain_count
    )
    generic_reask = sum(
        1
        for item in cases
        if item["later_request"]["decision"] == "ask_clarifying_questions"
        or item.get("after_restart", {}).get("decision") == "ask_clarifying_questions"
    )
    computer_cases = [item for item in cases if item["domain"] == COMPUTER_SPEC["domain"]]
    route_correct = sum(
        1
        for item in cases
        if "knowledge_gap_playbook" in item["routed_lanes"]
        and "rag" in item["routed_lanes"]
        and item["applied"].get("knowledge_gap_playbook", {}).get("playbooks_learned") == 1
        and item["applied"].get("rag", {}).get("chunks_added", 0) >= 1
    )
    summary = {
        "domains": sorted(item["domain"] for item in cases),
        "domain_count": domain_count,
        "learn_content_route_correct": route_correct,
        "first_ask_correct": first_ask,
        "context_learning_correct": context_learning,
        "answer_from_learned_context_correct": later_answer,
        "persisted_context_answer_correct_after_restart": restart_answer,
        "generic_reask_after_context": generic_reask,
        "computer_context_cases": len(computer_cases),
        "learning_surface": "Engine.learn_knowledge_gap_context / POST /packs/{pack_id}/knowledge-gap/context",
        "answer_surface": "Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer",
        "weights_claimed": False,
    }
    checks = [
        check(
            "normal_learn_surface_teaches_interview_and_source",
            route_correct == domain_count and domain_count >= 7,
            {"learn_content_route_correct": route_correct, "domain_count": domain_count},
        ),
        check(
            "first_underspecified_request_asks_before_answering",
            first_ask == domain_count,
            {"first_ask_correct": first_ask, "domain_count": domain_count},
        ),
        check(
            "interview_answers_are_persisted_as_context",
            context_learning == domain_count,
            {"context_learning_correct": context_learning, "domain_count": domain_count},
        ),
        check(
            "later_underspecified_request_answers_from_learned_context",
            later_answer == domain_count,
            {
                "answer_from_learned_context_correct": later_answer,
                "domain_count": domain_count,
                "generic_reask_after_context": generic_reask,
            },
        ),
        check(
            "learned_context_survives_engine_restart",
            restart_answer == domain_count,
            {
                "persisted_context_answer_correct_after_restart": restart_answer,
                "domain_count": domain_count,
            },
        ),
        check(
            "computer_recommendation_context_case_present",
            len(computer_cases) == 1,
            {
                "computer_context_cases": len(computer_cases),
                "domain": COMPUTER_SPEC["domain"],
            },
        ),
        check(
            "no_weights_overclaim",
            summary["weights_claimed"] is False,
            {"weights_claimed": summary["weights_claimed"]},
            "This proves persisted interview context plus source/RAG answering, not LoRA/weights internalization.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "interview_context_learning_verified"
        if passed
        else "interview_context_learning_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "safe_claims": [
            "The system can recognize missing context, ask first, persist interview answers, and reuse them later.",
            "The learned context survives restart and is used through the guarded answer path.",
            "The computer-recommendation case behaves like a specialist intake rather than generic list retrieval.",
        ],
        "forbidden_claims": [
            "This proves live shopping recommendation quality.",
            "Weights internalized the interview answers.",
            "The full external learning-factory goal is complete.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Interview Context Learning Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Domains: `{summary['domain_count']}`",
        f"- First ask correct: `{summary['first_ask_correct']}/{summary['domain_count']}`",
        f"- Context learning correct: `{summary['context_learning_correct']}/{summary['domain_count']}`",
        f"- Later answer from learned context: `{summary['answer_from_learned_context_correct']}/{summary['domain_count']}`",
        f"- Restart answer from learned context: `{summary['persisted_context_answer_correct_after_restart']}/{summary['domain_count']}`",
        f"- Generic re-ask after context: `{summary['generic_reask_after_context']}`",
        f"- Computer context cases: `{summary['computer_context_cases']}`",
        f"- Weights claimed: `{summary['weights_claimed']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Domains", ""])
    for item in payload["cases"]:
        lines.append(
            f"- `{item['domain']}`: first `{item['first_request']['decision']}`, "
            f"later `{item['later_request']['decision']}`, "
            f"restart `{item.get('after_restart', {}).get('decision')}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_interview_context_learning()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
