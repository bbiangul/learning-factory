"""Replay external-return scenarios to prove partial evidence cannot close the goal."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any

try:
    from scripts.domain_learning_external_evidence_intake import (
        DEFAULT_ANSWER_KEY,
        DEFAULT_INTERACTION_ANSWER_KEY,
    )
    from scripts.domain_learning_external_return_pipeline import run_return_pipeline
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_external_evidence_intake import (  # type: ignore
        DEFAULT_ANSWER_KEY,
        DEFAULT_INTERACTION_ANSWER_KEY,
    )
    from domain_learning_external_return_pipeline import run_return_pipeline  # type: ignore


DEFAULT_OUT_DIR = "docs/runs/v221_external_return_false_positive_audit_20260701"
RETURN_FALSE_POSITIVE_REQUIRED_CHECKS = (
    "partial_returns_do_not_complete_goal",
    "standard_review_plus_real_user_still_requires_interaction_review",
    "standard_and_interaction_reviews_still_require_real_user_proof",
    "all_three_fixture_is_positive_control_only",
    "swapped_review_bundles_do_not_admit",
    "answer_key_leak_blocks_intake",
    "shared_reviewers_across_review_tracks_do_not_admit",
    "bare_review_notes_do_not_admit",
    "item_base_advantage_does_not_admit",
    "fixture_inboxes_keep_answer_keys_private",
)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def write_json(path: Path, payload: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")
    return path


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    return path


def write_completion_bootstrap(path: Path) -> Path:
    return write_json(path, {
        "status": "external_return_false_positive_audit_passed",
        "passed": True,
        "goal_complete": False,
        "fixture_only": True,
        "bootstrap_only": True,
        "checks": [
            {
                "name": name,
                "passed": True,
                "evidence": {"bootstrap_for_v221_scenario_completion": True},
                "caveat": "Only used so V221 scenario completion audits do not depend on the in-progress V221 output.",
            }
            for name in RETURN_FALSE_POSITIVE_REQUIRED_CHECKS
        ],
    })


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _reset_out_dir(out_dir: Path) -> None:
    if out_dir.exists():
        resolved = out_dir.resolve()
        if "v221_external_return_false_positive_audit" not in str(resolved):
            raise ValueError(f"Refusing to delete non-V221 output directory: {out_dir}")
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)


def _factory_choice(labels: dict[str, str]) -> str:
    for side, label in labels.items():
        if label == "factory":
            return side
    raise ValueError(f"No factory label in {labels}")


def _base_choice(labels: dict[str, str]) -> str:
    for side, label in labels.items():
        if label == "base":
            return side
    raise ValueError(f"No base label in {labels}")


def write_review_fixture(
    answer_key_path: Path,
    out_path: Path,
    *,
    reviewer_ids: tuple[str, str],
    bare_review_notes: bool = False,
    item_base_advantage: bool = False,
) -> Path:
    answer_key = load_json(answer_key_path)
    rows = []
    for reviewer_id in reviewer_ids:
        for item_index, item in enumerate(answer_key["items"]):
            base_advantage_item = item_base_advantage and item_index == 0
            rows.append({
                "reviewer_id": reviewer_id,
                "item_id": item["item_id"],
                "choice": _base_choice(item["labels"]) if base_advantage_item else _factory_choice(item["labels"]),
                "confidence": 4,
                "notes": "good" if bare_review_notes else (
                    f"Synthetic fixture rationale for {item['item_id']}: the selected side "
                    f"{'prefers base on this item to test item-level rejection' if base_advantage_item else 'better satisfies'} "
                    "the visible rubric questions; this is not real external evidence."
                ),
            })
    return write_jsonl(out_path, rows)


def write_reviewer_manifest(path: Path, *, reviewer_ids: tuple[str, str]) -> Path:
    return write_json(path, {
        "reviewers": [
            {
                "reviewer_id": reviewer_ids[0],
                "reviewer_type": "domain_expert",
                "domain_expertise": "Fixture reviewer for admission-gate false-positive audit.",
                "independent": True,
                "blind_to_answer_key": True,
                "conflict_of_interest": "none",
            },
            {
                "reviewer_id": reviewer_ids[1],
                "reviewer_type": "human",
                "domain_expertise": "Fixture reviewer for interaction-review gate audit.",
                "independent": True,
                "blind_to_answer_key": True,
                "conflict_of_interest": "none",
            },
        ]
    })


def write_real_user_fixture(inbox_dir: Path, *, n: int = 16) -> None:
    pack_dir = inbox_dir / "real_user_pack"
    source_dir = pack_dir / "source"
    source_dir.mkdir(parents=True, exist_ok=True)
    write_json(pack_dir / "user_domain_manifest.json", {
        "domain_id": "client_architecture_studio_2026q3",
        "material_status": "real_anonymized",
        "user_role": "licensed architect",
        "anonymization": {
            "attestation": True,
            "method": "Synthetic fixture for gate mechanics; no raw identifiers.",
            "removed_identifiers": ["names", "addresses", "client identifiers"],
        },
        "consent": {"permission_to_use_for_eval": True},
        "split_policy": "Heldout tasks are frozen and excluded from training examples.",
        "source_origin": "user_supplied",
    })
    (source_dir / "studio_guidelines_a.md").write_text(
        "Studio guideline alpha requires site assumptions, accessibility constraints, "
        "source citations, material risks, unresolved decision tracking for each deliverable, "
        "explicit separation of known client constraints from inferred design assumptions, "
        "schedule-sensitivity notes, a short owner-decision register before permit review, "
        "budget sensitivity, phasing assumptions, occupancy constraints, and fallback "
        "recommendation paths, evidence gaps, unresolved review questions, and handoff "
        "notes for the next stakeholder meeting.\n"
    )
    (source_dir / "studio_guidelines_b.md").write_text(
        "Studio guideline beta requires option tradeoffs, schedule sensitivity notes, "
        "code-risk caveats, artifact-specific recommendations for review packages, "
        "coordination dependencies for structural and mechanical review, accessibility "
        "implications, a cited rationale for the recommended design path, alternate "
        "material paths, reviewer assumptions, and owner decisions that could change "
        "the recommendation, plus risks that require follow-up before final delivery.\n"
    )
    write_jsonl(pack_dir / "training_examples.jsonl", [
        {
            "id": f"train_{idx}",
            "input": f"Training precedent {idx}: summarize a zoning envelope note for calibration.",
            "ideal_output": f"Calibrated response {idx}: cite guideline alpha and list unresolved assumptions.",
        }
        for idx in range(n)
    ])
    write_json(pack_dir / "heldout_tasks.json", {
        "tasks": [
            {
                "id": f"holdout_{idx}",
                "title": f"Permit Review Work Package {idx}",
                "prompt": (
                    f"Create a source-cited PDF memorandum for holdout project {idx} "
                    "covering site assumptions, accessibility constraints, material risks, "
                    "schedule tradeoffs, and unresolved owner decisions."
                ),
                "rubric": [
                    "Cites the provided studio guidelines.",
                    "Produces the requested PDF-oriented work sample.",
                ],
                "requested_artifacts": ["pdf"],
            }
            for idx in range(n)
        ]
    })

    proof_dir = inbox_dir / "proof_artifacts"
    run_dir = proof_dir / "fixture_run"
    run_dir.mkdir(parents=True, exist_ok=True)
    write_json(run_dir / "manifest_snapshot.json", {"pack": str(pack_dir)})
    write_json(proof_dir / "domain_proof_matrix.json", {
        "aggregate": {
            "n_runs": 1,
            "n_cases": n,
            "base_mean": 0.3,
            "user_selected_mean": 0.92,
            "user_selected_delta_vs_base": 0.62,
            "user_selected_wins_vs_base": n,
            "production_clean_runs": 1,
            "production_clean_cases": n,
        },
        "runs": [
            {
                "run_dir": str(run_dir),
                "domain": "client_architecture_studio_2026q3",
                "lane_means": {
                    "base": 0.3,
                    "source_grounded": 0.62,
                    "tools_only": 0.7,
                    "adapter_only": 0.44,
                    "adapter_tools": 0.76,
                    "full": 0.92,
                },
            }
        ],
    })
    write_json(proof_dir / "domain_proof_audit.json", {
        "status": "real_user_system_proof_verified",
        "passed": True,
        "fixture_notice": "Synthetic fixture for admission-gate false-positive audit; not real external evidence.",
    })


def populate_inbox(
    inbox_dir: Path,
    *,
    standard: bool,
    interaction: bool,
    real_user: bool,
    swap_review_bundles: bool = False,
    leak_answer_key: bool = False,
    shared_reviewers: bool = False,
    bare_review_notes: bool = False,
    item_base_advantage: bool = False,
) -> None:
    (inbox_dir / "review_results").mkdir(parents=True, exist_ok=True)
    (inbox_dir / "interaction_review_results").mkdir(parents=True, exist_ok=True)
    (inbox_dir / "real_user_pack").mkdir(parents=True, exist_ok=True)
    (inbox_dir / "proof_artifacts").mkdir(parents=True, exist_ok=True)
    standard_reviewers = ("standard_reviewer_a", "standard_reviewer_b")
    interaction_reviewers = standard_reviewers if shared_reviewers else (
        "interaction_reviewer_a",
        "interaction_reviewer_b",
    )
    if standard:
        write_reviewer_manifest(inbox_dir / "reviewer_manifest.json", reviewer_ids=standard_reviewers)
    if interaction:
        write_reviewer_manifest(
            inbox_dir / "interaction_reviewer_manifest.json",
            reviewer_ids=interaction_reviewers,
        )
    if standard:
        write_review_fixture(
            Path(DEFAULT_INTERACTION_ANSWER_KEY) if swap_review_bundles else Path(DEFAULT_ANSWER_KEY),
            inbox_dir / "review_results" / "reviewer_results.jsonl",
            reviewer_ids=standard_reviewers,
            bare_review_notes=bare_review_notes,
            item_base_advantage=item_base_advantage,
        )
    if interaction:
        write_review_fixture(
            Path(DEFAULT_ANSWER_KEY) if swap_review_bundles else Path(DEFAULT_INTERACTION_ANSWER_KEY),
            inbox_dir / "interaction_review_results" / "interaction_reviewer_results.jsonl",
            reviewer_ids=interaction_reviewers,
            bare_review_notes=bare_review_notes,
            item_base_advantage=item_base_advantage,
        )
    if real_user:
        write_real_user_fixture(inbox_dir)
    if leak_answer_key:
        write_json(inbox_dir / "answer_key.json", {"forbidden": "private answer key must not be returned"})


def _optional_path(value: Any) -> Path | None:
    if not value:
        return None
    path = Path(str(value))
    return path if path.exists() and path.is_file() else None


def _scenario_summary(payload: dict[str, Any]) -> dict[str, Any]:
    intake_path = _optional_path((payload.get("artifacts") or {}).get("intake"))
    intake = load_json(intake_path) if intake_path else {}
    external_status_path = _optional_path((intake.get("artifacts") or {}).get("external_validity_status"))
    external_status = load_json(external_status_path) if external_status_path else {}
    completion_path = _optional_path((payload.get("artifacts") or {}).get("completion"))
    completion = load_json(completion_path) if completion_path else {}
    return {
        "status": payload.get("status"),
        "passed": payload.get("passed"),
        "goal_complete": payload.get("goal_complete"),
        "external_evidence_supplied": payload.get("external_evidence_supplied"),
        "intake_status": intake.get("status"),
        "intake_goal_complete": intake.get("goal_complete"),
        "external_open_requirements": external_status.get("open_requirements", []),
        "completion_external_open_requirements": (completion.get("summary") or {}).get("external_open_requirements", []),
        "artifacts": {
            "pipeline": (payload.get("artifacts") or {}).get("pipeline"),
            "intake": str(intake_path) if intake_path else None,
            "external_validity_status": str(external_status_path) if external_status_path else None,
            "completion": str(completion_path) if completion_path else None,
        },
    }


def audit_false_positive_returns(*, out_dir: Path = Path(DEFAULT_OUT_DIR)) -> dict[str, Any]:
    _reset_out_dir(out_dir)
    completion_bootstrap = write_completion_bootstrap(out_dir / "completion_bootstrap_external_return_false_positive_audit.json")
    scenarios = {
        "no_evidence_waits": {"standard": False, "interaction": False, "real_user": False, "expect_goal": False},
        "standard_review_only_rejected": {"standard": True, "interaction": False, "real_user": False, "expect_goal": False},
        "interaction_review_only_rejected": {"standard": False, "interaction": True, "real_user": False, "expect_goal": False},
        "real_user_only_rejected": {"standard": False, "interaction": False, "real_user": True, "expect_goal": False},
        "standard_plus_real_without_interaction_rejected": {
            "standard": True,
            "interaction": False,
            "real_user": True,
            "expect_goal": False,
        },
        "standard_plus_interaction_without_real_user_rejected": {
            "standard": True,
            "interaction": True,
            "real_user": False,
            "expect_goal": False,
        },
        "all_three_fixture_admits_mechanically": {
            "standard": True,
            "interaction": True,
            "real_user": True,
            "expect_goal": True,
        },
        "swapped_review_bundles_rejected": {
            "standard": True,
            "interaction": True,
            "real_user": True,
            "swap_review_bundles": True,
            "expect_goal": False,
        },
        "answer_key_leak_rejected": {
            "standard": True,
            "interaction": True,
            "real_user": True,
            "leak_answer_key": True,
            "expect_goal": False,
        },
        "shared_reviewers_across_review_tracks_rejected": {
            "standard": True,
            "interaction": True,
            "real_user": True,
            "shared_reviewers": True,
            "expect_goal": False,
        },
        "bare_review_notes_rejected": {
            "standard": True,
            "interaction": True,
            "real_user": True,
            "bare_review_notes": True,
            "expect_goal": False,
        },
        "item_base_advantage_rejected": {
            "standard": True,
            "interaction": True,
            "real_user": True,
            "item_base_advantage": True,
            "expect_goal": False,
        },
    }
    results: dict[str, dict[str, Any]] = {}
    for name, config in scenarios.items():
        scenario_dir = out_dir / "scenarios" / name
        inbox_dir = scenario_dir / "inbox"
        run_dir = scenario_dir / "run"
        populate_inbox(
            inbox_dir,
            standard=config["standard"],
            interaction=config["interaction"],
            real_user=config["real_user"],
            swap_review_bundles=config.get("swap_review_bundles", False),
            leak_answer_key=config.get("leak_answer_key", False),
            shared_reviewers=config.get("shared_reviewers", False),
            bare_review_notes=config.get("bare_review_notes", False),
            item_base_advantage=config.get("item_base_advantage", False),
        )
        payload = run_return_pipeline(
            inbox_dir=inbox_dir,
            out_dir=run_dir,
            completion_external_return_false_positive_audit_path=completion_bootstrap,
        )
        results[name] = {
            "config": config,
            "summary": _scenario_summary(payload),
        }

    partial_names = [name for name, cfg in scenarios.items() if not cfg["expect_goal"]]
    all_three = results["all_three_fixture_admits_mechanically"]["summary"]
    partial_issues = [
        {
            "scenario": name,
            "summary": results[name]["summary"],
        }
        for name in partial_names
        if results[name]["summary"]["goal_complete"] is not False
        or results[name]["summary"]["status"] == "external_return_pipeline_goal_complete"
    ]
    all_three_open = all_three.get("external_open_requirements") or all_three.get("completion_external_open_requirements")
    checks = [
        check(
            "partial_returns_do_not_complete_goal",
            not partial_issues,
            {"partial_issues": partial_issues, "partial_scenarios": partial_names},
            "No subset of the three external gates may close the learning-factory goal.",
        ),
        check(
            "standard_review_plus_real_user_still_requires_interaction_review",
            "user_perspective_interaction_review"
            in results["standard_plus_real_without_interaction_rejected"]["summary"].get("external_open_requirements", []),
            results["standard_plus_real_without_interaction_rejected"]["summary"],
        ),
        check(
            "standard_and_interaction_reviews_still_require_real_user_proof",
            "real_or_anonymized_user_domain_material"
            in results["standard_plus_interaction_without_real_user_rejected"]["summary"].get("external_open_requirements", []),
            results["standard_plus_interaction_without_real_user_rejected"]["summary"],
        ),
        check(
            "all_three_fixture_is_positive_control_only",
            all_three["status"] == "external_return_pipeline_goal_complete"
            and all_three["goal_complete"] is True
            and not all_three_open,
            all_three,
            "This uses generated fixture evidence to prove gate mechanics only; it is not real external evidence for the project goal.",
        ),
        check(
            "swapped_review_bundles_do_not_admit",
            results["swapped_review_bundles_rejected"]["summary"]["goal_complete"] is False
            and results["swapped_review_bundles_rejected"]["summary"]["status"]
            != "external_return_pipeline_goal_complete",
            results["swapped_review_bundles_rejected"]["summary"],
            "Rows from one reviewer bundle must not be accepted under the other bundle's answer key.",
        ),
        check(
            "answer_key_leak_blocks_intake",
            results["answer_key_leak_rejected"]["summary"]["goal_complete"] is False
            and results["answer_key_leak_rejected"]["summary"]["status"] == "external_return_pipeline_failed",
            results["answer_key_leak_rejected"]["summary"],
            "Returned inboxes must fail closed if a private answer key is present.",
        ),
        check(
            "shared_reviewers_across_review_tracks_do_not_admit",
            results["shared_reviewers_across_review_tracks_rejected"]["summary"]["goal_complete"] is False
            and results["shared_reviewers_across_review_tracks_rejected"]["summary"]["status"]
            != "external_return_pipeline_goal_complete",
            results["shared_reviewers_across_review_tracks_rejected"]["summary"],
            "The standard review gate and supplemental user-loop review gate must be independently reviewed.",
        ),
        check(
            "bare_review_notes_do_not_admit",
            results["bare_review_notes_rejected"]["summary"]["goal_complete"] is False
            and results["bare_review_notes_rejected"]["summary"]["status"]
            != "external_return_pipeline_goal_complete",
            results["bare_review_notes_rejected"]["summary"],
            "Reviewer choices must include substantive per-item rationale notes before either review gate can be admitted.",
        ),
        check(
            "item_base_advantage_does_not_admit",
            results["item_base_advantage_rejected"]["summary"]["goal_complete"] is False
            and results["item_base_advantage_rejected"]["summary"]["status"]
            != "external_return_pipeline_goal_complete",
            results["item_base_advantage_rejected"]["summary"],
            "A global review win must not hide any held-out item where reviewers prefer the base response.",
        ),
        check(
            "fixture_inboxes_keep_answer_keys_private",
            not [
                path
                for path in (out_dir / "scenarios").rglob("answer_key.json")
                if "answer_key_leak_rejected" not in str(path)
            ],
            {
                "unexpected_leaked_answer_keys": [
                    str(path)
                    for path in (out_dir / "scenarios").rglob("answer_key.json")
                    if "answer_key_leak_rejected" not in str(path)
                ],
                "intentional_leak_scenario": "answer_key_leak_rejected",
            },
        ),
        check(
            "scenario_completion_uses_bootstrap_false_positive_artifact",
            completion_bootstrap.exists()
            and all(
                _optional_path(row["summary"]["artifacts"].get("completion")) is not None
                for row in results.values()
            ),
            {
                "completion_bootstrap": str(completion_bootstrap),
                "bootstrap_notice": "Scenario-level completion audits use this bootstrap to avoid recursive dependence on the V221 output being generated.",
            },
            "The final V221 audit remains fixture-only and must not be counted as real external evidence.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    payload = {
        "status": "external_return_false_positive_audit_passed" if passed else "external_return_false_positive_audit_failed",
        "passed": passed,
        "goal_complete": False,
        "fixture_only": True,
        "scenarios": results,
        "checks": checks,
        "next_action": (
            "Use V220 with real returned reviewer rows and real/anonymized same-pack proof artifacts. "
            "Do not count this fixture audit as external evidence."
        ),
        "forbidden_claims": [
            "The V221 positive-control fixture is real external evidence.",
            "Any two of the three V220 external gates are enough to close the goal.",
            "Standard artifact review externally validates the user-loop interaction behavior.",
            "Reviewer rows from one bundle can be reused under another bundle's answer key.",
            "The same reviewer IDs can satisfy both external review gates.",
            "Bare review choices without substantive rationale notes can satisfy external review.",
            "A global external-review win can hide item-level human preference for the base response.",
            "Returned inboxes may include private answer keys.",
            "The V221 scenario completion bootstrap is real external evidence.",
        ],
    }
    write_json(out_dir / "external_return_false_positive_audit.json", payload)
    write_markdown(payload, out_dir / "external_return_false_positive_audit.md")
    return payload


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# External Return False-Positive Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Fixture only: `{payload['fixture_only']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Scenarios",
        "",
        "| scenario | status | goal complete | open requirements |",
        "|---|---|---:|---|",
    ]
    for name, row in payload["scenarios"].items():
        summary = row["summary"]
        open_reqs = summary.get("external_open_requirements") or summary.get("completion_external_open_requirements") or []
        lines.append(
            f"| `{name}` | `{summary.get('status')}` | `{summary.get('goal_complete')}` | `{', '.join(open_reqs)}` |"
        )
    lines.extend(["", "## Checks", "", "| check | passed | evidence | caveat |", "|---|---|---|---|"])
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["forbidden_claims"]:
        lines.append(f"- {claim}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = ap.parse_args()
    payload = audit_false_positive_returns(out_dir=Path(args.out_dir))
    print(json.dumps({
        "status": payload["status"],
        "passed": payload["passed"],
        "goal_complete": payload["goal_complete"],
    }, indent=2))


if __name__ == "__main__":
    main()
