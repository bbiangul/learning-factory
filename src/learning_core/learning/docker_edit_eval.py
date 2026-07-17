"""Bounded Docker evaluation for exact search/replace repository edits.

Unified diffs mix two abilities: choosing the right code change and reproducing
line numbers/hunk syntax.  This evaluator keeps the same locked-fixture and
Docker-test contract as :mod:`docker_patch_eval`, but accepts a smaller,
domain-neutral edit language::

    FILE: pkg/value.py
    <<<<<<< FIND
    VALUE = 1
    =======
    VALUE = 2
    >>>>>>> REPLACE

Every FIND must occur exactly once at the point it is applied.  Edits are
sequential, so later blocks may deliberately target text created by an earlier
block.  Model output can never select a path outside the explicit allowlist.
"""
from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Any

from .docker_patch_eval import (
    MAX_ANSWER_CHARS,
    MAX_FILES,
    DockerPatchValidationError,
    _IMAGE_ID_RE,
    _IMAGE_RE,
    _inspect_image_id,
    _resolve_fixture,
    _run_in_docker,
    _safe_relative_path,
    _validate_commands,
    _validate_pythonpath,
)


MAX_EDIT_BYTES = 48_000
MAX_EDIT_BLOCKS = 32
_FILE_PREFIX = "FILE: "
_FIND_MARKER = "<<<<<<< FIND"
_DIVIDER = "======="
_REPLACE_MARKER = ">>>>>>> REPLACE"


def _extract_body(answer: str) -> str:
    if not isinstance(answer, str) or not answer.strip():
        raise DockerPatchValidationError("empty edit answer")
    if len(answer) > MAX_ANSWER_CHARS:
        raise DockerPatchValidationError("edit answer is too large")
    fences: list[str] = []
    cursor = 0
    while True:
        start = answer.find("```", cursor)
        if start < 0:
            break
        line_end = answer.find("\n", start + 3)
        if line_end < 0:
            raise DockerPatchValidationError("unterminated edit fence")
        language = answer[start + 3:line_end].strip().lower()
        end = answer.find("```", line_end + 1)
        if end < 0:
            raise DockerPatchValidationError("unterminated edit fence")
        if language in {"edit", "search-replace"}:
            fences.append(answer[line_end + 1:end])
        cursor = end + 3
    if len(fences) > 1:
        raise DockerPatchValidationError("answer must contain exactly one edit program")
    return (fences[0] if fences else answer).strip("\r\n") + "\n"


def parse_and_validate_edits(answer: str, allowed_paths: list[str]) -> list[dict[str, str]]:
    """Parse the bounded edit language and validate every referenced path."""
    body = _extract_body(answer)
    if len(body.encode()) > MAX_EDIT_BYTES:
        raise DockerPatchValidationError("edit program is too large")
    allowed = {_safe_relative_path(str(path)) for path in allowed_paths}
    if not allowed or len(allowed) > MAX_FILES:
        raise DockerPatchValidationError(f"allowed_paths needs 1-{MAX_FILES} files")

    lines = body.splitlines(keepends=True)
    edits: list[dict[str, str]] = []
    index = 0
    while index < len(lines):
        if not lines[index].strip():
            index += 1
            continue
        header = lines[index].rstrip("\r\n")
        if not header.startswith(_FILE_PREFIX):
            raise DockerPatchValidationError("expected FILE header")
        path = _safe_relative_path(header[len(_FILE_PREFIX):].strip())
        if path not in allowed:
            raise DockerPatchValidationError(f"edit path is not allowlisted: {path!r}")
        index += 1
        if index >= len(lines) or lines[index].rstrip("\r\n") != _FIND_MARKER:
            raise DockerPatchValidationError("expected FIND marker")
        index += 1

        find_parts: list[str] = []
        while index < len(lines) and lines[index].rstrip("\r\n") != _DIVIDER:
            find_parts.append(lines[index])
            index += 1
        if index >= len(lines):
            raise DockerPatchValidationError("missing edit divider")
        index += 1

        replace_parts: list[str] = []
        while index < len(lines) and lines[index].rstrip("\r\n") != _REPLACE_MARKER:
            replace_parts.append(lines[index])
            index += 1
        if index >= len(lines):
            raise DockerPatchValidationError("missing REPLACE marker")
        index += 1

        find = "".join(find_parts)
        replacement = "".join(replace_parts)
        if not find:
            raise DockerPatchValidationError("FIND text may not be empty")
        edits.append({"path": path, "find": find, "replace": replacement})
        if len(edits) > MAX_EDIT_BLOCKS:
            raise DockerPatchValidationError("edit program contains too many blocks")
    if not edits:
        raise DockerPatchValidationError("answer does not contain an edit block")
    return edits


