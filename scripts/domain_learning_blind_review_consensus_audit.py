"""Audit completed blinded review rows for consensus-ready human evidence."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_blind_review_score import load_jsonl, normalize_choice, score_reviews
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_blind_review_score import load_jsonl, normalize_choice, score_reviews


VALID_CHOICES = {"A", "B", "tie", "neither"}
VALID_REVIEWER_TYPES = {"human_expert", "domain_expert", "expert"}
NO_CONFLICT_VALUES = {"", "none", "no", "n/a", "na"}
PLACEHOLDER_MARKERS = ("replace_with", "brief description", "placeholder")
NOTE_PLACEHOLDER_MARKERS = (
    "replace_with",
    "brief description",
    "placeholder",
    "n/a",
    "na",
    "none",
    "no notes",
    "same as above",
    "see above",
)


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _domain_from_item_id(item_id: str) -> str:
    return item_id.split("::", 1)[0] if "::" in item_id else "unknown"


def load_review_rows(paths: list[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in paths:
        for row in load_jsonl(path):
            item = dict(row)
            item["_source_file"] = str(path)
            rows.append(item)
    return rows


def load_reviewer_manifest(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {"reviewers": []}
    return json.loads(path.read_text())


def _complete_rows(review_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [row for row in review_rows if str(row.get("reviewer_id", "")).strip()]


def _reviewer_manifest_by_id(reviewer_manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    reviewers: dict[str, dict[str, Any]] = {}
    for reviewer in reviewer_manifest.get("reviewers", []):
        reviewer_id = str(reviewer.get("reviewer_id", "")).strip()
        if reviewer_id:
            reviewers[reviewer_id] = reviewer
    return reviewers


def _duplicate_manifest_reviewer_ids(reviewer_manifest: dict[str, Any]) -> list[dict[str, Any]]:
    counts: Counter[str] = Counter()
    for reviewer in reviewer_manifest.get("reviewers", []):
        reviewer_id = str(reviewer.get("reviewer_id", "")).strip()
        if reviewer_id:
            counts[reviewer_id] += 1
    return [
        {"reviewer_id": reviewer_id, "count": count}
        for reviewer_id, count in sorted(counts.items())
        if count > 1
    ]


def _reviewer_type_ok(reviewer: dict[str, Any]) -> bool:
    reviewer_type = str(reviewer.get("reviewer_type", "")).strip().lower()
    domain_expertise = str(reviewer.get("domain_expertise", "")).strip()
    return reviewer_type in VALID_REVIEWER_TYPES or (reviewer_type == "human" and bool(domain_expertise))


def _reviewer_independent_blind_ok(reviewer: dict[str, Any]) -> bool:
    conflict = str(reviewer.get("conflict_of_interest", "")).strip().lower()
    return (
        reviewer.get("independent") is True
        and reviewer.get("blind_to_answer_key") is True
        and conflict in NO_CONFLICT_VALUES
    )


def _reviewer_placeholder_issue(reviewer_id: str, reviewer: dict[str, Any]) -> bool:
    values = [
        reviewer_id,
        str(reviewer.get("domain_expertise", "")),
        str(reviewer.get("conflict_of_interest", "")),
    ]
    return any(marker in value.lower() for value in values for marker in PLACEHOLDER_MARKERS)


def _reviewer_side_bias_issues(
    complete_rows: list[dict[str, Any]],
    expected_item_set: set[str],
    *,
    max_decisive_side_fraction: float,
) -> list[dict[str, Any]]:
    choices_by_reviewer: dict[str, Counter[str]] = defaultdict(Counter)
    for row in complete_rows:
        reviewer_id = str(row.get("reviewer_id", "")).strip()
        item_id = str(row.get("item_id", ""))
        if not reviewer_id or item_id not in expected_item_set:
            continue
        choices_by_reviewer[reviewer_id][normalize_choice(row.get("choice"))] += 1

    issues = []
    for reviewer_id, choices in sorted(choices_by_reviewer.items()):
        decisive = choices["A"] + choices["B"]
        if decisive == 0:
            continue
        largest_side = max(choices["A"], choices["B"])
        side_fraction = largest_side / decisive
        if side_fraction > max_decisive_side_fraction:
            issues.append({
                "reviewer_id": reviewer_id,
                "A": choices["A"],
                "B": choices["B"],
                "decisive": decisive,
                "max_decisive_side_fraction": round(side_fraction, 3),
            })
    return issues


def _normalize_note(value: Any) -> str:
    return " ".join(str(value or "").split())


def _review_note_issues(
    complete_rows: list[dict[str, Any]],
    expected_item_set: set[str],
    *,
    min_review_note_chars: int,
) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    for row in complete_rows:
        reviewer_id = str(row.get("reviewer_id", "")).strip()
        item_id = str(row.get("item_id", ""))
        if not reviewer_id or item_id not in expected_item_set:
            continue
        note = _normalize_note(row.get("notes"))
        note_lower = note.lower()
        if len(note) < min_review_note_chars or note_lower in NOTE_PLACEHOLDER_MARKERS:
            issues.append({
                "reviewer_id": reviewer_id,
                "item_id": item_id,
                "note_chars": len(note),
                "minimum": min_review_note_chars,
            })
    return issues


def _reused_note_issues(
    complete_rows: list[dict[str, Any]],
    expected_item_set: set[str],
    *,
    max_reused_review_note_fraction: float,
) -> list[dict[str, Any]]:
    notes_by_reviewer: dict[str, Counter[str]] = defaultdict(Counter)
    expected_counts_by_reviewer: Counter[str] = Counter()
    for row in complete_rows:
        reviewer_id = str(row.get("reviewer_id", "")).strip()
        item_id = str(row.get("item_id", ""))
        if not reviewer_id or item_id not in expected_item_set:
            continue
        expected_counts_by_reviewer[reviewer_id] += 1
        note = _normalize_note(row.get("notes")).lower()
        if note:
            notes_by_reviewer[reviewer_id][note] += 1

    issues: list[dict[str, Any]] = []
    for reviewer_id, counts in sorted(notes_by_reviewer.items()):
        expected_count = expected_counts_by_reviewer[reviewer_id]
        if expected_count <= 1 or not counts:
            continue
        note, count = counts.most_common(1)[0]
        repeated_fraction = count / expected_count
        if repeated_fraction > max_reused_review_note_fraction:
            issues.append({
                "reviewer_id": reviewer_id,
                "reused_note_count": count,
                "review_rows": expected_count,
                "max_reused_review_note_fraction": round(repeated_fraction, 3),
                "note_preview": note[:120],
            })
    return issues


def _item_base_advantages(score_summary: dict[str, Any]) -> dict[str, dict[str, int]]:
    counts_by_item: dict[str, Counter[str]] = defaultdict(Counter)
    for row in score_summary.get("scored_rows", []):
        item_id = str(row.get("item_id", ""))
        winner = str(row.get("winner", ""))
        if item_id:
            counts_by_item[item_id][winner] += 1
    return {
        item_id: {"factory": counts["factory"], "base": counts["base"]}
        for item_id, counts in sorted(counts_by_item.items())
        if counts["base"] > counts["factory"]
    }


def audit_consensus(
    answer_key: dict[str, Any],
    review_rows: list[dict[str, Any]],
    *,
    reviewer_manifest: dict[str, Any] | None = None,
    min_reviewers: int = 2,
    min_factory_decisive_win_rate: float = 0.60,
    min_decisive_fraction: float = 0.50,
    max_reviewer_decisive_side_fraction: float = 0.85,
    min_review_note_chars: int = 30,
    max_reused_review_note_fraction: float = 0.85,
    require_no_domain_base_advantage: bool = True,
    require_no_item_base_advantage: bool = True,
    require_human_expert_attestation: bool = True,
) -> dict[str, Any]:
    key_items = answer_key.get("items", [])
    expected_item_ids = sorted(item.get("item_id", "") for item in key_items)
    expected_item_set = set(expected_item_ids)
    expected_domains = sorted({_domain_from_item_id(item_id) for item_id in expected_item_ids})
    complete_rows = _complete_rows(review_rows)
    reviewer_ids = sorted({str(row.get("reviewer_id", "")).strip() for row in complete_rows})
    manifest_by_id = _reviewer_manifest_by_id(reviewer_manifest or {})
    duplicate_manifest_reviewer_ids = _duplicate_manifest_reviewer_ids(reviewer_manifest or {})
    missing_reviewer_attestations = [reviewer_id for reviewer_id in reviewer_ids if reviewer_id not in manifest_by_id]
    nonhuman_or_unqualified_reviewers = [
        reviewer_id
        for reviewer_id in reviewer_ids
        if reviewer_id in manifest_by_id and not _reviewer_type_ok(manifest_by_id[reviewer_id])
    ]
    nonindependent_or_unblind_reviewers = [
        reviewer_id
        for reviewer_id in reviewer_ids
        if reviewer_id in manifest_by_id and not _reviewer_independent_blind_ok(manifest_by_id[reviewer_id])
    ]
    placeholder_reviewer_attestations = [
        reviewer_id
        for reviewer_id in reviewer_ids
        if reviewer_id in manifest_by_id and _reviewer_placeholder_issue(reviewer_id, manifest_by_id[reviewer_id])
    ]

    extra_item_ids = sorted({
        str(row.get("item_id", ""))
        for row in complete_rows
        if str(row.get("item_id", "")) not in expected_item_set
    })

    pair_counts: Counter[tuple[str, str]] = Counter()
    for row in complete_rows:
        reviewer_id = str(row.get("reviewer_id", "")).strip()
        item_id = str(row.get("item_id", ""))
        if reviewer_id and item_id in expected_item_set:
            pair_counts[(reviewer_id, item_id)] += 1
    duplicate_pairs = [
        {"reviewer_id": reviewer_id, "item_id": item_id, "count": count}
        for (reviewer_id, item_id), count in sorted(pair_counts.items())
        if count > 1
    ]

    item_ids_by_reviewer: dict[str, set[str]] = defaultdict(set)
    for row in complete_rows:
        reviewer_id = str(row.get("reviewer_id", "")).strip()
        item_id = str(row.get("item_id", ""))
        if reviewer_id and item_id in expected_item_set:
            item_ids_by_reviewer[reviewer_id].add(item_id)
    missing_by_reviewer = {
        reviewer_id: sorted(expected_item_set - item_ids)
        for reviewer_id, item_ids in sorted(item_ids_by_reviewer.items())
        if expected_item_set - item_ids
    }

    choice_issues = []
    confidence_issues = []
    for row in complete_rows:
        reviewer_id = str(row.get("reviewer_id", "")).strip()
        item_id = str(row.get("item_id", ""))
        if item_id not in expected_item_set:
            continue
        choice = normalize_choice(row.get("choice"))
        if choice not in VALID_CHOICES:
            choice_issues.append({
                "reviewer_id": reviewer_id,
                "item_id": item_id,
                "choice": row.get("choice"),
            })
        confidence = row.get("confidence")
        if not isinstance(confidence, (int, float)) or not 1 <= float(confidence) <= 5:
            confidence_issues.append({
                "reviewer_id": reviewer_id,
                "item_id": item_id,
                "confidence": confidence,
            })
    side_bias_issues = _reviewer_side_bias_issues(
        complete_rows,
        expected_item_set,
        max_decisive_side_fraction=max_reviewer_decisive_side_fraction,
    )
    review_note_issues = _review_note_issues(
        complete_rows,
        expected_item_set,
        min_review_note_chars=min_review_note_chars,
    )
    reused_note_issues = _reused_note_issues(
        complete_rows,
        expected_item_set,
        max_reused_review_note_fraction=max_reused_review_note_fraction,
    )

    scoring_rows = [
        {key: value for key, value in row.items() if key != "_source_file"}
        for row in complete_rows
    ]
    score_summary = score_reviews(answer_key, scoring_rows)
    decisive = score_summary["counts"]["factory"] + score_summary["counts"]["base"]
    expected_review_rows = len(expected_item_ids) * max(len(reviewer_ids), min_reviewers)
    decisive_fraction = decisive / expected_review_rows if expected_review_rows else 0.0
    factory_decisive_win_rate = score_summary["factory_win_rate_decisive"]

    domain_base_advantages = {}
    for domain, counts in score_summary["by_domain"].items():
        factory = counts.get("factory", 0)
        base = counts.get("base", 0)
        if base > factory:
            domain_base_advantages[domain] = {"factory": factory, "base": base}
    item_base_advantages = _item_base_advantages(score_summary)

    checks = [
        check(
            "minimum_reviewer_count",
            len(reviewer_ids) >= min_reviewers,
            {"reviewers": reviewer_ids, "minimum": min_reviewers},
        ),
        check(
            "all_reviewers_cover_all_items",
            len(reviewer_ids) >= min_reviewers and not missing_by_reviewer,
            {
                "expected_items": len(expected_item_ids),
                "missing_by_reviewer": missing_by_reviewer,
            },
        ),
        check(
            "reviewer_attestations_present",
            (not require_human_expert_attestation)
            or (not missing_reviewer_attestations and not duplicate_manifest_reviewer_ids),
            {
                "missing_reviewer_attestations": missing_reviewer_attestations,
                "duplicate_manifest_reviewer_ids": duplicate_manifest_reviewer_ids,
                "manifest_reviewers": sorted(manifest_by_id),
            },
        ),
        check(
            "reviewers_are_human_or_domain_experts",
            (not require_human_expert_attestation) or not nonhuman_or_unqualified_reviewers,
            {
                "nonhuman_or_unqualified_reviewers": nonhuman_or_unqualified_reviewers,
                "accepted_reviewer_types": sorted(VALID_REVIEWER_TYPES),
                "human_requires_domain_expertise": True,
            },
        ),
        check(
            "reviewers_are_independent_and_blind",
            (not require_human_expert_attestation) or not nonindependent_or_unblind_reviewers,
            {
                "nonindependent_or_unblind_reviewers": nonindependent_or_unblind_reviewers,
                "required": {
                    "independent": True,
                    "blind_to_answer_key": True,
                    "conflict_of_interest": sorted(NO_CONFLICT_VALUES),
                },
            },
        ),
        check(
            "reviewer_attestations_are_not_placeholders",
            (not require_human_expert_attestation) or not placeholder_reviewer_attestations,
            {"placeholder_reviewer_attestations": placeholder_reviewer_attestations},
        ),
        check(
            "no_extra_item_ids",
            not extra_item_ids,
            {"extra_item_ids": extra_item_ids},
        ),
        check(
            "no_duplicate_reviewer_item_rows",
            not duplicate_pairs,
            {"duplicate_pairs": duplicate_pairs},
        ),
        check(
            "choices_are_complete_and_scoreable",
            not choice_issues and len(complete_rows) > 0,
            {"choice_issues": choice_issues},
        ),
        check(
            "confidence_is_numeric_1_to_5",
            not confidence_issues and len(complete_rows) > 0,
            {"confidence_issues": confidence_issues},
        ),
        check(
            "review_notes_are_substantive",
            not review_note_issues and len(complete_rows) > 0,
            {
                "review_note_issues": review_note_issues,
                "minimum_note_chars": min_review_note_chars,
            },
            "Prevents bare choice rows from satisfying blind review without visible reviewer rationale.",
        ),
        check(
            "review_notes_not_reused_verbatim",
            not reused_note_issues,
            {
                "reused_note_issues": reused_note_issues,
                "maximum_reused_note_fraction": max_reused_review_note_fraction,
            },
            "Prevents a single boilerplate rationale from being copied across an entire review.",
        ),
        check(
            "reviewers_not_extremely_side_biased",
            not side_bias_issues,
            {
                "side_bias_issues": side_bias_issues,
                "maximum_decisive_side_fraction": max_reviewer_decisive_side_fraction,
            },
            "Prevents a low-effort always-A or always-B review from satisfying blind review even when the answer key is imbalanced.",
        ),
        check(
            "factory_decisive_win_rate_gate",
            factory_decisive_win_rate is not None and factory_decisive_win_rate >= min_factory_decisive_win_rate,
            {
                "factory_decisive_win_rate": factory_decisive_win_rate,
                "minimum": min_factory_decisive_win_rate,
                "decisive_rows": decisive,
            },
            "Outcome gate only becomes meaningful after enough completed review rows exist.",
        ),
        check(
            "minimum_decisive_fraction",
            decisive_fraction >= min_decisive_fraction,
            {
                "decisive_fraction": decisive_fraction,
                "minimum": min_decisive_fraction,
                "decisive_rows": decisive,
                "expected_review_rows": expected_review_rows,
            },
        ),
        check(
            "no_domain_base_advantage",
            (not require_no_domain_base_advantage) or not domain_base_advantages,
            {"domain_base_advantages": domain_base_advantages},
            "Prevents a global pass from hiding a domain-specific human preference for the base response.",
        ),
        check(
            "no_item_base_advantage",
            (not require_no_item_base_advantage) or not item_base_advantages,
            {"item_base_advantages": item_base_advantages},
            "Prevents a global or domain-level pass from hiding a held-out item where reviewers prefer the base response.",
        ),
    ]

    has_min_reviewers = len(reviewer_ids) >= min_reviewers
    passed = has_min_reviewers and all(item["passed"] for item in checks)
    if passed:
        status = "blind_review_consensus_passed"
    elif not has_min_reviewers:
        status = "waiting_for_reviews"
    else:
        status = "blind_review_consensus_failed"

    return {
        "status": status,
        "passed": passed,
        "goal_requirement_satisfied": passed,
        "criteria": {
            "min_reviewers": min_reviewers,
            "min_factory_decisive_win_rate": min_factory_decisive_win_rate,
            "min_decisive_fraction": min_decisive_fraction,
            "max_reviewer_decisive_side_fraction": max_reviewer_decisive_side_fraction,
            "min_review_note_chars": min_review_note_chars,
            "max_reused_review_note_fraction": max_reused_review_note_fraction,
            "require_no_domain_base_advantage": require_no_domain_base_advantage,
            "require_no_item_base_advantage": require_no_item_base_advantage,
            "require_human_expert_attestation": require_human_expert_attestation,
        },
        "expected": {
            "items": len(expected_item_ids),
            "domains": expected_domains,
        },
        "reviewers": reviewer_ids,
        "reviewer_manifest_reviewers": sorted(manifest_by_id),
        "review_rows_received": len(complete_rows),
        "score_summary": score_summary,
        "checks": checks,
        "next_action": (
            "Collect completed review_results_template.jsonl rows from at least "
            f"{min_reviewers} independent human/expert reviewers."
        )
        if not passed
        else "Blind human/expert review requirement is satisfied under the configured consensus gate.",
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Blind Review Consensus Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal requirement satisfied: `{payload['goal_requirement_satisfied']}`",
        f"- Reviewers: {len(payload['reviewers'])}",
        f"- Reviewer manifest entries: {len(payload.get('reviewer_manifest_reviewers', []))}",
        f"- Review rows received: {payload['review_rows_received']}",
        f"- Expected items: {payload['expected']['items']}",
        f"- Expected domains: {', '.join(payload['expected']['domains'])}",
        f"- Next action: {payload['next_action']}",
        "",
        "## Outcome Summary",
        "",
        f"- Factory decisive win rate: `{payload['score_summary']['factory_win_rate_decisive']}`",
        f"- Factory all-row win rate: `{payload['score_summary']['factory_win_rate_all_rows']}`",
        f"- Mean confidence: `{payload['score_summary']['mean_confidence']}`",
        "",
        "Counts:",
    ]
    for key, value in payload["score_summary"]["counts"].items():
        lines.append(f"- `{key}`: {value}")

    lines.extend([
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ])
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")

    lines.extend(["", "## By Domain", ""])
    for domain, counts in payload["score_summary"]["by_domain"].items():
        lines.append(f"- `{domain}`: {counts}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer-key", required=True)
    ap.add_argument("--review-results", nargs="+", required=True)
    ap.add_argument("--reviewer-manifest")
    ap.add_argument("--min-reviewers", type=int, default=2)
    ap.add_argument("--min-factory-decisive-win-rate", type=float, default=0.60)
    ap.add_argument("--min-decisive-fraction", type=float, default=0.50)
    ap.add_argument("--max-reviewer-decisive-side-fraction", type=float, default=0.85)
    ap.add_argument("--min-review-note-chars", type=int, default=30)
    ap.add_argument("--max-reused-review-note-fraction", type=float, default=0.85)
    ap.add_argument("--allow-domain-base-advantage", action="store_true")
    ap.add_argument("--allow-item-base-advantage", action="store_true")
    ap.add_argument("--allow-missing-reviewer-attestation", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_consensus(
        json.loads(Path(args.answer_key).read_text()),
        load_review_rows([Path(path) for path in args.review_results]),
        reviewer_manifest=load_reviewer_manifest(Path(args.reviewer_manifest) if args.reviewer_manifest else None),
        min_reviewers=args.min_reviewers,
        min_factory_decisive_win_rate=args.min_factory_decisive_win_rate,
        min_decisive_fraction=args.min_decisive_fraction,
        max_reviewer_decisive_side_fraction=args.max_reviewer_decisive_side_fraction,
        min_review_note_chars=args.min_review_note_chars,
        max_reused_review_note_fraction=args.max_reused_review_note_fraction,
        require_no_domain_base_advantage=not args.allow_domain_base_advantage,
        require_no_item_base_advantage=not args.allow_item_base_advantage,
        require_human_expert_attestation=not args.allow_missing_reviewer_attestation,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"status": payload["status"], "passed": payload["passed"]}, indent=2))


if __name__ == "__main__":
    main()
