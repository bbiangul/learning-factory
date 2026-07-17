"""Deterministic, bounded evaluation for generated Python functions.

The test contract is data, not executable code: an entry-point name plus JSON
arguments and expected JSON values. Candidate source is AST-checked before it is
run in an isolated, resource-limited subprocess. This is a validator, not a
general-purpose Python sandbox, and intentionally supports only small pure
functions over JSON-compatible values.
"""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


MAX_SOURCE_CHARS = 16_000
MAX_AST_NODES = 1_500
MAX_TEST_CASES = 64
MAX_TEST_JSON_CHARS = 96_000
ALLOWED_BUILTINS = frozenset({
    "abs", "all", "any", "bool", "dict", "enumerate", "float", "int",
    "len", "list", "max", "min", "range", "reversed", "round", "set",
    "sorted", "str", "sum", "tuple", "zip",
})
ALLOWED_METHODS = frozenset({
    "append", "clear", "copy", "count", "extend", "index", "insert", "pop",
    "remove", "reverse", "sort",
})
DENIED_NODE_TYPES = (
    ast.AsyncFunctionDef, ast.Await, ast.ClassDef, ast.Delete, ast.Global,
    ast.Import, ast.ImportFrom, ast.Lambda, ast.Nonlocal, ast.Raise, ast.Try,
    ast.With, ast.AsyncWith, ast.Yield, ast.YieldFrom,
)


class CodeValidationError(ValueError):
    """Candidate code or its data-only test contract is outside the safe subset."""


def extract_python_code(answer: str) -> str:
    """Extract one Python block, or accept a bare function definition."""
    if not isinstance(answer, str) or not answer.strip():
        raise CodeValidationError("empty code answer")
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", answer, re.I | re.S)
    if blocks:
        code = blocks[-1].strip()
    else:
        code = answer.strip()
        if not re.match(r"^(?:def\s|#[^\n]*\n\s*def\s)", code):
            raise CodeValidationError("answer must contain a Python function")
    if len(code) > MAX_SOURCE_CHARS:
        raise CodeValidationError("candidate source is too large")
    return code


def _validate_source(code: str, entry_point: str) -> ast.Module:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", entry_point or ""):
        raise CodeValidationError("invalid Python entry point")
    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError as exc:
        raise CodeValidationError(f"candidate syntax error: {exc.msg}") from exc
    nodes = list(ast.walk(tree))
    if len(nodes) > MAX_AST_NODES:
        raise CodeValidationError("candidate program is too large")
    functions = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    if entry_point not in functions:
        raise CodeValidationError(f"candidate must define {entry_point}")
    for node in nodes:
        if isinstance(node, DENIED_NODE_TYPES):
            raise CodeValidationError(f"unsupported Python construct: {type(node).__name__}")
    for top in tree.body:
        if isinstance(top, ast.FunctionDef):
            continue
        if isinstance(top, ast.Expr) and isinstance(top.value, ast.Constant) \
                and isinstance(top.value.value, str):
            continue
        raise CodeValidationError("only function definitions are allowed at module scope")
    for node in nodes:
        if isinstance(node, ast.Name) and "__" in node.id:
            raise CodeValidationError("dunder names are forbidden")
        if isinstance(node, ast.Attribute):
            if node.attr not in ALLOWED_METHODS or not isinstance(node.value, ast.Name):
                raise CodeValidationError(f"method {node.attr!r} is not allowed")
        if isinstance(node, ast.Call):
            if any(keyword.arg is None for keyword in node.keywords):
                raise CodeValidationError("expanded keyword arguments are not allowed")
            if any(isinstance(arg, ast.Starred) for arg in node.args):
                raise CodeValidationError("expanded positional arguments are not allowed")
            if isinstance(node.func, ast.Name):
                if node.func.id not in ALLOWED_BUILTINS and node.func.id not in functions:
                    raise CodeValidationError(f"call to {node.func.id!r} is not allowed")
            elif not isinstance(node.func, ast.Attribute):
                raise CodeValidationError("dynamic calls are not allowed")
    return tree


