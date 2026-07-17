from learning_core.learning.knowledge_gap import (
    SPECIALIST_PLAYBOOKS,
    assess_knowledge_gap,
    format_gap_response,
    induce_playbook_from_examples,
)


def test_computer_recommendation_asks_specialist_questions_before_recommending():
    assessment = assess_knowledge_gap(
        "Suggest a better computer for me.", playbooks=SPECIALIST_PLAYBOOKS
    )

    assert assessment["domain"] == "computer_recommendation"
    assert assessment["decision"] == "ask_clarifying_questions"
    assert {"workload", "budget", "portability"} <= set(assessment["critical_missing_slots"])
    assert any("What will you do" in question for question in assessment["questions"])

    response = format_gap_response(assessment)
    assert "recommend" in response
    assert "After that" in response
    assert "buy" not in response.lower()


def test_task_with_required_context_can_be_answered():
    task = (
        "Recommend a laptop for coding and local AI. Budget under 2500 USD, "
        "Windows or Linux is fine, portability matters, and I need 64GB RAM."
    )

    assessment = assess_knowledge_gap(task, playbooks=SPECIALIST_PLAYBOOKS)

    assert assessment["domain"] == "computer_recommendation"
    assert assessment["decision"] == "answer"
    assert assessment["needs_clarification"] is False
    assert assessment["questions"] == []


def test_unknown_domain_uses_generic_professional_questions():
    assessment = assess_knowledge_gap("Help me choose the right option.")

    assert assessment["domain"] == "generic"
    assert assessment["profile_source"] == "generic_fallback"
    assert assessment["decision"] == "ask_clarifying_questions"
    assert assessment["question_count"] >= 3


def test_named_domain_has_no_privileged_profile_until_learned():
    assessment = assess_knowledge_gap("Act as an architect and design a studio.")

    assert assessment["domain"] == "generic"
    assert assessment["profile_source"] == "generic_fallback"


def test_architecture_task_uses_architecture_slots():
    assessment = assess_knowledge_gap(
        "Act as an architect and design a studio.", playbooks=SPECIALIST_PLAYBOOKS
    )

    assert assessment["domain"] == "architecture_design"
    assert "site_context" in assessment["critical_missing_slots"]
    assert any("site" in question.lower() for question in assessment["questions"])


def test_induce_playbook_from_examples_learns_sections_and_schema():
    examples = [
        {
            "input": "Write a metric memo with SQL.",
            "ideal_output": (
                "## Objective\nMeasure activation.\n\n"
                "## Metric Definition\nActivated within 7 days.\n\n"
                "## SQL\n```sql\nselect channel, count(*) as signups from users group by channel;\n```\n"
            ),
        },
        {
            "input": "Write a metric memo with SQL.",
            "ideal_output": (
                "## Objective\nMeasure retention.\n\n"
                "## Metric Definition\nRetained users.\n\n"
                "## SQL\n```sql\nselect team, count(*) as retained_users from events group by team;\n```\n"
            ),
        },
    ]

    playbook = induce_playbook_from_examples(
        domain="demo_analytics",
        label="Demo Analytics",
        examples=examples,
        keywords=["analytics", "sql"],
    )

    questions = [slot.question for slot in playbook.slots]
    assert any("required sections" in question.lower() for question in questions)
    assert any("columns" in question.lower() for question in questions)
    assert "sql_execution" in playbook.tools

    assessment = assess_knowledge_gap("Write the analytics SQL.", playbooks=[playbook])
    assert assessment["domain"] == "demo_analytics"
    assert assessment["decision"] == "ask_clarifying_questions"
