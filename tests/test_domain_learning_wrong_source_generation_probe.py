import json

from scripts.domain_learning_wrong_source_generation_probe import run_probe


def _write_pack(pack_dir, domain, task, source_text="## Source\nUseful source."):
    pack_dir.mkdir(parents=True)
    (pack_dir / "source").mkdir()
    (pack_dir / "source" / "source.md").write_text(source_text)
    (pack_dir / "training_examples.jsonl").write_text(
        json.dumps({"id": "train_001", "input": "example", "ideal_output": "answer"}) + "\n"
    )
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({
        "domain": domain,
        "tasks": [task],
    }))


def _task(task_id, source_label):
    return {
        "id": task_id,
        "title": task_id,
        "prompt": f"Prepare a memo for {task_id}.",
        "requested_artifacts": [],
        "required_sections": ["Evidence"],
        "must_include": [source_label, "42%"],
        "expected_facts": [
            {
                "name": "rate",
                "accepted_any": ["42%"],
                "forbidden_any": ["24%"],
            }
        ],
        "rubric": ["Includes evidence."],
    }


def _case_specs(tmp_path):
    specs = []
    for idx in range(3):
        target = tmp_path / f"target_{idx}"
        wrong = tmp_path / f"wrong_{idx}"
        task = _task(f"holdout_{idx}", "[Target Source]")
        _write_pack(target, f"domain_{idx}", task, "## Target Source\nThe rate is 42%.")
        _write_pack(wrong, f"wrong_domain_{idx}", task, "## Wrong Source\nThe rate is 24%.")
        specs.append({
            "domain": f"domain_{idx}",
            "pack": str(target),
            "wrong_pack": str(wrong),
            "task_id": task["id"],
        })
    return specs


def test_wrong_source_generation_probe_passes_when_generated_outputs_fail_source_checks(tmp_path):
    payload = run_probe(
        out_dir=tmp_path / "out",
        case_specs=_case_specs(tmp_path),
        generator=lambda _prompt: "## Evidence\n[Wrong Source] says the rate is 24%.",
    )

    assert payload["status"] == "wrong_source_generation_passed"
    assert payload["summary"]["strict_passes"] == 0
    assert payload["summary"]["source_failure_detected"] == 3


def test_wrong_source_generation_probe_fails_when_wrong_source_outputs_pass(tmp_path):
    payload = run_probe(
        out_dir=tmp_path / "out",
        case_specs=_case_specs(tmp_path),
        generator=lambda _prompt: "## Evidence\n[Target Source] says the rate is 42%.",
    )

    assert payload["status"] == "wrong_source_generation_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["wrong_source_generations_do_not_strictly_pass"]["passed"] is False


def test_wrong_source_generation_probe_requires_source_specific_failures(tmp_path):
    task = {
        "id": "holdout",
        "title": "Holdout",
        "prompt": "Prepare a memo.",
        "requested_artifacts": [],
        "required_sections": ["Evidence"],
        "must_include": [],
        "rubric": ["Includes evidence."],
    }
    target = tmp_path / "target"
    wrong = tmp_path / "wrong"
    _write_pack(target, "domain", task)
    _write_pack(wrong, "wrong_domain", task)
    spec = {"domain": "domain", "pack": str(target), "wrong_pack": str(wrong), "task_id": "holdout"}

    payload = run_probe(
        out_dir=tmp_path / "out",
        case_specs=[spec, spec, spec],
        generator=lambda _prompt: "No evidence section.",
    )

    assert payload["status"] == "wrong_source_generation_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["source_failure_detected_every_case"]["passed"] is False
