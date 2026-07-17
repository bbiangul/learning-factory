from scripts.tool_call_lora_probe import (
    CONTRACTS,
    execute_plan,
    extract_numeric_inputs_from_prompt,
    expected_result,
    heldout_cases,
    numeric_guard_output,
    parse_json_object,
    repair_schema_keys,
    selected_contract_ids,
    validate,
)


def _all_contract_ids():
    class Args:
        contracts = ["all"]

    return selected_contract_ids(Args())


def test_parse_json_object_accepts_fenced_or_inline_plan():
    fenced = '```json\n{"tool":"ops_capacity_v1","input":{"f7":100,"q2":2,"m9":25,"r4":1,"z6":3}}\n```'
    inline = 'plan: {"tool":"stock_reorder_v1","input":{"a8":100,"n3":40,"k5":10,"r9":20}}'

    assert parse_json_object(fenced)["input"]["f7"] == 100
    assert parse_json_object(inline)["input"]["k5"] == 10


def test_execute_plan_uses_only_structured_inputs_for_capacity():
    case = heldout_cases(["mira_capacity"])[0]
    plan = {"tool": "ops_capacity_v1", "input": {"f7": 1260, "q2": 6, "m9": 35, "r4": 4, "z6": 8}}

    assert execute_plan(case, plan) == {
        "required_operators": 6,
        "operator_gap": 2,
        "risk": "amber",
        "cap_exceeded": False,
    }
    assert execute_plan(case, {"tool": "wrong", "input": plan["input"]}) is None


def test_execute_plan_uses_only_structured_inputs_for_reorder():
    case = heldout_cases(["novastock_reorder"])[0]
    plan = {"tool": "stock_reorder_v1", "input": {"a8": 115, "n3": 70, "k5": 20, "r9": 30}}

    assert execute_plan(case, plan) == {
        "order_units": 75,
        "order_packs": 4,
        "post_order_units": 150,
        "risk": "amber",
    }


def test_validate_scores_exact_plan_and_penalizes_wrong_mapping():
    case = heldout_cases(["mira_capacity"])[0]
    exact = '{"tool":"ops_capacity_v1","input":{"f7":1260,"q2":6,"m9":35,"r4":4,"z6":8}}'
    wrong = '{"tool":"ops_capacity_v1","input":{"f7":6,"q2":1260,"m9":35,"r4":4,"z6":8}}'

    exact_validation = validate(case, exact)
    wrong_validation = validate(case, wrong)

    assert exact_validation["passed"] is True
    assert exact_validation["tool_result"] == expected_result(case)
    assert wrong_validation["passed"] is False
    assert wrong_validation["score"] < exact_validation["score"]


def test_schema_repair_fixes_key_drift_but_not_value_drift():
    case = heldout_cases(["mira_capacity"])[0]
    drifted = '{"tool":"ops_capacity_v1","input":{"f1260":1260,"q6":6,"m35":35,"r4":4,"z8":8}}'
    wrong_values = '{"tool":"ops_capacity_v1","input":{"f1260":6,"q6":1260,"m35":35,"r4":4,"z8":8}}'

    repaired = validate(case, drifted, repair_schema=True)
    wrong = validate(case, wrong_values, repair_schema=True)

    assert repaired["passed"] is True
    assert wrong["passed"] is False
    assert wrong["score"] < repaired["score"]


def test_numeric_guard_extracts_prompt_numbers_and_corrects_values():
    case = heldout_cases(["novastock_reorder"])[4]
    wrong = '{"tool":"stock_reorder_v1","input":{"a8":280,"n3":140,"k5":35,"r9":80}}'

    guarded_output, meta = numeric_guard_output(case, wrong)
    guarded = validate(case, guarded_output)

    assert meta["numeric_guard_applied"] is True
    assert extract_numeric_inputs_from_prompt(case) == {"a8": 240, "n3": 140, "k5": 35, "r9": 80}
    assert guarded["passed"] is True


def test_numeric_guard_handles_capacity_commas_and_singular_bench_live():
    cases = heldout_cases(["mira_capacity"])
    rush = next(case for case in cases if case["id"].endswith("holdout_006"))
    noon = next(case for case in cases if case["id"].endswith("holdout_012"))

    assert extract_numeric_inputs_from_prompt(rush)["r4"] == 5
    assert extract_numeric_inputs_from_prompt(rush)["q2"] == 6
    assert extract_numeric_inputs_from_prompt(noon)["r4"] == 1


def test_numeric_guard_does_not_invent_missing_plan():
    case = heldout_cases(["mira_capacity"])[0]

    guarded_output, meta = numeric_guard_output(case, "not json")

    assert guarded_output == "not json"
    assert meta["numeric_guard_applied"] is False


def test_all_contracts_have_distinct_heldout_cases_and_schema():
    cases = heldout_cases(_all_contract_ids())

    assert len(cases) == 24
    assert {case["contract_id"] for case in cases} == set(CONTRACTS)
    assert CONTRACTS["mira_capacity"]["schema"] != CONTRACTS["novastock_reorder"]["schema"]
    assert repair_schema_keys(CONTRACTS["novastock_reorder"], {"input": {"a75": 75}})["input"]["a8"] == 75
