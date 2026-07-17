"""Bounded Docker evaluation for real-repository unified-diff answers.

The task contract is trusted builder data. Model output is not: it may modify
only explicitly allowlisted files in a hash-locked fixture. Hidden commands run
without network access, Linux capabilities, a writable root filesystem, or a
host path other than a read-only copy of that fixture.

This is an executable grader, not a general-purpose agent sandbox. Docker must
already contain the locally built image; evaluation never pulls an image.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


EVAL_ROOT_ENV = "LEARNING_CORE_DOCKER_EVAL_ROOT"
MAX_ANSWER_CHARS = 64_000
MAX_PATCH_BYTES = 48_000
MAX_FILES = 8
MAX_COMMANDS = 16
MAX_COMMAND_PARTS = 32
MAX_FIXTURE_BYTES = 128 * 1024 * 1024
MAX_OUTPUT_CHARS = 8_000
_IMAGE_RE = re.compile(r"^learning-core-eval-[a-z0-9._-]+:[a-z0-9._-]+$")
_IMAGE_ID_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
_FENCE_RE = re.compile(r"```(?:diff|patch)\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)
_DIFF_HEADER_RE = re.compile(r"^diff --git a/(.+) b/(.+)$")


class DockerPatchValidationError(ValueError):
    """The answer or locked evaluator contract is outside the safe subset."""


def _canonicalize_file_headers(patch: str) -> str:
    """Add redundant ``diff --git`` headers to conventional unified diffs.

    Frontier and local models commonly emit only the required ``---``/``+++``
    pair. Git accepts that form, but our path validator needs an explicit section
    boundary. Insert it mechanically without changing any hunk content.
    """
    lines = patch.splitlines(keepends=True)
    out: list[str] = []
    for index, line in enumerate(lines):
        if line.startswith("--- a/") and not (
                out and out[-1].startswith("diff --git ")):
            old = line[4:].split("\t", 1)[0].strip()
            new = ""
            if index + 1 < len(lines) and lines[index + 1].startswith("+++ b/"):
                new = lines[index + 1][4:].split("\t", 1)[0].strip()
            if new:
                out.append(f"diff --git {old} {new}\n")
        out.append(line)
    return "".join(out)


def _safe_relative_path(raw: str) -> str:
    path = PurePosixPath(raw)
    if not raw or path.is_absolute() or ".." in path.parts or "." in path.parts:
        raise DockerPatchValidationError(f"invalid patch path: {raw!r}")
    if any(not part for part in path.parts):
        raise DockerPatchValidationError(f"invalid patch path: {raw!r}")
    return path.as_posix()


def extract_and_validate_patch(answer: str, allowed_paths: list[str]) -> str:
    """Extract one unified diff and prove that it touches only allowed files."""
    if not isinstance(answer, str) or not answer.strip():
        raise DockerPatchValidationError("empty patch answer")
    if len(answer) > MAX_ANSWER_CHARS:
        raise DockerPatchValidationError("patch answer is too large")
    fences = _FENCE_RE.findall(answer)
    if len(fences) > 1:
        raise DockerPatchValidationError("answer must contain exactly one patch")
    # Unified-diff context lines may be a single space. Generic ``strip()``
    # deletes that significant final context marker and corrupts the hunk.
    patch = fences[0].strip("\r\n") if fences else answer.strip("\r\n")
    patch += "\n"
    patch = _canonicalize_file_headers(patch)
    if len(patch.encode()) > MAX_PATCH_BYTES:
        raise DockerPatchValidationError("patch is too large")

    allowed = {_safe_relative_path(str(path)) for path in allowed_paths}
    if not allowed or len(allowed) > MAX_FILES:
        raise DockerPatchValidationError(f"allowed_paths needs 1-{MAX_FILES} files")
    touched: list[str] = []
    forbidden_markers = (
        "GIT binary patch", "Binary files ", "new file mode ",
        "deleted file mode ", "rename from ", "rename to ",
        "copy from ", "copy to ", "Submodule ",
    )
    for line in patch.splitlines():
        if line.startswith(forbidden_markers):
            raise DockerPatchValidationError("binary, create/delete, rename, and copy patches are forbidden")
        match = _DIFF_HEADER_RE.match(line)
        if match:
            left = _safe_relative_path(match.group(1))
            right = _safe_relative_path(match.group(2))
            if left != right:
                raise DockerPatchValidationError("patch may not rename files")
            if left not in allowed:
                raise DockerPatchValidationError(f"patch path is not allowlisted: {left!r}")
            touched.append(left)
        elif line.startswith("--- "):
            raw = line[4:].split("\t", 1)[0]
            if not raw.startswith("a/") or _safe_relative_path(raw[2:]) not in allowed:
                raise DockerPatchValidationError("invalid old-file patch header")
        elif line.startswith("+++ "):
            raw = line[4:].split("\t", 1)[0]
            if not raw.startswith("b/") or _safe_relative_path(raw[2:]) not in allowed:
                raise DockerPatchValidationError("invalid new-file patch header")
    if not touched:
        raise DockerPatchValidationError("answer does not contain a unified diff")
    if len(touched) > MAX_FILES * 4:
        raise DockerPatchValidationError("patch contains too many file sections")
    return patch


def fixture_tree_sha256(root: Path) -> str:
    """Hash fixture paths, modes, and bytes; reject links and oversized fixtures."""
    digest = hashlib.sha256()
    total = 0
    files = sorted(path for path in root.rglob("*") if path.name != ".DS_Store")
    for path in files:
        if path.is_symlink():
            raise DockerPatchValidationError("fixture may not contain symlinks")
        if path.is_dir():
            continue
        if not path.is_file():
            raise DockerPatchValidationError("fixture contains a non-regular file")
        rel = path.relative_to(root).as_posix()
        data = path.read_bytes()
        total += len(data)
        if total > MAX_FIXTURE_BYTES:
            raise DockerPatchValidationError("fixture is too large")
        digest.update(rel.encode() + b"\0")
        digest.update(str(path.stat().st_mode & 0o777).encode() + b"\0")
        digest.update(data)
        digest.update(b"\0")
    return digest.hexdigest()


def _resolve_fixture(relpath: str, expected_sha256: str) -> Path:
    root_raw = os.environ.get(EVAL_ROOT_ENV, "")
    if not root_raw:
        raise DockerPatchValidationError(f"{EVAL_ROOT_ENV} is not configured")
    root = Path(root_raw).expanduser().resolve(strict=True)
    relative = PurePosixPath(relpath)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise DockerPatchValidationError("invalid fixture_relpath")
    fixture = (root / Path(*relative.parts)).resolve(strict=True)
    if root != fixture and root not in fixture.parents:
        raise DockerPatchValidationError("fixture escapes the configured evaluation root")
    if not fixture.is_dir():
        raise DockerPatchValidationError("fixture is not a directory")
    actual = fixture_tree_sha256(fixture)
    if actual != expected_sha256:
        raise DockerPatchValidationError("fixture hash mismatch")
    return fixture


def _validate_commands(commands: list[list[str]], workdir: str) -> tuple[list[list[str]], str]:
    if not isinstance(commands, list) or not 1 <= len(commands) <= MAX_COMMANDS:
        raise DockerPatchValidationError(f"test_commands needs 1-{MAX_COMMANDS} commands")
    clean: list[list[str]] = []
    for command in commands:
        if not isinstance(command, list) or not 1 <= len(command) <= MAX_COMMAND_PARTS:
            raise DockerPatchValidationError("invalid test command")
        parts = []
        for part in command:
            if not isinstance(part, str) or not part or "\x00" in part or len(part) > 1000:
                raise DockerPatchValidationError("invalid test command part")
            parts.append(part)
        clean.append(parts)
    work = PurePosixPath(workdir or ".")
    if work.is_absolute() or ".." in work.parts:
        raise DockerPatchValidationError("invalid container workdir")
    suffix = "/".join(part for part in work.parts if part != ".")
    return clean, "/workspace" + (f"/{suffix}" if suffix else "")


def _validate_pythonpath(paths: list[str] | None) -> str:
    clean = []
    for raw in paths or []:
        path = PurePosixPath(raw)
        if path.is_absolute() or ".." in path.parts:
            raise DockerPatchValidationError("invalid pythonpath entry")
        suffix = "/".join(part for part in path.parts if part != ".")
        clean.append("/workspace" + (f"/{suffix}" if suffix else ""))
    return ":".join(clean)


def _inspect_image_id(image: str) -> str:
    result = subprocess.run(
        ["docker", "image", "inspect", image, "--format", "{{.Id}}"],
        capture_output=True, text=True, timeout=15,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def _run_in_docker(*, image: str, workspace: Path, workdir: str,
                   command: list[str], timeout_seconds: int,
                   pythonpath: str = "") -> tuple[bool, str]:
    args = [
        "docker", "run", "--rm", "--pull", "never",
        "--network", "none", "--read-only", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--pids-limit", "128",
        "--memory", "2g", "--cpus", "2", "--user", "65534:65534",
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=128m",
        "--env", "HOME=/tmp", "--env", "PYTHONDONTWRITEBYTECODE=1",
        "--mount", f"type=bind,src={workspace},dst=/workspace,readonly",
        "--workdir", workdir, image, *command,
    ]
    if pythonpath:
        insert_at = args.index("--mount")
        args[insert_at:insert_at] = ["--env", f"PYTHONPATH={pythonpath}"]
    try:
        result = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout_seconds,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"docker execution failed: {type(exc).__name__}"
    output = (result.stdout + "\n" + result.stderr).strip()
    return result.returncode == 0, output[-MAX_OUTPUT_CHARS:]


def run_docker_patch_tests(
    answer: str, *, fixture_relpath: str, fixture_sha256: str,
    allowed_paths: list[str], image: str, image_id: str,
    test_commands: list[list[str]], workdir: str = ".",
    pythonpath: list[str] | None = None, timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Apply a candidate patch to a copy, then execute locked Docker tests."""
    try:
        if not _IMAGE_RE.fullmatch(image) or not _IMAGE_ID_RE.fullmatch(image_id):
            raise DockerPatchValidationError("invalid locked Docker image identity")
        if not 1 <= int(timeout_seconds) <= 300:
            raise DockerPatchValidationError("timeout_seconds must be 1-300")
        commands, container_workdir = _validate_commands(test_commands, workdir)
        container_pythonpath = _validate_pythonpath(pythonpath)
        fixture = _resolve_fixture(fixture_relpath, fixture_sha256)
        patch = extract_and_validate_patch(answer, allowed_paths)
        if _inspect_image_id(image) != image_id:
            raise DockerPatchValidationError("Docker image identity mismatch")
    except (DockerPatchValidationError, OSError, ValueError) as exc:
        return {"passed": False, "pass_count": 0, "total": len(test_commands or []),
                "error": str(exc), "commands": []}

    with tempfile.TemporaryDirectory(prefix="learning-core-docker-eval-") as temp:
        workspace = Path(temp) / "workspace"
        shutil.copytree(fixture, workspace)
        applied = subprocess.run(
            ["git", "apply", "--recount", "--check", "--whitespace=nowarn", "-"],
            cwd=workspace, input=patch, capture_output=True, text=True, timeout=15,
        )
        if applied.returncode != 0:
            return {"passed": False, "pass_count": 0, "total": len(commands),
                    "error": "patch does not apply", "commands": [],
                    "detail": applied.stderr[-2000:]}
        subprocess.run(
            ["git", "apply", "--recount", "--whitespace=nowarn", "-"], cwd=workspace,
            input=patch, capture_output=True, text=True, timeout=15, check=True,
        )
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
