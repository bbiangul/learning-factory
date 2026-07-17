from scripts.domain_learning_user_layer_decision_audit import audit_user_layer_decision


def _metric(present=2, positive=2, negative=0, mean=0.2):
    return {
        "present_cases": present,
        "positive_cases": positive,
        "negative_cases": negative,
        "zeroish_cases": max(present - positive - negative, 0),
        "mean_delta": mean,
    }


def _matrix():
    return {
        "aggregate": {
            "n_runs": 2,
            "n_cases": 4,
            "base_mean": 0.35,
            "user_selected_mean": 0.95,
            "user_selected_delta_vs_base": 0.60,
            "weights_promoted_runs": 0,
        }
    }


def _layer_audit():
    return {
        "status": "layer_isolation_verified",
        "passed": True,
        "aggregate": {"n_runs": 2, "n_cases": 4},
        "runs": [
            {
                "domain": "architect_studio_v1",
                "n_cases": 2,
                "selected_clean_cases": 2,
                "selected_wins_vs_base": 2,
                "selected_sources": {"full_constrained_repaired": 2},
                "metrics": {
                    "source_rag_vs_base": _metric(mean=0.3),
                    "tools_vs_base": _metric(mean=0.1),
                    "selected_vs_full": _metric(mean=0.3),
                    "adapter_only_vs_base": _metric(positive=1, negative=1, mean=0.0),
                    "adapter_tools_vs_tools": _metric(positive=0, negative=0, mean=0.0),
                    "selected_vs_base": _metric(mean=0.6),
                },
            },
            {
                "domain": "tool_call_lora_probe_test",
                "n_cases": 2,
                "selected_clean_cases": 2,
                "selected_wins_vs_base": 2,
                "selected_sources": {"source_tool_induced_guard": 2},
                "metrics": {
                    "source_rag_vs_base": _metric(mean=0.4),
                    "tools_vs_base": _metric(mean=0.7),
                    "selected_vs_full": _metric(mean=0.1),
                    "adapter_only_vs_base": _metric(positive=1, negative=0, mean=0.2),
                    "adapter_tools_vs_tools": _metric(positive=0, negative=0, mean=0.0),
                    "selected_vs_base": _metric(mean=0.7),
                },
            },
        ],
    }


def _user_contribution(*, missing_card=False):
    cards = [
        {
            "domain": "architect_studio_v1",
            "cases": 2,
            "weights_lora": {"classification": "neutral_or_mixed", "selected_cases": 0},
            "user_reading": "architect studio: source plus repair; weights neutral.",
        },
        {
            "domain": "tool_call_lora_probe_test",
            "cases": 2,
            "weights_lora": {"classification": "weights_only_signal", "selected_cases": 0},
            "user_reading": "tool probe: source plus tools; weights changed behavior before guard.",
        },
    ]
    if missing_card:
        cards.pop()
    return {
        "status": "user_contribution_view_verified",
        "passed": True,
        "domain_cards": cards,
    }


def _weights(*, promoted=False):
    return {
        "status": "weights_contribution_audited_not_promoted",
        "passed": True,
        "promotion_decision": "globally_promote_lora" if promoted else "do_not_globally_promote_lora",
    }


def _artifact(*, passed=True):
    return {
        "status": "artifact_rubric_evidence_verified" if passed else "artifact_rubric_evidence_failed",
        "passed": passed,
        "summary": {
            "non_tool_cases": 2,
            "rubric_items": 4,
            "artifact_evidenced_rubric_items": 4 if passed else 3,
            "unevidenced_rubric_items": 0 if passed else 1,
        },
    }


def _audit(**kwargs):
    return audit_user_layer_decision(
        _matrix(),
        _layer_audit(),
        _user_contribution(missing_card=kwargs.get("missing_card", False)),
        _weights(promoted=kwargs.get("promoted", False)),
        _artifact(passed=kwargs.get("artifact_passed", True)),
        min_domains=2,
        min_cases=4,
        min_route_families=2,
        min_non_tool_artifact_cases=2,
    )


def test_user_layer_decision_audit_passes_complete_layer_story():
    payload = _audit()

    assert payload["passed"] is True
    assert payload["status"] == "user_layer_decision_verified"
    assert payload["summary"]["route_families"] == ["constrained_repair", "source_guard_tool"]
    assert payload["summary"]["non_tool_artifact_visible_domains"] == 1
    assert all(card["nontechnical_explanation_present"] for card in payload["decision_cards"])


def test_user_layer_decision_audit_fails_missing_user_card():
    payload = _audit(missing_card=True)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["decision_cards_cover_current_matrix"]["passed"] is False


def test_user_layer_decision_audit_fails_artifact_evidence_gap():
    payload = _audit(artifact_passed=False)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["artifact_evidence_is_visible_for_non_tool_user_domains"]["passed"] is False


def test_user_layer_decision_audit_fails_weight_promotion_overclaim():
    payload = _audit(promoted=True)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["weights_are_accounted_for_not_overpromoted"]["passed"] is False
