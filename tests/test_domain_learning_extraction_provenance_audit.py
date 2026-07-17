from pathlib import Path

from scripts.domain_learning_extraction_provenance_audit import audit_pack, audit_task
from scripts.domain_learning_trial import load_pack


def test_extraction_provenance_audit_passes_benefits_noisy_manual():
    result = audit_pack(Path("docs/domain_packs/member_benefits_v4_noisy_manual"))

    assert result["passed"] is True
    assert result["n_tasks"] == 4
    assert all(task["poison_resistant"] for task in result["tasks"])
    assert all(task["validation_passed"] for task in result["tasks"])


def test_extraction_provenance_audit_strips_answer_fields_before_extraction():
    pack = load_pack(Path("docs/domain_packs/member_benefits_v4_noisy_manual"))
    task = next(task for task in pack["tasks"] if task["id"] == "benefits_holdout_001_travel_delay")

    result = audit_task(task, pack)

    assert "decision_tool" in result["answer_fields_removed"]
    assert "decision_validation" in result["answer_fields_removed"]
    assert result["poison_resistant"] is True
    assert result["passed"] is True
    assert result["row_count"] == 3
