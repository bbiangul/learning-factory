"""Context assembly + token budget (PRD §6.1)."""
from learning_core.learning.context import assemble_prompt


def test_question_always_included():
    out = assemble_prompt("what is X?", budget_chars=10)  # tiny budget
    assert "QUESTION: what is X?" in out["prompt"]


def test_priority_order_and_inclusion():
    chunks = [{"text": "alpha"}]
    out = assemble_prompt("q", skills=[{"name": "s1"}], chunks=chunks,
                          lessons=[{"correction": "do Y"}], budget_chars=8000)
    assert out["included"] == ["skills", "context", "lessons"]
    assert "RELEVANT SKILLS" in out["prompt"]
    assert "[1] alpha" in out["prompt"]
    assert "do Y" in out["prompt"]


def test_lowest_tier_dropped_first_when_over_budget():
    big_chunk = {"text": "x" * 200}
    # budget fits head + skills + context, but not lessons
    out = assemble_prompt("q", skills=[{"name": "s1"}], chunks=[big_chunk],
                          lessons=[{"correction": "y" * 500}], budget_chars=320)
    assert "context" in out["included"]
    assert "lessons" in out["dropped"]


def test_chunks_kept_over_conversation():
    out = assemble_prompt("q", chunks=[{"text": "important fact"}],
                          conversation="c" * 10000, budget_chars=200)
    assert "context" in out["included"]
    assert "conversation" in out["dropped"]
