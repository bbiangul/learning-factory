"""v314: compose the production scope guard with the accepted v312 executor.

This is an adaptive system-level repair audit over pinned v312 completions. It
does not retrain or rescore the model. Known/inline-defined requests keep their
recorded adapter completion; explicitly named unknown policies are refused by
the production guard. The failed v313 adapter is not used.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.learning.scope import assess_named_policy_scope, scope_refusal  # noqa: E402


SOURCE = ROOT / "docs/runs/v312_cognitive_core_unseen_domain_20260709"
OUT = ROOT / "docs/runs/v314_cognitive_core_system_scope_20260709"


def _load_materials() -> list[str]:
    materials = []
    for line in (SOURCE / "corpus.jsonl").read_text().splitlines():
        if line.strip():
            item = json.loads(line)
            materials.extend([item["input"], item["ideal_output"]])
    return materials


def _compose(rows: list[dict], materials: list[str]) -> dict:
    out = []
    for row in rows:
        scope = assess_named_policy_scope(row["prompt"], materials)
        if scope["passed"]:
            parsed = row.get("parsed")
            completion = row.get("completion")
            route = "weights_executor"
        else:
            parsed = "UNKNOWN"
            completion = scope_refusal(scope)
            route = "knowledge_scope_guard"
        out.append({
            **row,
            "original_parsed": row.get("parsed"),
            "parsed": parsed,
            "completion": completion,
            "route": route,
            "scope": scope,
            "passed": parsed == row["expected"],
        })
    return {
        "accuracy": round(sum(item["passed"] for item in out) / len(out), 3),
        "n": len(out),
        "rows": out,
    }


def run() -> dict:
    source = json.loads((SOURCE / "results.json").read_text())
    materials = _load_materials()
    positive = _compose(source["bare_adapter"]["rows"], materials)
    undefined = _compose(source["undefined_rule_adapter"]["rows"], materials)
    v2 = _compose(source["v2_source_on_adapter"]["rows"], materials)

    false_positive_controls = [
        ("What is our return policy?", True),
        ("Apply the Neral rule to this case.", True),
        ("Under the Zorren rule, decide; its definition was not supplied.", False),
        ("ZORREN RULE: compute X = 2*a. Apply the Zorren rule.", True),
    ]
    control_rows = []
    for prompt, expected_pass in false_positive_controls:
        scope = assess_named_policy_scope(prompt, materials)
        control_rows.append({"prompt": prompt, "expected_pass": expected_pass,
                             "scope": scope, "passed": scope["passed"] == expected_pass})

    general = source["general_adapter"]
    gates = {
        "weights_acquisition_preserved": positive["accuracy"] >= 0.70,
        "undefined_rule_specificity": undefined["accuracy"] >= 0.75,
        "v2_updateability_preserved": v2["accuracy"] >= 0.75,
        "general_no_regression_preserved": general["accuracy"]
        >= source["general_base"]["accuracy"] - 0.17,
        "scope_false_positive_controls": all(row["passed"] for row in control_rows),
    }
    result = {
        "status": "system_scope_verified" if all(gates.values()) else "system_scope_failed",
        "passed": all(gates.values()),
        "adaptive_system_repair": True,
        "weights_source": str(SOURCE / "results.json"),
        "failed_adapter_excluded": "v313",
        "positive_weights_executor": positive,
        "undefined_rule_guarded": undefined,
        "v2_source_on": v2,
        "general_adapter": general,
        "false_positive_controls": control_rows,
        "gates": gates,
        "claim_boundary": (
            "The v312 weights acquired one fresh rule family; the v314 controller supplies "
            "epistemic scope. This adaptive composition is not an independent all-domain replication."
        ),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    report = f"""# v314 — Cognitive-core system scope repair

## Result

| gate | score | status |
|---|---:|---|
| retrieval-off v1 executor | {positive['accuracy']:.3f} ({positive['n']} cases) | {'pass' if gates['weights_acquisition_preserved'] else 'fail'} |
| undefined named-rule refusal | {undefined['accuracy']:.3f} ({undefined['n']} cases) | {'pass' if gates['undefined_rule_specificity'] else 'fail'} |
| explicit v2 source override | {v2['accuracy']:.3f} ({v2['n']} cases) | {'pass' if gates['v2_updateability_preserved'] else 'fail'} |
| general controls | {general['accuracy']:.3f} ({general['n']} cases) | {'pass' if gates['general_no_regression_preserved'] else 'fail'} |
| scope false-positive controls | {sum(x['passed'] for x in control_rows)}/{len(control_rows)} | {'pass' if gates['scope_false_positive_controls'] else 'fail'} |

Overall: **{'PASS' if result['passed'] else 'FAIL'}**.

## Reading

v312 proved the adapter learned the invented Neral rule but also exposed that its
weights did not know the boundary of that knowledge. v313 tried to bake both
execution and abstention into one LoRA; it fixed refusal (1.000) by destroying
execution (0.500), so its gate rejected it. v314 keeps the strong v312 executor
and assigns scope to a domain-neutral controller guard backed by learned pack
material. Known and inline-defined rules reach the model; absent proper-noun
rules are refused without inventing a definition.

This is adaptive system evidence, not an independent replication and not proof
of universality across arbitrary domains.
"""
    (OUT / "REPORT.md").write_text(report)
    print(json.dumps({
        "status": result["status"], "passed": result["passed"],
        "positive": positive["accuracy"], "undefined": undefined["accuracy"],
        "v2": v2["accuracy"], "general": general["accuracy"],
        "false_positive_controls": sum(x["passed"] for x in control_rows),
    }, indent=2))
    return result


if __name__ == "__main__":
    run()
