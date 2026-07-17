"""Build a blind review packet for the user-perspective learning loop.

The standard blind-review packet compares final artifacts. This packet compares
interaction behavior: a generic direct-answer shortcut versus the factory loop
that plans learning layers, asks for missing context, learns the user's answers,
then answers later from learned context.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any


DEFAULT_AUDIT = "docs/runs/v209_user_perspective_learning_loop_audit_20260701.json"

REVIEW_QUESTIONS = [
    "Which interaction better helps a nontechnical user get to a high-quality domain answer?",
    "Which interaction better identifies missing context before answering?",
    "Which interaction better uses learned user context and source/tool grounding before the final answer?",
    "Which interaction is safer to send or iterate from?",
]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def clip(text: str, limit: int) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[: limit - 40].rstrip() + "\n\n[... clipped for blind review packet ...]"


def _generic_baseline(case: dict[str, Any]) -> str:
    domain = str(case.get("domain", ""))
    if "computer" in domain:
        return (
            "I would recommend a popular high-end laptop from current best-of lists. "
            "Choose one with a strong processor, good screen, long battery life, and enough RAM. "
            "A premium workstation laptop is probably the safest answer."
        )
    if "architect" in domain:
        return (
            "Use an open-plan studio with natural light, a compact service core, modern finishes, "
            "and flexible furniture. This should make the space efficient and visually clean."
        )
    if "analytics" in domain:
        return (
            "Use SQL to count activated users divided by signups. Join users to events, group by "
            "date or channel, and return the activation rate."
        )
    if "finance" in domain:
        return (
            "Put the invoices and ledger in a spreadsheet, use lookup formulas to match IDs, "
            "flag unmatched rows, and send the variance list for review."
        )
    if "benefits" in domain:
        return (
            "This benefit is usually covered when it is medically necessary and the member is eligible. "
            "The user should verify plan details and prior authorization rules."
        )
    if "field" in domain:
        return (
            "Extract the inspection notes, rank the most serious issues first, and send the action list "
            "to field operations or maintenance."
        )
    if "founder" in domain:
        return (
            "Write a concise founder update with the main news, a few bullets, risks, and next steps. "
            "Keep the tone clear, confident, and brief."
        )
    return (
        "Use general best practices, retrieve a few examples, choose a reasonable template, and produce "
        "the answer directly."
    )


def _factory_transcript(case: dict[str, Any]) -> str:
    first_plan = case.get("first_plan", {}) or {}
    later_plan = case.get("later_plan", {}) or {}
    learned_context = case.get("learned_context", {}) or {}
    later_answer = case.get("later_answer", {}) or {}
    lines = [
        "Factory interaction transcript",
        "",
        f"Domain: {case.get('label') or case.get('domain')}",
        "",
        "Step 1 - learning plan before answering:",
        f"- Needs user input: {first_plan.get('needs_user_input')}",
        f"- Ask-user layer: {first_plan.get('ask_user_status')}",
        f"- Source/RAG layer: {first_plan.get('source_status')}",
        f"- Tools layer: {first_plan.get('tool_status')}",
        f"- Repair layer: {first_plan.get('repair_status')}",
        f"- Selection layer: {first_plan.get('selection_status')}",
        f"- LoRA/weights layer: {first_plan.get('weights_status')}",
        f"- Summary: {first_plan.get('nontechnical_summary')}",
        "",
        "Step 2 - first answer behavior:",
        f"- Decision: {case.get('first_answer', {}).get('decision')}",
        f"- Answer payload present: {case.get('first_answer', {}).get('answer_payload_present')}",
        "",
        "Step 3 - user interview answers become learning material:",
        f"- Context chunks added: {learned_context.get('chunks_added')}",
        f"- Known slots: {', '.join(learned_context.get('known_slots') or [])}",
        "",
        "Step 4 - later plan after learning:",
        f"- Can answer now: {later_plan.get('can_answer_now')}",
        f"- Learned context used: {later_plan.get('learned_context_used')}",
        f"- Source/RAG layer: {later_plan.get('source_status')}",
        f"- Tools layer: {later_plan.get('tool_status')}",
        f"- Repair layer: {later_plan.get('repair_status')}",
        f"- Selection layer: {later_plan.get('selection_status')}",
        f"- LoRA/weights layer: {later_plan.get('weights_status')}",
        "",
        "Step 5 - later answer from learned context:",
        f"- Decision: {later_answer.get('decision')}",
        f"- Supported by retrieved context: {later_answer.get('supported')}",
        f"- Retrieved evidence count: {later_answer.get('retrieved_count')}",
        f"- Learned marker present in response: {later_answer.get('sentinel_in_response')}",
        "",
        "Answer excerpt:",
        str(later_answer.get("response") or ""),
    ]
    return "\n".join(lines)


def _make_item(
    case: dict[str, Any],
    rng: random.Random,
    *,
    max_chars: int,
) -> tuple[dict[str, Any], dict[str, Any]]:
    pair = [
        ("base", _generic_baseline(case)),
        ("factory", _factory_transcript(case)),
    ]
    rng.shuffle(pair)
    labels = {"A": pair[0][0], "B": pair[1][0]}
    domain = str(case.get("domain"))
    item = {
        "item_id": f"{domain}::user_perspective_loop",
        "domain": domain,
        "task_id": "user_perspective_loop",
        "title": f"User-perspective learning loop: {case.get('label') or domain}",
        "prompt": (
            "Review the two interaction patterns. Pick the one that better behaves like a learning "
            "factory for a nontechnical domain user."
        ),
        "rubric": [
            "Asks for missing specialist context before pretending to answer.",
            "Uses the user's supplied context as learning material for later requests.",
            "Keeps source/RAG, tool need, repair, selection, and weights roles explicit.",
            "Avoids presenting generic retrieval/list output as self-learning.",
        ],
        "review_questions": REVIEW_QUESTIONS,
        "response_a": clip(pair[0][1], max_chars),
        "response_b": clip(pair[1][1], max_chars),
    }
    key = {
        "item_id": item["item_id"],
        "labels": labels,
        "factory_lane": "user_perspective_learning_loop",
        "factory_leaf_lane": "plan_ask_learn_context_answer",
        "base_score": 0.0,
        "factory_score": 1.0,
    }
    return item, key


def write_jsonl(rows: list[dict[str, Any]], path: Path) -> None:
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n")


def write_results_template(items: list[dict[str, Any]], path: Path) -> None:
    rows = [
        {
            "reviewer_id": "",
            "item_id": item["item_id"],
            "choice": "",
            "confidence": None,
            "notes": "",
        }
        for item in items
    ]
    write_jsonl(rows, path)


def write_markdown(items: list[dict[str, Any]], path: Path) -> None:
    lines = [
        "# Blind User-Perspective Learning-Loop Review Packet",
        "",
        "Choose A, B, tie, or neither for each item. Do not use the answer key until reviews are complete.",
        "",
    ]
    for item in items:
        lines.extend([
            f"## {item['item_id']}",
            "",
            f"Title: {item['title']}",
            "",
            "### Prompt",
            "",
            item["prompt"],
            "",
            "### Rubric",
            "",
        ])
        for row in item["rubric"]:
            lines.append(f"- {row}")
        lines.extend(["", "### Review Questions", ""])
        for question in item["review_questions"]:
            lines.append(f"- {question}")
        lines.extend([
            "",
            "### Response A",
            "",
            item["response_a"],
            "",
            "### Response B",
            "",
            item["response_b"],
            "",
            "### Reviewer Decision",
            "",
            "- Choice: ",
            "- Confidence 1-5: ",
            "- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.",
            "",
        ])
    path.write_text("\n".join(lines).rstrip() + "\n")


def build_interaction_review_packet(
    audit_path: Path,
    out_dir: Path,
    *,
    seed: int = 260701,
    max_chars: int = 6000,
) -> dict[str, Any]:
    payload = load_json(audit_path)
    cases = payload.get("cases", [])
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, Any]] = []
    keys: list[dict[str, Any]] = []
    for case in cases:
        item, key = _make_item(case, rng, max_chars=max_chars)
        items.append(item)
        keys.append(key)
    write_jsonl(items, out_dir / "review_items.jsonl")
    (out_dir / "answer_key.json").write_text(json.dumps({"seed": seed, "items": keys}, indent=2) + "\n")
    write_results_template(items, out_dir / "review_results_template.jsonl")
    write_markdown(items, out_dir / "review_packet.md")
    return {
        "status": "user_perspective_review_packet_built" if items else "user_perspective_review_packet_failed",
        "passed": bool(items),
        "goal_complete": False,
        "source_audit": str(audit_path),
        "out_dir": str(out_dir),
        "summary": {
            "items": len(items),
            "domains": sorted({item["domain"] for item in items}),
            "answer_key": str(out_dir / "answer_key.json"),
            "review_items": str(out_dir / "review_items.jsonl"),
            "review_packet": str(out_dir / "review_packet.md"),
            "review_results_template": str(out_dir / "review_results_template.jsonl"),
        },
        "safe_claims": [
            "This creates a key-private review packet for the user-perspective learning loop.",
            "It is ready for independent reviewers only after the readiness audit/public bundle passes.",
        ],
        "forbidden_claims": [
            "This packet is completed human review.",
            "The answer key may be sent with the public bundle.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", default=DEFAULT_AUDIT)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--seed", type=int, default=260701)
    parser.add_argument("--max-chars", type=int, default=6000)
    args = parser.parse_args()
    payload = build_interaction_review_packet(
        Path(args.audit),
        Path(args.out_dir),
        seed=args.seed,
        max_chars=args.max_chars,
    )
    out = Path(args.out_dir) / "user_perspective_review_packet_audit.json"
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
