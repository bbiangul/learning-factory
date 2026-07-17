import json
from pathlib import Path

from scripts.make_founder_comms_augmented_pack import write_pack


HELDOUT_TOKENS = [
    "Maya",
    "Jules",
    "Priya",
    "Omar",
    "Lina",
    "Sam",
    "Noor",
    "Theo",
    "9.8%",
    "6.1%",
    "11 days",
    "trial-to-paid",
    "42%",
    "35%",
    "July 10",
    "July 17",
    "90k ARR",
    "12-hour",
    "40%",
    "August 5",
    "August 9",
    "99.2%",
    "96.4%",
    "offline cache",
    "No data was lost",
    "June 12",
    "June 14",
    "2.3x",
    "3.0x",
    "17 hours",
    "6-hour",
    "58%",
    "31%",
    "September 6",
    "September 20",
]


def test_founder_comms_augmented_pack_avoids_heldout_fact_leakage(tmp_path):
    out = tmp_path / "founder_comms_v2_augmented_style"

    write_pack(Path("docs/domain_packs/founder_comms_v1"), out)

    rows = [json.loads(line) for line in (out / "training_examples.jsonl").read_text().splitlines()]
    training_text = "\n".join(json.dumps(row) for row in rows)
    leaked = [token for token in HELDOUT_TOKENS if token in training_text]

    assert len(rows) == 12
    assert leaked == []
    tasks = json.loads((out / "heldout_tasks.json").read_text())
    assert tasks["domain"] == "founder_comms_v2_augmented_style"
    mobile = next(task for task in tasks["tasks"] if task["id"] == "founder_holdout_003_mobile_reliability")
    conflict_names = {fact["name"] for fact in mobile["expected_facts"]}
    assert "crash_free_current" in conflict_names
    assert "alert_thresholds_due" in conflict_names
