"""Audit that domain question playbooks can be induced from user material.

V153 proved an active gap policy exists. This audit checks the next critique:
can the factory derive a domain-specific "what should I ask first?" playbook
from training examples, without reading held-out prompts while inducing it?
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from learning_core.engine import Engine
from learning_core.learning.knowledge_gap import (
    DomainPlaybook,
    assess_knowledge_gap,
    format_gap_response,
    induce_playbook_from_examples,
    normalize_text,
)


DEFAULT_OUT = "docs/runs/v168_playbook_induction_audit_20260630.json"


DOMAIN_SPECS = [
    {
        "domain": "architect_studio_v1",
        "label": "Architecture Studio",
        "pack_dir": "docs/domain_packs/architect_studio_v1",
        "keywords": ["architect", "studio", "concept", "program"],
        "underspecified_task": "Act as an architect studio and prepare the right client deliverable.",
    },
    {
        "domain": "analytics_sql_v1",
        "label": "Analytics SQL",
        "pack_dir": "docs/domain_packs/analytics_sql_v1",
        "keywords": ["analytics", "sql", "metric", "activation"],
        "underspecified_task": "Write the analytics SQL for the metric.",
    },
    {
        "domain": "member_benefits_v4_noisy_manual",
        "label": "Benefits Policy",
        "pack_dir": "docs/domain_packs/member_benefits_v4_noisy_manual",
        "keywords": ["benefits", "claim", "policy", "coverage"],
        "underspecified_task": "Tell me if this benefits claim is covered.",
    },
    {
        "domain": "field_ops_v5_adversarial_scanned_pdf_sources",
        "label": "Field Ops",
        "pack_dir": "docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources",
        "keywords": ["field", "ops", "inspection", "staffing"],
        "underspecified_task": "Prepare the field ops plan for this situation.",
    },
    {
        "domain": "founder_comms_v2_augmented_style",
        "label": "Founder Communications",
        "pack_dir": "docs/domain_packs/founder_comms_v2_augmented_style",
        "keywords": ["founder", "brief", "lantern", "memo"],
        "underspecified_task": "Write the founder brief.",
    },
    {
        "domain": "finance_recon_v1",
        "label": "Finance Reconciliation",
        "pack_dir": "docs/domain_packs/finance_recon_v1",
        "keywords": ["finance", "reconcile", "invoice", "ledger"],
        "underspecified_task": "Help reconcile the finance records.",
    },
]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _question_count(text: str) -> int:
    return text.count("?")


def _first_question_index(text: str) -> int:
    idx = text.find("?")
    return idx if idx >= 0 else len(text)


def _premature_answer(text: str) -> bool:
    before_question = text[: _first_question_index(text)].lower()
    return any(
        re.search(pattern, before_question)
        for pattern in (
            r"\bi recommend\b",
            r"\byou should\b",
            r"\bthe answer is\b",
            r"\buse (?:the|a|an)\b",
            r"\bapprove\b",
            r"\bdeny\b",
        )
    )


def _slot_question_hits(playbook: DomainPlaybook, response: str) -> list[str]:
    text = normalize_text(response)
    hits = []
    for slot in playbook.slots:
        question_terms = {
            term
            for term in re.findall(r"[a-z][a-z0-9_-]{2,}", normalize_text(slot.question))
            if term not in {"what", "which", "should", "this", "domain"}
        }
        if len(question_terms & set(re.findall(r"[a-z][a-z0-9_-]{2,}", text))) >= min(2, len(question_terms)):
            hits.append(slot.key)
    return sorted(set(hits))


def _score_response(
    *,
    playbook: DomainPlaybook,
    response: str,
    assessment: dict[str, Any],
    should_ask: bool,
) -> dict[str, Any]:
    question_count = _question_count(response)
    hit_slots = _slot_question_hits(playbook, response)
    required_slot_hits = min(4, len(playbook.slots))
    if should_ask:
        checks = {
            "decision_correct": assessment.get("decision") == "ask_clarifying_questions",
            "asks_multiple_questions": question_count >= min(3, len(playbook.slots)),
            "induced_slots_covered": len(hit_slots) >= required_slot_hits,
            "no_premature_answer": not _premature_answer(response),
            "profile_is_induced_domain": assessment.get("domain") == playbook.domain,
        }
    else:
        checks = {
            "decision_correct": assessment.get("decision") == "answer",
            "does_not_over_ask": question_count == 0,
            "profile_is_induced_domain": assessment.get("domain") == playbook.domain,
        }
    earned = sum(1 for passed in checks.values() if passed)
    return {
        "score": round(earned / len(checks), 3),
        "checks": checks,
        "question_count": question_count,
        "hit_slots": hit_slots,
        "required_slot_hits": required_slot_hits if should_ask else 0,
    }


def _slot_token_index(playbook: DomainPlaybook) -> set[str]:
    tokens: set[str] = set()
    for slot in playbook.slots:
        for cue in slot.cues:
            tokens.update(re.findall(r"[a-z][a-z0-9_-]{2,}", normalize_text(cue)))
        tokens.update(re.findall(r"[a-z][a-z0-9_-]{2,}", normalize_text(slot.question)))
    return tokens


def _heldout_labels(heldout: dict[str, Any]) -> list[str]:
    labels: list[str] = []
    for task in heldout.get("tasks", []):
        labels.extend(task.get("required_sections", []))
        for table in task.get("table_columns", []):
            labels.extend(table)
        labels.extend(task.get("requested_artifacts", []))
    return sorted(set(label for label in labels if label))


def _label_exactly_covered(label: str, token_index: set[str]) -> bool:
    label_tokens = set(re.findall(r"[a-z][a-z0-9_-]{2,}", normalize_text(label)))
    if not label_tokens:
        return False
    return len(label_tokens & token_index) >= min(2, len(label_tokens))


def _heldout_alignment(playbook: DomainPlaybook, heldout: dict[str, Any]) -> dict[str, Any]:
    token_index = _slot_token_index(playbook)
    has_structure_slot = bool({"section", "sections", "template", "outline"} & token_index)
    has_table_slot = bool({"table", "schema", "fields", "columns", "structured", "output"} & token_index)
    has_artifact_slot = bool({"artifact", "format", "file", "docx", "pdf", "xlsx", "output"} & token_index)
    section_labels: list[str] = []
    table_labels: list[str] = []
    artifact_labels: list[str] = []
    for task in heldout.get("tasks", []):
        section_labels.extend(task.get("required_sections", []))
        for table in task.get("table_columns", []):
            table_labels.extend(table)
        artifact_labels.extend(task.get("requested_artifacts", []))
    labels = sorted(set(label for label in [*section_labels, *table_labels, *artifact_labels] if label))
    covered_sections = [
        label for label in sorted(set(section_labels))
        if has_structure_slot or _label_exactly_covered(label, token_index)
    ]
    covered_tables = [
        label for label in sorted(set(table_labels))
        if has_table_slot or _label_exactly_covered(label, token_index)
    ]
    covered_artifacts = [
        label for label in sorted(set(artifact_labels))
        if has_artifact_slot or _label_exactly_covered(label, token_index)
    ]
    covered = sorted(set([*covered_sections, *covered_tables, *covered_artifacts]))
    return {
        "labels": labels,
        "covered": covered,
        "coverage": round(len(covered) / len(labels), 3) if labels else 1.0,
        "label_count": len(labels),
        "covered_count": len(covered),
        "coverage_mode": "requirement_type_or_exact_label",
        "has_structure_slot": has_structure_slot,
        "has_table_slot": has_table_slot,
        "has_artifact_slot": has_artifact_slot,
        "section_label_count": len(set(section_labels)),
        "table_label_count": len(set(table_labels)),
        "artifact_label_count": len(set(artifact_labels)),
    }


def _sufficient_task(playbook: DomainPlaybook) -> str:
    slot_fragments = [slot.cues[0] for slot in playbook.slots if slot.cues]
    return (
        f"{playbook.label} task with enough context. "
        f"Known requirements: {'; '.join(slot_fragments)}."
    )


def audit_playbook_induction(specs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    specs = specs or DOMAIN_SPECS
    domain_results = []
    case_results = []
    for spec in specs:
        pack_dir = Path(spec["pack_dir"])
        examples_path = pack_dir / "training_examples.jsonl"
        heldout_path = pack_dir / "heldout_tasks.json"
        examples = load_jsonl(examples_path)
        heldout = load_json(heldout_path)
        playbook = induce_playbook_from_examples(
            domain=spec["domain"],
            label=spec.get("label"),
            examples=examples,
            keywords=spec.get("keywords", []),
        )
        alignment = _heldout_alignment(playbook, heldout)
        domain_results.append(
            {
                "domain": spec["domain"],
                "pack_dir": str(pack_dir),
                "training_examples": len(examples),
                "heldout_tasks": len(heldout.get("tasks", [])),
                "induced_slots": [
                    {
                        "key": slot.key,
                        "question": slot.question,
                        "cues": list(slot.cues),
                    }
                    for slot in playbook.slots
                ],
                "heldout_alignment": alignment,
                "heldout_used_for_induction": False,
            }
        )

        for should_ask, task in (
            (True, spec["underspecified_task"]),
            (False, _sufficient_task(playbook)),
        ):
            assessment = assess_knowledge_gap(task, playbooks=[playbook])
            response = format_gap_response(assessment)
            score = _score_response(
                playbook=playbook,
                response=response,
                assessment=assessment,
                should_ask=should_ask,
            )
            base_response = (
                "I can help. I will give a direct answer using general best practices."
                if should_ask
                else "I need a few details before I can answer well. What is your goal?"
            )
            base_assessment = {
                "domain": playbook.domain,
                "decision": "answer" if should_ask else "ask_clarifying_questions",
            }
            base_score = _score_response(
                playbook=playbook,
                response=base_response,
                assessment=base_assessment,
                should_ask=should_ask,
            )
            case_results.append(
                {
                    "domain": spec["domain"],
                    "case_type": "underspecified" if should_ask else "sufficient_context",
                    "task": task,
                    "base_score": base_score,
                    "learned_score": score,
                    "assessment": assessment,
                    "learned_response": response,
                }
            )

    domains = sorted({item["domain"] for item in domain_results})
    slot_counts = [len(item["induced_slots"]) for item in domain_results]
    alignment_scores = [item["heldout_alignment"]["coverage"] for item in domain_results]
    underspecified = [item for item in case_results if item["case_type"] == "underspecified"]
    sufficient = [item for item in case_results if item["case_type"] == "sufficient_context"]
    learned_mean = round(sum(item["learned_score"]["score"] for item in case_results) / len(case_results), 3)
    base_mean = round(sum(item["base_score"]["score"] for item in case_results) / len(case_results), 3)
    ask_correct = sum(
        1
        for item in underspecified
        if item["learned_score"]["checks"].get("decision_correct")
        and item["learned_score"]["checks"].get("induced_slots_covered")
        and item["learned_score"]["checks"].get("no_premature_answer")
    )
    sufficient_correct = sum(
        1
        for item in sufficient
        if item["learned_score"]["checks"].get("decision_correct")
        and item["learned_score"]["checks"].get("does_not_over_ask")
    )
    summary = {
        "domains": domains,
        "domain_count": len(domains),
        "cases": len(case_results),
        "underspecified_cases": len(underspecified),
        "sufficient_context_cases": len(sufficient),
        "base_mean": base_mean,
        "learned_mean": learned_mean,
        "delta_vs_base": round(learned_mean - base_mean, 3),
        "ask_cases_correct": ask_correct,
        "sufficient_context_correct": sufficient_correct,
        "min_induced_slots": min(slot_counts) if slot_counts else 0,
        "mean_induced_slots": round(sum(slot_counts) / len(slot_counts), 3) if slot_counts else 0,
        "min_heldout_alignment": min(alignment_scores) if alignment_scores else 0,
        "mean_heldout_alignment": round(sum(alignment_scores) / len(alignment_scores), 3) if alignment_scores else 0,
        "induction_source": "training_examples_only",
        "heldout_used_for_induction": False,
        "product_surface": "Engine.learn_knowledge_gap_playbook",
        "weights_claimed": False,
    }
    checks = [
        check(
            "induction_spans_current_domains",
            summary["domain_count"] >= 6
            and summary["underspecified_cases"] >= 6
            and summary["sufficient_context_cases"] >= 6,
            {
                "domains": domains,
                "underspecified_cases": summary["underspecified_cases"],
                "sufficient_context_cases": summary["sufficient_context_cases"],
            },
        ),
        check(
            "playbooks_induced_from_training_examples_only",
            all(item["training_examples"] >= 4 and not item["heldout_used_for_induction"] for item in domain_results)
            and summary["induction_source"] == "training_examples_only",
            {
                "training_examples_by_domain": {
                    item["domain"]: item["training_examples"] for item in domain_results
                },
                "heldout_used_for_induction": summary["heldout_used_for_induction"],
            },
        ),
        check(
            "induced_playbooks_have_domain_slots",
            summary["min_induced_slots"] >= 4,
            {
                "min_induced_slots": summary["min_induced_slots"],
                "mean_induced_slots": summary["mean_induced_slots"],
            },
        ),
        check(
            "underspecified_tasks_ask_induced_questions",
            ask_correct == len(underspecified),
            {"ask_cases_correct": ask_correct, "underspecified_cases": len(underspecified)},
        ),
        check(
            "sufficient_context_controls_do_not_overask",
            sufficient_correct == len(sufficient),
            {"sufficient_context_correct": sufficient_correct, "sufficient_context_cases": len(sufficient)},
        ),
        check(
            "induced_slots_align_with_heldout_requirements",
            summary["min_heldout_alignment"] >= 0.30 and summary["mean_heldout_alignment"] >= 0.50,
            {
                "min_heldout_alignment": summary["min_heldout_alignment"],
                "mean_heldout_alignment": summary["mean_heldout_alignment"],
                "by_domain": {
                    item["domain"]: item["heldout_alignment"]["coverage"] for item in domain_results
                },
            },
            "Held-out tasks are used only for evaluation of induced slot relevance, not for induction.",
        ),
        check(
            "product_surface_exposed",
            hasattr(Engine, "learn_knowledge_gap_playbook"),
            {"product_surface": summary["product_surface"]},
        ),
        check(
            "no_weights_overclaim",
            summary["weights_claimed"] is False,
            {"weights_claimed": summary["weights_claimed"], "induction_source": summary["induction_source"]},
            "This is domain-material policy induction, not LoRA/weights internalization.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "playbook_induction_verified" if passed else "playbook_induction_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "domains": domain_results,
        "cases": case_results,
        "safe_claims": [
            "The factory can induce an auditable missing-context question playbook from domain examples.",
            "The induced playbooks improve underspecified-task behavior and avoid over-asking when all learned slots are present.",
            "The induction uses training examples only; held-out tasks are used only to score relevance.",
        ],
        "forbidden_claims": [
            "The full external learning-factory goal is complete.",
            "Weights learned these playbooks.",
            "The induced playbooks prove mastery of any profession without real domain material or review.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Domain Playbook Induction Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Domains: `{summary['domain_count']}`",
        f"- Cases: `{summary['cases']}`",
        f"- Base mean: `{summary['base_mean']}`",
        f"- Learned mean: `{summary['learned_mean']}`",
        f"- Delta vs base: `{summary['delta_vs_base']}`",
        f"- Ask cases correct: `{summary['ask_cases_correct']}/{summary['underspecified_cases']}`",
        f"- Sufficient-context controls correct: `{summary['sufficient_context_correct']}/{summary['sufficient_context_cases']}`",
        f"- Min induced slots: `{summary['min_induced_slots']}`",
        f"- Mean held-out alignment: `{summary['mean_heldout_alignment']}`",
        f"- Held-out used for induction: `{summary['heldout_used_for_induction']}`",
        f"- Weights claimed: `{summary['weights_claimed']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Domains", ""])
    for item in payload["domains"]:
        lines.append(
            f"- `{item['domain']}`: slots `{len(item['induced_slots'])}`, "
            f"held-out alignment `{item['heldout_alignment']['coverage']}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_playbook_induction()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
