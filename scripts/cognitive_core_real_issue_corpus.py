"""Freeze v337: chronological real-issue correction/probe/heldout corpus.

The corpus uses public Python PRs merged after the local model's likely training
window. Training corrections precede probe and heldout issues within each repo.
Each fixture is the exact pre-fix commit plus only the PR's hidden regression-test
changes. Admission requires the untouched fixture to fail and the historical
production patch to pass inside a digest-locked, dependency-only Docker image.

Claim boundary: bounded relevant source excerpts are supplied in the prompt.
This evaluates patch synthesis and learned repository/domain conventions, not
autonomous repository navigation or tool selection.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.learning.docker_patch_eval import (  # noqa: E402
    EVAL_ROOT_ENV, _run_in_docker, fixture_tree_sha256,
    run_docker_patch_tests,
)


VERSION = 337
OUT = ROOT / "docs/runs/v337_real_issue_corpus_20260711"
FIXTURE_ROOT = Path("/tmp/learning-core-v337-fixtures")
LOCK_PATH = OUT / "CORPUS_LOCK.sha256"

REPOSITORIES = {
    "nameparser": {
        "slug": "derek73/python-nameparser",
        "clone": Path("/tmp/cc-real-issues/nameparser"),
        "url": "https://github.com/derek73/python-nameparser.git",
        "image": "learning-core-eval-nameparser:v337",
        "image_id": "sha256:9c23cf84e3ac4ef769fcf2dbbfab3d7378c84f01922cb090821f019225cf7b26",
        "archive_paths": [], "workdir": ".", "pythonpath": ["."],
    },
    "oemof": {
        "slug": "oemof/oemof-solph",
        "clone": Path("/tmp/cc-real-issues/oemof-solph"),
        "url": "https://github.com/oemof/oemof-solph.git",
        "image": "learning-core-eval-oemof:v337",
        "image_id": "sha256:a6461d3104d9e25a1d26698ad8afb968461ab50bd855a1a50212ecca76a9bf0c",
        "archive_paths": ["src", "tests/test_plumbing.py", "pyproject.toml"],
        "workdir": ".", "pythonpath": ["src"],
    },
    "dashboard": {
        "slug": "mmiura-2351/mc-server-dashboard-v2",
        "clone": Path("/tmp/cc-real-issues/mc-server-dashboard-v2"),
        "url": "https://github.com/mmiura-2351/mc-server-dashboard-v2.git",
        "image": "learning-core-eval-dashboard:v337",
        "image_id": "sha256:57586ab3037b147418e1af6df56b4f8730b9cae65d2e77d4c4dba085613d13e8",
        "archive_paths": ["api/src", "api/tests", "api/pyproject.toml"],
        "workdir": "api", "pythonpath": ["api/src", "api"],
    },
}

# Selection was frozen from repository chronology before any local-model call.
TASKS = (
    # nameparser corrections, then locked later issues
    {"id": "nameparser_214", "repo": "nameparser", "pr": 214, "role": "train",
     "base": "b626fc2137ac72d006e74edb4ff96d9b4d3fdfe4",
     "head": "ec13999299bfe056ea1a562703740a53268e53c6",
     "production": ["nameparser/parser.py"], "tests": ["tests/test_python_api.py"]},
    {"id": "nameparser_217", "repo": "nameparser", "pr": 217, "role": "train",
     "base": "e51d5b88980cbb6be205bb303b060f3d77eb8421",
     "head": "ae9bcc9a9f458252ff4eaeb0c6b3bcd7cb0b8381",
     "production": ["nameparser/parser.py"],
     "tests": ["tests/test_python_api.py", "tests/test_suffixes.py"]},
    {"id": "nameparser_235", "repo": "nameparser", "pr": 235, "role": "train",
     "issue": 225, "base": "547e113671a087d4d811fc8d538e64129cecf084",
     "head": "a6cb4e015e16ffce7076317431ac4946090ee29f",
     "production": ["nameparser/parser.py"], "tests": ["tests/test_python_api.py"]},
    {"id": "nameparser_236", "repo": "nameparser", "pr": 236, "role": "train",
     "issue": 232, "base": "7b4c5fee761d373c57f364efaf98ec18e65ae9c9",
     "head": "c72953cbd0fde124599f3f62ce80d094309d1482",
     "production": ["nameparser/parser.py"], "tests": ["tests/test_initials.py"]},
    {"id": "nameparser_246", "repo": "nameparser", "pr": 246, "role": "probe",
     "base": "605e31f081f13f4820e3194591ac4fb673247247",
     "head": "c95462f9fa0a8f6ddcdccb079cb5e0ca1f581541",
     "production": ["nameparser/config/__init__.py", "nameparser/parser.py"],
     "tests": ["tests/test_constants.py"]},
    {"id": "nameparser_276", "repo": "nameparser", "pr": 276, "role": "heldout",
     "issue": 266, "base": "90b3c32898fa7f0892674994d92dcc019637f583",
     "head": "9a0115318caac0236b93ae72ed9824038ec7ef7e",
     "production": ["nameparser/config/regexes.py", "nameparser/parser.py"],
     "tests": ["tests/test_output_format.py"]},
    {"id": "nameparser_277", "repo": "nameparser", "pr": 277, "role": "heldout",
     "issue": 254, "base": "770ed0a7eb40b255df9a0058f94c6a24663aa4d3",
     "head": "c8b245ae34190befcf33570020ee762c6924ee13",
     "production": ["nameparser/parser.py"], "tests": ["tests/test_output_format.py"]},
    # numeric-sequence semantics
    {"id": "oemof_1296", "repo": "oemof", "pr": 1296, "role": "train",
     "base": "621e3ccd4716d176fdd1c09230285e6c79679cc2",
     "head": "12b86e87c90db13541c31382129282d4541063d8",
     "production": ["src/oemof/solph/_plumbing.py"], "tests": ["tests/test_plumbing.py"]},
    {"id": "oemof_1312", "repo": "oemof", "pr": 1312, "role": "probe",
     "base": "cbc6fb8cc8c86c4f0d282065eccd2b981c8eb76f",
     "head": "55047fccc1292e2d9d86791115ed8e47554f717b",
     "production": ["src/oemof/solph/_plumbing.py"], "tests": ["tests/test_plumbing.py"]},
    {"id": "oemof_1315", "repo": "oemof", "pr": 1315, "role": "heldout",
     "issue": 1314, "base": "205c59fd1a0e4724a1d458acafe82dd4b5c096dd",
     "head": "f1ff1d88e737fb35b7bac3670c7b30db100fb075",
     "production": ["src/oemof/solph/_plumbing.py"], "tests": ["tests/test_plumbing.py"]},
    # transaction/file-operation ordering
    {"id": "dashboard_1823", "repo": "dashboard", "pr": 1823, "role": "train",
     "issue": 1705, "base": "b31352385e084ea0f8b9cee4765af04d4c147e0c",
     "head": "60cfd9c76da5f120613f173a1ae228ba2b5d8ab6",
     "production": ["api/src/mc_server_dashboard_api/servers/application/manage_server.py"],
     "tests": ["api/tests/servers/test_manage_server.py"]},
    {"id": "dashboard_1825", "repo": "dashboard", "pr": 1825, "role": "probe",
     "issue": 1706, "base": "77c3b2c86c0369914e6c6bc36e0c77671959ac08",
     "head": "fb44e86bfd27cfa931a0491e8af6046fb4734e41",
     "production": ["api/src/mc_server_dashboard_api/servers/application/plugins.py"],
     "tests": ["api/tests/servers/test_plugins.py"]},
    {"id": "dashboard_1828", "repo": "dashboard", "pr": 1828, "role": "heldout",
     "issue": 1826, "base": "caccf26fac4a7f96f50a25a907d026e4c7d87e96",
     "head": "19c399d511d2c9866a49cd4a903ca6ec9a7ca1f3",
     "production": ["api/src/mc_server_dashboard_api/servers/application/catalog.py"],
     "tests": ["api/tests/servers/test_catalog.py"]},
)


def _run(args: list[str], *, cwd: Path | None = None, input_text: str | None = None) -> str:
    result = subprocess.run(args, cwd=cwd, input=input_text, capture_output=True,
                            text=True, timeout=120)
    if result.returncode:
        raise RuntimeError(f"command failed ({args}):\n{result.stderr[-4000:]}")
    return result.stdout


def _json_command(args: list[str]) -> dict[str, Any]:
    return json.loads(_run(args))


def _ensure_clone(cfg: dict[str, Any]) -> Path:
    clone = cfg["clone"]
    if not clone.exists():
        clone.parent.mkdir(parents=True, exist_ok=True)
        _run(["git", "clone", "--filter=blob:none", cfg["url"], str(clone)])
    return clone


def _diff(clone: Path, task: dict[str, Any], paths: list[str]) -> str:
    return _run(["git", "diff", "--no-ext-diff", "--binary", task["base"],
                 task["head"], "--", *paths], cwd=clone)


def _archive_fixture(clone: Path, task: dict[str, Any], cfg: dict[str, Any], dest: Path) -> None:
    args = ["git", "archive", task["base"]]
    if cfg["archive_paths"]:
        args += ["--", *cfg["archive_paths"]]
    archive = subprocess.run(args, cwd=clone, capture_output=True, timeout=120, check=True).stdout
    dest.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        for member in tar.getmembers():
            path = Path(member.name)
            if path.is_absolute() or ".." in path.parts or member.issym() or member.islnk():
                raise RuntimeError("unsafe git archive member")
        tar.extractall(dest, filter="data")


def _apply(patch: str, cwd: Path) -> None:
    _run(["git", "apply", "--whitespace=nowarn", "-"], cwd=cwd, input_text=patch)


def _source_excerpt(clone: Path, task: dict[str, Any], path: str, patch: str) -> str:
    source = _run(["git", "show", f"{task['base']}:{path}"], cwd=clone).splitlines()
    starts = []
    current_file = None
    for line in patch.splitlines():
        match_file = re.match(r"^diff --git a/(.+) b/(.+)$", line)
        if match_file:
            current_file = match_file.group(1)
        match_hunk = re.match(r"^@@ -(\d+)(?:,(\d+))? \+", line)
        if match_hunk and current_file == path:
            start = int(match_hunk.group(1))
            count = int(match_hunk.group(2) or "1")
            starts.append((max(1, start - 55), min(len(source), start + count + 55)))
    if not starts:
        raise RuntimeError(f"no patch hunk for {path}")
    merged: list[list[int]] = []
    for start, end in sorted(starts):
        if merged and start <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    chunks = []
    for start, end in merged:
        numbered = "\n".join(f"{idx:>5}: {source[idx - 1]}" for idx in range(start, end + 1))
        chunks.append(f"FILE: {path} (lines {start}-{end})\n```python\n{numbered}\n```")
    return "\n\n".join(chunks)


def _problem(task: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any]:
    repo = cfg["slug"]
    pr = _json_command(["gh", "pr", "view", str(task["pr"]), "-R", repo,
                        "--json", "title,body,url,mergedAt,baseRefOid,headRefOid"])
    if pr["baseRefOid"] != task["base"] or pr["headRefOid"] != task["head"]:
        raise RuntimeError(f"PR identity drift for {task['id']}")
    if task.get("issue"):
        issue = _json_command(["gh", "issue", "view", str(task["issue"]), "-R", repo,
                               "--json", "title,body,url,createdAt"])
        title, body, url, source = issue["title"], issue["body"], issue["url"], "issue"
    else:
        title, body, url, source = pr["title"], pr["body"], pr["url"], "pull_request"
    return {"title": title, "body": body, "url": url, "source": source,
            "pr_url": pr["url"], "merged_at": pr["mergedAt"]}


def _test_commands(task: dict[str, Any], cfg: dict[str, Any]) -> list[list[str]]:
    prefix = "api/" if task["repo"] == "dashboard" else ""
    return [["python", "-m", "pytest", "-q", path.removeprefix(prefix)]
            for path in task["tests"]]


def _base_test(fixture: Path, contract: dict[str, Any]) -> dict[str, Any]:
    rows = []
    workdir = "/workspace" + (f"/{contract['workdir']}" if contract["workdir"] != "." else "")
    pythonpath = ":".join(
        "/workspace" + (f"/{path}" if path != "." else "")
        for path in contract["pythonpath"]
    )
    for command in contract["test_commands"]:
        passed, output = _run_in_docker(
            image=contract["image"], workspace=fixture, workdir=workdir,
            command=command, timeout_seconds=contract["timeout_seconds"],
            pythonpath=pythonpath,
        )
        rows.append({"command": command, "passed": passed, "output": output})
    return {"passed": all(row["passed"] for row in rows),
            "pass_count": sum(row["passed"] for row in rows),
            "total": len(rows), "commands": rows}


def _sha(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def freeze() -> None:
    if LOCK_PATH.exists():
        raise SystemExit("v337 corpus is already frozen")
    OUT.mkdir(parents=True, exist_ok=True)
    if FIXTURE_ROOT.exists():
        shutil.rmtree(FIXTURE_ROOT)
    FIXTURE_ROOT.mkdir(parents=True)
    os.environ[EVAL_ROOT_ENV] = str(FIXTURE_ROOT)

    rows = []
    rejected = []
    for selected in TASKS:
        task = dict(selected)
        cfg = REPOSITORIES[task["repo"]]
        clone = _ensure_clone(cfg)
        fixture = FIXTURE_ROOT / task["id"]
        _archive_fixture(clone, task, cfg, fixture)
        test_patch = _diff(clone, task, task["tests"])
        production_patch = _diff(clone, task, task["production"])
        if not test_patch.strip() or not production_patch.strip():
            raise RuntimeError(f"missing test or production patch for {task['id']}")
        _apply(test_patch, fixture)
        problem = _problem(task, cfg)
        excerpts = "\n\n".join(
            _source_excerpt(clone, task, path, production_patch)
            for path in task["production"]
        )
        prompt = (
            f"You are maintaining the public Python repository `{cfg['slug']}` at commit "
            f"`{task['base']}`.\n\nISSUE\n{problem['title']}\n\n{problem['body'].strip()}\n\n"
            f"BOUNDED RELEVANT SOURCE CONTEXT\n{excerpts}\n\n"
            "Return ONLY one fenced unified diff (`diff`) that fixes the issue. "
            f"You may modify only: {', '.join(task['production'])}. "
            "Do not add, delete, or rename files. Preserve unrelated behavior."
        )
        # A final unified-diff context line can be a significant single space.
        ideal = f"```diff\n{production_patch.rstrip(chr(13) + chr(10))}\n```"
        contract = {
            "fixture_relpath": task["id"],
            "fixture_sha256": fixture_tree_sha256(fixture),
            "allowed_paths": task["production"],
            "image": cfg["image"], "image_id": cfg["image_id"],
            "test_commands": _test_commands(task, cfg),
            "workdir": cfg["workdir"], "pythonpath": cfg["pythonpath"],
            "timeout_seconds": 180,
        }
        base_result = _base_test(fixture, contract)
        reference_result = run_docker_patch_tests(ideal, **contract)
        if base_result["passed"] or not reference_result["passed"]:
            reason = "base_tests_already_pass" if base_result["passed"] \
                else "reference_patch_does_not_pass"
            rejected.append({"id": task["id"], "repo": task["repo"],
                             "role": task["role"], "reason": reason,
                             "base_verification": base_result,
                             "reference_verification": reference_result})
            shutil.rmtree(fixture)
            print(f"rejected {task['id']}: {reason}", flush=True)
            continue
        rows.append({
            **task, "repository": cfg["slug"], "problem": problem,
            "prompt": prompt, "ideal_output": ideal,
            "docker_patch_tests": contract,
            "base_verification": base_result,
            "reference_verification": reference_result,
            "test_patch_sha256": hashlib.sha256(test_patch.encode()).hexdigest(),
            "production_patch_sha256": hashlib.sha256(production_patch.encode()).hexdigest(),
        })
        print(f"admitted {task['id']}: base {base_result['pass_count']}/{base_result['total']} "
              f"reference {reference_result['pass_count']}/{reference_result['total']}", flush=True)

    split = {role: [row for row in rows if row["role"] == role]
             for role in ("train", "probe", "heldout")}
    coverage = {
        role: sorted({row["repo"] for row in data}) for role, data in split.items()
    }
    expected_repos = sorted(REPOSITORIES)
    if any(coverage[role] != expected_repos for role in coverage):
        (OUT / "rejected.json").write_text(
            json.dumps(rejected, indent=2, sort_keys=True) + "\n"
        )
        raise RuntimeError(f"admission removed required repository coverage: {coverage}")
    for role, data in split.items():
        path = OUT / ("train_locked.jsonl" if role == "train" else f"{role}_locked.json")
        if role == "train":
            path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in data))
        else:
            path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    manifest = {
        "status": "real_issue_corpus_frozen", "version": VERSION,
        "selection_rule": "chronological within-repository corrections preceding locked later issues",
        "claim_boundary": "bounded relevant source context; no autonomous repository navigation",
        "fixture_root_env": EVAL_ROOT_ENV,
        "counts": {role: len(data) for role, data in split.items()},
        "coverage": coverage,
        "rejected_count": len(rejected),
        "task_ids": {role: [row["id"] for row in data] for role, data in split.items()},
        "split_sha256": {role: _sha(data) for role, data in split.items()},
        "docker_images": {name: {key: cfg[key] for key in ("image", "image_id")}
                          for name, cfg in REPOSITORIES.items()},
        "caveats": [
            "Some public issue reports include suggested fix directions.",
            "Relevant excerpts are selected from historical production diff hunks.",
            "The pilot measures patch synthesis, not autonomous file discovery or tool use.",
            "One promotion issue and one or two heldouts per repository is a small sample.",
        ],
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (OUT / "rejected.json").write_text(json.dumps(rejected, indent=2, sort_keys=True) + "\n")
    lock = _sha({"manifest": manifest, "splits": split})
    LOCK_PATH.write_text(lock + "\n")
    print(json.dumps({**manifest, "corpus_lock_sha256": lock}, indent=2), flush=True)


if __name__ == "__main__":
    freeze()
