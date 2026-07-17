from learning_core.learning.evaluator import Judge, grade_eval_case
from learning_core.learning.repository_eval import run_python_repository_tests


FILES = {
    "novapkg/__init__.py": "\n",
    "novapkg/primitives.py": "def double(values):\n    return [x * 2 for x in values]\n",
    "novapkg/policy.py": (
        "from .primitives import double\n\n"
        "def identity_policy(values):\n    return list(values)\n"
    ),
    "novapkg/service.py": (
        "from .policy import identity_policy\n\n"
        "def identity(values):\n"
        "    out = identity_policy(values)\n"
        "    return {\"endpoint\": \"identity\", \"values\": out, \"count\": len(out)}\n"
    ),
}
ALLOWED = ["novapkg/policy.py", "novapkg/service.py"]
CASES = [
    {"args": [[1, 3]], "expected": {"endpoint": "scaled", "values": [2, 6], "count": 2}},
    {"args": [[]], "expected": {"endpoint": "scaled", "values": [], "count": 0}},
]
ANSWER = '''FILE: novapkg/policy.py
```python
from .primitives import double


def identity_policy(values):
    return list(values)


def scaled_policy(values):
    return double(values)
```

FILE: novapkg/service.py
```python
from .policy import identity_policy, scaled_policy


def identity(values):
    out = identity_policy(values)
    return {"endpoint": "identity", "values": out, "count": len(out)}


def scaled(values):
    out = scaled_policy(values)
    return {"endpoint": "scaled", "values": out, "count": len(out)}
```
'''


def _contract():
    return {"files": FILES, "allowed_paths": ALLOWED,
            "entry_point": "novapkg.service:scaled", "cases": CASES}


def test_repository_contract_applies_two_files_and_runs_hidden_cases():
    result = run_python_repository_tests(ANSWER, **_contract())
    assert result == {
        "passed": True, "pass_count": 2, "total": 2,
        "files_changed": ["novapkg/policy.py", "novapkg/service.py"], "failures": [],
    }


def test_repository_contract_reports_missing_cross_file_edit():
    one_file = ANSWER.split("FILE: novapkg/service.py", 1)[0]
    result = run_python_repository_tests(one_file, **_contract())
    assert result["passed"] is False
    assert result["pass_count"] == 0
    assert result["error"] == "repository process failed"


def test_repository_contract_rejects_path_escape_and_unsafe_calls():
    escaped = "FILE: ../outside.py\n```python\ndef bad():\n    return 1\n```"
    assert "invalid repository path" in run_python_repository_tests(
        escaped, **_contract(),
    )["error"]

    unsafe = '''FILE: novapkg/service.py
```python
from .policy import identity_policy
def scaled(values):
    open("stolen", "w")
    return values
```
'''
    assert "open" in run_python_repository_tests(unsafe, **_contract())["error"]


def test_repository_contract_integrates_with_inner_and_north_star_graders():
    contract = _contract()
    assert grade_eval_case(ANSWER, {"kind": "python_repository_tests", **contract})
    assert Judge().score(ANSWER, "", {"python_repository_tests": contract}) == 1.0
