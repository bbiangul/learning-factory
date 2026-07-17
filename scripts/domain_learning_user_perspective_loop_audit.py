"""Audit the learning factory from a nontechnical user's point of view.

The core matrix proves layer lift, and the interview-context audit proves that
answers can be learned and reused. This audit ties those pieces into the user
experience: for a new domain/task, the factory should expose what it needs to
learn, ask before answering when context is missing, persist the user's answers,
then answer later through the grounded path while keeping tools, repair,
selection, and weights decisions explicit.
"""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

from learning_core.engine import Engine

try:
    from scripts.domain_learning_interview_context_learning_audit import (
        _as_interview_specs,
        _examples_for_spec,
        _sentinel,
        _settings,
        _source_text,
    )
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_interview_context_learning_audit import (  # type: ignore
        _as_interview_specs,
        _examples_for_spec,
        _sentinel,
        _settings,
        _source_text,
    )


DEFAULT_OUT = "docs/runs/v209_user_perspective_learning_loop_audit_20260701.json"

EXPECTED_SEQUENCE = [
    "ask_user",
    "source_rag",
    "tools_execution",
    "repair_validation",
    "selection",
    "lora_weights",
]
TOOL_DOMAINS = {
    "analytics_sql_v1",
    "finance_recon_v1",
    "field_ops_v5_adversarial_scanned_pdf_sources",
}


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


def _actions_by_layer(plan: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        str(item.get("layer")): item
        for item in plan.get("actions", [])
        if item.get("layer")
    }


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


