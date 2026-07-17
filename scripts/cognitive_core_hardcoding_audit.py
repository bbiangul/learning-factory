"""v315: static + black-box audit for domain/evaluation hardcoding."""
from __future__ import annotations

import ast
import inspect
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings  # noqa: E402
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.knowledge_gap import assess_knowledge_gap  # noqa: E402


OUT = ROOT / "docs/runs/v336_cognitive_core_hardcoding_audit_20260710"
EVAL_TOKENS = (
    "Mirelith", "Neral", "Tovan", "Zorren",
    "Varnholt", "Brenwick", "Quenlith", "Verelith", "Krendal",
    "Ashvane", "QUBRAXEN", "FYNTOKAL", "VESKIROP", "MOZWALTH",
    "HIBRENZO", "CLOVANTIX",
    "Fenwrick", "trilkosen", "GRUVANTEK", "NOZBLIFTY", "KEVSATRON",
    "WOMBRELIX", "YUNTRAPEL",
)
KNOWN_DOMAIN_IDS = {
    "analytics_sql", "analytics_sql_v1", "finance_reconciliation", "finance_recon_v1",
    "field_ops_ocr", "field_ops_v5_adversarial_scanned_pdf_sources",
    "architecture_design", "computer_recommendation", "benefits_policy",
}


def check(name: str, passed: bool, evidence) -> dict:
    return {"name": name, "passed": bool(passed), "evidence": evidence}


def _engine_domain_key_literals() -> list[str]:
    path = ROOT / "src/learning_core/engine.py"
    tree = ast.parse(path.read_text())
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for key in node.keys:
                if isinstance(key, ast.Constant) and isinstance(key.value, str) \
                        and key.value in KNOWN_DOMAIN_IDS:
                    hits.append(key.value)
        if isinstance(node, ast.Compare):
            values = [node.left, *node.comparators]
            for value in values:
                if isinstance(value, ast.Constant) and value.value in KNOWN_DOMAIN_IDS:
                    hits.append(value.value)
    return sorted(set(hits))


def _eval_token_hits() -> dict[str, list[str]]:
    hits = {}
    for path in (ROOT / "src/learning_core").rglob("*.py"):
        text = path.read_text()
        found = [token for token in EVAL_TOKENS
                 if re.search(rf"\b{re.escape(token)}\b", text, re.I)]
        if found:
            hits[str(path.relative_to(ROOT))] = found
    return hits


def _examples(noun: str) -> list[dict]:
    return [
        {
            "input": f"Prepare a {noun} handoff with SQL.",
            "ideal_output": (
                "## Objective\nCoordinate the handoff.\n\n"
                "## Decision Query\n```sql\nselect owner, count(*) as cases from events group by owner;\n```\n"
            ),
        },
        {
            "input": f"Write another {noun} handoff with SQL.",
            "ideal_output": (
                "## Objective\nProtect the handoff.\n\n"
                "## Decision Query\n```sql\nselect risk, count(*) as cases from events group by risk;\n```\n"
            ),
        },
    ]


def run() -> dict:
    checks = []
    default = inspect.signature(assess_knowledge_gap).parameters["playbooks"].default
    checks.append(check("default_playbook_set_is_empty", default == (), repr(default)))

    inference_src = inspect.getsource(Engine._knowledge_gap_playbooks_for_inference)
    checks.append(check(
        "engine_inference_uses_only_persisted_playbooks",
        "SPECIALIST_PLAYBOOKS" not in inference_src and "self._knowledge_gap_playbooks" in inference_src,
        inference_src,
    ))
    key_hits = _engine_domain_key_literals()
    checks.append(check("engine_has_no_known_domain_id_switch", not key_hits, key_hits))
    eval_hits = _eval_token_hits()
    checks.append(check("production_has_no_audit_eval_tokens", not eval_hits, eval_hits))

    with tempfile.TemporaryDirectory() as tmp:
        settings = Settings(
            db_path=str(Path(tmp) / "audit.db"),
            model=ModelConfig(runtime="stub"),
            embedding=EmbeddingConfig(runtime="stub", dim=64),
            adapter=AdapterConfig(registry_dir=str(Path(tmp) / "adapters")),
        )
        engine = Engine(settings)
        try:
            cold_tasks = [
                "Write the SQL for activation.",
                "Help reconcile these invoices.",
                "Act as an architect and design a studio.",
                "Suggest a better computer for me.",
            ]
            cold = [engine.diagnose_knowledge_gap(task)["assessment"]["domain"]
                    for task in cold_tasks]
            checks.append(check("named_domains_receive_no_cold_start_privilege",
                                cold == ["generic"] * len(cold), cold))

            learned = []
            for domain, noun in (("quasar_alpha", "quasar"), ("omega_totally_new", "omega")):
                result = engine.learn_knowledge_gap_playbook(
                    domain=domain, label=noun.title(), keywords=[noun], examples=_examples(noun)
                )
                diagnosis = engine.diagnose_knowledge_gap(f"Create the {noun} handoff.")
                plan = engine.plan_learning_layers(f"Create the {noun} SQL handoff.")
                learned.append({
                    "domain": domain,
                    "diagnosed": diagnosis["assessment"]["domain"],
                    "decision": diagnosis["assessment"]["decision"],
                    "slot_count": len(result["playbook"]["slots"]),
                    "tools": result["playbook"]["tools"],
                    "plan_tools": next(x for x in plan["actions"] if x["layer"] == "tools_execution")["tools"],
                })
            checks.append(check(
                "renamed_unseen_domains_get_equivalent_learned_behavior",
                all(item["diagnosed"] == item["domain"]
                    and item["decision"] == "ask_clarifying_questions"
                    and "sql_execution" in item["tools"]
                    and "sql_execution" in item["plan_tools"] for item in learned)
                and learned[0]["slot_count"] == learned[1]["slot_count"],
                learned,
            ))
        finally:
            engine.close()

    passed = all(item["passed"] for item in checks)
    payload = {
        "status": "hardcoding_audit_passed" if passed else "hardcoding_audit_failed",
        "passed": passed,
        "checks": checks,
        "caveat": (
            "This falsifies several concrete hardcoding paths; no finite static/black-box audit "
            "can prove the absence of every possible overfit mechanism."
        ),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(payload, indent=2) + "\n")
    report = ["# v336 — Expanded cognitive-core hardcoding audit", "",
              f"Status: **{'PASS' if passed else 'FAIL'}**", "", "## Checks", ""]
    report.extend(f"- `{item['name']}`: `{item['passed']}`" for item in checks)
    report.extend(["", "## Caveat", "", payload["caveat"]])
    (OUT / "REPORT.md").write_text("\n".join(report) + "\n")
    print(json.dumps({"status": payload["status"], "passed": passed,
                      "checks": {x["name"]: x["passed"] for x in checks}}, indent=2))
    return payload


if __name__ == "__main__":
    run()