def apply_structured_edits(workspace: Path, edits: list[dict[str, str]]) -> None:
    """Apply validated exact edits, rejecting absent or ambiguous FIND text."""
    root = workspace.resolve(strict=True)
    for number, edit in enumerate(edits, start=1):
        target = (root / edit["path"]).resolve(strict=True)
        if root not in target.parents or not target.is_file() or target.is_symlink():
            raise DockerPatchValidationError(f"invalid edit target in block {number}")
        try:
            content = target.read_text(encoding="utf-8")
        except UnicodeError as exc:
            raise DockerPatchValidationError(f"edit target is not UTF-8 in block {number}") from exc
        occurrences = content.count(edit["find"])
        if occurrences != 1:
            raise DockerPatchValidationError(
                f"FIND text occurs {occurrences} times in block {number}; expected exactly once"
            )
        target.write_text(
            content.replace(edit["find"], edit["replace"], 1), encoding="utf-8"
        )


def run_docker_edit_tests(
    answer: str, *, fixture_relpath: str, fixture_sha256: str,
    allowed_paths: list[str], image: str, image_id: str,
    test_commands: list[list[str]], workdir: str = ".",
    pythonpath: list[str] | None = None, timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Apply exact edits to a copy, then execute the locked Docker tests."""
    try:
        if not _IMAGE_RE.fullmatch(image) or not _IMAGE_ID_RE.fullmatch(image_id):
            raise DockerPatchValidationError("invalid locked Docker image identity")
        if not 1 <= int(timeout_seconds) <= 300:
            raise DockerPatchValidationError("timeout_seconds must be 1-300")
        commands, container_workdir = _validate_commands(test_commands, workdir)
        container_pythonpath = _validate_pythonpath(pythonpath)
        fixture = _resolve_fixture(fixture_relpath, fixture_sha256)
        edits = parse_and_validate_edits(answer, allowed_paths)
        if _inspect_image_id(image) != image_id:
            raise DockerPatchValidationError("Docker image identity mismatch")
    except (DockerPatchValidationError, OSError, ValueError) as exc:
        return {"passed": False, "pass_count": 0, "total": len(test_commands or []),
                "error": str(exc), "commands": []}

    with tempfile.TemporaryDirectory(prefix="learning-core-docker-edit-eval-") as temp:
        workspace = Path(temp) / "workspace"
        shutil.copytree(fixture, workspace)
        try:
            apply_structured_edits(workspace, edits)
        except (DockerPatchValidationError, OSError) as exc:
            return {"passed": False, "pass_count": 0, "total": len(commands),
                    "error": str(exc), "commands": []}
        rows = []
        for command in commands:
            passed, output = _run_in_docker(
                image=image, workspace=workspace, workdir=container_workdir,
                command=command, timeout_seconds=int(timeout_seconds),
                pythonpath=container_pythonpath,
            )
            rows.append({"command": command, "passed": passed, "output": output})
        pass_count = sum(row["passed"] for row in rows)
        return {
            "passed": pass_count == len(rows), "pass_count": pass_count,
            "total": len(rows), "error": None, "commands": rows,
        }
