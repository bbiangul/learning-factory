from scripts.tool_call_induced_guard_probe import (
    apply_induced_guards,
    induced_numeric_inputs,
    train_induced_guard,
)
from scripts.tool_call_lora_probe import heldout_cases


def test_induced_guard_learns_all_heldout_inputs_from_train_examples():
    for contract_id in ["mira_capacity", "novastock_reorder"]:
        spec = train_induced_guard(contract_id)
        assert spec["learned_examples"] > 0
        for case in heldout_cases([contract_id]):
            extracted, meta = induced_numeric_inputs(case, spec)
            assert extracted == case["input"]
            assert meta["assignment_score"] > 0


def test_apply_induced_guards_adds_clean_lanes_from_wrong_numeric_plan():
    case = heldout_cases(["mira_capacity"])[5]
    rec = {
        "task_id": case["id"],
        "contract_id": case["contract_id"],
        "prompt": case["prompt"],
        "expected_input": case["input"],
        "lanes": {
            "source_tool": {
                "prompt": "prompt",
                "output": '{"tool":"ops_capacity_v1","input":{"f7":6,"q2":45,"m9":9,"r4":1890,"z6":5}}',
                "domain_validation": {"score": 0.25, "passed": False},
            },
            "adapter_source_tool": {
                "prompt": "prompt",
                "output": '{"tool":"ops_capacity_v1","input":{"f7":6,"q2":45,"m9":9,"r4":1890,"z6":5}}',
                "domain_validation": {"score": 0.25, "passed": False},
            },
        },
    }

    guarded = apply_induced_guards([rec], {"mira_capacity": train_induced_guard("mira_capacity")})[0]

    source_lane = guarded["lanes"]["source_tool_induced_guard"]
    adapter_lane = guarded["lanes"]["adapter_source_tool_induced_guard"]
    assert source_lane["domain_validation"]["passed"] is True
    assert adapter_lane["domain_validation"]["passed"] is True
    assert source_lane["induced_guard"]["induced_guard_applied"] is True
    assert source_lane["induced_guard"]["extracted_input"] == case["input"]
