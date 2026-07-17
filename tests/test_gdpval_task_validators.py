from scripts.gdpval_task_validators import (
    needs_overpassql_validation,
    validate_overpassql,
)


def test_overpassql_validator_accepts_i40_relation_query():
    text = """
```overpassql
[out:json][timeout:180];
(
  relation["type"="route"]["route"="road"]["network"="US:I"]["ref"="40"](34.8,-106.8,35.8,-97.2);
  way(r);
);
(._;>;);
out body;
```
"""

    result = validate_overpassql(text)

    assert result["passed"] is True
    assert result["issues"] == []


def test_overpassql_validator_rejects_corrupted_query_shape():
    text = """
[out:json};
[timeout:60];
{{bbox:-107.5,33.0,-97.8,34.2}};
way[highway=motorway["*", "I-4'40"]][name~~:=~->|("I-'40";"US-'76")];
node((highway=motorway["*", "I-4'40"])[name~~:=~->|("I-'40";"US-'76")]);
out body;
"""

    result = validate_overpassql(text)

    assert result["passed"] is False
    assert "missing_valid_out_json_header" in result["issues"]
    assert "timeout_below_120" in result["issues"]
    assert "missing_i40_safe_selector" in result["issues"]
    assert "missing_relation_selector" in result["issues"]
    assert "malformed_out_header" in result["issues"]
    assert "corrupted_i40" in result["issues"]


def test_overpassql_detection_uses_prompt_and_rubric():
    assert needs_overpassql_validation("Write an OverpassQL query.", []) is True
    assert needs_overpassql_validation(
        "Prepare route extraction instructions.",
        [{"criterion": "Includes the full OpenStreetMap query."}],
    ) is True
    assert needs_overpassql_validation("Create a will as a PDF.", []) is False
