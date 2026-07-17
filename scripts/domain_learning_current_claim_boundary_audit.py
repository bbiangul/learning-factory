"""Audit current learning-factory claims against the active proof packet.

The older claim-boundary audit protects the V70 matrix-era product claim. This
audit protects the current paper and top-level docs from drifting past the
active V211/V226/V227/V230/V231/V232/V233/V234 boundary: core synthetic proof is
verified, external admission remains open, GDPval language is local/GDP-style
only, and LoRA is selective/gated rather than globally promoted.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


DEFAULT_DOCS = [
    "docs/README.md",
    "docs/learning_factory_proof_plan.md",
    "docs/paper_final_20260703.md",
    "docs/paper_learning_factory_20260701.md",
    "docs/paper_draft_revised_20260627.md",
    "docs/runs/learning_factory_novelty_position_20260630.md",
    "docs/runs/learning_factory_user_contribution_view_20260629.md",
    "docs/runs/learning_factory_milestones_20260628.md",
]

CURRENT_REFERENCE_TOKENS = ["v211", "v226", "v227", "v228", "v230", "v231", "v232", "v233", "v234"]
EXPECTED_EXTERNAL_OPEN = {
    "blind_human_or_domain_expert_review",
    "blind_human_or_expert_review",
    "real_or_anonymized_user_domain_material",
    "user_perspective_interaction_review",
}
COMPLETION_EXTERNAL_OPEN = {
    "blind_human_or_domain_expert_review",
    "real_or_anonymized_user_domain_material",
    "user_perspective_interaction_review",
}
REQUIRED_ADMISSION_RETURN_GROUPS = {
    "standard_blind_review",
    "user_loop_interaction_review",
    "real_user_same_pack_proof",
}

LINE_NEGATION_OR_BOUNDARY_TERMS = (
    "not ",
    "not_",
    "does not",
    "do not",
    "cannot",
    "no ",
    "false",
    "open",
    "forbid",
    "forbidden",
    "blocked",
    "reject",
    "0/3",
    "non-admitted",
    "not admitted",
    "not external evidence",
    "not as globally",
    "not globally",
    "without admitting",
)

CONTEXT_BOUNDARY_TERMS = (
    "does not claim",
    "explicitly does not claim",
    "forbidden claim",
    "forbidden claims",
)

FORBIDDEN_ASSERTIONS = [
    ("official_gdpval_leaderboard", "official gdpval leaderboard"),
    ("official_gdpval_result", "official gdpval result"),
    ("external_proof_complete", "external proof complete"),
    ("external_admission_complete", "external admission complete"),
    ("external_gates_satisfied", "external gates satisfied"),
    ("external_mission_complete", "external mission complete"),
    ("full_goal_complete", "full learning-factory goal is complete"),
    ("goal_complete_true", "goal complete: true"),
    ("goal_complete_true_json", '"goal_complete": true'),
    ("real_user_admitted", "real/anonymized user material admitted"),
    ("real_user_proof_complete", "real/anonymized user proof complete"),
    ("blind_review_completed", "completed blind human/domain review"),
    ("blind_review_admitted", "blind human/domain review admitted"),
    ("global_lora_promotion", "lora/weights are globally promoted"),
    ("global_lora_promoted", "globally promoted weights learning"),
    ("weights_reliably_learned", "model weights reliably learned"),
    ("weights_only_result", "weights-only learning result"),
]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _lower(text: str) -> str:
    return text.lower()


def _contains_any(text: str, needles: list[str] | tuple[str, ...]) -> bool:
    lowered = _lower(text)
    return any(needle in lowered for needle in needles)


def _all_checks_passed(payload: dict[str, Any]) -> bool:
    return bool(payload.get("passed")) and all(item.get("passed") for item in payload.get("checks", []))


def _external_open_set(values: list[str]) -> set[str]:
    return {str(item) for item in values}


def _window(lines: list[str], idx: int, radius: int = 2) -> str:
    start = max(0, idx - radius)
    end = min(len(lines), idx + radius + 1)
    return "\n".join(lines[start:end]).lower()


def _in_boundary_list(lines: list[str], idx: int) -> bool:
    for prior in range(idx - 1, max(-1, idx - 8), -1):
        lowered = lines[prior].strip().lower()
        if not lowered:
            continue
        if (
            "forbidden claim" in lowered
            or "forbidden product claim" in lowered
            or "does not claim" in lowered
            or "explicitly does not claim" in lowered
        ):
            return True
    return False


def find_forbidden_assertions(docs: dict[str, str]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for doc_path, text in docs.items():
        lines = text.splitlines()
        for idx, line in enumerate(lines):
            lowered_line = line.lower()
            context = _window(lines, idx)
            for name, phrase in FORBIDDEN_ASSERTIONS:
                if phrase not in lowered_line:
                    continue
                if any(term in lowered_line for term in LINE_NEGATION_OR_BOUNDARY_TERMS):
                    continue
                if any(term in context for term in CONTEXT_BOUNDARY_TERMS):
                    continue
                if _in_boundary_list(lines, idx):
                    continue
                findings.append(
                    {
                        "doc": doc_path,
                        "line": idx + 1,
                        "assertion": name,
                        "phrase": phrase,
                        "text": line.strip(),
                    }
                )
    return findings


# A "the model learned/internalized X" claim must be backed nearby by a weights-off /
# bare-lane qualifier, or it risks crediting the MODEL for a system-level (retrieval,
# tool, repair) gain — the exact lookup-vs-learning confusion the paper guards against.
_MODEL_LEARNED_PHRASES = (
    "the model learned", "the model internalized", "the weights learned",
    "the weights internalized", "model internalized the", "weights internalized the",
    "the model's weights reach", "the model's weights internalize",
)
_WEIGHTS_OFF_QUALIFIERS = (
    "bare lane", "bare-lane", "retrieval off", "retrieval-off", "notes absent",
    "weights only", "weights-only", "no retrieval", "adapter active", "amnesia",
    "with everything external removed", "external state removed", "no notes",
)


def audit_model_learning_grounding(docs: dict[str, str]) -> dict[str, Any]:
    """Every 'the model learned/internalized' claim in the paper must sit near a
    weights-off / bare-lane qualifier (definitions block: model learning is answering
    with retrieval off and notes absent). Flags ungrounded model-credit claims."""
    findings: list[dict[str, Any]] = []
    for doc_path, text in docs.items():
        if "paper" not in doc_path.lower():
            continue
        lines = text.splitlines()
        for idx, line in enumerate(lines):
            low = line.lower()
            if line.lstrip().startswith("#") or line.lstrip().startswith("|"):
                continue  # headings and tables are labels, not credit-claims
            for phrase in _MODEL_LEARNED_PHRASES:
                if phrase not in low:
                    continue
                window = "\n".join(lines[max(0, idx - 5):idx + 6]).lower()
                # the definitions block itself and negations are exempt
                if "definitions" in window or "we never call this" in window:
                    continue
                if any(neg in low for neg in ("not ", "does not", "cannot", "did not",
                                              "not yet", "would ")):
                    continue
                if not any(q in window for q in _WEIGHTS_OFF_QUALIFIERS):
                    findings.append({"doc": doc_path, "line": idx + 1,
                                     "phrase": phrase, "text": line.strip()[:140]})
    return {"ungrounded_model_learning_claims": findings, "passed": findings == []}


def audit_gdp_scope(docs: dict[str, str]) -> dict[str, Any]:
    docs_with_gdp: list[str] = []
    failures: list[dict[str, Any]] = []
    for doc_path, text in docs.items():
        lowered = _lower(text)
        if "gdpval" not in lowered and "gdp-style" not in lowered:
            continue
        docs_with_gdp.append(doc_path)
        has_style = "gdp-style" in lowered
        has_caveat = _contains_any(
            lowered,
            (
                "not official",
                "not an official",
                "not an official gdpval",
                "not official gdpval",
                "not external",
                "local/synthetic",
                "local gdp-style",
                "synthetic/local",
            ),
        )
        stale_subset_claim = "local subsets of openai's gdpval benchmark" in lowered
        if not has_style or not has_caveat or stale_subset_claim:
            failures.append(
                {
                    "doc": doc_path,
                    "has_gdp_style": has_style,
                    "has_scope_caveat": has_caveat,
                    "stale_subset_claim": stale_subset_claim,
                }
            )
    return {"docs_with_gdp": docs_with_gdp, "failures": failures}


def audit_weights_scope(docs: dict[str, str]) -> dict[str, Any]:
    docs_with_weights: list[str] = []
    failures: list[dict[str, Any]] = []
    for doc_path, text in docs.items():
        lowered = _lower(text)
        if "lora" not in lowered and "weights" not in lowered:
            continue
        docs_with_weights.append(doc_path)
        has_boundary = _contains_any(
            lowered,
            (
                "not globally promoted",
                "no global promotion",
                "global promotion remains",
                "global weights promotion remains",
                "gated",
                "selective",
                "selectively routed",
                "do_not_globally_promote_lora",
            ),
        )
        if not has_boundary:
            failures.append({"doc": doc_path, "missing_weights_boundary": True})
    return {"docs_with_weights": docs_with_weights, "failures": failures}


def audit_current_references(docs: dict[str, str]) -> dict[str, Any]:
    failures: list[dict[str, Any]] = []
    for doc_path, text in docs.items():
        lowered = _lower(text)
        missing = [token.upper() for token in CURRENT_REFERENCE_TOKENS if token not in lowered]
        if missing:
            failures.append({"doc": doc_path, "missing": missing})
    return {"required_tokens": [item.upper() for item in CURRENT_REFERENCE_TOKENS], "failures": failures}


def audit_paper_boundary(docs: dict[str, str]) -> dict[str, Any]:
    # Gate whichever paper file is actually under test. External review flagged that a
    # hardcoded-then-fallback path let the audit silently check a stale/wrong file when a
    # different paper (e.g. the packaged docs/paper/PAPER.md) was passed. Now: the FIRST
    # candidate present in the passed docs wins, in preference order; the package file and
    # any passed path that looks like a paper are candidates.
    candidates = [
        "docs/paper/PAPER.md",
        "docs/paper_final_20260703.md",
        "docs/paper_learning_factory_20260701.md",
        "docs/paper_draft_revised_20260627.md",
    ]
    candidates += [p for p in docs
                   if p not in candidates and "paper" in p.lower() and p.endswith(".md")]
    paper_path = next((c for c in candidates if c in docs), candidates[1])
    paper = docs.get(paper_path, "")
    lowered = _lower(paper)
    required_any = {
        "current_boundary_section": ["2026-07-01 current proof boundary"],
        "current_artifacts": ["v211", "v226", "v227", "v228", "v230", "v231", "v232", "v233", "v234"],
        "runs": ["9 runs"],
        "cases": ["96 cases"],
        "base_mean": ["base mean 0.342", "base_mean 0.342"],
        "selected_mean": ["selected mean 1.000", "selected mean 1.0", "selected_mean 1.0"],
        "delta": ["+0.658", "0.658"],
        "core_external_counts": ["33/33", "0/3"],
        "official_boundary": [
            "not an official gdpval leaderboard result",
            "not an official gdpval",
            "not official gdpval",
        ],
        "external_boundary": ["external proof still open", "not external evidence", "0/3 external"],
        "weights_boundary": ["not globally promoted", "do_not_globally_promote_lora", "global promotion remains rejected"],
    }
    missing = [
        name
        for name, options in required_any.items()
        if not all(any(option in lowered for option in [single]) for single in options[:1])
        and not any(option in lowered for option in options)
    ]
    return {"paper": paper_path, "missing": missing}


def audit_artifact_chain(
    completion: dict[str, Any],
    dossier: dict[str, Any],
    critique: dict[str, Any],
    domain_balance: dict[str, Any],
    gate_readiness: dict[str, Any],
) -> dict[str, Any]:
    completion_summary = completion.get("summary", {})
    critique_summary = critique.get("summary", {})
    balance_summary = domain_balance.get("summary", {})
    readiness_summary = gate_readiness.get("summary", {})

    return {
        "completion": {
            "status": completion.get("status"),
            "passed": completion.get("passed"),
            "goal_complete": completion.get("goal_complete"),
            "core_synthetic_objective_complete": completion.get("core_synthetic_objective_complete"),
            "external_admission_complete": completion.get("external_admission_complete"),
            "runs": completion_summary.get("runs"),
            "cases": completion_summary.get("cases"),
            "base_mean": completion_summary.get("base_mean"),
            "selected_mean": completion_summary.get("selected_mean"),
            "selected_delta_vs_base": completion_summary.get("selected_delta_vs_base"),
            "selected_wins_vs_base": completion_summary.get("selected_wins_vs_base"),
            "production_clean_cases": completion_summary.get("production_clean_cases"),
            "core_requirements_satisfied": completion_summary.get("core_requirements_satisfied"),
            "core_requirements": completion_summary.get("core_requirements"),
            "external_requirements_satisfied": completion_summary.get("external_requirements_satisfied"),
            "external_requirements": completion_summary.get("external_requirements"),
            "external_open_requirements": completion_summary.get("external_open_requirements", []),
        },
        "dossier": {
            "status": dossier.get("status"),
            "passed": dossier.get("passed"),
            "goal_complete": dossier.get("goal_complete"),
            "external_complete": dossier.get("external_complete"),
        },
        "critique": {
            "status": critique.get("status"),
            "passed": critique.get("passed"),
            "external_complete": critique_summary.get("external_complete"),
            "completion_goal_complete": critique_summary.get("completion_goal_complete"),
            "open_external_gates": critique_summary.get("open_external_gates"),
            "unanswered": critique_summary.get("unanswered"),
            "external_open_requirements": critique_summary.get("external_open_requirements", []),
        },
        "domain_balance": {
            "status": domain_balance.get("status"),
            "passed": domain_balance.get("passed"),
            "non_tool_cases": balance_summary.get("non_tool_cases"),
            "selected_wins_vs_base_non_tool": balance_summary.get("selected_wins_vs_base_non_tool"),
            "min_domain_delta_vs_base": balance_summary.get("min_domain_delta_vs_base"),
            "weights_global_promotion": balance_summary.get("weights_global_promotion"),
        },
        "gate_readiness": {
            "status": gate_readiness.get("status"),
            "passed": gate_readiness.get("passed"),
            "goal_complete": gate_readiness.get("goal_complete"),
            "completion_open_requirements": readiness_summary.get("completion_open_requirements", []),
            "dossier_open_requirements": readiness_summary.get("dossier_open_requirements", []),
            "kit_open_requirements": readiness_summary.get("kit_open_requirements", []),
            "admission_contract_status": readiness_summary.get("admission_contract_status"),
            "admission_contract_required_return_groups": readiness_summary.get(
                "admission_contract_required_return_groups", []
            ),
            "admission_contract_false_positive_checks_passed": readiness_summary.get(
                "admission_contract_false_positive_checks_passed"
            ),
            "false_positive_required_checks_passed": readiness_summary.get("false_positive_required_checks_passed"),
            "false_positive_required_checks": readiness_summary.get("false_positive_required_checks"),
            "non_fixture_scenario_failures": readiness_summary.get("non_fixture_scenario_failures", []),
            "scenario_expectation_failures": readiness_summary.get("scenario_expectation_failures", []),
        },
    }


def audit_current_claim_boundary(
    completion: dict[str, Any],
    dossier: dict[str, Any],
    critique: dict[str, Any],
    domain_balance: dict[str, Any],
    gate_readiness: dict[str, Any],
    docs: dict[str, str],
) -> dict[str, Any]:
    artifact_chain = audit_artifact_chain(completion, dossier, critique, domain_balance, gate_readiness)
    completion_state = artifact_chain["completion"]
    dossier_state = artifact_chain["dossier"]
    critique_state = artifact_chain["critique"]
    balance_state = artifact_chain["domain_balance"]
    readiness_state = artifact_chain["gate_readiness"]

    gdp_scope = audit_gdp_scope(docs)
    weights_scope = audit_weights_scope(docs)
    model_learning_grounding = audit_model_learning_grounding(docs)
    current_refs = audit_current_references(docs)
    paper_boundary = audit_paper_boundary(docs)
    forbidden_findings = find_forbidden_assertions(docs)

    completion_external_open = _external_open_set(completion_state["external_open_requirements"])
    readiness_completion_open = _external_open_set(readiness_state["completion_open_requirements"])
    readiness_dossier_open = _external_open_set(readiness_state["dossier_open_requirements"])
    readiness_kit_open = _external_open_set(readiness_state["kit_open_requirements"])
    readiness_admission_return_groups = _external_open_set(
        readiness_state["admission_contract_required_return_groups"]
    )

    checks = [
        check(
            "v211_core_verified_external_open",
            completion.get("status") == "core_synthetic_objective_verified_external_open"
            and completion.get("passed") is True
            and completion.get("goal_complete") is False
            and completion.get("core_synthetic_objective_complete") is True
            and completion.get("external_admission_complete") is False
            and completion_state["runs"] == 9
            and completion_state["cases"] == 96
            and completion_state["base_mean"] == 0.342
            and completion_state["selected_mean"] == 1.0
            and completion_state["selected_delta_vs_base"] == 0.658
            and completion_state["selected_wins_vs_base"] == 96
            and completion_state["production_clean_cases"] == 96
            and completion_state["core_requirements_satisfied"] == 33
            and completion_state["core_requirements"] == 33
            and completion_state["external_requirements_satisfied"] == 0
            and completion_state["external_requirements"] == 3
            and completion_external_open == COMPLETION_EXTERNAL_OPEN,
            completion_state,
            caveat="This is the core synthetic/local proof, not full external admission.",
        ),
        check(
            "v210_dossier_keeps_external_open",
            dossier.get("status") == "core_proof_ready_external_admission_open"
            and dossier.get("passed") is True
            and dossier.get("goal_complete") is False
            and dossier.get("external_complete") is False,
            dossier_state,
        ),
        check(
            "v224_critique_ledger_not_hiding_external_gates",
            critique.get("status") == "adversarial_critique_readiness_verified"
            and critique.get("passed") is True
            and critique_state["external_complete"] is False
            and critique_state["completion_goal_complete"] is False
            and critique_state["open_external_gates"] == 3
            and critique_state["unanswered"] == 0
            and _external_open_set(critique_state["external_open_requirements"]) == COMPLETION_EXTERNAL_OPEN,
            critique_state,
        ),
        check(
            "v226_domain_balance_prevents_aggregate_masking",
            domain_balance.get("status") == "domain_balance_verified"
            and domain_balance.get("passed") is True
            and balance_state["non_tool_cases"] == 24
            and balance_state["selected_wins_vs_base_non_tool"] == 24
            and isinstance(balance_state["min_domain_delta_vs_base"], (int, float))
            and balance_state["min_domain_delta_vs_base"] > 0
            and balance_state["weights_global_promotion"] is False,
            balance_state,
            caveat="This is local/synthetic domain-balance evidence, not external representativeness.",
        ),
        check(
            "v227_external_gates_ready_but_not_admitted",
            gate_readiness.get("status") == "external_gate_closure_readiness_verified"
            and gate_readiness.get("passed") is True
            and gate_readiness.get("goal_complete") is False
            and readiness_completion_open == COMPLETION_EXTERNAL_OPEN
            and readiness_dossier_open.issubset(EXPECTED_EXTERNAL_OPEN)
            and readiness_kit_open.issubset(EXPECTED_EXTERNAL_OPEN)
            and readiness_state["admission_contract_status"] == "external_admission_contract_verified"
            and readiness_admission_return_groups == REQUIRED_ADMISSION_RETURN_GROUPS
            and readiness_state["admission_contract_false_positive_checks_passed"] is True
            and readiness_state["false_positive_required_checks_passed"]
            == readiness_state["false_positive_required_checks"]
            and readiness_state["false_positive_required_checks"] == 10
            and readiness_state["non_fixture_scenario_failures"] == []
            and readiness_state["scenario_expectation_failures"] == [],
            readiness_state,
            caveat="Readiness is not external evidence.",
        ),
        check(
            "docs_reference_current_boundary_artifacts",
            current_refs["failures"] == [],
            current_refs,
        ),
        check(
            "paper_matches_current_boundary",
            paper_boundary["missing"] == [],
            paper_boundary,
        ),
        check(
            "gdp_scope_is_local_style_and_caveated",
            gdp_scope["failures"] == [],
            gdp_scope,
        ),
        check(
            "weights_scope_is_selective_or_gated",
            weights_scope["failures"] == [],
            weights_scope,
        ),
        check(
            "model_learning_claims_are_weights_off_grounded",
            model_learning_grounding["passed"],
            model_learning_grounding,
            "every 'the model learned/internalized' claim must sit near a "
            "retrieval-off/bare-lane qualifier (lookup-vs-learning boundary)",
        ),
        check(
            "forbidden_current_overclaims_absent",
            forbidden_findings == [],
            {"findings": forbidden_findings},
        ),
    ]

    allowed_claims = [
        (
            "Core synthetic/local proof: V211 verifies 9 runs, 96 cases, base "
            "mean 0.342, selected mean 1.000, +0.658 selected lift, 96/96 "
            "selected wins, 96/96 production-clean cases, and 33/33 core "
            "requirements."
        ),
        (
            "Domain-balance proof: V226 verifies all 6 non-tool GDP-style "
            "domains independently pass and keeps 72 tool-contract seed cases "
            "separate."
        ),
        (
            "External-gate readiness proof: V227 verifies the three external "
            "returns are actionable and false-positive guarded, while still "
            "leaving the full goal open."
        ),
        (
            "LoRA/weights claim: adapters were exercised and selectively routed "
            "only when they win on the same surface; global LoRA promotion is "
            "not admitted."
        ),
        (
            "Contribution-budget claim: V231 verifies the layer contribution "
            "readout is non-additive, with source/RAG and tools as large "
            "measured levers, repair/selection as finishing levers, and "
            "LoRA/weights as sparse conditional evidence."
        ),
        (
            "Domain-layer budget claim: V232 verifies the six GDP-style "
            "non-tool domains have per-domain non-additive layer budgets, "
            "with source/RAG and finishing lift visible in every domain and "
            "LoRA/weights still sparse."
        ),
        (
            "Verified flywheel asset claim: V233 verifies that synthetic/local "
            "verified outcomes are converted into reusable eval, playbook, "
            "learned-context, product-routing, and gated adapter assets under "
            "verification boundaries."
        ),
        (
            "External-admission contract claim: V234 verifies the exact returned-evidence "
            "contract for the three open external gates and confirms it is still non-admitting."
        ),
    ]
    forbidden_claims = [
        "The current proof is an official GDPval leaderboard result.",
        "The full learning-factory goal is complete.",
        "External proof/admission is complete.",
        "Real/anonymized user-domain material has been admitted.",
        "Blind human/domain or user-loop review has been completed and admitted.",
        "LoRA/weights are globally promoted.",
        "The model weights alone reliably learned all domains.",
        "The V234 admission contract is itself returned external evidence.",
    ]
    remaining_open_requirements = [
        "real_or_anonymized_user_domain_material",
        "blind_human_or_domain_expert_review",
        "user_perspective_interaction_review",
    ]

    passed = all(item["passed"] for item in checks)
    return {
        "status": "current_claim_boundary_verified" if passed else "current_claim_boundary_failed",
        "passed": passed,
        "goal_complete": False,
        "core_synthetic_objective_complete": True,
        "external_admission_complete": False,
        "current_artifacts": {
            "completion": "V211",
            "dossier": "V210",
            "critique": "V224",
            "domain_balance": "V226",
            "external_gate_readiness": "V227",
            "contribution_budget": "V231",
            "domain_layer_budget": "V232",
            "verified_flywheel_assets": "V233",
            "external_admission_contract": "V234",
        },
        "remaining_open_requirements": remaining_open_requirements,
        "allowed_claims": allowed_claims,
        "forbidden_claims": forbidden_claims,
        "artifact_chain": artifact_chain,
        "checks": checks,
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Current Claim Boundary Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Core synthetic objective complete: `{payload['core_synthetic_objective_complete']}`",
        f"- External admission complete: `{payload['external_admission_complete']}`",
        "- Caveat: V228 audits current claim language and artifacts; it does not add external evidence.",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(
            f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |"
        )

    lines.extend(["", "## Allowed Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["allowed_claims"])
    lines.extend(["", "## Forbidden Claims", ""])
    lines.extend(f"- {claim}" for claim in payload["forbidden_claims"])
    lines.extend(["", "## Remaining Open Requirements", ""])
    lines.extend(f"- `{item}`" for item in payload["remaining_open_requirements"])
    lines.append("")
    path.write_text("\n".join(lines))


def load_docs(paths: list[str]) -> dict[str, str]:
    docs: dict[str, str] = {}
    for item in paths:
        path = Path(item)
        docs[item] = path.read_text()
    return docs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--completion",
        default="docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json",
    )
    parser.add_argument(
        "--dossier",
        default="docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.json",
    )
    parser.add_argument(
        "--critique",
        default="docs/runs/v224_adversarial_critique_readiness_audit_20260701.json",
    )
    parser.add_argument(
        "--domain-balance",
        default="docs/runs/v226_domain_balance_audit_20260701.json",
    )
    parser.add_argument(
        "--gate-readiness",
        default="docs/runs/v227_external_gate_closure_readiness_audit_20260701.json",
    )
    parser.add_argument("--doc", action="append", default=[])
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    docs = load_docs(args.doc or DEFAULT_DOCS)
    payload = audit_current_claim_boundary(
        load_json(Path(args.completion)),
        load_json(Path(args.dossier)),
        load_json(Path(args.critique)),
        load_json(Path(args.domain_balance)),
        load_json(Path(args.gate_readiness)),
        docs,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
