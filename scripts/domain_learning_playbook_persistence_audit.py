"""Audit that induced playbooks persist and reactivate after engine restart."""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

try:
    from scripts.domain_learning_playbook_activation_audit import _sufficient_task
    from scripts.domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    from domain_learning_playbook_activation_audit import _sufficient_task  # type: ignore
    from domain_learning_playbook_induction_audit import DOMAIN_SPECS, load_jsonl  # type: ignore


DEFAULT_OUT = "docs/runs/v178_playbook_persistence_audit_20260630.json"


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _settings(tmp_dir: Path) -> Settings:
    return Settings(
        db_path=str(tmp_dir / "persistence.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_dir / "adapters")),
    )


def _persisted_count(engine: Engine) -> int:
    row = engine.db.conn.execute(
        "SELECT COUNT(*) c FROM knowledge_gap_playbook WHERE status='active'"
    ).fetchone()
    return int(row["c"])


def audit_playbook_persistence(specs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    specs = specs or DOMAIN_SPECS
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        settings = _settings(tmp_dir)
        learned_payloads: dict[str, dict[str, Any]] = {}
        first = Engine(settings)
        try:
            for spec in specs:
                examples = load_jsonl(Path(spec["pack_dir"]) / "training_examples.jsonl")
                learned = first.learn_knowledge_gap_playbook(
                    domain=spec["domain"],
                    label=spec.get("label"),
                    keywords=spec.get("keywords", []),
                    examples=examples,
                )
                learned_payloads[spec["domain"]] = learned["playbook"]
            persisted_before_restart = _persisted_count(first)
        finally:
            first.close()

        restarted = Engine(settings)
        try:
            persisted_after_restart = _persisted_count(restarted)
            loaded_after_restart = len(restarted._knowledge_gap_playbooks)
            for spec in specs:
                playbook = learned_payloads[spec["domain"]]
                underspecified = restarted.diagnose_knowledge_gap(spec["underspecified_task"])
                sufficient = restarted.diagnose_knowledge_gap(_sufficient_task(playbook))
                cases.append(
                    {
                        "domain": spec["domain"],
                        "induced_slots": len(playbook.get("slots", [])),
                        "underspecified": {
                            "domain": underspecified["assessment"]["domain"],
                            "decision": underspecified["assessment"]["decision"],
                            "question_count": underspecified["assessment"]["question_count"],
                            "learned_playbooks": underspecified["learned_playbooks"],
                        },
                        "sufficient_context": {
                            "domain": sufficient["assessment"]["domain"],
                            "decision": sufficient["assessment"]["decision"],
                            "question_count": sufficient["assessment"]["question_count"],
                            "learned_playbooks": sufficient["learned_playbooks"],
                        },
                    }
                )
        finally:
            restarted.close()

    underspecified_correct = sum(
        1
        for item in cases
        if item["underspecified"]["domain"] == item["domain"]
        and item["underspecified"]["decision"] == "ask_clarifying_questions"
        and item["underspecified"]["question_count"] >= 3
    )
    sufficient_correct = sum(
        1
        for item in cases
        if item["sufficient_context"]["domain"] == item["domain"]
        and item["sufficient_context"]["decision"] == "answer"
        and item["sufficient_context"]["question_count"] == 0
    )
    summary = {
        "domains": sorted(item["domain"] for item in cases),
        "domain_count": len(cases),
        "persisted_before_restart": persisted_before_restart,
        "persisted_after_restart": persisted_after_restart,
        "loaded_after_restart": loaded_after_restart,
        "underspecified_correct_after_restart": underspecified_correct,
        "sufficient_context_correct_after_restart": sufficient_correct,
        "min_induced_slots": min((item["induced_slots"] for item in cases), default=0),
        "storage": "SQLite knowledge_gap_playbook table",
        "reload_surface": "Engine startup -> db.list_knowledge_gap_playbooks",
        "product_surface_after_restart": "Engine.diagnose_knowledge_gap",
        "weights_claimed": False,
    }
    checks = [
        check(
            "playbooks_persisted_before_restart",
            summary["persisted_before_restart"] == summary["domain_count"],
            {
                "persisted_before_restart": summary["persisted_before_restart"],
                "domain_count": summary["domain_count"],
            },
        ),
        check(
            "playbooks_reloaded_after_restart",
            summary["persisted_after_restart"] == summary["domain_count"]
            and summary["loaded_after_restart"] == summary["domain_count"],
            {
                "persisted_after_restart": summary["persisted_after_restart"],
                "loaded_after_restart": summary["loaded_after_restart"],
                "domain_count": summary["domain_count"],
            },
        ),
        check(
            "restarted_diagnosis_uses_persisted_playbooks",
            underspecified_correct == len(cases),
            {
                "underspecified_correct_after_restart": underspecified_correct,
                "cases": len(cases),
            },
        ),
        check(
            "restarted_diagnosis_does_not_overask_when_slots_present",
            sufficient_correct == len(cases),
            {
                "sufficient_context_correct_after_restart": sufficient_correct,
                "cases": len(cases),
            },
        ),
        check(
            "persisted_playbooks_are_domain_rich",
            summary["min_induced_slots"] >= 4,
            {"min_induced_slots": summary["min_induced_slots"]},
        ),
        check(
            "no_weights_overclaim",
            summary["weights_claimed"] is False,
            {"weights_claimed": summary["weights_claimed"]},
            "This proves durable policy/playbook persistence, not LoRA/weights internalization.",
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "playbook_persistence_verified" if passed else "playbook_persistence_failed",
        "passed": passed,
        "goal_complete": False,
        "summary": summary,
        "checks": checks,
        "cases": cases,
        "safe_claims": [
            "Induced domain question playbooks persist in SQLite and reload into a fresh engine.",
            "After restart, the ordinary diagnosis path still asks learned specialist questions and does not over-ask when learned slots are present.",
        ],
        "forbidden_claims": [
            "Weights learned the question policy.",
            "The full external learning-factory goal is complete.",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Playbook Persistence Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Domains: `{summary['domain_count']}`",
        f"- Persisted before restart: `{summary['persisted_before_restart']}`",
        f"- Persisted after restart: `{summary['persisted_after_restart']}`",
        f"- Loaded after restart: `{summary['loaded_after_restart']}`",
        f"- Underspecified correct after restart: `{summary['underspecified_correct_after_restart']}/{summary['domain_count']}`",
        f"- Sufficient-context correct after restart: `{summary['sufficient_context_correct_after_restart']}/{summary['domain_count']}`",
        f"- Storage: `{summary['storage']}`",
        f"- Reload surface: `{summary['reload_surface']}`",
        f"- Product surface after restart: `{summary['product_surface_after_restart']}`",
        f"- Weights claimed: `{summary['weights_claimed']}`",
        "",
        "## Checks",
        "",
    ]
    for item in payload["checks"]:
        lines.append(f"- `{item['name']}`: `{item['passed']}`")
    lines.extend(["", "## Cases", ""])
    for item in payload["cases"]:
        lines.append(
            f"- `{item['domain']}`: after restart underspecified "
            f"`{item['underspecified']['decision']}`, sufficient "
            f"`{item['sufficient_context']['decision']}`"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    out = Path(args.out)
    payload = audit_playbook_persistence()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(json.dumps({"status": payload["status"], "passed": payload["passed"], "out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
