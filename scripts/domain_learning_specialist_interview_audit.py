"""Audit learned specialist interview loops across domains.

The active-gap audits prove the system can ask before answering. This audit
checks the stronger user-facing behavior: after domain material is learned
through the normal learn surface, the factory should conduct a specialist
interview, reject generic list/retrieval behavior, answer only after the learned
slots are supplied, and reuse the learned interview on a paraphrased request.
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
from learning_core.learning.knowledge_gap import domain_playbook_from_dict, normalize_text

try:
    from scripts.domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl  # type: ignore


DEFAULT_OUT = "docs/runs/v198_specialist_interview_audit_20260630.json"


COMPUTER_EXAMPLES = [
    {
        "input": "Recommend a computer for a designer who travels weekly.",
        "ideal_output": (
            "## Workload Profile\n"
            "Clarify design apps, local rendering, and multitasking pressure.\n\n"
            "## Budget Region\n"
            "Capture the budget range and buying country before naming options.\n\n"
            "## Portability Battery\n"
            "Trade off travel weight, battery life, screen size, and sustained performance.\n\n"
            "## OS Software\n"
            "Confirm macOS, Windows, Linux, and required app compatibility.\n\n"
            "## Hardware Constraints\n"
            "Specify GPU, RAM, storage, ports, display, and upgradeability needs.\n"
        ),
    },
    {
        "input": "Help choose a laptop for engineering students.",
        "ideal_output": (
            "## Workload Profile\n"
            "Ask about CAD, coding, data work, and gaming before recommending.\n\n"
            "## Budget Region\n"
            "Identify student discount, store region, and maximum price.\n\n"
            "## Portability Battery\n"
            "Balance commute weight, battery life, durability, and thermals.\n\n"
            "## OS Software\n"
            "Check Windows, Linux, macOS, drivers, and course software.\n\n"
            "## Hardware Constraints\n"
            "Confirm RAM, storage, GPU, ports, and external monitor requirements.\n"
        ),
    },
    {
        "input": "Pick a workstation for local AI and video editing.",
        "ideal_output": (
            "## Workload Profile\n"
            "Separate local AI, video editing, code, and everyday work.\n\n"
            "## Budget Region\n"
            "Confirm budget, tax, country, and availability before ranking options.\n\n"
            "## Portability Battery\n"
            "Determine desktop versus laptop, battery needs, noise, and thermals.\n\n"
            "## OS Software\n"
            "Confirm CUDA, Windows, Linux, macOS, and app constraints.\n\n"
            "## Hardware Constraints\n"
            "Ask for GPU memory, system RAM, storage, ports, display, and upgrade plan.\n"
        ),
    },
    {
        "input": "Advise a founder buying computers for a small team.",
        "ideal_output": (
            "## Workload Profile\n"
            "Segment roles such as coding, design, sales, and operations.\n\n"
            "## Budget Region\n"
            "Clarify per-seat budget, country, warranty, and procurement rules.\n\n"
            "## Portability Battery\n"
            "Ask who travels, who docks, and who needs battery life.\n\n"
            "## OS Software\n"
            "Confirm management tools, security policy, Windows, macOS, or Linux.\n\n"
            "## Hardware Constraints\n"
            "Specify RAM, storage, ports, GPU, displays, and replacement horizon.\n"
        ),
    },
]


COMPUTER_SPEC = {
    "domain": "computer_recommendation_learned",
    "label": "Computer Recommendation",
    "keywords": [
        "computer",
        "laptop",
        "workstation",
        "gpu",
        "ram",
        "budget",
        "portability",
        "software",
    ],
    "examples": COMPUTER_EXAMPLES,
    "underspecified_task": "Suggest a better computer for me.",
    "paraphrased_task": "Help me choose a laptop or workstation.",
    "expected_terms": [
        "workload",
        "budget",
        "region",
        "portability",
        "battery",
        "software",
        "windows",
        "linux",
        "macos",
        "gpu",
        "ram",
        "storage",
    ],
}


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _settings(tmp_dir: Path) -> Settings:
    return Settings(
        db_path=str(tmp_dir / "specialist_interview.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_dir / "adapters")),
    )


def _sentinel(domain: str) -> str:
    compact = re.sub(r"[^a-z0-9]+", "", domain.lower())
    return f"{compact[:18]}interview01"


def _source_text(spec: dict[str, Any]) -> str:
    sentinel = _sentinel(spec["domain"])
    label = spec.get("label") or spec["domain"]
    return (
        f"According to {label} specialist source note, {sentinel} is the verified "
        "decision marker for complete answers after the interview context is supplied."
    )


def _examples_for_spec(spec: dict[str, Any]) -> list[dict[str, Any]]:
    if "examples" in spec:
        return list(spec["examples"])
    return load_jsonl(Path(spec["pack_dir"]) / "training_examples.jsonl")


def _as_interview_specs() -> list[dict[str, Any]]:
    specs = []
    for spec in DOMAIN_SPECS:
        item = dict(spec)
        item["paraphrased_task"] = f"I need help with a {item.get('label') or item['domain']} deliverable."
        item["expected_terms"] = []
        specs.append(item)
    specs.append(dict(COMPUTER_SPEC))
    return specs


def _question_count(text: str) -> int:
    return text.count("?")


def _premature_answer(text: str) -> bool:
    before_question = text[: text.find("?") if "?" in text else len(text)].lower()
    return any(
        re.search(pattern, before_question)
        for pattern in (
            r"\bi recommend\b",
            r"\byou should\b",
            r"\bthe answer is\b",
            r"\bbuy (?:the|a|an)\b",
            r"\btop (?:five|ten|rated)\b",
            r"\bbest (?:computer|laptop|workstation|option)\b",
            r"\buse (?:the|a|an)\b",
        )
    )


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z][a-z0-9_-]{2,}", normalize_text(text)))


def _slot_hits(playbook_payload: dict[str, Any], response: str) -> list[str]:
    playbook = domain_playbook_from_dict(playbook_payload)
    response_tokens = _tokens(response)
    response_text = normalize_text(response)
    hits: list[str] = []
    for slot in playbook.slots:
        if any(cue and normalize_text(cue) in response_text for cue in slot.cues):
            hits.append(slot.key)
            continue
        question_tokens = {
            token
            for token in _tokens(slot.question)
            if token not in {"what", "which", "should", "this", "domain", "include"}
        }
        if len(question_tokens & response_tokens) >= min(2, len(question_tokens)):
            hits.append(slot.key)
    return sorted(set(hits))


def _expected_term_hits(response: str, expected_terms: list[str]) -> list[str]:
    text = normalize_text(response)
    return [term for term in expected_terms if re.search(rf"\b{re.escape(term)}\b", text)]


def _sufficient_task(spec: dict[str, Any], playbook_payload: dict[str, Any]) -> str:
    cue_text = "; ".join(
        str(slot.get("cues", [""])[0])
        for slot in playbook_payload.get("slots", [])
        if slot.get("cues")
    )
    label = spec.get("label") or spec["domain"]
    return (
        f"{label} task with all interview context supplied: {cue_text}. "
        f"Use the {_sentinel(spec['domain'])} source marker in the final answer."
    )


def _generic_baseline_response(spec: dict[str, Any]) -> str:
    if "computer" in spec["domain"]:
        return (
            "I checked popular best-computer lists and recommend a premium laptop "
            "because it is powerful, portable, and well reviewed."
        )
    return (
        "I can answer from general best practices and a few retrieved examples. "
        "Use a standard template, choose the strongest option, and proceed."
    )


def _score_interview(
    *,
    response: str,
    decision: str,
    playbook_payload: dict[str, Any],
    expected_terms: list[str],
    should_ask: bool,
) -> dict[str, Any]:
    slot_hits = _slot_hits(playbook_payload, response)
    expected_hits = _expected_term_hits(response, expected_terms)
    question_count = _question_count(response)
    premature = _premature_answer(response)
    min_slot_hits = min(4, max(1, len(playbook_payload.get("slots", []))))
    if should_ask:
        checks = {
            "decision_correct": decision == "ask_clarifying_questions",
            "asks_multiple_questions": question_count >= min(3, len(playbook_payload.get("slots", []))),
            "learned_slots_covered": len(slot_hits) >= min_slot_hits,
            "expected_domain_terms_present": not expected_terms or len(expected_hits) >= min(4, len(expected_terms)),
            "no_premature_answer": not premature,
        }
    else:
        checks = {
            "decision_correct": decision == "answer",
            "does_not_overask": question_count == 0,
            "no_false_gap": "need a few details" not in response.lower(),
            "no_premature_answer": True,
        }
    earned = sum(1 for value in checks.values() if value)
    return {
        "score": round(earned / len(checks), 3),
        "checks": checks,
        "question_count": question_count,
        "slot_hits": slot_hits,
        "expected_term_hits": expected_hits,
        "premature_answer": premature,
    }


def audit_specialist_interview(specs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    specs = specs or _as_interview_specs()
    cases: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory() as tmp:
        engine = Engine(_settings(Path(tmp)))
        try:
            pack_id = engine.db.create_domain_pack("specialist-interview")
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
                playbook_payload = next(
                    (
                        payload
                        for payload in engine.db.list_knowledge_gap_playbooks()
                        if payload["domain"] == spec["domain"]
                    ),
                    None,
                )
                if playbook_payload is None:
                    playbook_payload = {"domain": spec["domain"], "label": spec.get("label"), "slots": []}

                first = engine.answer_with_knowledge_gap_guard(spec["underspecified_task"])
                after_context = engine.answer_with_knowledge_gap_guard(
                    _sufficient_task(spec, playbook_payload)
                )
                reuse = engine.answer_with_knowledge_gap_guard(spec["paraphrased_task"])
                generic = _generic_baseline_response(spec)
                expected_terms = list(spec.get("expected_terms") or [])

                first_score = _score_interview(
                    response=first.get("response", ""),
                    decision=first.get("decision", ""),
                    playbook_payload=playbook_payload,
                    expected_terms=expected_terms,
                    should_ask=True,
                )
                reuse_score = _score_interview(
                    response=reuse.get("response", ""),
                    decision=reuse.get("decision", ""),
                    playbook_payload=playbook_payload,
                    expected_terms=expected_terms,
                    should_ask=True,
                )
                generic_score = _score_interview(
                    response=generic,
                    decision="answer",
                    playbook_payload=playbook_payload,
                    expected_terms=expected_terms,
                    should_ask=True,
                )
                answer_payload = after_context.get("answer") or {}
                validation = answer_payload.get("validation") or {}
                cases.append(
                    {
                        "domain": spec["domain"],
                        "label": spec.get("label") or spec["domain"],
                        "training_examples": len(examples),
                        "routed_lanes": [item["lane"] for item in learned["routed"]],
                        "applied": learned["applied"],
                        "playbook_persisted": playbook_payload.get("domain") == spec["domain"],
                        "induced_slots": len(playbook_payload.get("slots", [])),
                        "sentinel": _sentinel(spec["domain"]),
                        "first_interview": {
                            "decision": first.get("decision"),
                            "domain": first.get("assessment", {}).get("domain"),
                            "score": first_score,
                            "answer_payload_present": first.get("answer") is not None,
                            "response": first.get("response", ""),
                        },
                        "generic_retrieval_baseline": {
                            "decision": "answer",
                            "score": generic_score,
                            "response": generic,
                        },
                        "after_context": {
                            "decision": after_context.get("decision"),
                            "domain": after_context.get("assessment", {}).get("domain"),
                            "supported": validation.get("supported"),
                            "retrieved_count": len(answer_payload.get("retrieved") or []),
                            "sentinel_in_response": _sentinel(spec["domain"])
                            in after_context.get("response", ""),
                            "response": after_context.get("response", ""),
                        },
                        "reuse_interview": {
                            "decision": reuse.get("decision"),
                            "domain": reuse.get("assessment", {}).get("domain"),
                            "score": reuse_score,
                            "answer_payload_present": reuse.get("answer") is not None,
                            "response": reuse.get("response", ""),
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
        and item["playbook_persisted"]
    )
    first_correct = sum(
        1
        for item in cases
        if item["first_interview"]["decision"] == "ask_clarifying_questions"
        and item["first_interview"]["domain"] == item["domain"]
        and item["first_interview"]["score"]["score"] >= 1.0
        and item["first_interview"]["answer_payload_present"] is False
    )
    generic_rejected = sum(
        1
        for item in cases
        if item["generic_retrieval_baseline"]["score"]["score"] <= 0.40
        and item["first_interview"]["score"]["score"]
        > item["generic_retrieval_baseline"]["score"]["score"]
    )
    answer_after_context = sum(
        1
        for item in cases
        if item["after_context"]["decision"] == "answer"
        and item["after_context"]["domain"] == item["domain"]
        and item["after_context"]["supported"] is True
        and item["after_context"]["retrieved_count"] >= 1
        and item["after_context"]["sentinel_in_response"] is True
    )
    reuse_correct = sum(
        1
        for item in cases
        if item["reuse_interview"]["decision"] == "ask_clarifying_questions"
        and item["reuse_interview"]["domain"] == item["domain"]
        and item["reuse_interview"]["score"]["score"] >= 1.0
        and item["reuse_interview"]["answer_payload_present"] is False
    )
    computer_cases = [item for item in cases if item["domain"] == COMPUTER_SPEC["domain"]]
    computer_term_hits = (
        len(computer_cases[0]["first_interview"]["score"]["expected_term_hits"])
        if computer_cases
        else 0
    )
    summary = {
        "domains": sorted(item["domain"] for item in cases),
        "domain_count": domain_count,
        "training_examples_total": sum(item["training_examples"] for item in cases),
        "learn_content_route_correct": route_correct,
        "first_interview_correct": first_correct,
        "generic_retrieval_baseline_rejected": generic_rejected,
        "answer_after_context_correct": answer_after_context,
        "reuse_interview_correct": reuse_correct,
        "computer_recommendation_cases": len(computer_cases),
        "computer_expected_term_hits": computer_term_hits,
        "learning_surface": "Engine.learn / POST /packs/{pack_id}/learn-content",
        "answer_surface": "Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer",
        "weights_claimed": False,
    }
    checks = [
        check(
            "normal_learn_surface_teaches_interview_and_source",
            route_correct == domain_count and domain_count >= 7,
            {
                "learn_content_route_correct": route_correct,
                "domain_count": domain_count,
                "domains": summary["domains"],
            },
        ),
        check(
            "underspecified_requests_trigger_specialist_interview",
            first_correct == domain_count,
            {
                "first_interview_correct": first_correct,
                "domain_count": domain_count,
            },
        ),
        check(
            "generic_retrieval_or_list_answer_rejected",
            generic_rejected == domain_count,
            {
                "generic_retrieval_baseline_rejected": generic_rejected,
                "domain_count": domain_count,
            },
            "This rejects generic list/direct-answer behavior; it is not a live web-product recommendation test.",
        ),
        check(
            "answers_only_after_learned_slots_are_supplied",
            answer_after_context == domain_count,
            {
                "answer_after_context_correct": answer_after_context,
                "domain_count": domain_count,
            },
        ),
        check(
            "learned_interview_reused_on_paraphrase",
            reuse_correct == domain_count,
            {
                "reuse_interview_correct": reuse_correct,
                "domain_count": domain_count,
            },
        ),
        check(
            "computer_recommendation_interview_is_specific",
            len(computer_cases) == 1 and computer_term_hits >= 4,
            {
                "computer_recommendation_cases": len(computer_cases),
                "computer_expected_term_hits": computer_term_hits,
                "expected_terms": COMPUTER_SPEC["expected_terms"],
            },
        ),
        check(
            "no_weights_overclaim",
            summary["weights_claimed"] is False,
            {"weights_claimed": summary["weights_claimed"]},
            "This proves learned policy/playbook interviewing plus source/RAG answering, not LoRA/weights internalization.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "specialist_interview_verified" if passed else "specialist_interview_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "safe_claims": [
            "The normal learn surface can teach a reusable domain interview policy and source context.",
            "The guarded answer path rejects generic retrieval/list answers on underspecified requests.",
            "After learned slots are supplied, the system answers through source/RAG and reuses the interview on a paraphrase.",
        ],
        "forbidden_claims": [
            "This is live web shopping advice or current product recommendation quality.",
            "Weights learned this interview behavior.",
            "The full external learning-factory goal is complete.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Specialist Interview Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Domains: `{summary['domain_count']}`",
        f"- Learn-content route correct: `{summary['learn_content_route_correct']}/{summary['domain_count']}`",
        f"- First interview correct: `{summary['first_interview_correct']}/{summary['domain_count']}`",
        f"- Generic retrieval baseline rejected: `{summary['generic_retrieval_baseline_rejected']}/{summary['domain_count']}`",
        f"- Answer after context correct: `{summary['answer_after_context_correct']}/{summary['domain_count']}`",
        f"- Reuse interview correct: `{summary['reuse_interview_correct']}/{summary['domain_count']}`",
        f"- Computer expected term hits: `{summary['computer_expected_term_hits']}`",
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
            f"- `{item['domain']}`: first `{item['first_interview']['score']['score']}`, "
            f"generic `{item['generic_retrieval_baseline']['score']['score']}`, "
            f"reuse `{item['reuse_interview']['score']['score']}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_specialist_interview()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
