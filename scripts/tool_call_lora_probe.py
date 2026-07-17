"""Probe whether LoRA helps a small model use required tools.

The tools never read the natural-language prompt. They only execute strict JSON
plans emitted by the model. This isolates a weights-with-tools question:

- base_tool: base model emits a plan from schema only.
- source_tool: base model emits a plan with the domain glossary in context.
- adapter_tool: LoRA model emits a plan from schema only.
- adapter_source_tool: LoRA model emits a plan with the glossary in context.
- *_repaired: deterministic schema repair over the model-emitted JSON only.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import sys
import time
from pathlib import Path
from typing import Any

from learning_core.config import ModelConfig
from learning_core.learning.trainer import PeftTrainer
from learning_core.llm.gateway import TransformersLLM

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdpval_factory_proof import chat, language_lora_targets


DEFAULT_MODEL = "google/gemma-4-E4B-it"
DEFAULT_OUT_DIR = "docs/runs/v29_tool_call_lora_probe_gemma4"

GENERATION_LANES = [
    "base_tool",
    "source_tool",
    "adapter_tool",
    "adapter_source_tool",
]
REPAIR_LANES = {
    "base_tool_repaired": "base_tool",
    "source_tool_repaired": "source_tool",
    "adapter_tool_repaired": "adapter_tool",
    "adapter_source_tool_repaired": "adapter_source_tool",
}
NUMERIC_GUARD_LANES = {
    "source_tool_numeric_guard": "source_tool",
    "adapter_source_tool_numeric_guard": "adapter_source_tool",
}
ALL_LANES = [
    "base_tool",
    "base_tool_repaired",
    "source_tool",
    "source_tool_repaired",
    "adapter_tool",
    "adapter_tool_repaired",
    "adapter_source_tool",
    "adapter_source_tool_repaired",
    "source_tool_numeric_guard",
    "adapter_source_tool_numeric_guard",
]


CONTRACTS: dict[str, dict[str, Any]] = {
    "mira_capacity": {
        "tool": "ops_capacity_v1",
        "domain": "MiraOps",
        "schema": {"f7": "integer", "q2": "number", "m9": "number", "r4": "integer", "z6": "integer"},
        "roles": {
            "units": "f7",
            "hours": "q2",
            "rate": "m9",
            "current": "r4",
            "cap": "z6",
        },
        "glossary": """MiraOps glossary:
- tiles = load units = JSON field f7
- lamp hours = work window hours = JSON field q2
- maker pace = units per operator-hour = JSON field m9
- benches live = current operators = JSON field r4
- bench cap = maximum operators allowed = JSON field z6
- amber = add operators but stay at or below cap
- red = required operators exceed cap
""",
        "train_cases": [
            ("train_001", "MiraOps: North bay has 18 benches live and bench cap is 24. Maker pace is 40. Clear 960 tiles inside 4 lamp hours.", {"f7": 960, "q2": 4, "m9": 40, "r4": 18, "z6": 24}),
            ("train_002", "MiraOps: West sort has maker pace 30, bench cap 12, and 7 benches live. It must clear 1440 tiles during a 6 lamp hour watch.", {"f7": 1440, "q2": 6, "m9": 30, "r4": 7, "z6": 12}),
            ("train_003", "MiraOps: Cold room has bench cap 8 and benches live are 4. Queue is 675 tiles over 3 lamp hours at maker pace 45.", {"f7": 675, "q2": 3, "m9": 45, "r4": 4, "z6": 8}),
            ("train_004", "MiraOps: Return bench has 10 benches live, maker pace 35, bench cap 14, 2100 tiles, and 5 lamp hours.", {"f7": 2100, "q2": 5, "m9": 35, "r4": 10, "z6": 14}),
            ("train_005", "MiraOps: Redock has bench cap 9, maker pace 36, and 5 benches live; it needs 540 tiles done in 2 lamp hours.", {"f7": 540, "q2": 2, "m9": 36, "r4": 5, "z6": 9}),
            ("train_006", "MiraOps: Launch lane shows maker pace 25, 5 benches live, and bench cap 9; load is 1200 tiles across 8 lamp hours.", {"f7": 1200, "q2": 8, "m9": 25, "r4": 5, "z6": 9}),
            ("train_007", "MiraOps: Finish cell has bench cap 8, 6 benches live, and maker pace 50. Load is 3600 tiles across 9 lamp hours.", {"f7": 3600, "q2": 9, "m9": 50, "r4": 6, "z6": 8}),
            ("train_008", "MiraOps: Dock B has 4 benches live, bench cap 7, maker pace 60, and carries 1080 tiles in a 3 lamp hour sprint.", {"f7": 1080, "q2": 3, "m9": 60, "r4": 4, "z6": 7}),
            ("train_009", "MiraOps: East wrap has bench cap 15, maker pace 42, 9 benches live, and 1764 tiles to clear in 6 lamp hours.", {"f7": 1764, "q2": 6, "m9": 42, "r4": 9, "z6": 15}),
            ("train_010", "MiraOps: Night cell has 2 benches live, maker pace 18, bench cap 4, and 216 tiles for a 3 lamp hour block.", {"f7": 216, "q2": 3, "m9": 18, "r4": 2, "z6": 4}),
        ],
        "heldout_cases": [
            ("holdout_001", "MiraOps: South bay has 4 benches live, maker pace 35, and bench cap 8. It must finish 1260 tiles in 6 lamp hours.", {"f7": 1260, "q2": 6, "m9": 35, "r4": 4, "z6": 8}),
            ("holdout_002", "MiraOps: The returns lane has bench cap 5, maker pace 30, and 3 benches live. Load is 900 tiles with 5 lamp hours.", {"f7": 900, "q2": 5, "m9": 30, "r4": 3, "z6": 5}),
            ("holdout_003", "MiraOps: Late wave has 9 benches live and bench cap 12. Maker pace is 40 for 2400 tiles over 4 lamp hours.", {"f7": 2400, "q2": 4, "m9": 40, "r4": 9, "z6": 12}),
            ("holdout_004", "MiraOps: Packout queue has maker pace 22, bench cap 6, and 5 benches live; 770 tiles must fit in 7 lamp hours.", {"f7": 770, "q2": 7, "m9": 22, "r4": 5, "z6": 6}),
            ("holdout_005", "MiraOps: Blue dock has bench cap 10, 6 benches live, and maker pace 32. It has 1280 tiles for 5 lamp hours.", {"f7": 1280, "q2": 5, "m9": 32, "r4": 6, "z6": 10}),
            ("holdout_006", "MiraOps: Rush lane carries 1890 tiles. Bench cap is 9, maker pace is 45, benches live are 5, and lamp hours are 6.", {"f7": 1890, "q2": 6, "m9": 45, "r4": 5, "z6": 9}),
            ("holdout_007", "MiraOps: Mini cell has maker pace 16 and 2 benches live. Bench cap is 3. Clear 128 tiles in 4 lamp hours.", {"f7": 128, "q2": 4, "m9": 16, "r4": 2, "z6": 3}),
            ("holdout_008", "MiraOps: Oversize pod has 7 benches live, bench cap 7, maker pace 28, and 1176 tiles across 6 lamp hours.", {"f7": 1176, "q2": 6, "m9": 28, "r4": 7, "z6": 7}),
            ("holdout_009", "MiraOps: Sort tower has maker pace 55, bench cap 11, 8 benches live, and 2200 tiles in an 8 lamp hour window.", {"f7": 2200, "q2": 8, "m9": 55, "r4": 8, "z6": 11}),
            ("holdout_010", "MiraOps: Yard cell shows 3 benches live with bench cap 6. Maker pace is 24. Load is 720 tiles over 5 lamp hours.", {"f7": 720, "q2": 5, "m9": 24, "r4": 3, "z6": 6}),
            ("holdout_011", "MiraOps: Final mile has 15 benches live, maker pace 50, bench cap 18, and 4500 tiles for 5 lamp hours.", {"f7": 4500, "q2": 5, "m9": 50, "r4": 15, "z6": 18}),
            ("holdout_012", "MiraOps: Noon watch has bench cap 4, maker pace 20, 1 bench live, and 480 tiles to finish in 6 lamp hours.", {"f7": 480, "q2": 6, "m9": 20, "r4": 1, "z6": 4}),
        ],
    },
    "novastock_reorder": {
        "tool": "stock_reorder_v1",
        "domain": "NovaStock",
        "schema": {"a8": "integer", "n3": "integer", "k5": "integer", "r9": "integer"},
        "roles": {
            "demand": "a8",
            "on_hand": "n3",
            "pack_size": "k5",
            "reserve": "r9",
        },
        "glossary": """NovaStock glossary:
- flash need = demand units for the lead window = JSON field a8
- bin count = units currently on hand = JSON field n3
- bundle size = units per order pack = JSON field k5
- floor = minimum reserve units to preserve after demand = JSON field r9
- amber = order enough bundles to cover flash need plus floor
- red = current bin count is already below floor
""",
        "train_cases": [
            ("train_001", "NovaStock: South shelf has bin count 84, bundle size 24, floor 30, and flash need 120.", {"a8": 120, "n3": 84, "k5": 24, "r9": 30}),
            ("train_002", "NovaStock: Cold aisle has flash need 210, floor 50, bin count 90, and bundle size 40.", {"a8": 210, "n3": 90, "k5": 40, "r9": 50}),
            ("train_003", "NovaStock: Desk pod has bundle size 12, bin count 96, flash need 60, and floor 24.", {"a8": 60, "n3": 96, "k5": 12, "r9": 24}),
            ("train_004", "NovaStock: West rack has floor 75, flash need 180, bundle size 30, and bin count 120.", {"a8": 180, "n3": 120, "k5": 30, "r9": 75}),
            ("train_005", "NovaStock: Fast lane has bin count 22, floor 35, bundle size 10, and flash need 80.", {"a8": 80, "n3": 22, "k5": 10, "r9": 35}),
            ("train_006", "NovaStock: North shelf shows flash need 144, bin count 160, bundle size 16, and floor 40.", {"a8": 144, "n3": 160, "k5": 16, "r9": 40}),
            ("train_007", "NovaStock: Back wall has bundle size 25, floor 60, bin count 95, and flash need 175.", {"a8": 175, "n3": 95, "k5": 25, "r9": 60}),
            ("train_008", "NovaStock: Mini rack has floor 15, bin count 12, flash need 25, and bundle size 8.", {"a8": 25, "n3": 12, "k5": 8, "r9": 15}),
            ("train_009", "NovaStock: Launch bay has bin count 300, flash need 220, floor 40, and bundle size 50.", {"a8": 220, "n3": 300, "k5": 50, "r9": 40}),
            ("train_010", "NovaStock: Service shelf has bundle size 18, flash need 162, bin count 70, and floor 36.", {"a8": 162, "n3": 70, "k5": 18, "r9": 36}),
        ],
        "heldout_cases": [
            ("holdout_001", "NovaStock: Blue rack has bundle size 20, bin count 70, floor 30, and flash need 115.", {"a8": 115, "n3": 70, "k5": 20, "r9": 30}),
            ("holdout_002", "NovaStock: Returns shelf has floor 45, flash need 160, bundle size 25, and bin count 55.", {"a8": 160, "n3": 55, "k5": 25, "r9": 45}),
            ("holdout_003", "NovaStock: Express pod has bin count 210, bundle size 30, flash need 120, and floor 60.", {"a8": 120, "n3": 210, "k5": 30, "r9": 60}),
            ("holdout_004", "NovaStock: Yard shelf has flash need 75, floor 25, bin count 18, and bundle size 15.", {"a8": 75, "n3": 18, "k5": 15, "r9": 25}),
            ("holdout_005", "NovaStock: Event bay has floor 80, bin count 140, bundle size 35, and flash need 240.", {"a8": 240, "n3": 140, "k5": 35, "r9": 80}),
            ("holdout_006", "NovaStock: Desk refill has bundle size 14, flash need 42, floor 20, and bin count 90.", {"a8": 42, "n3": 90, "k5": 14, "r9": 20}),
            ("holdout_007", "NovaStock: Mobile kit has bin count 33, floor 18, bundle size 9, and flash need 54.", {"a8": 54, "n3": 33, "k5": 9, "r9": 18}),
            ("holdout_008", "NovaStock: Bulk rack has flash need 500, bundle size 60, bin count 220, and floor 100.", {"a8": 500, "n3": 220, "k5": 60, "r9": 100}),
            ("holdout_009", "NovaStock: Repair shelf has bundle size 16, floor 32, flash need 96, and bin count 44.", {"a8": 96, "n3": 44, "k5": 16, "r9": 32}),
            ("holdout_010", "NovaStock: Archive pod has bin count 180, floor 40, bundle size 20, and flash need 80.", {"a8": 80, "n3": 180, "k5": 20, "r9": 40}),
            ("holdout_011", "NovaStock: Pop-up kit has floor 55, bin count 20, flash need 105, and bundle size 25.", {"a8": 105, "n3": 20, "k5": 25, "r9": 55}),
            ("holdout_012", "NovaStock: Lab shelf has flash need 132, bin count 66, floor 33, and bundle size 11.", {"a8": 132, "n3": 66, "k5": 11, "r9": 33}),
        ],
    },
}


def make_case(contract_id: str, kind: str, raw: tuple[str, str, dict[str, Any]]) -> dict[str, Any]:
    case_id, prompt, inputs = raw
    return {
        "id": f"{contract_id}_{case_id}",
        "contract_id": contract_id,
        "split": kind,
        "prompt": prompt,
        "input": inputs,
    }


def selected_contract_ids(args: argparse.Namespace) -> list[str]:
    if args.contracts == ["all"]:
        return list(CONTRACTS)
    return args.contracts


def train_cases(contract_ids: list[str]) -> list[dict[str, Any]]:
    return [
        make_case(contract_id, "train", raw)
        for contract_id in contract_ids
        for raw in CONTRACTS[contract_id]["train_cases"]
    ]


def heldout_cases(contract_ids: list[str]) -> list[dict[str, Any]]:
    return [
        make_case(contract_id, "heldout", raw)
        for contract_id in contract_ids
        for raw in CONTRACTS[contract_id]["heldout_cases"]
    ]


def schema_text(contract: dict[str, Any]) -> str:
    schema = {
        "tool": contract["tool"],
        "input": {key: value for key, value in contract["schema"].items()},
    }
    return json.dumps(schema, separators=(",", ":"))


def build_prompt(case: dict[str, Any], *, include_glossary: bool) -> str:
    contract = CONTRACTS[case["contract_id"]]
    parts = [
        f"Return one JSON object only for the {contract['tool']} tool.",
        "Schema:",
        schema_text(contract),
        f"The input field names are opaque IDs. Their meanings come only from the {contract['domain']} contract.",
        "Copy numeric values exactly from the user request. Remove thousands separators only.",
        "Never use the digits inside field IDs as values.",
        "Do not answer directly. Do not include prose or markdown.",
    ]
    if include_glossary:
        parts.append(contract["glossary"])
    parts.append("User request:\n" + case["prompt"])
    return "\n\n".join(parts)


def expected_result(case: dict[str, Any] | dict[str, Any], inputs: dict[str, Any] | None = None) -> dict[str, Any]:
    if inputs is None:
        contract_id = case["contract_id"]
        inputs = case["input"]
    else:
        contract_id = case["contract_id"]
    contract = CONTRACTS[contract_id]
    roles = contract["roles"]
    if contract["tool"] == "ops_capacity_v1":
        required = math.ceil(
            float(inputs[roles["units"]])
            / (float(inputs[roles["hours"]]) * float(inputs[roles["rate"]]))
        )
        gap = max(0, required - int(inputs[roles["current"]]))
        risk = "red" if required > int(inputs[roles["cap"]]) else "amber" if gap else "green"
        return {
            "required_operators": required,
            "operator_gap": gap,
            "risk": risk,
            "cap_exceeded": required > int(inputs[roles["cap"]]),
        }
    if contract["tool"] == "stock_reorder_v1":
        needed_units = max(0, int(inputs[roles["demand"]]) + int(inputs[roles["reserve"]]) - int(inputs[roles["on_hand"]]))
        packs = math.ceil(needed_units / int(inputs[roles["pack_size"]])) if needed_units else 0
        post_order_units = int(inputs[roles["on_hand"]]) + packs * int(inputs[roles["pack_size"]])
        risk = "red" if int(inputs[roles["on_hand"]]) < int(inputs[roles["reserve"]]) else "amber" if packs else "green"
        return {
            "order_units": needed_units,
            "order_packs": packs,
            "post_order_units": post_order_units,
            "risk": risk,
        }
    raise ValueError(f"unknown tool: {contract['tool']}")


def ideal_plan(case: dict[str, Any]) -> str:
    return json.dumps(
        {"tool": CONTRACTS[case["contract_id"]]["tool"], "input": case["input"]},
        separators=(",", ":"),
    )


def parse_json_object(text: str) -> dict[str, Any] | None:
    for match in re.finditer(r"```(?:json)?\s*(.*?)```", text, flags=re.I | re.S):
        try:
            payload = json.loads(match.group(1).strip())
            if isinstance(payload, dict):
                return payload
        except json.JSONDecodeError:
            pass
    decoder = json.JSONDecoder()
    for idx, char in enumerate(text):
        if char != "{":
            continue
        try:
            payload, _ = decoder.raw_decode(text[idx:])
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            return payload
    return None


def repair_json_text(text: str, contract: dict[str, Any]) -> str:
    repaired = text
    for key in contract["schema"]:
        # Fix malformed outputs like "r4:3,"z6":5 without changing any value.
        repaired = re.sub(rf'"{re.escape(key)}:([0-9.-]+)([,}}])', rf'"{key}":\1\2', repaired)
    return repaired


def parse_json_object_repaired(text: str, contract: dict[str, Any]) -> dict[str, Any] | None:
    return parse_json_object(repair_json_text(text, contract))


def repair_schema_keys(contract: dict[str, Any], plan: dict[str, Any] | None) -> dict[str, Any] | None:
    if not isinstance(plan, dict):
        return None
    repaired = copy.deepcopy(plan)
    inputs = repaired.get("input")
    if not isinstance(inputs, dict):
        return repaired
    for key in contract["schema"]:
        if key in inputs:
            continue
        prefix = re.match(r"^[a-z]+", key)
        if not prefix:
            continue
        candidates = [candidate for candidate in inputs if isinstance(candidate, str) and candidate.startswith(prefix.group(0))]
        if len(candidates) == 1:
            inputs[key] = inputs.pop(candidates[0])
    return repaired


def parse_plan(text: str, contract: dict[str, Any], *, repair_schema: bool) -> dict[str, Any] | None:
    plan = parse_json_object_repaired(text, contract) if repair_schema else parse_json_object(text)
    if repair_schema:
        plan = repair_schema_keys(contract, plan)
    return plan


NUMERIC_TOKEN = r"(\d+(?:,\d{3})*(?:\.\d+)?)"


def _number_after(pattern: str, text: str) -> int | float | None:
    match = re.search(pattern, text, flags=re.I)
    if not match:
        return None
    raw = match.group(1).replace(",", "")
    value = float(raw) if "." in raw else int(raw)
    return value


def extract_numeric_inputs_from_prompt(case: dict[str, Any]) -> dict[str, Any]:
    contract = CONTRACTS[case["contract_id"]]
    roles = contract["roles"]
    prompt = case["prompt"]
    if contract["tool"] == "ops_capacity_v1":
        values = {
            roles["units"]: _number_after(NUMERIC_TOKEN + r"\s+tiles\b", prompt),
            roles["hours"]: (
                _number_after(NUMERIC_TOKEN + r"\s+lamp\s+hours?\b", prompt)
                or _number_after(r"lamp\s+hours?\s+(?:are\s+)?" + NUMERIC_TOKEN, prompt)
            ),
            roles["rate"]: _number_after(r"maker\s+pace(?:\s+is)?\s+" + NUMERIC_TOKEN, prompt),
            roles["current"]: (
                _number_after(NUMERIC_TOKEN + r"\s+bench(?:es)?\s+live\b", prompt)
                or _number_after(r"bench(?:es)?\s+live\s+(?:are\s+)?" + NUMERIC_TOKEN, prompt)
            ),
            roles["cap"]: _number_after(r"bench\s+cap(?:\s+is)?\s+" + NUMERIC_TOKEN, prompt),
        }
    elif contract["tool"] == "stock_reorder_v1":
        values = {
            roles["demand"]: _number_after(r"flash\s+need\s+" + NUMERIC_TOKEN, prompt),
            roles["on_hand"]: _number_after(r"bin\s+count\s+" + NUMERIC_TOKEN, prompt),
            roles["pack_size"]: _number_after(r"bundle\s+size\s+" + NUMERIC_TOKEN, prompt),
            roles["reserve"]: _number_after(r"floor\s+" + NUMERIC_TOKEN, prompt),
        }
    else:
        values = {}
    return {
        key: value
        for key, value in values.items()
        if value is not None
    }


def numeric_guard_output(case: dict[str, Any], output: str) -> tuple[str, dict[str, Any]]:
    contract = CONTRACTS[case["contract_id"]]
    plan = parse_plan(output, contract, repair_schema=True)
    extracted = extract_numeric_inputs_from_prompt(case)
    complete = set(extracted) == set(contract["schema"])
    if not isinstance(plan, dict) or plan.get("tool") != contract["tool"] or not complete:
        return output, {
            "numeric_guard_applied": False,
            "reason": "missing_plan_or_incomplete_extraction",
            "extracted_input": extracted,
        }
    guarded = {"tool": plan["tool"], "input": extracted}
    return json.dumps(guarded, separators=(",", ":")), {
        "numeric_guard_applied": True,
        "extracted_input": extracted,
        "source_plan": plan,
    }


def execute_plan(case: dict[str, Any], plan: dict[str, Any] | None) -> dict[str, Any] | None:
    contract = CONTRACTS[case["contract_id"]]
    if not isinstance(plan, dict) or plan.get("tool") != contract["tool"]:
        return None
    inputs = plan.get("input")
    if not isinstance(inputs, dict):
        return None
    required = set(contract["schema"])
    if not required.issubset(inputs):
        return None
    try:
        return expected_result(case, inputs)
    except (TypeError, ValueError, ZeroDivisionError, KeyError):
        return None


def values_match(actual: Any, expected: Any) -> bool:
    if isinstance(expected, bool):
        return isinstance(actual, bool) and actual is expected
    if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
        return abs(float(actual) - float(expected)) < 1e-6
    return str(actual).strip().lower() == str(expected).strip().lower()


def validate(case: dict[str, Any], output: str, *, repair_schema: bool = False) -> dict[str, Any]:
    contract = CONTRACTS[case["contract_id"]]
    plan = parse_plan(output, contract, repair_schema=repair_schema)
    result = execute_plan(case, plan)
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})

    add("json_plan_present", plan is not None, "strict JSON object")
    add("tool_name", bool(plan and plan.get("tool") == contract["tool"]), contract["tool"])
    actual_input = plan.get("input") if isinstance(plan, dict) and isinstance(plan.get("input"), dict) else {}
    for key, expected in case["input"].items():
        add(f"input_{key}", key in actual_input and values_match(actual_input[key], expected), str(expected))
    expected = expected_result(case)
    add("tool_executed", result is not None, "tool executed")
    for key, value in expected.items():
        add(f"result_{key}", bool(result and values_match(result.get(key), value)), str(value))
    earned = sum(1 for check in checks if check["passed"])
    return {
        "score": round(earned / len(checks), 3),
        "passed": earned == len(checks),
        "earned": earned,
        "total": len(checks),
        "checks": checks,
        "parsed_plan": plan,
        "tool_result": result,
        "expected_result": expected,
        "schema_repair": repair_schema,
    }


def train_adapter(llm: TransformersLLM, out_dir: Path, args: argparse.Namespace, cases: list[dict[str, Any]]) -> str:
    adapter_dir = out_dir / "adapter"
    if args.resume and (adapter_dir / "adapter_config.json").exists():
        print(f"[adapter] reuse {adapter_dir}", flush=True)
        return str(adapter_dir)
    llm.set_adapter(None)
    examples = [
        {
            "input": build_prompt(case, include_glossary=False),
            "ideal_output": ideal_plan(case),
        }
        for case in cases
    ]
    targets = language_lora_targets(llm, include_mlp=args.include_mlp_lora)
    if targets:
        print(f"[adapter] text-only LoRA targets: {len(targets)}", flush=True)
    return PeftTrainer(
        epochs=args.epochs,
        lr=args.lr,
        r=args.rank,
        seed=args.seed,
        max_length=args.max_length,
        target_modules=targets,
    ).train(examples, adapter_dir, args.model, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)


def generate_lane(
    llm: TransformersLLM,
    case: dict[str, Any],
    *,
    adapter: str | None,
    include_glossary: bool,
    max_new_tokens: int,
) -> dict[str, Any]:
    llm.set_adapter(adapter)
    prompt = build_prompt(case, include_glossary=include_glossary)
    output = llm.generate(chat(llm, prompt), max_new_tokens=max_new_tokens)
    validation = validate(case, output)
    return {
        "prompt": prompt,
        "output": output,
        "domain_validation": validation,
    }


def repair_lane(case: dict[str, Any], source_rec: dict[str, Any]) -> dict[str, Any]:
    output = source_rec["output"]
    return {
        "prompt": source_rec["prompt"],
        "output": output,
        "domain_validation": validate(case, output, repair_schema=True),
        "repaired_from": source_rec.get("lane"),
    }


def numeric_guard_lane(case: dict[str, Any], source_rec: dict[str, Any]) -> dict[str, Any]:
    output, meta = numeric_guard_output(case, source_rec["output"])
    return {
        "prompt": source_rec["prompt"],
        "output": output,
        "domain_validation": validate(case, output),
        "numeric_guard": meta,
        "guarded_from": source_rec.get("lane"),
    }


def aggregate(records: list[dict[str, Any]], out_dir: Path, args: argparse.Namespace) -> None:
    means: dict[str, float | None] = {}
    pass_counts: dict[str, int] = {}
    wins_vs_base: dict[str, int] = {}
    by_contract: dict[str, dict[str, Any]] = {}
    for lane in ALL_LANES:
        vals = [rec["lanes"][lane]["domain_validation"]["score"] for rec in records if lane in rec["lanes"]]
        means[lane] = round(sum(vals) / len(vals), 3) if vals else None
        pass_counts[lane] = sum(
            1 for rec in records
            if lane in rec["lanes"] and rec["lanes"][lane]["domain_validation"]["passed"]
        )
        if lane != "base_tool":
            wins_vs_base[lane] = sum(
                1
                for rec in records
                if lane in rec["lanes"]
                and rec["lanes"][lane]["domain_validation"]["score"]
                > rec["lanes"]["base_tool"]["domain_validation"]["score"] + 0.05
            )

    for contract_id in sorted({rec["contract_id"] for rec in records}):
        contract_records = [rec for rec in records if rec["contract_id"] == contract_id]
        by_contract[contract_id] = {
            "n_cases": len(contract_records),
            "mean_scores": {
                lane: round(
                    sum(rec["lanes"][lane]["domain_validation"]["score"] for rec in contract_records) / len(contract_records),
                    3,
                )
                for lane in ALL_LANES
                if all(lane in rec["lanes"] for rec in contract_records)
            },
            "clean_cases": {
                lane: sum(1 for rec in contract_records if rec["lanes"][lane]["domain_validation"]["passed"])
                for lane in ALL_LANES
                if all(lane in rec["lanes"] for rec in contract_records)
            },
        }

    summary = {
        "model": args.model,
        "domain": "tool_call_lora_probe_v2",
        "contracts": sorted({rec["contract_id"] for rec in records}),
        "n_train_cases": len(train_cases(selected_contract_ids(args))),
        "n_heldout_cases": len(records),
        "lanes": ALL_LANES,
        "mean_scores": means,
        "clean_cases": pass_counts,
        "mean_delta_adapter_tool_vs_base_tool": (
            round(means["adapter_tool"] - means["base_tool"], 3)
            if means["adapter_tool"] is not None and means["base_tool"] is not None
            else None
        ),
        "mean_delta_adapter_source_tool_vs_source_tool": (
            round(means["adapter_source_tool"] - means["source_tool"], 3)
            if means["adapter_source_tool"] is not None and means["source_tool"] is not None
            else None
        ),
        "wins_vs_base_tool": wins_vs_base,
        "by_contract": by_contract,
        "cases": [
            {
                "task_id": rec["task_id"],
                "contract_id": rec["contract_id"],
                "scores": {
                    lane: rec["lanes"][lane]["domain_validation"]["score"]
                    for lane in ALL_LANES
                    if lane in rec["lanes"]
                },
                "passed": {
                    lane: rec["lanes"][lane]["domain_validation"]["passed"]
                    for lane in ALL_LANES
                    if lane in rec["lanes"]
                },
                "parsed_plans": {
                    lane: rec["lanes"][lane]["domain_validation"]["parsed_plan"]
                    for lane in ALL_LANES
                    if lane in rec["lanes"]
                },
            }
            for rec in records
        ],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    def fmt(value: float | None) -> str:
        return "pending" if value is None else f"{value:.3f}"

    lines = [
        "# Tool-Call LoRA Probe",
        "",
        f"Model: `{args.model}`",
        f"Contracts: `{', '.join(summary['contracts'])}`",
        f"Held-out cases: `{len(records)}`",
        "",
        "## Mean Scores",
        "",
        "| lane | mean | clean cases | delta vs base_tool | wins vs base_tool |",
        "|---|---:|---:|---:|---:|",
    ]
    base = means["base_tool"]
    for lane in ALL_LANES:
        delta = "-" if lane == "base_tool" or base is None or means[lane] is None else f"{means[lane] - base:+.3f}"
        wins = "-" if lane == "base_tool" else str(wins_vs_base[lane])
        lines.append(f"| `{lane}` | {fmt(means[lane])} | {pass_counts[lane]}/{len(records)} | {delta} | {wins} |")
    lines.extend(["", "## By Contract", ""])
    for contract_id, contract_summary in by_contract.items():
        lines.append(f"### {contract_id}")
        lines.append("")
        lines.append("| lane | mean | clean cases |")
        lines.append("|---|---:|---:|")
        n_cases = contract_summary["n_cases"]
        for lane in ALL_LANES:
            if lane in contract_summary["mean_scores"]:
                lines.append(
                    f"| `{lane}` | {contract_summary['mean_scores'][lane]:.3f} | "
                    f"{contract_summary['clean_cases'][lane]}/{n_cases} |"
                )
        lines.append("")
    lines.extend([
        "## Cases",
        "",
        "| case | contract | " + " | ".join(f"`{lane}`" for lane in ALL_LANES) + " |",
        "|---|---|" + "|".join("---:" for _ in ALL_LANES) + "|",
    ])
    for rec in records:
        scores = {
            lane: rec["lanes"][lane]["domain_validation"]["score"]
            for lane in ALL_LANES
        }
        values = " | ".join(f"{scores[lane]:.3f}" for lane in ALL_LANES)
        lines.append(f"| `{rec['task_id']}` | `{rec['contract_id']}` | {values} |")
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n")


def run(args: argparse.Namespace) -> None:
    contract_ids = selected_contract_ids(args)
    train = train_cases(contract_ids)
    cases = heldout_cases(contract_ids)
    if args.case_limit:
        cases = cases[: args.case_limit]

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "probe_config.json").write_text(json.dumps({
        "model": args.model,
        "rank": args.rank,
        "epochs": args.epochs,
        "lr": args.lr,
        "seed": args.seed,
        "contracts": contract_ids,
        "train_ids": [case["id"] for case in train],
        "heldout_ids": [case["id"] for case in cases],
        "lanes": ALL_LANES,
    }, indent=2) + "\n")

    print(f"loading model: {args.model}", flush=True)
    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=args.model, device="auto", temperature=0.0, max_new_tokens=args.max_new_tokens))
    print(f"loaded on {llm.device} in {time.time() - t0:.1f}s", flush=True)
    adapter = train_adapter(llm, out_dir, args, train)

    records = []
    records_path = out_dir / "records.jsonl"
    records_path.write_text("")
    for idx, case in enumerate(cases, 1):
        print(f"\n[case {idx}/{len(cases)}] {case['id']}", flush=True)
        lanes: dict[str, dict[str, Any]] = {}
        lanes["base_tool"] = generate_lane(llm, case, adapter=None, include_glossary=False, max_new_tokens=args.max_new_tokens)
        lanes["source_tool"] = generate_lane(llm, case, adapter=None, include_glossary=True, max_new_tokens=args.max_new_tokens)
        lanes["adapter_tool"] = generate_lane(llm, case, adapter=adapter, include_glossary=False, max_new_tokens=args.max_new_tokens)
        lanes["adapter_source_tool"] = generate_lane(llm, case, adapter=adapter, include_glossary=True, max_new_tokens=args.max_new_tokens)
        for lane, lane_rec in lanes.items():
            lane_rec["lane"] = lane
        for repair_lane_name, source_lane in REPAIR_LANES.items():
            lanes[repair_lane_name] = repair_lane(case, lanes[source_lane])
            lanes[repair_lane_name]["repaired_from"] = source_lane
        for guard_lane_name, source_lane in NUMERIC_GUARD_LANES.items():
            lanes[guard_lane_name] = numeric_guard_lane(case, lanes[source_lane])
            lanes[guard_lane_name]["guarded_from"] = source_lane

        rec = {
            "domain": "tool_call_lora_probe_v2",
            "contract_id": case["contract_id"],
            "task_id": case["id"],
            "prompt": case["prompt"],
            "expected_input": case["input"],
            "expected_result": expected_result(case),
            "lanes": lanes,
            "adapter_path": adapter,
        }
        records.append(rec)
        with records_path.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        aggregate(records, out_dir, args)
        print(
            "  scores "
            + " ".join(f"{lane}={lanes[lane]['domain_validation']['score']:.3f}" for lane in ALL_LANES),
            flush=True,
        )
    aggregate(records, out_dir, args)
    print(f"\nwrote {out_dir / 'summary.md'}", flush=True)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--contracts", nargs="+", choices=["all", *CONTRACTS.keys()], default=["all"])
    ap.add_argument("--epochs", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--seed", type=int, default=2606)
    ap.add_argument("--max-length", type=int, default=512)
    ap.add_argument("--max-new-tokens", type=int, default=120)
    ap.add_argument("--case-limit", type=int, default=0)
    ap.add_argument("--include-mlp-lora", action="store_true")
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    return ap.parse_args()


if __name__ == "__main__":
    run(parse_args())
