from scripts.tool_call_lora_probe import heldout_cases
from scripts.tool_call_lora_probe_apply_numeric_guard import apply_numeric_guards


def test_apply_numeric_guards_adds_clean_guard_lane():
    case = heldout_cases(["novastock_reorder"])[4]
    rec = {
        "task_id": case["id"],
        "contract_id": case["contract_id"],
        "prompt": case["prompt"],
        "expected_input": case["input"],
        "lanes": {
            "source_tool": {
                "prompt": "prompt",
                "output": '{"tool":"stock_reorder_v1","input":{"a8":280,"n3":140,"k5":35,"r9":80}}',
                "domain_validation": {"score": 0.636, "passed": False},
            },
            "adapter_source_tool": {
                "prompt": "prompt",
                "output": '{"tool":"stock_reorder_v1","input":{"a8":280,"n3":140,"k5":35,"r9":80}}',
                "domain_validation": {"score": 0.636, "passed": False},
            },
        },
    }

    guarded = apply_numeric_guards([rec])[0]

    assert guarded["lanes"]["source_tool_numeric_guard"]["domain_validation"]["passed"] is True
    assert guarded["lanes"]["adapter_source_tool_numeric_guard"]["domain_validation"]["passed"] is True
    assert guarded["lanes"]["adapter_source_tool_numeric_guard"]["numeric_guard"]["numeric_guard_applied"] is True