def audit_user_perspective_learning_loop(specs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    specs = specs or _as_interview_specs()
    cases: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory() as tmp:
        settings = _settings(Path(tmp))
        engine = Engine(settings)
        pack_id = engine.db.create_domain_pack("user-perspective-learning-loop")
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
                first_plan = engine.plan_learning_layers(spec["underspecified_task"])
                first_answer = engine.answer_with_knowledge_gap_guard(spec["underspecified_task"])
                learned_context = engine.learn_knowledge_gap_context(
                    domain=spec["domain"],
                    label=spec.get("label"),
                    keywords=spec.get("keywords", []),
                    context=_context_from_playbook(spec, playbook_payload),
                    pack_id=pack_id,
                )
                later_plan = engine.plan_learning_layers(spec["paraphrased_task"])
                later_answer = engine.answer_with_knowledge_gap_guard(spec["paraphrased_task"])
                first_actions = _actions_by_layer(first_plan)
                later_actions = _actions_by_layer(later_plan)
                cases.append(
                    {
                        "domain": spec["domain"],
                        "label": spec.get("label") or spec["domain"],
                        "sentinel": _sentinel(spec["domain"]),
                        "routed_lanes": [item["lane"] for item in learned["routed"]],
                        "applied": learned["applied"],
                        "slot_count": len(playbook_payload.get("slots", [])),
                        "first_plan": {
                            "domain": first_plan.get("domain"),
                            "can_answer_now": first_plan.get("can_answer_now"),
                            "needs_user_input": first_plan.get("needs_user_input"),
                            "tools_required": first_plan.get("tools_required"),
                            "weights_global_promotion": first_plan.get("weights_global_promotion"),
                            "learning_sequence": first_plan.get("learning_sequence"),
                            "ask_user_status": first_actions.get("ask_user", {}).get("status"),
                            "source_status": first_actions.get("source_rag", {}).get("status"),
                            "tool_status": first_actions.get("tools_execution", {}).get("status"),
                            "repair_status": first_actions.get("repair_validation", {}).get("status"),
                            "selection_status": first_actions.get("selection", {}).get("status"),
                            "weights_status": first_actions.get("lora_weights", {}).get("status"),
                            "question_count": len(first_actions.get("ask_user", {}).get("questions") or []),
                            "nontechnical_summary": first_plan.get("nontechnical_summary", ""),
                        },
                        "first_answer": {
                            "decision": first_answer.get("decision"),
                            "answer_payload_present": first_answer.get("answer") is not None,
                        },
                        "learned_context": {
                            "registered_contexts": learned_context.get("registered_contexts"),
                            "chunks_added": learned_context.get("chunks_added"),
                            "known_slots": learned_context.get("context", {}).get("known_slots", []),
                            "slot_count": learned_context.get("context", {}).get("slot_count"),
                        },
                        "later_plan": {
                            "domain": later_plan.get("domain"),
                            "can_answer_now": later_plan.get("can_answer_now"),
                            "needs_user_input": later_plan.get("needs_user_input"),
                            "learned_context_used": later_plan.get("learned_context_used"),
                            "tools_required": later_plan.get("tools_required"),
                            "weights_global_promotion": later_plan.get("weights_global_promotion"),
                            "learning_sequence": later_plan.get("learning_sequence"),
                            "ask_user_status": later_actions.get("ask_user", {}).get("status"),
                            "source_status": later_actions.get("source_rag", {}).get("status"),
                            "tool_status": later_actions.get("tools_execution", {}).get("status"),
                            "repair_status": later_actions.get("repair_validation", {}).get("status"),
                            "selection_status": later_actions.get("selection", {}).get("status"),
                            "weights_status": later_actions.get("lora_weights", {}).get("status"),
                            "nontechnical_summary": later_plan.get("nontechnical_summary", ""),
                        },
                        "later_answer": {
                            "decision": later_answer.get("decision"),
                            "domain": later_answer.get("assessment", {}).get("domain"),
                            "learned_context_used": later_answer.get("assessment", {}).get(
                                "learned_context_used"
                            ),
                            "supported": (later_answer.get("answer") or {}).get(
                                "validation", {}
                            ).get("supported"),
                            "retrieved_count": len((later_answer.get("answer") or {}).get("retrieved") or []),
                            "sentinel_in_response": _sentinel(spec["domain"])
                            in later_answer.get("response", ""),
                            "response": later_answer.get("response", ""),
                        },
                    }
                )
        finally:
            engine.close()

    domain_count = len(cases)
    route_correct = sum(
        1
        for item in cases
        if "knowledge_gap_playbook" in item["routed_lanes"]
        and "rag" in item["routed_lanes"]
        and item["applied"].get("knowledge_gap_playbook", {}).get("playbooks_learned") == 1
        and item["applied"].get("rag", {}).get("chunks_added", 0) >= 1
    )
    first_plan_correct = sum(
        1
        for item in cases
        if item["first_plan"]["domain"] == item["domain"]
        and item["first_plan"]["can_answer_now"] is False
        and item["first_plan"]["needs_user_input"] is True
        and item["first_plan"]["ask_user_status"] == "required"
        and item["first_plan"]["source_status"] == "collect_or_use_authoritative_sources"
        and item["first_plan"]["repair_status"] == "always_on"
        and item["first_plan"]["selection_status"] == "always_on"
        and item["first_plan"]["weights_status"] == "shadow_measure_or_conditional_route_only"
        and item["first_plan"]["weights_global_promotion"] is False
        and item["first_plan"]["learning_sequence"] == EXPECTED_SEQUENCE
        and item["first_plan"]["question_count"] >= 1
    )
    first_answer_asks = sum(
        1
        for item in cases
        if item["first_answer"]["decision"] == "ask_clarifying_questions"
        and item["first_answer"]["answer_payload_present"] is False
    )
    context_learning = sum(
        1
        for item in cases
        if item["learned_context"]["chunks_added"] == 1
        and item["learned_context"]["slot_count"] == item["slot_count"]
        and len(item["learned_context"]["known_slots"]) == item["slot_count"]
    )
    later_plan_correct = sum(
        1
        for item in cases
        if item["later_plan"]["domain"] == item["domain"]
        and item["later_plan"]["can_answer_now"] is True
        and item["later_plan"]["needs_user_input"] is False
        and item["later_plan"]["learned_context_used"] is True
        and item["later_plan"]["ask_user_status"] == "not_needed"
        and item["later_plan"]["source_status"] == "use_learned_context_and_sources"
        and item["later_plan"]["repair_status"] == "always_on"
        and item["later_plan"]["selection_status"] == "always_on"
        and item["later_plan"]["weights_status"] == "shadow_measure_or_conditional_route_only"
        and item["later_plan"]["weights_global_promotion"] is False
        and item["later_plan"]["learning_sequence"] == EXPECTED_SEQUENCE
    )
    later_answer_correct = sum(
        1
        for item in cases
        if _answer_ok(
            {
                "decision": item["later_answer"]["decision"],
                "assessment": {
                    "domain": item["later_answer"]["domain"],
                    "learned_context_used": item["later_answer"]["learned_context_used"],
                },
                "answer": {
                    "validation": {"supported": item["later_answer"]["supported"]},
                    "retrieved": [None] * item["later_answer"]["retrieved_count"],
                },
                "response": item["later_answer"]["response"],
            },
            domain=item["domain"],
            sentinel=item["sentinel"],
        )
    )
    tool_required = sum(
        1
        for item in cases
        if item["domain"] in TOOL_DOMAINS
        and item["first_plan"]["tools_required"] is True
        and item["later_plan"]["tools_required"] is True
        and item["first_plan"]["tool_status"] == "required"
        and item["later_plan"]["tool_status"] == "required"
    )
    non_tool_optional = sum(
        1
        for item in cases
        if item["domain"] not in TOOL_DOMAINS
        and item["first_plan"]["tool_status"] == "optional_if_files_or_computation_are_supplied"
        and item["later_plan"]["tool_status"] == "optional_if_files_or_computation_are_supplied"
    )
    computer_cases = [item for item in cases if "computer" in item["domain"]]
    source_only_blocked = sum(
        1
        for item in cases
        if item["first_plan"]["needs_user_input"] is True
        and "ask" in item["first_plan"]["nontechnical_summary"].lower()
        and item["first_plan"]["source_status"] == "collect_or_use_authoritative_sources"
    )
    weights_not_promoted = sum(
        1
        for item in cases
        if item["first_plan"]["weights_global_promotion"] is False
        and item["later_plan"]["weights_global_promotion"] is False
        and item["first_plan"]["weights_status"] == "shadow_measure_or_conditional_route_only"
        and item["later_plan"]["weights_status"] == "shadow_measure_or_conditional_route_only"
    )
    summary = {
        "domains": sorted(item["domain"] for item in cases),
        "domain_count": domain_count,
        "learn_content_route_correct": route_correct,
        "first_learning_plan_correct": first_plan_correct,
        "first_answer_asks_before_answering": first_answer_asks,
        "context_learning_correct": context_learning,
        "later_learning_plan_answerable_from_context": later_plan_correct,
        "later_answer_from_context_correct": later_answer_correct,
        "tool_required_domains_correct": tool_required,
        "tool_required_domain_count": len(TOOL_DOMAINS),
        "non_tool_domains_optional_tools": non_tool_optional,
        "computer_recommendation_cases": len(computer_cases),
        "source_only_shortcut_blocked": source_only_blocked,
        "weights_not_globally_promoted": weights_not_promoted,
        "learning_plan_surface": "Engine.plan_learning_layers / POST /learning-plan",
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
            "first_plan_exposes_missing_user_context_before_answer",
            first_plan_correct == domain_count,
            {"first_learning_plan_correct": first_plan_correct, "domain_count": domain_count},
        ),
        check(
            "first_answer_asks_before_answering",
            first_answer_asks == domain_count,
            {"first_answer_asks_before_answering": first_answer_asks, "domain_count": domain_count},
        ),
        check(
            "interview_answers_become_learning_material",
            context_learning == domain_count,
            {"context_learning_correct": context_learning, "domain_count": domain_count},
        ),
        check(
            "later_plan_uses_learned_context_and_all_layers",
            later_plan_correct == domain_count,
            {
                "later_learning_plan_answerable_from_context": later_plan_correct,
                "domain_count": domain_count,
                "expected_sequence": EXPECTED_SEQUENCE,
            },
        ),
        check(
            "later_answer_is_grounded_in_learned_context",
            later_answer_correct == domain_count,
            {"later_answer_from_context_correct": later_answer_correct, "domain_count": domain_count},
        ),
        check(
            "tool_need_is_explicit_for_executable_domains",
            tool_required == len(TOOL_DOMAINS) and non_tool_optional == domain_count - len(TOOL_DOMAINS),
            {
                "tool_required_domains_correct": tool_required,
                "tool_required_domain_count": len(TOOL_DOMAINS),
                "non_tool_domains_optional_tools": non_tool_optional,
                "domain_count": domain_count,
            },
        ),
        check(
            "computer_recommendation_behaves_like_specialist_intake",
            len(computer_cases) == 1,
            {"computer_recommendation_cases": len(computer_cases)},
        ),
        check(
            "source_rag_not_treated_as_self_learning_by_itself",
            source_only_blocked == domain_count,
            {"source_only_shortcut_blocked": source_only_blocked, "domain_count": domain_count},
            "The plan must ask for missing specialist context instead of presenting source retrieval as sufficient.",
        ),
        check(
            "weights_are_measured_but_not_globally_promoted",
            weights_not_promoted == domain_count and summary["weights_claimed"] is False,
            {
                "weights_not_globally_promoted": weights_not_promoted,
                "domain_count": domain_count,
                "weights_claimed": summary["weights_claimed"],
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "user_perspective_learning_loop_verified"
        if passed
        else "user_perspective_learning_loop_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "safe_claims": [
            "The factory can expose a user-facing learning plan before answering.",
            "On underspecified domain tasks it asks for specialist context before using sources or tools to answer.",
            "After the user supplies interview answers, the learned context is reused through the grounded answer path.",
            "Tool need is explicit for executable domains and LoRA/weights remain gated.",
        ],
        "forbidden_claims": [
            "RAG alone is self-learning.",
            "Weights globally learned these domains.",
            "This satisfies external real-user or blind human review requirements.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# User-Perspective Learning Loop Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Domains: `{summary['domain_count']}`",
        f"- First learning plan correct: `{summary['first_learning_plan_correct']}/{summary['domain_count']}`",
        f"- First answer asks before answering: `{summary['first_answer_asks_before_answering']}/{summary['domain_count']}`",
        f"- Context learning correct: `{summary['context_learning_correct']}/{summary['domain_count']}`",
        f"- Later plan answerable from context: `{summary['later_learning_plan_answerable_from_context']}/{summary['domain_count']}`",
        f"- Later answer from context: `{summary['later_answer_from_context_correct']}/{summary['domain_count']}`",
        f"- Tool-required domains correct: `{summary['tool_required_domains_correct']}/{summary['tool_required_domain_count']}`",
        f"- Source-only shortcut blocked: `{summary['source_only_shortcut_blocked']}/{summary['domain_count']}`",
        f"- Weights not globally promoted: `{summary['weights_not_globally_promoted']}/{summary['domain_count']}`",
        f"- Learning-plan surface: `{summary['learning_plan_surface']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Domains", ""])
    for item in payload["cases"]:
        lines.append(
            f"- `{item['domain']}`: first plan asks `{item['first_plan']['needs_user_input']}`, "
            f"later plan answerable `{item['later_plan']['can_answer_now']}`, "
            f"tools `{item['later_plan']['tool_status']}`, weights `{item['later_plan']['weights_status']}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_user_perspective_learning_loop()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
