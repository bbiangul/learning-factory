"""Audit diversity of GDP-style held-out work samples in the proof matrix."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from scripts.domain_learning_matrix_breadth_audit import family, source_modalities
    from scripts.domain_learning_split_contamination_audit import token_jaccard
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_matrix_breadth_audit import family, source_modalities  # type: ignore
    from domain_learning_split_contamination_audit import token_jaccard  # type: ignore


DEFAULT_MATRIX = "docs/runs/v69_domain_learning_proof_matrix_20260630.json"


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


def is_tool_contract_domain(domain: str) -> bool:
    return domain.startswith("tool_call_lora_probe_")


def norm(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text).lower()).strip()


def digest(text: str) -> str:
    return hashlib.sha256(norm(text).encode("utf-8")).hexdigest()[:16]


def seq_ratio(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return round(SequenceMatcher(None, norm(a), norm(b)).ratio(), 3)


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9_'-]+", text or "")


def artifact_signature(task: dict[str, Any]) -> str:
    artifacts = sorted(str(item) for item in task.get("requested_artifacts", []) if str(item).strip())
    return "+".join(artifacts) if artifacts else "none"


def task_text(task: dict[str, Any]) -> str:
    return "\n".join(
        part
        for part in [
            str(task.get("title", "")),
            str(task.get("prompt", "")),
            "\n".join(str(item) for item in task.get("rubric", [])),
        ]
        if part.strip()
    )


def case_card(run: dict[str, Any], rec: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
    prompt = str(task.get("prompt", ""))
    rubric = [str(item) for item in task.get("rubric", [])]
    return {
        "domain": run["domain"],
        "family": family(run["domain"]),
        "run_dir": run["run_dir"],
        "task_id": task.get("id") or rec.get("task_id"),
        "title": task.get("title"),
        "prompt": prompt,
        "rubric": rubric,
        "prompt_words": len(words(prompt)),
        "rubric_items": len(rubric),
        "artifact_signature": artifact_signature(task),
        "prompt_hash": digest(prompt),
        "rubric_hash": digest("\n".join(rubric)),
        "case_text": task_text(task),
    }


def duplicate_groups(cases: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for case in cases:
        grouped.setdefault(str(case.get(key)), []).append(case)
    return [
        {
            key: value,
            "cases": [
                {"domain": case["domain"], "task_id": case["task_id"]}
                for case in members
            ],
        }
        for value, members in sorted(grouped.items())
        if value and len(members) > 1
    ]


def similarity_pairs(
    cases: list[dict[str, Any]],
    *,
    same_family_prompt_jaccard_threshold: float,
    same_family_prompt_sequence_threshold: float,
    cross_family_prompt_jaccard_threshold: float,
    cross_family_prompt_sequence_threshold: float,
    same_family_rubric_jaccard_threshold: float,
    same_family_rubric_sequence_threshold: float,
    cross_family_rubric_jaccard_threshold: float,
    cross_family_rubric_sequence_threshold: float,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    high_similarity: list[dict[str, Any]] = []
    stats = {
        "same_family_pairs": 0,
        "cross_family_pairs": 0,
        "max_same_family_prompt_jaccard": 0.0,
        "max_same_family_prompt_sequence": 0.0,
        "max_cross_family_prompt_jaccard": 0.0,
        "max_cross_family_prompt_sequence": 0.0,
        "max_same_family_rubric_jaccard": 0.0,
        "max_same_family_rubric_sequence": 0.0,
        "max_cross_family_rubric_jaccard": 0.0,
        "max_cross_family_rubric_sequence": 0.0,
    }

    for left, right in combinations(cases, 2):
        same_family = left["family"] == right["family"]
        bucket = "same_family" if same_family else "cross_family"
        stats[f"{bucket}_pairs"] += 1

        prompt_jaccard = token_jaccard(left["prompt"], right["prompt"])
        prompt_sequence = seq_ratio(left["prompt"], right["prompt"])
        rubric_left = "\n".join(left["rubric"])
        rubric_right = "\n".join(right["rubric"])
        rubric_jaccard = token_jaccard(rubric_left, rubric_right)
        rubric_sequence = seq_ratio(rubric_left, rubric_right)

        stats[f"max_{bucket}_prompt_jaccard"] = max(stats[f"max_{bucket}_prompt_jaccard"], prompt_jaccard)
        stats[f"max_{bucket}_prompt_sequence"] = max(stats[f"max_{bucket}_prompt_sequence"], prompt_sequence)
        stats[f"max_{bucket}_rubric_jaccard"] = max(stats[f"max_{bucket}_rubric_jaccard"], rubric_jaccard)
        stats[f"max_{bucket}_rubric_sequence"] = max(stats[f"max_{bucket}_rubric_sequence"], rubric_sequence)

        if same_family:
            prompt_too_close = (
                prompt_jaccard >= same_family_prompt_jaccard_threshold
                or prompt_sequence >= same_family_prompt_sequence_threshold
            )
            rubric_too_close = (
                rubric_jaccard >= same_family_rubric_jaccard_threshold
                or rubric_sequence >= same_family_rubric_sequence_threshold
            )
        else:
            prompt_too_close = (
                prompt_jaccard >= cross_family_prompt_jaccard_threshold
                or prompt_sequence >= cross_family_prompt_sequence_threshold
            )
            rubric_too_close = (
                rubric_jaccard >= cross_family_rubric_jaccard_threshold
                or rubric_sequence >= cross_family_rubric_sequence_threshold
            )

        if prompt_too_close or rubric_too_close:
            high_similarity.append({
                "left": {"domain": left["domain"], "task_id": left["task_id"]},
                "right": {"domain": right["domain"], "task_id": right["task_id"]},
                "same_family": same_family,
                "prompt_jaccard": prompt_jaccard,
                "prompt_sequence": prompt_sequence,
                "rubric_jaccard": rubric_jaccard,
                "rubric_sequence": rubric_sequence,
                "reason": {
                    "prompt_too_close": prompt_too_close,
                    "rubric_too_close": rubric_too_close,
                },
            })

    return high_similarity, {key: round(value, 3) if isinstance(value, float) else value for key, value in stats.items()}


def audit_gdp_style_diversity(
    matrix: dict[str, Any],
    *,
    min_non_tool_cases: int = 24,
    min_families: int = 6,
    min_cases_per_family: int = 4,
    min_artifact_signatures: int = 3,
    same_family_prompt_jaccard_threshold: float = 0.65,
    same_family_prompt_sequence_threshold: float = 0.75,
    cross_family_prompt_jaccard_threshold: float = 0.40,
    cross_family_prompt_sequence_threshold: float = 0.45,
    same_family_rubric_jaccard_threshold: float = 0.70,
    same_family_rubric_sequence_threshold: float = 0.85,
    cross_family_rubric_jaccard_threshold: float = 0.40,
    cross_family_rubric_sequence_threshold: float = 0.50,
) -> dict[str, Any]:
    cases: list[dict[str, Any]] = []
    run_cards = []
    skipped_tool_runs = []
    for run in matrix.get("runs", []):
        domain = run.get("domain", "")
        run_dir = Path(run["run_dir"])
        records = load_jsonl(run_dir / "records.jsonl")
        if is_tool_contract_domain(domain):
            skipped_tool_runs.append({"domain": domain, "cases": len(records), "run_dir": str(run_dir)})
            continue
        manifest = load_json(run_dir / "manifest_snapshot.json")
        pack_dir = Path(manifest["pack"])
        tasks_payload = load_json(pack_dir / "heldout_tasks.json")
        task_by_id = {task["id"]: task for task in tasks_payload.get("tasks", [])}
        run_cases = [
            case_card(run, rec, task_by_id.get(rec.get("task_id"), {"id": rec.get("task_id")}))
            for rec in records
        ]
        cases.extend(run_cases)
        run_cards.append({
            "domain": domain,
            "family": family(domain),
            "run_dir": str(run_dir),
            "pack": str(pack_dir),
            "cases": len(run_cases),
            "source_modalities": sorted(source_modalities(run_dir, domain)),
            "artifact_signatures": sorted({case["artifact_signature"] for case in run_cases}),
            "prompt_word_range": [
                min((case["prompt_words"] for case in run_cases), default=0),
                max((case["prompt_words"] for case in run_cases), default=0),
            ],
            "rubric_item_range": [
                min((case["rubric_items"] for case in run_cases), default=0),
                max((case["rubric_items"] for case in run_cases), default=0),
            ],
        })

    high_similarity, similarity_stats = similarity_pairs(
        cases,
        same_family_prompt_jaccard_threshold=same_family_prompt_jaccard_threshold,
        same_family_prompt_sequence_threshold=same_family_prompt_sequence_threshold,
        cross_family_prompt_jaccard_threshold=cross_family_prompt_jaccard_threshold,
        cross_family_prompt_sequence_threshold=cross_family_prompt_sequence_threshold,
        same_family_rubric_jaccard_threshold=same_family_rubric_jaccard_threshold,
        same_family_rubric_sequence_threshold=same_family_rubric_sequence_threshold,
        cross_family_rubric_jaccard_threshold=cross_family_rubric_jaccard_threshold,
        cross_family_rubric_sequence_threshold=cross_family_rubric_sequence_threshold,
    )
    family_counts = Counter(case["family"] for case in cases)
    artifact_signatures = sorted({case["artifact_signature"] for case in cases})
    duplicate_task_ids = duplicate_groups(cases, "task_id")
    duplicate_titles = duplicate_groups(cases, "title")
    duplicate_prompts = duplicate_groups(cases, "prompt_hash")
    duplicate_rubrics = duplicate_groups(cases, "rubric_hash")
    matrix_agg = matrix.get("aggregate", {})
    summary = {
        "matrix_runs": matrix_agg.get("n_runs"),
        "matrix_cases": matrix_agg.get("n_cases"),
        "non_tool_runs": len(run_cards),
        "non_tool_cases": len(cases),
        "tool_contract_runs_skipped": len(skipped_tool_runs),
        "tool_contract_cases_skipped": sum(run["cases"] for run in skipped_tool_runs),
        "families": sorted(family_counts),
        "family_counts": dict(sorted(family_counts.items())),
        "artifact_signatures": artifact_signatures,
        "source_modalities": sorted({item for run in run_cards for item in run["source_modalities"]}),
        "prompt_word_min": min((case["prompt_words"] for case in cases), default=0),
        "prompt_word_max": max((case["prompt_words"] for case in cases), default=0),
        "rubric_item_min": min((case["rubric_items"] for case in cases), default=0),
        "rubric_item_max": max((case["rubric_items"] for case in cases), default=0),
        "duplicate_task_id_groups": len(duplicate_task_ids),
        "duplicate_title_groups": len(duplicate_titles),
        "duplicate_prompt_groups": len(duplicate_prompts),
        "duplicate_rubric_groups": len(duplicate_rubrics),
        "high_similarity_pairs": len(high_similarity),
        **similarity_stats,
    }
    thresholds = {
        "same_family_prompt_jaccard": same_family_prompt_jaccard_threshold,
        "same_family_prompt_sequence": same_family_prompt_sequence_threshold,
        "cross_family_prompt_jaccard": cross_family_prompt_jaccard_threshold,
        "cross_family_prompt_sequence": cross_family_prompt_sequence_threshold,
        "same_family_rubric_jaccard": same_family_rubric_jaccard_threshold,
        "same_family_rubric_sequence": same_family_rubric_sequence_threshold,
        "cross_family_rubric_jaccard": cross_family_rubric_jaccard_threshold,
        "cross_family_rubric_sequence": cross_family_rubric_sequence_threshold,
    }
    checks = [
        check(
            "diversity_audit_matches_matrix",
            summary["non_tool_cases"] + summary["tool_contract_cases_skipped"] == matrix_agg.get("n_cases")
            and summary["non_tool_runs"] + summary["tool_contract_runs_skipped"] == matrix_agg.get("n_runs"),
            summary,
        ),
        check(
            "gdp_style_family_spread",
            summary["non_tool_cases"] >= min_non_tool_cases
            and len(family_counts) >= min_families
            and all(count >= min_cases_per_family for count in family_counts.values()),
            {
                "non_tool_cases": summary["non_tool_cases"],
                "families": summary["families"],
                "family_counts": summary["family_counts"],
                "min_non_tool_cases": min_non_tool_cases,
                "min_families": min_families,
                "min_cases_per_family": min_cases_per_family,
            },
        ),
        check(
            "case_identifiers_prompts_and_rubrics_are_unique",
            not duplicate_task_ids and not duplicate_titles and not duplicate_prompts and not duplicate_rubrics,
            {
                "duplicate_task_ids": duplicate_task_ids[:10],
                "duplicate_titles": duplicate_titles[:10],
                "duplicate_prompts": duplicate_prompts[:10],
                "duplicate_rubrics": duplicate_rubrics[:10],
            },
        ),
        check(
            "pairwise_similarity_not_template_clone_like",
            not high_similarity,
            {
                "high_similarity_pairs": high_similarity[:10],
                "similarity_stats": similarity_stats,
                "thresholds": thresholds,
            },
            "Lexical similarity is not a complete semantic diversity proof, but it catches cloned prompt/rubric templates.",
        ),
        check(
            "artifact_signatures_are_mixed",
            len(artifact_signatures) >= min_artifact_signatures,
            {
                "artifact_signatures": artifact_signatures,
                "min_artifact_signatures": min_artifact_signatures,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "gdp_style_diversity_verified" if passed else "gdp_style_diversity_failed",
        "passed": passed,
        "goal_complete": False,
        "criteria": {
            "min_non_tool_cases": min_non_tool_cases,
            "min_families": min_families,
            "min_cases_per_family": min_cases_per_family,
            "min_artifact_signatures": min_artifact_signatures,
            "similarity_thresholds": thresholds,
        },
        "summary": summary,
        "checks": checks,
        "runs": run_cards,
        "cases": [
            {
                key: case[key]
                for key in (
                    "domain",
                    "family",
                    "task_id",
                    "title",
                    "prompt_words",
                    "rubric_items",
                    "artifact_signature",
                )
            }
            for case in cases
        ],
        "skipped_tool_contract_runs": skipped_tool_runs,
        "high_similarity_pairs": high_similarity,
        "caveat": (
            "This checks lexical and structural diversity of local/synthetic GDP-style held-out cases. "
            "It reduces template-overfit risk but does not replace real/anonymized user material or blind human/domain review."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# GDP-Style Diversity Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Summary",
        "",
        f"- Non-tool cases: `{summary['non_tool_cases']}`",
        f"- Families: `{', '.join(summary['families'])}`",
        f"- Family counts: `{json.dumps(summary['family_counts'], sort_keys=True)}`",
        f"- Artifact signatures: `{', '.join(summary['artifact_signatures'])}`",
        f"- Duplicate prompt groups: `{summary['duplicate_prompt_groups']}`",
        f"- Duplicate rubric groups: `{summary['duplicate_rubric_groups']}`",
        f"- High-similarity pairs: `{summary['high_similarity_pairs']}`",
        f"- Max same-family prompt Jaccard: `{summary['max_same_family_prompt_jaccard']}`",
        f"- Max cross-family prompt Jaccard: `{summary['max_cross_family_prompt_jaccard']}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 320:
            evidence = evidence[:317] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    path.write_text("\n".join(lines).rstrip() + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default=DEFAULT_MATRIX)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-non-tool-cases", type=int, default=24)
    ap.add_argument("--min-families", type=int, default=6)
    ap.add_argument("--min-cases-per-family", type=int, default=4)
    ap.add_argument("--min-artifact-signatures", type=int, default=3)
    ap.add_argument("--same-family-prompt-jaccard-threshold", type=float, default=0.65)
    ap.add_argument("--same-family-prompt-sequence-threshold", type=float, default=0.75)
    ap.add_argument("--cross-family-prompt-jaccard-threshold", type=float, default=0.40)
    ap.add_argument("--cross-family-prompt-sequence-threshold", type=float, default=0.45)
    ap.add_argument("--same-family-rubric-jaccard-threshold", type=float, default=0.70)
    ap.add_argument("--same-family-rubric-sequence-threshold", type=float, default=0.85)
    ap.add_argument("--cross-family-rubric-jaccard-threshold", type=float, default=0.40)
    ap.add_argument("--cross-family-rubric-sequence-threshold", type=float, default=0.50)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    payload = audit_gdp_style_diversity(
        load_json(Path(args.matrix)),
        min_non_tool_cases=args.min_non_tool_cases,
        min_families=args.min_families,
        min_cases_per_family=args.min_cases_per_family,
        min_artifact_signatures=args.min_artifact_signatures,
        same_family_prompt_jaccard_threshold=args.same_family_prompt_jaccard_threshold,
        same_family_prompt_sequence_threshold=args.same_family_prompt_sequence_threshold,
        cross_family_prompt_jaccard_threshold=args.cross_family_prompt_jaccard_threshold,
        cross_family_prompt_sequence_threshold=args.cross_family_prompt_sequence_threshold,
        same_family_rubric_jaccard_threshold=args.same_family_rubric_jaccard_threshold,
        same_family_rubric_sequence_threshold=args.same_family_rubric_sequence_threshold,
        cross_family_rubric_jaccard_threshold=args.cross_family_rubric_jaccard_threshold,
        cross_family_rubric_sequence_threshold=args.cross_family_rubric_sequence_threshold,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "summary": payload["summary"]}, indent=2))


if __name__ == "__main__":
    main()