def _validate_contract(entry_point: str, cases: Any) -> list[dict[str, Any]]:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", entry_point or ""):
        raise CodeValidationError("invalid Python entry point")
    if not isinstance(cases, list) or not 1 <= len(cases) <= MAX_TEST_CASES:
        raise CodeValidationError(f"python test contract needs 1-{MAX_TEST_CASES} cases")
    clean: list[dict[str, Any]] = []
    for index, case in enumerate(cases):
        if not isinstance(case, dict) or set(case) != {"args", "expected"}:
            raise CodeValidationError(f"test case {index + 1} needs only args and expected")
        if not isinstance(case["args"], list):
            raise CodeValidationError(f"test case {index + 1} args must be a list")
        try:
            encoded = json.dumps(case, allow_nan=False, separators=(",", ":"))
        except (TypeError, ValueError) as exc:
            raise CodeValidationError(f"test case {index + 1} is not JSON-compatible") from exc
        clean.append(json.loads(encoded))
    if len(json.dumps(clean, separators=(",", ":"))) > MAX_TEST_JSON_CHARS:
        raise CodeValidationError("python test contract is too large")
    return clean


def run_python_function_tests(answer: str, *, entry_point: str,
                              cases: list[dict[str, Any]], timeout_s: float = 6.0) -> dict[str, Any]:
    """Execute a pure candidate function against hidden, data-only cases."""
    try:
        code = extract_python_code(answer)
        _validate_source(code, entry_point)
        clean_cases = _validate_contract(entry_point, cases)
    except CodeValidationError as exc:
        return {"passed": False, "pass_count": 0,
                "total": len(cases) if isinstance(cases, list) else 0,
                "error": str(exc), "failures": []}

    case_json = json.dumps(clean_cases, ensure_ascii=True, separators=(",", ":"))
    wrapper = (
        "import json, resource\n"
        "try:\n"
        " resource.setrlimit(resource.RLIMIT_CPU,(4,4))\n"
        " resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576))\n"
        " resource.setrlimit(resource.RLIMIT_NOFILE,(16,16))\n"
        "except Exception:\n pass\n"
        + code + "\n"
        + f"_cases=json.loads({case_json!r})\n"
        + "_rows=[]\n"
        + "for _i,_case in enumerate(_cases):\n"
        + " try:\n"
        + f"  _actual={entry_point}(*_case['args'])\n"
        + "  _encoded=json.loads(json.dumps(_actual,allow_nan=False))\n"
        + "  _ok=_encoded==_case['expected']\n"
        + "  _rows.append({'index':_i,'passed':_ok,'actual':_encoded})\n"
        + " except Exception as _exc:\n"
        + "  _rows.append({'index':_i,'passed':False,'error':type(_exc).__name__})\n"
        + "print(json.dumps({'rows':_rows},separators=(',',':')))\n"
    )
    with tempfile.TemporaryDirectory(prefix="core_code_eval_") as work:
        path = Path(work) / "candidate.py"
        path.write_text(wrapper)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-S", str(path)], cwd=work,
                env={"PYTHONHASHSEED": "0", "PATH": os.environ.get("PATH", "")},
                capture_output=True, text=True, timeout=max(1.0, min(timeout_s, 12.0)),
            )
        except subprocess.TimeoutExpired:
            return {"passed": False, "pass_count": 0, "total": len(clean_cases),
                    "error": "candidate timed out", "failures": []}
        if proc.returncode != 0:
            return {"passed": False, "pass_count": 0, "total": len(clean_cases),
                    "error": "candidate process failed", "failures": []}
        try:
            payload = json.loads((proc.stdout or "").strip().splitlines()[-1])
            rows = payload["rows"]
        except (IndexError, KeyError, TypeError, json.JSONDecodeError):
            return {"passed": False, "pass_count": 0, "total": len(clean_cases),
                    "error": "candidate returned invalid test output", "failures": []}
    pass_count = sum(bool(row.get("passed")) for row in rows)
    failures = []
    for row in rows:
        if row.get("passed"):
            continue
        item = {"index": row.get("index"), "expected": clean_cases[row["index"]]["expected"]}
        if "actual" in row:
            item["actual"] = row["actual"]
        if "error" in row:
            item["error"] = row["error"]
        failures.append(item)
        if len(failures) >= 5:
            break
    return {"passed": pass_count == len(clean_cases), "pass_count": pass_count,
            "total": len(clean_cases), "failures": failures}
