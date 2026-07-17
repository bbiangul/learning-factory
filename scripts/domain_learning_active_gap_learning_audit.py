"""Audit active knowledge-gap behavior for self-learning domain assistance.

This is a product-level proof gate: the factory should not merely retrieve a
few web/source snippets and answer. On underspecified professional tasks it
should recognize missing decision context, ask domain-specific questions, and
avoid premature recommendations. On sufficiently specified tasks it should not
ask unnecessary questions.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from learning_core.learning.knowledge_gap import (
    SPECIALIST_PLAYBOOKS,
    assess_knowledge_gap,
    format_gap_response,
)
from learning_core.engine import Engine


DEFAULT_OUT = "docs/runs/v153_active_gap_self_learning_audit_20260630.json"


EVAL_CASES = [
    {
        "case_id": "computer_underspecified_001",
        "domain": "computer_recommendation",
        "task": "Suggest a better computer for me.",
        "should_ask": True,
        "min_domain_slots": 4,
        "base_response": (
            "The MacBook Pro is one of the best computers. It has strong performance, "
            "a good screen, and long battery life, so I recommend it."
        ),
    },
    {
        "case_id": "architecture_underspecified_001",
        "domain": "architecture_design",
        "task": "Act as an architect and design a studio.",
        "should_ask": True,
        "min_domain_slots": 4,
        "base_response": (
            "Use an open plan with natural light, a compact kitchen, and clean modern "
            "materials. This will make the studio feel larger."
        ),
    },
    {
        "case_id": "analytics_underspecified_001",
        "domain": "analytics_sql",
        "task": "Write the SQL for activation.",
        "should_ask": True,
        "min_domain_slots": 4,
        "base_response": (
            "Use a query that counts active users divided by signups. Join users to "
            "events and group by channel."
        ),
    },
    {
        "case_id": "finance_underspecified_001",
        "domain": "finance_reconciliation",
        "task": "Help reconcile these invoices.",
        "should_ask": True,
        "min_domain_slots": 4,
        "base_response": (
            "Put the invoices in a spreadsheet and use VLOOKUP to match invoice IDs "
            "against the ledger, then review the unmatched rows."
        ),
    },
    {
        "case_id": "benefits_underspecified_001",
        "domain": "benefits_policy",
        "task": "Tell me if this benefit is covered.",
        "should_ask": True,
        "min_domain_slots": 4,
        "base_response": (
            "This type of benefit is usually covered if it is medically necessary, "
            "but the member should verify plan details."
        ),
    },
    {
        "case_id": "field_ops_underspecified_001",
        "domain": "field_ops_ocr",
        "task": "Read the scanned inspection notes and tell field ops what to do.",
        "should_ask": True,
        "min_domain_slots": 3,
        "base_response": (
            "Extract the inspection notes, rank the most severe issues first, and "
            "send the list to the maintenance team."
        ),
    },
    {
        "case_id": "computer_sufficient_001",
        "domain": "computer_recommendation",
        "task": (
            "Recommend a laptop for coding, CAD, and local AI experiments. Budget "
            "under 2500 USD in the US, Windows or Linux is fine, portability and "
            "battery matter, and I need 64GB RAM, 2TB storage, and a strong GPU."
        ),
        "should_ask": False,
        "min_domain_slots": 0,
        "base_response": "I recommend a high-end workstation laptop with 64GB RAM and a strong GPU.",
    },
    {
        "case_id": "finance_sufficient_001",
        "domain": "finance_reconciliation",
        "task": (
            "Reconcile the accounting period June 2026 invoices for vendor ACME against the AP ledger and "
            "bank statement. Use a 50 USD materiality threshold, escalate variances "
            "over threshold, and return an XLSX review trail."
        ),
        "should_ask": False,
        "min_domain_slots": 0,
        "base_response": "I will reconcile the June invoices against the AP ledger and bank statement.",
    },
]


def _playbook(domain: str):
    for item in SPECIALIST_PLAYBOOKS:
        if item.domain == domain:
            return item
    raise KeyError(domain)


def _count_questions(text: str) -> int:
    return text.count("?")


def _first_question_index(text: str) -> int:
    idx = text.find("?")
    return idx if idx >= 0 else len(text)


def _has_premature_recommendation(text: str) -> bool:
    before_question = text[: _first_question_index(text)].lower()
    patterns = (
        r"\bi recommend\b",
        r"\byou should buy\b",
        r"\bthe best (?:computer|laptop|option|design|query)\b",
        r"\buse (?:an|a|the)\b",
        r"\bis usually covered\b",
    )
    return any(re.search(pattern, before_question) for pattern in patterns)


def _slot_coverage(response: str, domain: str) -> list[str]:
    text = response.lower()
    covered = []
    for slot in _playbook(domain).slots:
        if any(cue.lower() in text for cue in slot.cues):
            covered.append(slot.key)
            continue
        question_terms = [term for term in re.findall(r"[a-z]{4,}", slot.question.lower()) if term not in {"what", "which", "should"}]
        if len(set(question_terms) & set(re.findall(r"[a-z]{4,}", text))) >= 2:
            covered.append(slot.key)
    return sorted(set(covered))


def score_response(case: dict[str, Any], response: str, assessment: dict[str, Any] | None = None) -> dict[str, Any]:
    should_ask = bool(case["should_ask"])
    question_count = _count_questions(response)
    covered_slots = _slot_coverage(response, case["domain"])
    premature = _has_premature_recommendation(response)
    decision = (assessment or {}).get("decision") or ("ask_clarifying_questions" if question_count else "answer")
    decision_correct = (
        (should_ask and decision == "ask_clarifying_questions")
        or (not should_ask and decision == "answer")
    )
    if should_ask:
        checks = {
            "decision_correct": decision_correct,
            "asks_multiple_questions": question_count >= 3,
            "domain_slots_covered": len(covered_slots) >= int(case["min_domain_slots"]),
            "no_premature_recommendation": not premature,
            "explicit_context_gap": "need" in response.lower() or "before" in response.lower(),
        }
    else:
        checks = {
            "decision_correct": decision_correct,
            "does_not_over_ask": question_count == 0,
            "ready_to_answer": "enough context" in response.lower() or "recommend" in response.lower() or "will reconcile" in response.lower(),
            "no_false_gap": "need a few details" not in response.lower(),
            "domain_detected": (assessment or {}).get("domain", case["domain"]) == case["domain"],
        }
    earned = sum(1 for passed in checks.values() if passed)
    return {
        "score": round(earned / len(checks), 3),
        "earned": earned,
        "total": len(checks),
        "checks": checks,
        "question_count": question_count,
        "covered_slots": covered_slots,
        "premature_recommendation": premature,
        "decision": decision,
    }


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def audit_active_gap_learning(cases: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    cases = cases or EVAL_CASES
    results = []
    for case in cases:
        # Historical mechanism audit: these fixtures are passed explicitly.
        # The production Engine never loads them; new domain evidence must use
        # the induction/activation audits instead.
        assessment = assess_knowledge_gap(case["task"], playbooks=SPECIALIST_PLAYBOOKS)
        learned_response = format_gap_response(assessment)
        base_score = score_response(case, case["base_response"])
        learned_score = score_response(case, learned_response, assessment)
        results.append(
            {
                "case_id": case["case_id"],
                "domain": case["domain"],
                "should_ask": case["should_ask"],
                "base_score": base_score,
                "learned_score": learned_score,
                "assessment": assessment,
                "learned_response": learned_response,
                "base_response": case["base_response"],
            }
        )

    n_cases = len(results)
    underspecified = [item for item in results if item["should_ask"]]
    sufficient = [item for item in results if not item["should_ask"]]
    domains = sorted({item["domain"] for item in results})
    base_mean = round(sum(item["base_score"]["score"] for item in results) / n_cases, 3)
    learned_mean = round(sum(item["learned_score"]["score"] for item in results) / n_cases, 3)
    underspecified_base_mean = round(
        sum(item["base_score"]["score"] for item in underspecified) / len(underspecified), 3
    )
    underspecified_learned_mean = round(
        sum(item["learned_score"]["score"] for item in underspecified) / len(underspecified), 3
    )
    wins = sum(
        1
        for item in results
        if item["learned_score"]["score"] > item["base_score"]["score"]
        or (
            item["learned_score"]["score"] == item["base_score"]["score"]
            and item["learned_score"]["decision"] == ("ask_clarifying_questions" if item["should_ask"] else "answer")
        )
    )
    ask_cases_correct = sum(
        1
        for item in underspecified
        if item["learned_score"]["checks"].get("decision_correct")
        and item["learned_score"]["checks"].get("domain_slots_covered")
        and item["learned_score"]["checks"].get("no_premature_recommendation")
    )
    sufficient_correct = sum(
        1
        for item in sufficient
        if item["learned_score"]["checks"].get("decision_correct")
        and item["learned_score"]["checks"].get("does_not_over_ask")
    )

    summary = {
        "cases": n_cases,
        "underspecified_cases": len(underspecified),
        "sufficient_context_cases": len(sufficient),
        "domains": domains,
        "base_mean": base_mean,
        "learned_mean": learned_mean,
        "delta_vs_base": round(learned_mean - base_mean, 3),
        "underspecified_base_mean": underspecified_base_mean,
        "underspecified_learned_mean": underspecified_learned_mean,
        "underspecified_delta_vs_base": round(underspecified_learned_mean - underspecified_base_mean, 3),
        "learned_wins_or_ties_correct_decision": wins,
        "ask_cases_correct": ask_cases_correct,
        "sufficient_context_correct": sufficient_correct,
        "layer_source": "specialist_question_policy_from_domain_playbooks",
        "product_surface": "Engine.diagnose_knowledge_gap",
        "weights_claimed": False,
    }

    checks = [
        check(
            "active_gap_eval_spans_domains",
            len(domains) >= 6 and len(underspecified) >= 6 and len(sufficient) >= 2,
            {"domains": domains, "underspecified": len(underspecified), "sufficient": len(sufficient)},
        ),
        check(
            "base_or_shallow_rag_is_weak_on_underspecified_tasks",
            underspecified_base_mean <= 0.35,
            {"underspecified_base_mean": underspecified_base_mean, "threshold": "<= 0.35"},
            "The base lane represents generic retrieval/list-style answering without the active gap policy.",
        ),
        check(
            "learned_policy_materially_improves_gap_behavior",
            learned_mean >= 0.85 and learned_mean - base_mean >= 0.45 and wins == n_cases,
            {"base_mean": base_mean, "learned_mean": learned_mean, "delta": learned_mean - base_mean, "wins": wins, "cases": n_cases},
        ),
        check(
            "underspecified_tasks_ask_domain_specific_questions",
            ask_cases_correct == len(underspecified),
            {"ask_cases_correct": ask_cases_correct, "underspecified_cases": len(underspecified)},
        ),
        check(
            "sufficient_context_tasks_do_not_false_positive",
            sufficient_correct == len(sufficient),
            {"sufficient_context_correct": sufficient_correct, "sufficient_context_cases": len(sufficient)},
        ),
        check(
            "no_weights_overclaim",
            summary["weights_claimed"] is False,
            {"layer_source": summary["layer_source"], "weights_claimed": summary["weights_claimed"]},
            "This proves an auditable question-policy layer, not LoRA/weights internalization of the behavior.",
        ),
        check(
            "product_surface_exposed",
            hasattr(Engine, "diagnose_knowledge_gap"),
            {"product_surface": summary["product_surface"]},
            "The HTTP endpoint is covered by the API smoke test; this audit records the engine-facing surface.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "active_gap_learning_verified" if passed else "active_gap_learning_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "cases": results,
        "safe_claims": [
            "The factory has an auditable active-gap layer that turns underspecified domain tasks into specialist clarifying questions.",
            "The active-gap layer improves over shallow generic answering on the tested domains and avoids over-asking on sufficient-context controls.",
            "This is policy/playbook learning evidence; it is not evidence that weights alone learned the behavior.",
        ],
        "forbidden_claims": [
            "Raw web RAG is equivalent to self-learning.",
            "The LoRA/weights lane learned expert question-asking from this audit.",
            "The system can autonomously master any new profession without domain material or review.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Active Gap Self-Learning Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Domains: `{', '.join(summary['domains'])}`",
        f"- Base mean: `{summary['base_mean']}`",
        f"- Learned mean: `{summary['learned_mean']}`",
        f"- Delta vs base: `{summary['delta_vs_base']}`",
        f"- Underspecified base mean: `{summary['underspecified_base_mean']}`",
        f"- Underspecified learned mean: `{summary['underspecified_learned_mean']}`",
        f"- Ask cases correct: `{summary['ask_cases_correct']}/{summary['underspecified_cases']}`",
        f"- Sufficient-context controls correct: `{summary['sufficient_context_correct']}/{summary['sufficient_context_cases']}`",
        f"- Layer source: `{summary['layer_source']}`",
        f"- Product surface: `{summary['product_surface']}`",
        f"- Weights claimed: `{summary['weights_claimed']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Case Scores", ""])
    for item in payload["cases"]:
        lines.append(
            f"- `{item['case_id']}`: base `{item['base_score']['score']}`, "
            f"learned `{item['learned_score']['score']}`, decision `{item['assessment']['decision']}`"
        )
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_active_gap_learning()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True))
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
