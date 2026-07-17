"""Score completed blinded A/B review results against a sealed answer key."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def normalize_choice(choice: Any) -> str:
    value = str(choice or "").strip().lower()
    if value in {"a", "response a"}:
        return "A"
    if value in {"b", "response b"}:
        return "B"
    if value in {"tie", "draw"}:
        return "tie"
    if value in {"neither", "none"}:
        return "neither"
    return "missing"


def score_reviews(answer_key: dict[str, Any], review_rows: list[dict[str, Any]]) -> dict[str, Any]:
    key_by_item = {item["item_id"]: item for item in answer_key["items"]}
    rows_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    extra_item_ids: list[str] = []
    for row in review_rows:
        item_id = row.get("item_id", "")
        if item_id not in key_by_item:
            extra_item_ids.append(item_id)
            continue
        rows_by_item[item_id].append(row)

    counts: Counter[str] = Counter()
    by_domain: dict[str, Counter[str]] = defaultdict(Counter)
    scored_rows: list[dict[str, Any]] = []
    confidences: list[float] = []
    for item_id, rows in sorted(rows_by_item.items()):
        key = key_by_item[item_id]
        domain = item_id.split("::", 1)[0]
        for row in rows:
            choice = normalize_choice(row.get("choice"))
            if choice in {"A", "B"}:
                winner = key["labels"][choice]
            else:
                winner = choice
            counts[winner] += 1
            by_domain[domain][winner] += 1
            confidence = row.get("confidence")
            if isinstance(confidence, (int, float)):
                confidences.append(float(confidence))
            scored_rows.append({
                "item_id": item_id,
                "reviewer_id": row.get("reviewer_id", ""),
                "choice": choice,
                "winner": winner,
                "confidence": confidence,
            })

    completed_item_ids = set(rows_by_item)
    missing_item_ids = sorted(set(key_by_item) - completed_item_ids)
    decisive = counts["factory"] + counts["base"]
    return {
        "n_expected_items": len(key_by_item),
        "n_completed_items": len(completed_item_ids),
        "n_review_rows": len(scored_rows),
        "missing_item_ids": missing_item_ids,
        "extra_item_ids": sorted(extra_item_ids),
        "counts": {
            "factory": counts["factory"],
            "base": counts["base"],
            "tie": counts["tie"],
            "neither": counts["neither"],
            "missing": counts["missing"],
        },
        "factory_win_rate_decisive": (counts["factory"] / decisive) if decisive else None,
        "factory_win_rate_all_rows": (counts["factory"] / len(scored_rows)) if scored_rows else None,
        "mean_confidence": mean(confidences) if confidences else None,
        "by_domain": {domain: dict(counter) for domain, counter in sorted(by_domain.items())},
        "scored_rows": scored_rows,
    }


def write_markdown(summary: dict[str, Any], path: Path) -> None:
    lines = [
        "# Blind Review Score",
        "",
        f"Expected items: {summary['n_expected_items']}",
        f"Completed items: {summary['n_completed_items']}",
        f"Review rows: {summary['n_review_rows']}",
        "",
        "## Outcomes",
        "",
    ]
    for key, value in summary["counts"].items():
        lines.append(f"- {key}: {value}")
    lines.extend([
        "",
        f"Factory decisive win rate: {summary['factory_win_rate_decisive']}",
        f"Factory all-row win rate: {summary['factory_win_rate_all_rows']}",
        f"Mean confidence: {summary['mean_confidence']}",
        "",
        "## By Domain",
        "",
    ])
    for domain, counts in summary["by_domain"].items():
        lines.append(f"- {domain}: {counts}")
    if summary["missing_item_ids"]:
        lines.extend(["", "## Missing Items", ""])
        lines.extend(f"- {item_id}" for item_id in summary["missing_item_ids"])
    if summary["extra_item_ids"]:
        lines.extend(["", "## Extra Items", ""])
        lines.extend(f"- {item_id}" for item_id in summary["extra_item_ids"])
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer-key", required=True)
    ap.add_argument("--review-results", required=True)
    ap.add_argument("--out-json")
    ap.add_argument("--out-md")
    args = ap.parse_args()

    summary = score_reviews(
        json.loads(Path(args.answer_key).read_text()),
        load_jsonl(Path(args.review_results)),
    )
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(summary, indent=2) + "\n")
    if args.out_md:
        write_markdown(summary, Path(args.out_md))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
