from scripts.domain_learning_external_return_false_positive_audit import audit_false_positive_returns


def test_external_return_false_positive_audit_blocks_partial_returns(tmp_path):
    payload = audit_false_positive_returns(out_dir=tmp_path / "v221_external_return_false_positive_audit")

    assert payload["status"] == "external_return_false_positive_audit_passed"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["fixture_only"] is True

    scenarios = payload["scenarios"]
    assert scenarios["standard_plus_real_without_interaction_rejected"]["summary"]["goal_complete"] is False
    assert (
        scenarios["standard_plus_real_without_interaction_rejected"]["summary"]["status"]
        == "external_return_pipeline_received_not_admitted"
    )
    assert "user_perspective_interaction_review" in (
        scenarios["standard_plus_real_without_interaction_rejected"]["summary"]["external_open_requirements"]
    )
    assert scenarios["standard_plus_interaction_without_real_user_rejected"]["summary"]["goal_complete"] is False
    assert (
        scenarios["standard_plus_interaction_without_real_user_rejected"]["summary"]["status"]
        == "external_return_pipeline_received_not_admitted"
    )
    assert "real_or_anonymized_user_domain_material" in (
        scenarios["standard_plus_interaction_without_real_user_rejected"]["summary"]["external_open_requirements"]
    )
    assert scenarios["swapped_review_bundles_rejected"]["summary"]["goal_complete"] is False
    assert scenarios["swapped_review_bundles_rejected"]["summary"]["status"] != "external_return_pipeline_goal_complete"
    assert scenarios["answer_key_leak_rejected"]["summary"]["goal_complete"] is False
    assert scenarios["answer_key_leak_rejected"]["summary"]["status"] == "external_return_pipeline_failed"
    assert scenarios["shared_reviewers_across_review_tracks_rejected"]["summary"]["goal_complete"] is False
    assert (
        scenarios["shared_reviewers_across_review_tracks_rejected"]["summary"]["status"]
        == "external_return_pipeline_failed"
    )
    assert scenarios["bare_review_notes_rejected"]["summary"]["goal_complete"] is False
    assert scenarios["bare_review_notes_rejected"]["summary"]["status"] != "external_return_pipeline_goal_complete"
    assert scenarios["item_base_advantage_rejected"]["summary"]["goal_complete"] is False
    assert scenarios["item_base_advantage_rejected"]["summary"]["status"] != "external_return_pipeline_goal_complete"


def test_external_return_false_positive_audit_positive_control_is_fixture_only(tmp_path):
    payload = audit_false_positive_returns(out_dir=tmp_path / "v221_external_return_false_positive_audit")
    positive = payload["scenarios"]["all_three_fixture_admits_mechanically"]["summary"]

    assert positive["status"] == "external_return_pipeline_goal_complete"
    assert positive["goal_complete"] is True
    assert payload["goal_complete"] is False
    assert "positive-control fixture is real external evidence" in payload["forbidden_claims"][0]
    assert any("Reviewer rows from one bundle can be reused" in claim for claim in payload["forbidden_claims"])
    assert any("same reviewer IDs" in claim for claim in payload["forbidden_claims"])
    assert any("substantive rationale notes" in claim for claim in payload["forbidden_claims"])
    assert any("item-level human preference" in claim for claim in payload["forbidden_claims"])
    assert "Returned inboxes may include private answer keys." in payload["forbidden_claims"]
