import json

import pytest

from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                  ModelConfig, Settings)
from learning_core.engine import Engine
from learning_core.learning.formula_skill import (
    FormulaSpecError, compile_formula_spec, evaluate_expression,
    execute_formula_spec, validate_formula_spec,
)
from learning_core.learning.toolkit import run_tool


EXPR = {
    "op": "round",
    "args": [
        {"op": "mul", "args": [
            {"op": "if", "args": [
                {"field": "vent"},
                {"op": "sub", "args": [
                    {"op": "mul", "args": [{"field": "temperature"}, 0.5]}, 2,
                ]},
                {"op": "add", "args": [
                    {"op": "mul", "args": [{"field": "temperature"}, 0.5]}, 3,
                ]},
            ]},
            {"op": "if", "args": [
                {"op": "eq", "args": [{"field": "grade"}, "red"]}, 1.2, 0.8,
            ]},
        ]},
        2,
    ],
}


def _spec():
    return {
        "fields": [
            {"name": "grade", "type": "enum", "values": ["red", "blue"]},
            {"name": "temperature", "type": "number"},
            {"name": "vent", "type": "bool"},
        ],
        "expression": EXPR,
        "unit": "qet",
        "output_label": "Calyx index",
        "tolerance": 0.001,
    }


def test_bounded_expression_validates_and_evaluates_conditionals():
    clean = validate_formula_spec(_spec())
    assert evaluate_expression(clean["expression"], {
        "grade": "red", "temperature": 20.0, "vent": False,
    }) == 15.6
    assert evaluate_expression(clean["expression"], {
        "grade": "blue", "temperature": 20.0, "vent": True,
    }) == 6.4
    assert evaluate_expression({"op": "add", "args": [1, 2, 3, 4]}, {}) == 10
    assert evaluate_expression({"op": "mul", "args": [2, 3, 4]}, {}) == 24


def test_formula_executor_extracts_named_values_and_formats_tool_result():
    question = "Calyx record: vent=false, temperature=20.0, grade=red. Calculate it."
    result = execute_formula_spec(_spec(), question)
    assert result["ok"] and result["value"] == 15.6
    tool = {"kind": "formula_expr", "spec": _spec()}
    routed = run_tool(tool, question)
    assert routed["ok"]
    assert routed["value"] == "ANSWER: Calyx index = 15.6 qet"

    compact = execute_formula_spec(_spec(), "Calyx sensors [G:red, T:20.0, V:false]")
    assert compact["ok"] and compact["value"] == 15.6


def test_compiler_proposal_has_no_authority_until_all_examples_pass():
    examples = [
        {"inputs": {"grade": "red", "temperature": 20.0, "vent": False},
         "expected": 15.6},
        {"inputs": {"grade": "blue", "temperature": 20.0, "vent": True},
         "expected": 6.4},
        {"inputs": {"grade": "red", "temperature": 30.0, "vent": True},
         "expected": 15.6},
    ]
    generator = lambda prompt, **kw: json.dumps({"expression": EXPR})
    learned = compile_formula_spec(
        "Calyx uses temperature, vent adjustment, then a grade multiplier.",
        examples, generator, unit="qet", output_label="Calyx index", tolerance=0.001,
    )
    assert learned["verification"] == {"passed": 3, "total": 3}

    calls = {"n": 0}
    def wrong(prompt, **kw):
        calls["n"] += 1
        return json.dumps({"expression": {"op": "add", "args": [
            {"field": "temperature"},
            {"op": "if", "args": [{"field": "vent"}, 1,
                                     {"op": "if", "args": [
                                         {"op": "eq", "args": [{"field": "grade"}, "red"]},
                                         2, 3,
                                     ]}]},
        ]}})
    with pytest.raises(FormulaSpecError, match="rejected"):
        compile_formula_spec("A deliberately wrong Calyx candidate source card.",
                             examples, wrong, retries=2)
    assert calls["n"] == 3


def test_same_bounded_engine_can_compile_a_text_decision():
    expression = {"op": "if", "args": [
        {"op": "or", "args": [
            {"op": "gt", "args": [{"field": "score"}, 10]},
            {"field": "override"},
        ]},
        "RED",
        "GREEN",
    ]}
    examples = [
        {"inputs": {"score": 5, "override": False}, "expected": "GREEN"},
        {"inputs": {"score": 11, "override": False}, "expected": "RED"},
        {"inputs": {"score": 2, "override": True}, "expected": "RED"},
    ]
    learned = compile_formula_spec(
        "The private decision is RED above ten or under an override; otherwise GREEN.",
        examples, lambda prompt, **kw: json.dumps({"expression": expression}),
        output_type="text", output_label="decision",
    )
    assert learned["output_type"] == "text"
    assert learned["verification"] == {"passed": 3, "total": 3}
    result = run_tool(
        {"kind": "formula_expr", "spec": learned},
        "Apply it with score=7, override=false.",
    )
    assert result["ok"] and result["value"] == "ANSWER: decision = GREEN"


def test_engine_installs_and_executes_formula_tool_without_domain_branch(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "core.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    pack = engine.db.create_domain_pack("arbitrary")
    installed = engine.install_formula_tool(
        pack, name="Calyx index", spec=_spec(), triggers=["calyx", "temperature"],
    )
    assert installed["kind"] == "formula_expr"
    row = engine.db.conn.execute(
        "SELECT kind FROM learned_tool WHERE id=?", (installed["tool_id"],)
    ).fetchone()
    assert row["kind"] == "formula_expr"

    answer = engine.ask(
        "Calculate the Calyx index with grade=red, temperature=20.0, vent=false.",
        domain_pack_id=pack,
    )
    assert answer["route"] == "tool"
    assert answer["answer"] == "ANSWER: Calyx index = 15.6 qet"
    assert answer["grounding"]["level"] == "tool_executed"

    unknown = engine.ask(
        "Calculate the undefined Sable index with grade=red, temperature=20.0, vent=false.",
        domain_pack_id=pack,
    )
    assert unknown["route"] == "knowledge_scope_guard"
    assert "Sable" in unknown["answer"] and "UNKNOWN" in unknown["answer"]
    engine.close()
