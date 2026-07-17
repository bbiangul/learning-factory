from learning_core.learning.code_eval import run_python_function_tests
from learning_core.learning.evaluator import (
    Judge,
    grade_eval_case,
    visible_assistant_answer,
)


CASES = [
    {"args": [[1, 2, 3]], "expected": [2, 4, 6]},
    {"args": [[]], "expected": []},
    {"args": [[-2, 0, 5]], "expected": [-4, 0, 10]},
]


def test_python_function_contract_executes_hidden_json_cases():
    answer = """```python
def transform(values):
    return [value * 2 for value in values]
```"""
    result = run_python_function_tests(answer, entry_point="transform", cases=CASES)
    assert result == {"passed": True, "pass_count": 3, "total": 3, "failures": []}


def test_python_function_contract_reports_semantic_failures():
    answer = """```python
def transform(values):
    return [value + 2 for value in values]
```"""
    result = run_python_function_tests(answer, entry_point="transform", cases=CASES)
    assert result["passed"] is False
    assert result["pass_count"] == 1
    assert result["failures"][0]["expected"] == [2, 4, 6]


def test_python_function_contract_rejects_io_imports_and_dynamic_calls():
    imported = """```python
import os
def transform(values):
    return values
```"""
    assert "Import" in run_python_function_tests(
        imported, entry_point="transform", cases=CASES,
    )["error"]

    opened = """```python
def transform(values):
    open('/tmp/not-allowed', 'w')
    return values
```"""
    assert "open" in run_python_function_tests(
        opened, entry_point="transform", cases=CASES,
    )["error"]


def test_python_test_contract_integrates_with_inner_and_north_star_graders():
    answer = """```python
def transform(values):
    out = []
    for value in values:
        out.append(value * 2)
    return out
```"""
    criteria = {"kind": "python_tests", "entry_point": "transform", "cases": CASES}
    assert grade_eval_case(answer, criteria)
    judge = Judge()
    assert judge.score(answer, "", {"python_tests": {
        "entry_point": "transform", "cases": CASES,
    }}) == 1.0


def test_python_test_score_gives_partial_credit_per_hidden_case():
    answer = """```python
def transform(values):
    if not values:
        return []
    return values
```"""
    score = Judge().score(answer, "", {"python_tests": {
        "entry_point": "transform", "cases": CASES,
    }})
    assert score == 1 / 3


def test_gdpval_task_evidence_keeps_bounded_completion_and_digest(tmp_path):
    import json

    from learning_core.db import Database
    from learning_core.learning.evaluator import GdpvalGrader

    db = Database(tmp_path / "evidence.db", embed_dim=8)
    pack = db.create_domain_pack("code evidence")
    db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
        "VALUES (?,?,?,?)",
        (pack, "Write it.", "", json.dumps({"python_tests": {
            "entry_point": "transform", "cases": CASES,
        }})),
    )
    db.conn.commit()
    answer = "```python\ndef transform(values):\n return [x * 2 for x in values]\n```"
    result = GdpvalGrader().score(db, pack, lambda prompt: answer)
    task = result["per_task"][0]
    assert task["score"] == 1.0
    assert task["answer"] == answer
    assert len(task["answer_sha256"]) == 64
    assert task["answer_truncated"] is False
    db.close()


def test_owner_challenge_uses_short_generation_budget(tmp_path):
    import json

    from learning_core.db import Database
    from learning_core.learning.evaluator import GdpvalGrader

    db = Database(tmp_path / "owner-challenge.db", embed_dim=8)
    pack = db.create_domain_pack("owner challenge")
    db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
        "VALUES (?,?,?,?)",
        (pack, "Is it optional?", "It is optional.", json.dumps({
            "keywords": ["optional"], "author": "owner_challenge",
        })),
    )
    db.conn.commit()
    calls = []

    def answer(prompt, max_new_tokens=None):
        calls.append((prompt, max_new_tokens))
        return "It is optional."

    result = GdpvalGrader().score(db, pack, answer)
    assert result["score"] == 1.0
    assert calls == [("Is it optional?", 256)]
    db.close()


def test_hidden_thought_trace_is_not_scored_as_a_deliverable():
    unfinished = (
        "<|channel>thought\nThe prompt says optional and not mandatory, "
        "so I should answer with those keywords."
    )
    assert visible_assistant_answer(unfinished) == ""
    assert Judge().score(
        unfinished, "", {"keywords": ["optional", "not mandatory"]},
    ) == 0.0
    assert not grade_eval_case(
        unfinished, {"kind": "contains", "all": ["optional"]},
    )


def test_final_channel_is_scored_without_hidden_thought():
    completion = (
        "<|channel>thought\nI considered saying mandatory.\n"
        "<|channel>final\nThe visit is optional."
    )
    assert visible_assistant_answer(completion) == "The visit is optional."
    assert Judge().score(completion, "", {"keywords": ["optional"]}) == 1.0
    assert Judge().score(completion, "", {"keywords": ["mandatory"]}) == 0.0


def test_closed_think_envelope_keeps_only_visible_answer():
    completion = "<think>Maybe mandatory.</think>It is optional."
    assert visible_assistant_answer(completion) == "It is optional."
    assert Judge().score(completion, "", {"keywords": ["mandatory"]}) == 0.0
    assert Judge().score(completion, "", {"keywords": ["optional"]}) == 1.0
