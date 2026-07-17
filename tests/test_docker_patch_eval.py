from pathlib import Path

import pytest

from learning_core.learning import docker_patch_eval as subject
from learning_core.learning.evaluator import Judge, grade_eval_case


PATCH = """```diff
diff --git a/pkg/value.py b/pkg/value.py
--- a/pkg/value.py
+++ b/pkg/value.py
@@ -1 +1 @@
-VALUE = 1
+VALUE = 2
```"""


def _fixture(tmp_path: Path, monkeypatch) -> tuple[Path, dict]:
    root = tmp_path / "fixtures"
    fixture = root / "task-1"
    (fixture / "pkg").mkdir(parents=True)
    (fixture / "pkg/value.py").write_text("VALUE = 1\n")
    (fixture / "hidden_test.py").write_text("assert True\n")
    monkeypatch.setenv(subject.EVAL_ROOT_ENV, str(root))
    contract = {
        "fixture_relpath": "task-1",
        "fixture_sha256": subject.fixture_tree_sha256(fixture),
        "allowed_paths": ["pkg/value.py"],
        "image": "learning-core-eval-demo:v1",
        "image_id": "sha256:" + "a" * 64,
        "test_commands": [["python", "hidden_test.py"], ["python", "-V"]],
        "pythonpath": ["pkg"],
    }
    return fixture, contract


def test_patch_parser_rejects_paths_outside_allowlist_and_renames():
    with pytest.raises(subject.DockerPatchValidationError):
        subject.extract_and_validate_patch(PATCH, ["pkg/other.py"])
    renamed = PATCH.replace("b/pkg/value.py", "b/pkg/other.py")
    with pytest.raises(subject.DockerPatchValidationError):
        subject.extract_and_validate_patch(renamed, ["pkg/value.py", "pkg/other.py"])


def test_patch_parser_preserves_trailing_blank_context_line():
    patch = """```diff
diff --git a/pkg/value.py b/pkg/value.py
--- a/pkg/value.py
+++ b/pkg/value.py
@@ -1,2 +1,2 @@
-VALUE = 1
+VALUE = 2
 
```"""
    extracted = subject.extract_and_validate_patch(patch, ["pkg/value.py"])
    assert extracted.endswith(" \n")


def test_patch_parser_adds_missing_diff_header_and_allows_repeated_sections():
    answer = """```diff
--- a/pkg/value.py
+++ b/pkg/value.py
@@ -1 +1 @@
-VALUE = 1
+VALUE = 2
--- a/pkg/value.py
+++ b/pkg/value.py
@@ -3 +3 @@
-OTHER = 1
+OTHER = 2
```"""
    extracted = subject.extract_and_validate_patch(answer, ["pkg/value.py"])
    assert extracted.count("diff --git a/pkg/value.py b/pkg/value.py") == 2


def test_fixture_hash_detects_content_drift(tmp_path, monkeypatch):
    fixture, contract = _fixture(tmp_path, monkeypatch)
    fixture.joinpath("hidden_test.py").write_text("assert False\n")
    result = subject.run_docker_patch_tests(PATCH, **contract)
    assert result["passed"] is False
    assert result["error"] == "fixture hash mismatch"


def test_docker_patch_contract_applies_patch_and_scores_commands(tmp_path, monkeypatch):
    _, contract = _fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(subject, "_inspect_image_id", lambda image: contract["image_id"])

    def fake_run(**kwargs):
        assert kwargs["workspace"].joinpath("pkg/value.py").read_text() == "VALUE = 2\n"
        assert kwargs["pythonpath"] == "/workspace/pkg"
        return kwargs["command"][-1] != "-V", "locked output"

    monkeypatch.setattr(subject, "_run_in_docker", fake_run)
    result = subject.run_docker_patch_tests(PATCH, **contract)
    assert result["passed"] is False
    assert result["pass_count"] == 1
    assert result["total"] == 2


def test_docker_patch_contract_recounts_generated_hunk_lengths(tmp_path, monkeypatch):
    _, contract = _fixture(tmp_path, monkeypatch)
    malformed_count = PATCH.replace("@@ -1 +1 @@", "@@ -1,9 +1,7 @@")
    monkeypatch.setattr(subject, "_inspect_image_id", lambda image: contract["image_id"])
    monkeypatch.setattr(subject, "_run_in_docker", lambda **kwargs: (True, "ok"))
    result = subject.run_docker_patch_tests(malformed_count, **contract)
    assert result["passed"] is True


def test_docker_patch_contract_integrates_with_graders(tmp_path, monkeypatch):
    _, contract = _fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(subject, "_inspect_image_id", lambda image: contract["image_id"])
    monkeypatch.setattr(subject, "_run_in_docker", lambda **kwargs: (True, "ok"))
    assert grade_eval_case(PATCH, {"kind": "docker_patch_tests", **contract})
    assert Judge().score(PATCH, "", {"docker_patch_tests": contract}) == 1.0
