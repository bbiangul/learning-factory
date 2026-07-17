"""Bounded executable evaluation for small generated Python repository edits.

Candidates replace only explicitly allowlisted files using ``FILE: path`` fenced
blocks. Every resulting module is AST-checked before a trusted data-only harness
imports one entry point in a resource-limited isolated subprocess. This is a
validator for tiny pure-Python repositories, not a general sandbox.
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


MAX_ANSWER_CHARS = 64_000
MAX_FILES = 12
MAX_FILE_CHARS = 32_000
MAX_REPOSITORY_CHARS = 160_000
MAX_AST_NODES_PER_FILE = 2_500
MAX_TEST_CASES = 48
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
    ast.Import, ast.Lambda, ast.Nonlocal, ast.Raise, ast.Try, ast.With,
    ast.AsyncWith, ast.Yield, ast.YieldFrom,
)
_PATH_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]*/(?:[A-Za-z][A-Za-z0-9_]*/)*"
                      r"(?:__init__|[A-Za-z][A-Za-z0-9_]*)\.py")


class RepositoryValidationError(ValueError):
    """Candidate edit or repository test contract is outside the safe subset."""


def extract_file_replacements(answer: str) -> dict[str, str]:
    """Parse explicit full-file replacement blocks from a model answer."""
    if not isinstance(answer, str) or not answer.strip():
        raise RepositoryValidationError("empty repository answer")
    if len(answer) > MAX_ANSWER_CHARS:
        raise RepositoryValidationError("repository answer is too large")
    matches = re.findall(
        r"(?:^|\n)FILE:\s*([^\n]+?)\s*\n```(?:python|py)\s*\n(.*?)```",
        answer, re.I | re.S,
    )
    if not matches:
        raise RepositoryValidationError(
            "answer needs FILE: package/module.py followed by a Python block"
        )
    replacements: dict[str, str] = {}
    for raw_path, raw_source in matches:
        path = raw_path.strip()
        source = raw_source.strip() + "\n"
        if not _PATH_RE.fullmatch(path) or ".." in path:
            raise RepositoryValidationError(f"invalid repository path: {path!r}")
        if path in replacements:
            raise RepositoryValidationError(f"duplicate replacement path: {path}")
        if not source.strip() or len(source) > MAX_FILE_CHARS:
            raise RepositoryValidationError(f"invalid replacement size for {path}")
        replacements[path] = source
    return replacements


def _validate_cases(cases: Any) -> list[dict[str, Any]]:
    if not isinstance(cases, list) or not 1 <= len(cases) <= MAX_TEST_CASES:
        raise RepositoryValidationError(
            f"repository test contract needs 1-{MAX_TEST_CASES} cases"
        )
    clean = []
    for index, case in enumerate(cases):
        if not isinstance(case, dict) or set(case) != {"args", "expected"}:
            raise RepositoryValidationError(
                f"test case {index + 1} needs only args and expected"
            )
        if not isinstance(case["args"], list):
            raise RepositoryValidationError(f"test case {index + 1} args must be a list")
        try:
            encoded = json.dumps(case, allow_nan=False, separators=(",", ":"))
        except (TypeError, ValueError) as exc:
            raise RepositoryValidationError(
                f"test case {index + 1} is not JSON-compatible"
            ) from exc
        clean.append(json.loads(encoded))
    if len(json.dumps(clean, separators=(",", ":"))) > MAX_TEST_JSON_CHARS:
        raise RepositoryValidationError("repository test contract is too large")
    return clean


def _validate_contract(files: Any, allowed_paths: Any, entry_point: str,
                       cases: Any) -> tuple[dict[str, str], set[str], str, str, list[dict]]:
    if not isinstance(files, dict) or not 1 <= len(files) <= MAX_FILES:
        raise RepositoryValidationError(f"repository needs 1-{MAX_FILES} source files")
    clean_files: dict[str, str] = {}
    for path, source in files.items():
        if not isinstance(path, str) or not _PATH_RE.fullmatch(path) or ".." in path:
            raise RepositoryValidationError(f"invalid base repository path: {path!r}")
        if not isinstance(source, str) or len(source) > MAX_FILE_CHARS:
            raise RepositoryValidationError(f"invalid base source for {path}")
        clean_files[path] = source
    if sum(len(value) for value in clean_files.values()) > MAX_REPOSITORY_CHARS:
        raise RepositoryValidationError("base repository is too large")
    if not isinstance(allowed_paths, list) or not allowed_paths:
        raise RepositoryValidationError("allowed_paths must be a non-empty list")
    allowed = set(allowed_paths)
    if len(allowed) != len(allowed_paths) or not allowed <= set(clean_files):
        raise RepositoryValidationError("allowed_paths must be unique base repository files")
    match = re.fullmatch(
        r"([A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*):"
        r"([A-Za-z][A-Za-z0-9_]*)", entry_point or "",
    )
    if not match:
        raise RepositoryValidationError("entry_point must be package.module:function")
    module, function = match.groups()
    module_path = module.replace(".", "/") + ".py"
    if module_path not in clean_files:
        raise RepositoryValidationError("entry-point module is absent from repository")
    return clean_files, allowed, module, function, _validate_cases(cases)


def _validate_module(path: str, source: str, repository_paths: set[str]) -> None:
    try:
        tree = ast.parse(source, filename=path, mode="exec")
    except SyntaxError as exc:
        raise RepositoryValidationError(f"syntax error in {path}: {exc.msg}") from exc
    nodes = list(ast.walk(tree))
    if len(nodes) > MAX_AST_NODES_PER_FILE:
        raise RepositoryValidationError(f"module is too large: {path}")
    package = path.split("/", 1)[0]
    known_modules = {
        item[:-3].replace("/", ".") for item in repository_paths if item.endswith(".py")
    }
    defined = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    imported: set[str] = set()
    for top in tree.body:
        if isinstance(top, ast.FunctionDef):
            continue
        if isinstance(top, ast.Expr) and isinstance(top.value, ast.Constant) \
                and isinstance(top.value.value, str):
            continue
        if isinstance(top, ast.ImportFrom):
            if top.level != 1 or not top.module:
                raise RepositoryValidationError(f"only relative internal imports allowed in {path}")
            target = f"{package}.{top.module}"
            if target not in known_modules:
                raise RepositoryValidationError(f"unknown internal module in {path}: {top.module}")
            for alias in top.names:
                if alias.name == "*" or "__" in alias.name or alias.asname:
                    raise RepositoryValidationError(f"unsupported internal import in {path}")
                imported.add(alias.name)
            continue
        raise RepositoryValidationError(f"unsupported module-level statement in {path}")
    callable_names = ALLOWED_BUILTINS | defined | imported
    for node in nodes:
        if isinstance(node, DENIED_NODE_TYPES):
            raise RepositoryValidationError(
                f"unsupported construct in {path}: {type(node).__name__}"
            )
        if isinstance(node, ast.Name) and "__" in node.id:
            raise RepositoryValidationError(f"dunder name forbidden in {path}")
        if isinstance(node, ast.Attribute):
            if node.attr not in ALLOWED_METHODS or not isinstance(node.value, ast.Name):
                raise RepositoryValidationError(
                    f"method {node.attr!r} is not allowed in {path}"
                )
        if isinstance(node, ast.Call):
            if any(keyword.arg is None for keyword in node.keywords) or any(
                    isinstance(arg, ast.Starred) for arg in node.args):
                raise RepositoryValidationError(f"expanded call arguments forbidden in {path}")
            if isinstance(node.func, ast.Name):
                if node.func.id not in callable_names:
                    raise RepositoryValidationError(
                        f"call to {node.func.id!r} is not allowed in {path}"
                    )
            elif not isinstance(node.func, ast.Attribute):
                raise RepositoryValidationError(f"dynamic call forbidden in {path}")


def run_python_repository_tests(
        answer: str, *, files: dict[str, str], allowed_paths: list[str],
        entry_point: str, cases: list[dict[str, Any]], timeout_s: float = 8.0) -> dict[str, Any]:
    """Apply bounded full-file replacements and execute hidden integration cases."""
    try:
        clean_files, allowed, module, function, clean_cases = _validate_contract(
            files, allowed_paths, entry_point, cases,
        )
        replacements = extract_file_replacements(answer)
        if not set(replacements) <= allowed:
            extra = sorted(set(replacements) - allowed)
            raise RepositoryValidationError(f"replacement path is not allowlisted: {extra}")
        result_files = {**clean_files, **replacements}
        for path, source in result_files.items():
            _validate_module(path, source, set(result_files))
    except RepositoryValidationError as exc:
        return {"passed": False, "pass_count": 0,
                "total": len(cases) if isinstance(cases, list) else 0,
                "files_changed": [], "error": str(exc), "failures": []}

    case_json = json.dumps(clean_cases, ensure_ascii=True, separators=(",", ":"))
    wrapper = (
        "import importlib,json,resource,sys\n"
        "try:\n"
        " resource.setrlimit(resource.RLIMIT_CPU,(5,5))\n"
        " resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576))\n"
        " resource.setrlimit(resource.RLIMIT_NOFILE,(16,16))\n"
        "except Exception:\n pass\n"
        "sys.path.insert(0,sys.argv[1])\n"
        f"_fn=getattr(importlib.import_module({module!r}),{function!r})\n"
        f"_cases=json.loads({case_json!r})\n"
        "_rows=[]\n"
        "for _i,_case in enumerate(_cases):\n"
        " try:\n"
        "  _actual=_fn(*_case['args'])\n"
        "  _encoded=json.loads(json.dumps(_actual,allow_nan=False))\n"
        "  _ok=_encoded==_case['expected']\n"
        "  _rows.append({'index':_i,'passed':_ok,'actual':_encoded})\n"
        " except Exception as _exc:\n"
        "  _rows.append({'index':_i,'passed':False,'error':type(_exc).__name__})\n"
        "print(json.dumps({'rows':_rows},separators=(',',':')))\n"
    )
    with tempfile.TemporaryDirectory(prefix="core_repo_eval_") as work:
        root = Path(work) / "repo"
        root.mkdir()
        for path, source in result_files.items():
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source)
        harness = Path(work) / "harness.py"
        harness.write_text(wrapper)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-S", str(harness), str(root)],
                cwd=work, env={"PYTHONHASHSEED": "0", "PATH": os.environ.get("PATH", "")},
                capture_output=True, text=True, timeout=max(1.0, min(timeout_s, 15.0)),
            )
        except subprocess.TimeoutExpired:
            return {"passed": False, "pass_count": 0, "total": len(clean_cases),
                    "files_changed": sorted(replacements), "error": "repository timed out",
                    "failures": []}
        if proc.returncode != 0:
            return {"passed": False, "pass_count": 0, "total": len(clean_cases),
                    "files_changed": sorted(replacements),
                    "error": "repository process failed", "failures": []}
        try:
            rows = json.loads((proc.stdout or "").strip().splitlines()[-1])["rows"]
        except (IndexError, KeyError, TypeError, json.JSONDecodeError):
            return {"passed": False, "pass_count": 0, "total": len(clean_cases),
                    "files_changed": sorted(replacements),
                    "error": "repository returned invalid test output", "failures": []}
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
            "total": len(clean_cases), "files_changed": sorted(replacements),
            "failures": failures}
