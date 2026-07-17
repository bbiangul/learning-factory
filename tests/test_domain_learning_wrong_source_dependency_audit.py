import json

from scripts.domain_learning_wrong_source_dependency_audit import audit_wrong_source_dependency


def _write_pack(pack_dir, domain, source_text, task):
    pack_dir.mkdir(parents=True)
    (pack_dir / "source").mkdir()
    (pack_dir / "source" / "policy.md").write_text(source_text)
    (pack_dir / "training_examples.jsonl").write_text(
        json.dumps({"id": "train_001", "input": "example", "ideal_output": "answer"}) + "\n"
    )
    (pack_dir / "heldout_tasks.json").write_text(json.dumps({
        "domain": domain,
        "tasks": [task],
    }))


def _travel_task(task_id="benefits_holdout_001_travel_delay"):
    return {
        "id": task_id,
        "title": "Travel Delay Batch",
        "prompt": (
            "Prepare a memo for Travel Delay Batch. Cases: T-701 had an 8 hour "
            "airline delay, receipt present, claimed amount 260. T-702 had a 5 "
            "hour weather delay, receipt present, claimed amount 190."
        ),
        "decision_validation": {
            "result_key": "decisions",
            "required_fields": ["claim_id", "decision", "amount", "owner", "risk", "reason"],
            "min_rows": 2,
            "max_rows": 2,
            "required_rows": [
                {"claim_id": "T-701", "decision": "approve", "amount": 260, "owner": "travel desk", "risk": "green"},
                {"claim_id": "T-702", "decision": "deny", "amount": 0, "owner": "travel desk", "risk": "red"},
            ],
        },
    }


def _cafe_task():
    return {
        "id": "ops_holdout_001_cafe_launch",
        "title": "Downtown Cafe Saturday Launch",
        "prompt": "Prepare an operating memo for the Downtown Cafe Saturday Launch.",
        "decision_validation": {
            "result_key": "ops_state",
            "required_fields": ["workstream", "metric", "decision", "owner", "risk", "reason"],
            "min_rows": 3,
            "max_rows": 3,
            "required_rows": [
                {
                    "workstream": "barista station",
                    "metric": "34 drinks/hour",
                    "decision": "protect first rush",
                    "owner": "shift lead",
                    "risk": "yellow",
                    "reason": "180 covers over 7 hours makes barista station a monitored constraint",
                },
                {
                    "workstream": "runner coverage",
                    "metric": "noon-2pm",
                    "decision": "assign runner",
                    "owner": "shift lead",
                    "risk": "green",
                    "reason": "runner must be assigned from noon-2pm",
                },
                {
                    "workstream": "allergy escalation",
                    "metric": "single source of truth board",
                    "decision": "escalate to shift lead",
                    "owner": "shift lead",
                    "risk": "red",
                    "reason": "allergy escalation owner is shift lead",
                },
            ],
        },
    }


TRAVEL_SOURCE = """
# Benefits

## Travel Delay Benefit

Travel delay claims require at least 6 hours, airline or weather cause, receipt
present, and pay up to a 300 cap. Owner: travel desk.
"""


CAFE_SOURCE = """
# Ops

## Downtown Cafe Saturday Launch

Forecast demand: 180 covers.
Service window: 7 hours.
Barista station capacity: 34 drinks/hour.
Kitchen hot line capacity: 42 entrees/hour.
Maximum labor budget: 56 staff-hours.
The runner must be assigned from noon-2pm.
Allergy escalation owner: shift lead.
"""


def test_wrong_source_dependency_passes_when_wrong_sources_fail(tmp_path):
    benefits = tmp_path / "benefits"
    ops = tmp_path / "ops"
    _write_pack(benefits, "benefits", TRAVEL_SOURCE, _travel_task())
    _write_pack(ops, "ops", CAFE_SOURCE, _cafe_task())

    payload = audit_wrong_source_dependency(
        [benefits, ops],
        min_tasks=2,
        min_wrong_source_controls=4,
    )

    assert payload["status"] == "wrong_source_dependency_passed"
    assert payload["summary"]["correct_source_passes"] == 2
    assert payload["summary"]["wrong_source_validation_passes"] == 0
    assert payload["summary"]["wrong_source_controls"] == 4


def test_wrong_source_dependency_fails_when_wrong_source_is_compatible(tmp_path):
    benefits = tmp_path / "benefits"
    clone = tmp_path / "benefits_clone"
    _write_pack(benefits, "benefits", TRAVEL_SOURCE, _travel_task("benefits_holdout_001_travel_delay"))
    _write_pack(clone, "benefits_clone", TRAVEL_SOURCE, _travel_task("benefits_clone_holdout_001_travel_delay"))

    payload = audit_wrong_source_dependency(
        [benefits, clone],
        min_tasks=2,
        min_wrong_source_controls=4,
    )

    assert payload["status"] == "wrong_source_dependency_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["cross_pack_wrong_source_controls_fail"]["passed"] is False
    assert payload["summary"]["cross_pack_wrong_source_passes"] == 2


def test_wrong_source_dependency_requires_correct_source_to_pass(tmp_path):
    benefits = tmp_path / "benefits"
    _write_pack(
        benefits,
        "benefits",
        "# Benefits\n\n## Travel Delay Benefit\n\nTravel claims need receipts, but omit the numeric policy.",
        _travel_task(),
    )

    payload = audit_wrong_source_dependency(
        [benefits],
        min_tasks=1,
        min_wrong_source_controls=1,
    )

    assert payload["status"] == "wrong_source_dependency_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["correct_sources_pass_all_decision_tasks"]["passed"] is False
