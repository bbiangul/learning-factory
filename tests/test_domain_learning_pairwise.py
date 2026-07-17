import json

from scripts.domain_learning_pairwise import aggregate, normalize_rubric


def test_pairwise_normalizes_string_and_dict_rubrics():
    rubric = normalize_rubric([
        "cite source constraints",
        {"criterion": "produce requested artifact", "score": 3},
        {"criterion": "   "},
    ])

    assert rubric == [
        {"criterion": "cite source constraints", "score": 1},
        {"criterion": "produce requested artifact", "score": 3},
    ]


def test_pairwise_aggregate_counts_wins_ties_and_agreement(tmp_path):
    out = tmp_path / "pairwise.jsonl"
    rows = [
        {"lane": "full_selected", "verdict": "model", "agreed": True},
        {"lane": "full_selected", "verdict": "reference", "agreed": True},
        {"lane": "full_selected", "verdict": "tie", "agreed": False},
    ]

    aggregate(rows, out)

    summary = json.loads(out.with_suffix(".summary.json").read_text())
    stats = summary["lanes"]["full_selected"]
    assert stats["n"] == 3
    assert stats["candidate_wins"] == 1
    assert stats["base_wins"] == 1
    assert stats["ties"] == 1
    assert stats["candidate_win_fraction"] == 0.333
    assert stats["candidate_win_tie_fraction"] == 0.667
    assert stats["agreement_fraction"] == 0.667
    assert "| `full_selected` | 3 | 1 | 1 | 1 | 0.333 | 0.667 | 0.667 |" in out.with_suffix(".summary.md").read_text()
