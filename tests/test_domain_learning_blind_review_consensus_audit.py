from scripts.domain_learning_blind_review_consensus_audit import audit_consensus


def _answer_key():
    return {
        "items": [
            {"item_id": "architect::case1", "labels": {"A": "factory", "B": "base"}},
            {"item_id": "architect::case2", "labels": {"A": "base", "B": "factory"}},
            {"item_id": "founder::case3", "labels": {"A": "factory", "B": "base"}},
            {"item_id": "founder::case4", "labels": {"A": "base", "B": "factory"}},
        ]
    }


def _factory_choice(labels):
    return next(side for side, label in labels.items() if label == "factory")


def _complete_factory_rows(answer_key):
    rows = []
    for reviewer_id in ["reviewer_1", "reviewer_2"]:
        for item in answer_key["items"]:
            rows.append({
                "reviewer_id": reviewer_id,
                "item_id": item["item_id"],
                "choice": _factory_choice(item["labels"]),
                "confidence": 4,
                "notes": f"Factory response is stronger for {item['item_id']} because it satisfies the rubric with clearer domain grounding.",
            })
    return rows


def _human_reviewer_manifest():
    return {
        "reviewers": [
            {
                "reviewer_id": "reviewer_1",
                "reviewer_type": "domain_expert",
                "domain_expertise": "architecture and executive communication review",
                "independent": True,
                "blind_to_answer_key": True,
                "conflict_of_interest": "none",
            },
            {
                "reviewer_id": "reviewer_2",
                "reviewer_type": "human",
                "domain_expertise": "professional writing and client deliverable review",
                "independent": True,
                "blind_to_answer_key": True,
                "conflict_of_interest": "none",
            },
        ]
    }


def test_consensus_audit_passes_two_complete_reviewers():
    answer_key = _answer_key()
    payload = audit_consensus(
        answer_key,
        _complete_factory_rows(answer_key),
        reviewer_manifest=_human_reviewer_manifest(),
        min_reviewers=2,
    )

    assert payload["status"] == "blind_review_consensus_passed"
    assert payload["passed"] is True
    assert payload["goal_requirement_satisfied"] is True
    assert payload["score_summary"]["counts"]["factory"] == 8
    assert payload["score_summary"]["counts"]["base"] == 0


def test_consensus_audit_rejects_machine_reviewers():
    answer_key = _answer_key()
    payload = audit_consensus(
        answer_key,
        _complete_factory_rows(answer_key),
        reviewer_manifest={
            "reviewers": [
                {
                    "reviewer_id": "reviewer_1",
                    "reviewer_type": "machine",
                    "domain_expertise": "automated heuristic",
                    "independent": True,
                    "blind_to_answer_key": True,
                    "conflict_of_interest": "none",
                },
                {
                    "reviewer_id": "reviewer_2",
                    "reviewer_type": "llm_judge",
                    "domain_expertise": "automated heuristic",
                    "independent": True,
                    "blind_to_answer_key": True,
                    "conflict_of_interest": "none",
                },
            ]
        },
        min_reviewers=2,
    )

    assert payload["status"] == "blind_review_consensus_failed"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["reviewers_are_human_or_domain_experts"]["passed"] is False


def test_consensus_audit_rejects_placeholder_reviewer_manifest():
    answer_key = _answer_key()
    rows = []
    for item in answer_key["items"]:
        rows.append({
            "reviewer_id": "replace_with_same_id_used_in_review_results",
            "item_id": item["item_id"],
            "choice": _factory_choice(item["labels"]),
            "confidence": 4,
            "notes": f"Factory response is stronger for {item['item_id']} because it follows the review rubric.",
        })
    rows = rows * 2

    payload = audit_consensus(
        answer_key,
        rows,
        reviewer_manifest={
            "reviewers": [
                {
                    "reviewer_id": "replace_with_same_id_used_in_review_results",
                    "reviewer_type": "domain_expert",
                    "domain_expertise": "Brief description of relevant professional/domain review experience.",
                    "independent": True,
                    "blind_to_answer_key": True,
                    "conflict_of_interest": "none",
                }
            ]
        },
        min_reviewers=1,
    )

    assert payload["status"] == "blind_review_consensus_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["reviewer_attestations_are_not_placeholders"]["passed"] is False


def test_consensus_audit_rejects_duplicate_reviewer_manifest_ids():
    answer_key = _answer_key()
    manifest = _human_reviewer_manifest()
    manifest["reviewers"].append({
        "reviewer_id": "reviewer_1",
        "reviewer_type": "domain_expert",
        "domain_expertise": "duplicate entry should block admission",
        "independent": True,
        "blind_to_answer_key": True,
        "conflict_of_interest": "none",
    })

    payload = audit_consensus(
        answer_key,
        _complete_factory_rows(answer_key),
        reviewer_manifest=manifest,
        min_reviewers=2,
    )

    assert payload["status"] == "blind_review_consensus_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["reviewer_attestations_present"]["passed"] is False
    assert checks["reviewer_attestations_present"]["evidence"]["duplicate_manifest_reviewer_ids"] == [
        {"reviewer_id": "reviewer_1", "count": 2}
    ]


