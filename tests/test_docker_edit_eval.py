from pathlib import Path

import pytest

from learning_core.learning import docker_edit_eval as subject
from learning_core.learning.evaluator import Judge, grade_eval_case


EDIT = """```edit
FILE: pkg/value.py
<<<<<<< FIND
VALUE = 1
=======
VALUE = 2
>>>>>>> REPLACE
```"""


def _fixture(tmp_path: Path, monkeypatch) -> dict:
    root = tmp_path / "fixtures"
    fixture = root / "task-1"
    (fixture / "pkg").mkdir(parents=True)
    (fixture / "pkg/value.py").write_text("VALUE = 1\nOTHER = 1\n")
    (fixture / "hidden_test.py").write_text("assert True\n")
    monkeypatch.setenv("LEARNING_CORE_DOCKER_EVAL_ROOT", str(root))
    from learning_core.learning.docker_patch_eval import fixture_tree_sha256
    return {
        "fixture_relpath": "task-1",
        "fixture_sha256": fixture_tree_sha256(fixture),
        "allowed_paths": ["pkg/value.py"],
        "image": "learning-core-eval-demo:v1",
        "image_id": "sha256:" + "a" * 64,
        "test_commands": [["python", "hidden_test.py"]],
    }


def test_parser_preserves_exact_text_and_supports_sequential_blocks():
    answer = EDIT.rstrip("`") + """

FILE: pkg/value.py
<<<<<<< FIND
OTHER = 1
=======
OTHER = 2
>>>>>>> REPLACE
```"""
    edits = subject.parse_and_validate_edits(answer, ["pkg/value.py"])
    assert edits == [
        {"path": "pkg/value.py", "find": "VALUE = 1\n", "replace": "VALUE = 2\n"},
        {"path": "pkg/value.py", "find": "OTHER = 1\n", "replace": "OTHER = 2\n"},
    ]


def test_parser_rejects_non_allowlisted_paths_and_empty_find():
    with pytest.raises(subject.DockerPatchValidationError, match="not allowlisted"):
        subject.parse_and_validate_edits(EDIT, ["pkg/other.py"])
    empty = EDIT.replace("VALUE = 1\n", "")
    with pytest.raises(subject.DockerPatchValidationError, match="may not be empty"):
        subject.parse_and_validate_edits(empty, ["pkg/value.py"])


def test_apply_rejects_ambiguous_or_missing_find(tmp_path):
    (tmp_path / "value.py").write_text("same\nsame\n")
    with pytest.raises(subject.DockerPatchValidationError, match="occurs 2 times"):
        subject.apply_structured_edits(
            tmp_path, [{"path": "value.py", "find": "same\n", "replace": "new\n"}]
        )
    with pytest.raises(subject.DockerPatchValidationError, match="occurs 0 times"):
        subject.apply_structured_edits(
            tmp_path, [{"path": "value.py", "find": "absent\n", "replace": "new\n"}]
        )


def test_contract_applies_edit_and_integrates_with_graders(tmp_path, monkeypatch):
    contract = _fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(subject, "_inspect_image_id", lambda image: contract["image_id"])

    def fake_run(**kwargs):
        assert kwargs["workspace"].joinpath("pkg/value.py").read_text().startswith("VALUE = 2\n")
        return True, "ok"

    monkeypatch.setattr(subject, "_run_in_docker", fake_run)
    result = subject.run_docker_edit_tests(EDIT, **contract)
    assert result["passed"] is True
    assert grade_eval_case(EDIT, {"kind": "docker_edit_tests", **contract})
    assert Judge().score(EDIT, "", {"docker_edit_tests": contract}) == 1.0


def test_contract_rejects_fixture_drift(tmp_path, monkeypatch):
    contract = _fixture(tmp_path, monkeypatch)
    root = Path(__import__("os").environ["LEARNING_CORE_DOCKER_EVAL_ROOT"])
    root.joinpath("task-1/hidden_test.py").write_text("assert False\n")
    result = subject.run_docker_edit_tests(EDIT, **contract)
    assert result["passed"] is False
    assert result["error"] == "fixture hash mismatch"
