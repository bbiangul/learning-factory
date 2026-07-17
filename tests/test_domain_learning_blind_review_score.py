from scripts.domain_learning_blind_review_score import normalize_choice, score_reviews


def test_blind_review_score_maps_choices_through_answer_key():
    answer_key = {
        "items": [
            {"item_id": "architect::case1", "labels": {"A": "factory", "B": "base"}},
            {"item_id": "founder::case2", "labels": {"A": "base", "B": "factory"}},
            {"item_id": "founder::case3", "labels": {"A": "factory", "B": "base"}},
        ]
    }
    rows = [
        {"item_id": "architect::case1", "choice": "A", "confidence": 5},
        {"item_id": "founder::case2", "choice": "A", "confidence": 4},
        {"item_id": "founder::case3", "choice": "tie", "confidence": 3},
        {"item_id": "unknown::case", "choice": "B", "confidence": 2},
    ]

    summary = score_reviews(answer_key, rows)

    assert summary["n_expected_items"] == 3
    assert summary["n_completed_items"] == 3
    assert summary["n_review_rows"] == 3
    assert summary["counts"] == {
        "factory": 1,
        "base": 1,
        "tie": 1,
        "neither": 0,
        "missing": 0,
    }
    assert summary["factory_win_rate_decisive"] == 0.5
    assert summary["extra_item_ids"] == ["unknown::case"]
    assert summary["by_domain"]["founder"]["base"] == 1


def test_normalize_choice_accepts_common_forms():
    assert normalize_choice("Response A") == "A"
    assert normalize_choice("b") == "B"
    assert normalize_choice("draw") == "tie"
    assert normalize_choice("none") == "neither"
    assert normalize_choice("") == "missing"