def test_consensus_audit_rejects_extreme_response_side_bias_even_if_factory_wins():
    answer_key = {
        "items": [
            {"item_id": f"domain::case{idx}", "labels": {"A": "factory", "B": "base"}}
            for idx in range(4)
        ]
    }
    rows = []
    for reviewer_id in ["reviewer_1", "reviewer_2"]:
        for item in answer_key["items"]:
            rows.append({
                "reviewer_id": reviewer_id,
                "item_id": item["item_id"],
                "choice": "A",
                "confidence": 4,
                "notes": f"Response A is stronger for {item['item_id']} because it addresses the task requirements.",
            })

    payload = audit_consensus(
        answer_key,
        rows,
        reviewer_manifest=_human_reviewer_manifest(),
        min_reviewers=2,
    )

    assert payload["status"] == "blind_review_consensus_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["factory_decisive_win_rate_gate"]["passed"] is True
    assert checks["reviewers_not_extremely_side_biased"]["passed"] is False


def test_consensus_audit_rejects_bare_or_boilerplate_review_notes():
    answer_key = _answer_key()
    rows = _complete_factory_rows(answer_key)
    for row in rows:
        row["notes"] = "good"

    payload = audit_consensus(
        answer_key,
        rows,
        reviewer_manifest=_human_reviewer_manifest(),
        min_reviewers=2,
    )

    assert payload["status"] == "blind_review_consensus_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["review_notes_are_substantive"]["passed"] is False
    assert checks["review_notes_not_reused_verbatim"]["passed"] is False


def test_consensus_audit_rejects_item_level_base_advantage_even_if_global_passes():
    answer_key = {
        "items": [
            {"item_id": f"domain::case{idx}", "labels": {"A": "factory", "B": "base"}}
            for idx in range(8)
        ]
    }
    rows = []
    for reviewer_id in ["reviewer_1", "reviewer_2"]:
        for item in answer_key["items"]:
            item_id = item["item_id"]
            rows.append({
                "reviewer_id": reviewer_id,
                "item_id": item_id,
                "choice": "B" if item_id == "domain::case0" else "A",
                "confidence": 4,
                "notes": f"This item-specific review note for {item_id} explains the selected side against the rubric.",
            })

    payload = audit_consensus(
        answer_key,
        rows,
        reviewer_manifest=_human_reviewer_manifest(),
        min_reviewers=2,
        max_reviewer_decisive_side_fraction=0.90,
    )

    assert payload["status"] == "blind_review_consensus_failed"
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["factory_decisive_win_rate_gate"]["passed"] is True
    assert checks["no_domain_base_advantage"]["passed"] is True
    assert checks["no_item_base_advantage"]["passed"] is False
    assert checks["no_item_base_advantage"]["evidence"]["item_base_advantages"] == {
        "domain::case0": {"factory": 0, "base": 2}
    }


def test_consensus_audit_waits_for_blank_template():
    answer_key = _answer_key()
    blank_rows = [
        {"reviewer_id": "", "item_id": item["item_id"], "choice": "", "confidence": None, "notes": ""}
        for item in answer_key["items"]
    ]

    payload = audit_consensus(answer_key, blank_rows, min_reviewers=2)

    assert payload["status"] == "waiting_for_reviews"
    assert payload["passed"] is False
    assert payload["reviewers"] == []
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["minimum_reviewer_count"]["passed"] is False


def test_consensus_audit_fails_dirty_completed_reviews():
    answer_key = _answer_key()
    rows = _complete_factory_rows(answer_key)
    rows.append({
        "reviewer_id": "reviewer_2",
        "item_id": "architect::case1",
        "choice": "A",
        "confidence": 3,
        "notes": "duplicate",
    })
    rows.append({
        "reviewer_id": "reviewer_1",
        "item_id": "unknown::case",
        "choice": "B",
        "confidence": 4,
        "notes": "extra",
    })
    rows[0]["choice"] = ""
    rows[1]["confidence"] = 9

    payload = audit_consensus(answer_key, rows, reviewer_manifest=_human_reviewer_manifest(), min_reviewers=2)

    assert payload["status"] == "blind_review_consensus_failed"
    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["no_duplicate_reviewer_item_rows"]["passed"] is False
    assert checks["no_extra_item_ids"]["passed"] is False
    assert checks["choices_are_complete_and_scoreable"]["passed"] is False
    assert checks["confidence_is_numeric_1_to_5"]["passed"] is False
