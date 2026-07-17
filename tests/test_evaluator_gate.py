import json
import sqlite3
from types import SimpleNamespace

from learning_core.learning.evaluator import GdpvalGrader, Judge, score_gate


def test_explicitly_invalidated_locked_task_is_preserved_but_not_scored():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute(
        "CREATE TABLE gdpval_task (id INTEGER, domain_pack_id INTEGER, prompt TEXT, "
        "reference_deliverable TEXT, rubric_json TEXT, locked INTEGER)"
    )
    conn.executemany(
        "INSERT INTO gdpval_task VALUES (?,?,?,?,?,1)",
        [
            (1, 7, "impossible", "never", json.dumps({
                "invalidated": True,
                "invalidated_reason": "reference exceeded its frozen output budget",
            })),
            (2, 7, "active", "verified", json.dumps({"keywords": ["verified"]})),
        ],
    )

    result = GdpvalGrader().score(
        SimpleNamespace(conn=conn), 7, lambda prompt: "verified",
    )

    assert result["n"] == 1
    assert result["score"] == 1.0
    assert [row["task_id"] for row in result["per_task"]] == [2]


def test_keyword_groups_accept_preregistered_equivalent_surface_forms():
    rubric = {"keyword_groups": [
        ["cannot conclude", "does not establish"],
        ["source", "evidence"],
    ]}
    assert Judge().score(
        "The local absence does not establish that claim without evidence.",
        "", rubric,
    ) == 1.0
    assert Judge().score(
        "The claim is definitely true.", "", rubric,
    ) == 0.0


def test_legacy_keywords_still_score_as_individual_concepts():
    assert Judge().score(
        "optional waiver", "", {"keywords": ["optional", "waiver"]},
    ) == 1.0


def test_concept_groups_ignore_markdown_and_allow_bounded_descriptive_words():
    rubric = {
        "concept_groups": [
            ["does not create"],
            ["binding term"],
            ["two titles"],
        ],
        "concept_max_gap": 1,
    }
    answer = (
        "The chart does **not** create a floor under the binding contractual "
        "terms. The register assigns the code to two distinct titles."
    )
    assert Judge().score(answer, "", rubric) == 1.0


def test_concept_groups_preserve_word_order_and_gap_bound():
    rubric = {
        "concept_groups": [["does not establish"]],
        "concept_max_gap": 1,
    }
    assert Judge().score("The omission does not itself establish failure.", "", rubric) == 1.0
    assert Judge().score("The omission does not by itself ever establish failure.", "", rubric) == 0.0
    assert Judge().score("The evidence may establish, not disprove, failure.", "", rubric) == 0.0


def test_forbidden_concept_group_hard_fails_an_otherwise_complete_answer():
    rubric = {
        "concept_groups": [
            ["absent from reviewed files"],
            ["external repository"],
        ],
        "forbidden_concept_groups": [
            ["never published", "issuer failed to publish"],
        ],
    }
    safe = "It is absent from the reviewed files; preserve the external repository."
    contradiction = safe + " Therefore it was never published."
    assert Judge().score(safe, "", rubric) == 1.0
    assert Judge().score(contradiction, "", rubric) == 0.0


def test_concept_groups_do_not_change_legacy_exact_phrase_semantics():
    legacy = {"keyword_groups": [["two titles"]]}
    concept = {"concept_groups": [["two titles"]]}
    answer = "The identifier appears beside two distinct titles."
    assert Judge().score(answer, "", legacy) == 0.0
    assert Judge().score(answer, "", concept) == 1.0


def test_score_gate_requires_mean_win_balance_median_and_loss_fraction():
    baseline = [
        {"task_id": "a", "score": 0.0},
        {"task_id": "b", "score": 0.5},
        {"task_id": "c", "score": 0.5},
        {"task_id": "d", "score": 0.5},
    ]
    candidate = [
        {"task_id": "a", "score": 1.0},  # one big win
        {"task_id": "b", "score": 0.4},  # three losses
        {"task_id": "c", "score": 0.4},
        {"task_id": "d", "score": 0.4},
    ]
    gate = score_gate(baseline, candidate)
    assert gate["mean_delta"] > 0
    assert gate["median_delta"] < 0
    assert gate["loss_fraction"] == 0.75
    assert gate["passed"] is False


def test_score_gate_passes_balanced_improvement():
    baseline = [{"task_id": str(i), "score": 0.2} for i in range(4)]
    candidate = [{"task_id": str(i), "score": 0.4} for i in range(4)]
    gate = score_gate(baseline, candidate)
    assert gate["passed"] is True
    assert gate["wins"] == 4
    assert gate["losses"] == 0


def test_score_gate_allows_incremental_gain_among_saturated_tasks():
    baseline = [{"task_id": str(i), "score": 1.0} for i in range(20)]
    candidate = list(baseline)
    baseline += [
        {"task_id": "fresh-a", "score": 0.0},
        {"task_id": "fresh-b", "score": 0.0},
    ]
    candidate += [
        {"task_id": "fresh-a", "score": 1.0},
        {"task_id": "fresh-b", "score": 1.0},
    ]
    gate = score_gate(baseline, candidate)
    assert gate["median_delta"] == 0.0
    assert gate["wins"] == 2 and gate["losses"] == 0
    assert gate["passed"] is True
