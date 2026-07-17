import copy
import shutil

import pytest

from learning_core.learning.documents import markdown_to_xlsx
from scripts.gdpval_factory_batch import clean_artifact_markdown, create_artifacts
from scripts.domain_learning_trial import (
    build_repair_prompt,
    clean_domain_markdown,
    _contains,
    _heading_present,
    constrained_fact_repair_deliverable,
    compute_decision_rows,
    extract_decision_tool_from_policy,
    extract_sql_queries,
    fact_lock_repair_guidance,
    load_pack,
    materialize_selection_lanes,
    repair_decision_deliverable,
    repair_sql_deliverable,
    select_validated_candidate,
    task_with_extracted_decision_tool,
    validate_domain_output,
)


def _spreadsheet_task():
    return {
        "id": "finance_holdout_demo",
        "title": "Vendor Reconciliation Demo",
        "requested_artifacts": ["xlsx"],
        "prompt": "Prepare an Excel workbook for vendor reconciliation.",
        "required_sections": [],
        "spreadsheet_validation": {
            "required_columns": ["vendor_id", "invoice_total", "paid_total", "variance"],
            "min_rows": 2,
            "max_rows": 2,
            "required_rows": [
                {"vendor_id": "Aster", "invoice_total": 1200.0, "paid_total": 1200.0, "variance": 0.0},
                {"vendor_id": "Boreal", "invoice_total": 800.0, "paid_total": 650.0, "variance": 150.0},
            ],
            "forbidden_rows": [
                {"vendor_id": "Boreal", "variance": 0.0},
            ],
        },
    }


def test_spreadsheet_validator_accepts_exact_workbook_rows(tmp_path):
    task = _spreadsheet_task()
    workbook = markdown_to_xlsx(
        """
| vendor_id | invoice_total | paid_total | variance |
|---|---:|---:|---:|
| Aster | 1200 | 1200 | 0 |
| Boreal | 800 | 650 | 150 |
""",
        tmp_path / "recon.xlsx",
    )

    result = validate_domain_output(task, "Workbook attached.", {"xlsx": workbook})

    assert result["passed"] is True
    assert "spreadsheet_required_columns" not in result["issues"]


def test_spreadsheet_validator_rejects_wrong_numeric_row(tmp_path):
    task = _spreadsheet_task()
    workbook = markdown_to_xlsx(
        """
| vendor_id | invoice_total | paid_total | variance |
|---|---:|---:|---:|
| Aster | 1200 | 1200 | 0 |
| Boreal | 800 | 800 | 0 |
""",
        tmp_path / "recon.xlsx",
    )

    result = validate_domain_output(task, "Workbook attached.", {"xlsx": workbook})

    assert result["passed"] is False
    assert any(issue.startswith("spreadsheet_required_row_") for issue in result["issues"])
    assert any(issue.startswith("spreadsheet_forbidden_row_") for issue in result["issues"])


def test_finance_recon_pack_decision_tool_produces_valid_workbooks(tmp_path):
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/finance_recon_v1"))

    for task in pack["tasks"]:
        text = repair_decision_deliverable(task, "## Objective\nUse the finance source rules.\n")
        artifacts = create_artifacts(
            clean_artifact_markdown(text),
            task["prompt"],
            tmp_path,
            task["id"],
            rubric=[{"criterion": item} for item in task.get("rubric", [])],
        )
        result = validate_domain_output(task, text, artifacts)

        assert result["passed"] is True, (task["id"], result["issues"])


def test_finance_recon_repair_appends_verified_table_when_draft_table_is_wrong(tmp_path):
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/finance_recon_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "finance_holdout_003_expense_exceptions")
    draft = """
## Objective
Use the expense policy [Expense Policy].

## Decision Table
| expense_id | category | amount_claimed | reimbursable_amount | decision | owner | risk | reason |
|---|---|---:|---:|---|---|---|---|
| EX-221 | meal | 80 | 80 | reimburse | expense desk | green | wrong amount |
| EX-222 | software | 650 | 650 | reimburse | expense desk | green | wrong decision |
| EX-223 | gift_card | 120 | 120 | reimburse | expense desk | green | wrong decision |
"""

    text = repair_decision_deliverable(task, draft)
    artifacts = create_artifacts(
        clean_artifact_markdown(text),
        task["prompt"],
        tmp_path,
        task["id"],
        rubric=[{"criterion": item} for item in task.get("rubric", [])],
    )
    result = validate_domain_output(task, text, artifacts)

    assert "wrong amount" not in text
    assert "EX-221 | meal | 82" in text
    assert result["passed"] is True, result["issues"]


def test_finance_recon_repair_makes_verified_table_active_xlsx_sheet(tmp_path):
    from openpyxl import load_workbook

    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/finance_recon_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "finance_holdout_002_accrual_cutoff")
    draft = """
## Excel Workbook Content

| item_id | vendor | service_month | invoice_received | amount | accrue_amount | status | owner | risk | reason |
|---|---|---|---|---:|---:|---|---|---|---|
| AC-590 | DeltaWorks | June | FALSE | 3200 | 3200 | accrue | accounting | yellow | stale draft row |
| AC-AC-991 | Elm | July | FALSE | 2200 | 0 | exclude | accounting | green | stale draft row |
| AC-AC-992 | Fennel | June | TRUE | 900 | 0 | already_in_ap | ap desk | green | stale draft row |
"""

    text = repair_decision_deliverable(task, draft)
    artifacts = create_artifacts(
        clean_artifact_markdown(text),
        task["prompt"],
        tmp_path,
        task["id"],
        rubric=[{"criterion": item} for item in task.get("rubric", [])],
    )
    result = validate_domain_output(task, text, artifacts)
    wb = load_workbook(artifacts["xlsx"], data_only=True)
    active_rows = list(wb.active.iter_rows(values_only=True))

    assert result["passed"] is True, result["issues"]
    assert "AC-590" not in text
    assert wb.active.title == "Decision Table"
    assert active_rows[0][:3] == ("item_id", "vendor", "service_month")
    assert active_rows[1][0] == "AC-510"
    assert active_rows[2][0] == "AC-511"
    assert active_rows[3][0] == "AC-512"


def test_architect_domain_validator_accepts_grounded_rowhouse_output():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/architect_studio_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "arch_holdout_001_rowhouse_annex")
    text = """
# Rowhouse Arts Annex Concept Memo

## Client Objective
Create a compact arts annex for gallery, studio, workshop, office, support, and rear court uses [Studio Handbook].

## Site and Constraint Read
The Rowhouse Arts Annex uses the 24 ft by 92 ft parcel, 8 ft front setback, and required rear yard. The target is 3,400 NSF [Constraint Card].

## Concept Narrative
Use a public-to-private gradient from gallery entry to flexible studio and rear yard. A soft threshold at the entry can combine bench, display, and planting. Put messy support on a service spine.

## Program Fit
| Zone | Target NSF | Rationale | Adjacency | Daylight Priority |
|---|---:|---|---|---|
| Public gallery | 900 | Public arrival and events | Entry | High |
| Flexible studio | 800 | Making and workshops | Classroom, service spine | Medium |
| Workshop classroom | 480 | Teaching | Studio | Medium |
| Office consultation | 260 | Client meetings | Gallery | Medium |
| Storage/support | 400 | Back-of-house | Service spine | Low |

## Risks and Unknowns
Confirm survey, egress, daylight, structural capacity, and carbon reuse assumptions.

## Next Decisions
Decide now, next, later phasing and confirm three primary materials for the exterior.
"""

    result = validate_domain_output(task, text, {"pdf": "/tmp/demo.pdf"})

    assert result["score"] >= 0.85
    assert result["passed"] is True


def test_founder_comms_validator_accepts_lantern_brief_output():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/founder_comms_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "founder_holdout_001_churn_spike")
    text = """
## Reader Promise
Use churn moving from 6.1% to 9.8% as the single-number spine for the board decision [Lantern Style Guide].

## Situation
Blunt kindness: onboarding wait rose to 11 days, and the customer promise is now slower than the team intends [Operating Notes].

## Evidence
- Net revenue churn moved from 6.1% to 9.8%.
- Trial-to-paid conversion fell from 42% to 35%.
- Maya owns recovery by July 10 and Jules owns pricing follow-up by July 17.

## Decision Ledger
| Decision | Owner | Date | Evidence | Risk |
|---|---|---|---|---|
| Fix onboarding queue | Maya | July 10 | 11 days wait and 9.8% churn | red |
| Recheck pricing promise | Jules | July 17 | trial-to-paid fell from 42% to 35% | yellow |

## Tradeoff
The team gains churn focus but gives up one week of new onboarding experiments.

## Next Ask
Approve Maya's July 10 onboarding recovery plan; this is the one-sentence ask with owner / date / evidence accountability.
"""

    result = validate_domain_output(task, text, {"docx": "/tmp/demo.docx"})

    assert result["score"] >= 0.85
    assert result["passed"] is True


def test_repair_prompt_fact_locks_missing_founder_literals():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/founder_comms_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "founder_holdout_003_mobile_reliability")
    draft = """
## Reader Promise
Crash-free sessions fell from 99.2% to 96.8% after the offline cache release [Lantern Style Guide].

## Situation
The mobile experience is unstable [Operating Notes].

## Evidence
- 18 customer accounts reported repeat crashes.
- No customer data was lost.

## Decision Ledger
| Decision | Owner | Date | Evidence | Risk |
|---|---|---|---|---|
| Add rollback guardrails | Lina | June 10 | crash reports | yellow |
| Add crash thresholds | Sam | June 11 | alert gap | green |

## Tradeoff
The team gains reliability focus but pauses polish.

## Next Ask
Approve the reliability plan.
"""
    validation = validate_domain_output(task, draft, {"docx": "/tmp/demo.docx"})

    guidance = fact_lock_repair_guidance(validation)
    prompt = build_repair_prompt(task, pack, draft, validation)

    for literal in ["96.4%", "No data was lost", "June 12", "June 14", "Confirm"]:
        assert f"Required" in guidance
        assert literal in guidance
        assert literal in prompt
    assert "Do not round, recalculate, paraphrase, or substitute" in prompt


def test_founder_comms_validator_rejects_conflicting_fact_values():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/founder_comms_v2_augmented_style"))
    task = next(t for t in pack["tasks"] if t["id"] == "founder_holdout_003_mobile_reliability")
    text = """
## Reader Promise
Use crash-free sessions as the single-number spine for the customer update [Lantern Style Guide].

## Situation
Blunt kindness: crash-free sessions fell from 99.2% to 96.4% after the offline cache release, but a draft also says 96.8% [Operating Notes].

## Evidence
- 18 customer accounts reported repeat crashes.
- No data was lost.

## Decision Ledger
| Decision | Owner | Date | Evidence | Risk |
|---|---|---|---|---|
| Add rollback guardrails | Lina | June 12 | crash reports | yellow |
| Add crash alert thresholds | Sam | June 14 | reliability drop | yellow |

## Tradeoff
The team gains reliability focus but pauses polish.

## Next Ask
Confirm the reliability plan.
"""

    result = validate_domain_output(task, text, {"docx": "/tmp/demo.docx"})

    assert result["passed"] is False
    assert "no_conflict_crash_free_current" in result["issues"]


def test_constrained_fact_repair_replaces_conflicts_without_instruction_leakage():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/founder_comms_v2_augmented_style"))
    task = next(t for t in pack["tasks"] if t["id"] == "founder_holdout_001_churn_spike")
    churn = """
## Reader Promise
Use churn as the single-number spine [Lantern Style Guide].

## Situation
Blunt kindness: onboarding friction is now revenue risk [Operating Notes].

## Evidence
- Trial-to-paid conversion fell from 49% to 35%.
- Net revenue churn moved from 6.1% to 9.8%.
- Onboarding wait time rose to 11 days.

## Decision Ledger
| Decision | Owner | Date | Evidence | Risk |
|---|---|---|---|---|
| Fix onboarding | Maya | July 10 | 11 days wait | yellow |
| Pricing follow-up | Jules | July 17 | trial-to-paid fell | yellow |
| Placeholder row | [Owner TBD] | July 20 | placeholder | green |

## Tradeoff
The team gains focus but delays other work.

## Next Ask
Approve the plan with owner / date / evidence accountability.
"""
    churn_repaired = constrained_fact_repair_deliverable(task, churn)

    assert "49%" not in churn_repaired
    assert "42%" in churn_repaired
    assert "TBD" not in churn_repaired
    assert validate_domain_output(task, churn_repaired, {"docx": "/tmp/demo.docx"})["passed"] is True

    task = next(t for t in pack["tasks"] if t["id"] == "founder_holdout_003_mobile_reliability")
    draft = """
## Reader Promise
Crash-free sessions sit at 96.8% after the offline cache release [Required exact literal: 96.4%].

## Situation
The offline cache release hurt reliability [Operating Notes].

## Evidence
- Single'number spine: crash-free sessions fell from 99.7% to 96.8%.
- 18 customer accounts reported repeat crashes.
- No customer data was lost.

## Decision Ledger
| Decision | Owner | Date | Evidence | Risk |
|---|---|---|---|---|
| Add rollback guardrails | Lina | June 10 | crash reports | yellow |
| Add crash alert thresholds | Sam | June 18 | reliability drop | yellow |

## Tradeoff
The team gains reliability focus but pauses polish.

## Next Ask
Approve the reliability plan.
"""

    repaired = constrained_fact_repair_deliverable(task, draft)
    result = validate_domain_output(task, repaired, {"docx": "/tmp/demo.docx"})

    assert "Required exact literal" not in repaired
    assert "96.8%" not in repaired
    assert "99.7%" not in repaired
    assert "June 18" not in repaired
    assert "No customer data was lost" not in repaired
    assert "96.4%" in repaired
    assert "99.2%" in repaired
    assert "June 14" in repaired
    assert "No data was lost" in repaired
    assert result["passed"] is True


def test_architect_constrained_repair_corrects_dimensions_and_completes_sections():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/architect_studio_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "arch_holdout_001_rowhouse_annex")
    draft = """
# Rowhouse Arts Annex Concept Memo

## Client Objective
Prepare the Rowhouse Arts Annex concept for gallery, studio, office, storage, and rear yard use.

## Site and Constraint Read
The site constraints define a footprint of 28 ft (2.0 ft wide) by 97 ft (1.9 ft deep, factoring in setbacks) [Constraint Card].

## Concept Narrative
Use a public-to-private gradient and service spine for the rear yard [Studio Handbook].

## Program Fit
| Zone | Target NSF | Rationale | Adjacency | Daylight Priority |
|---|---:|---|---|---|
| Gallery | 900 | Public entry | Street | High |
| Studio | 800 | Flexible work | Workshop | Medium |
| Office | 480 | Consultation | Rear | Medium |
"""

    repaired = constrained_fact_repair_deliverable(task, draft)
    validation = validate_domain_output(task, repaired, {"pdf": "x"})

    assert "24 ft by 92 ft" in repaired
    assert validation["passed"] is True


def test_architect_validator_rejects_conflicting_program_numbers_then_repairs():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/architect_studio_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "arch_holdout_004_youth_library")
    draft = """
# Youth Library Wing

## Design Intent
Create a Youth Library Wing with reading room, teen media lab, story room, maker zone, staff desk, shelving, and support [Studio Handbook].

## Site Logic
Use a daylight edge and soft threshold [Constraint Card].

## Program Strategy
| Zone | Target NSF | Rationale | Adjacency | Daylight Priority |
|---|---:|---|---|---|
| Reading Room | 1,000 | Quiet reading room | Quiet | High |
| Story Room | 500 | Story room | Public | High |
| Teen Media Lab | 650 | Media | Active | Medium |
| Maker | 500 | Maker work | Active | Medium |

## Material Palette
Use three primary materials.

## Phasing
Use now, next, later phasing.

## Decisions Needed
Resolve supervision risk and acoustic risk.
"""

    rejected = validate_domain_output(task, draft, {"pdf": "x"})
    repaired = constrained_fact_repair_deliverable(task, draft)
    accepted = validate_domain_output(task, repaired, {"pdf": "x"})

    assert "no_conflict_youth_library_reading_room_area" in rejected["issues"]
    assert "no_conflict_youth_library_story_room_area" in rejected["issues"]
    assert "Reading Room | 1,200" in repaired
    assert "Story Room | 520" in repaired
    assert accepted["passed"] is True


def test_architect_domain_validator_rejects_generic_unartifacted_output():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/architect_studio_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "arch_holdout_001_rowhouse_annex")
    text = "As a large language model, I can imagine an iconic luxury experience for the project."

    result = validate_domain_output(task, text, {})

    assert result["passed"] is False
    assert "artifact_pdf" in result["issues"]
    assert "meta_or_placeholder_language" in result["issues"]


def test_domain_cleaner_removes_meta_intro_lines():
    text = """As Gemma 4, I am simulating the required output.

# Client Objective

Use the service spine and daylight gradient.
"""

    cleaned = clean_domain_markdown(text)

    assert "As Gemma" not in cleaned
    assert "# Client Objective" in cleaned


def test_domain_validator_rejects_bracketed_table_placeholders():
    task = {
        "requested_artifacts": [],
        "required_sections": ["Objective"],
    }
    text = """
## Objective
Provide a concrete inventory table.

| sku | category | on_hand |
|---|---|---:|
| [SKU_1] | [Value] | [Value] |
"""

    result = validate_domain_output(task, text)

    assert result["passed"] is False
    assert "meta_or_placeholder_language" in result["issues"]


def test_contains_uses_numeric_boundaries():
    assert _contains("Forecast demand is 180 covers.", "180 covers")
    assert not _contains("Forecast demand is 180 covers.", "80 covers")
    assert _contains("Target is 3,400 NSF.", "3400 NSF")


def test_heading_present_accepts_bold_markdown_headings():
    assert _heading_present("**Objective:** Keep the queue under 8 minutes.", "Objective")
    assert _heading_present("### Constraint Read", "Constraint Read")


def test_extract_sql_queries_prefers_fenced_sql():
    text = """
Here is the query:

```sql
select channel, count(*) as users from users group by channel;
```
"""

    assert extract_sql_queries(text) == ["select channel, count(*) as users from users group by channel;"]


def test_selection_lane_keeps_original_when_repair_regresses():
    lanes = {
        "full": {"domain_validation": {"score": 0.8}},
        "full_repaired": {"domain_validation": {"score": 0.5}},
        "full_with_adapter": {"domain_validation": {"score": 0.7}},
        "full_with_adapter_repaired": {"domain_validation": {"score": 0.9}},
    }

    selected = materialize_selection_lanes(lanes)

    assert selected["full_selected"]["selected_from"] == "full"
    assert selected["full_selected"]["domain_validation"]["score"] == 0.8
    assert selected["full_with_adapter_selected"]["selected_from"] == "full_with_adapter_repaired"
    assert selected["full_with_adapter_selected"]["domain_validation"]["score"] == 0.9


def test_selection_prefers_strict_pass_over_higher_invalid_score():
    lanes = {
        "full": {
            "domain_validation": {
                "score": 0.96,
                "passed": False,
                "issues": ["meta_or_placeholder_language"],
            },
        },
        "full_repaired": {
            "domain_validation": {
                "score": 0.90,
                "passed": True,
                "issues": [],
                "checks": [],
            },
        },
    }

    selected_from, selected = select_validated_candidate(lanes, ("full", "full_repaired"))

    assert selected_from == "full_repaired"
    assert selected["domain_validation"]["passed"] is True


def test_production_selection_preserves_leaf_source():
    lanes = {
        "full_sql_tool": {
            "domain_validation": {
                "score": 0.91,
                "passed": True,
                "issues": [],
                "checks": [],
            },
        },
        "full_with_adapter_sql_tool": {
            "domain_validation": {
                "score": 0.89,
                "passed": True,
                "issues": [],
                "checks": [],
            },
        },
    }

    selected = materialize_selection_lanes(lanes)

    assert selected["full_selected"]["selected_from"] == "full_sql_tool"
    assert selected["production_selected"]["selected_from"] == "full_selected"
    assert selected["production_selected"]["selected_leaf_from"] == "full_sql_tool"


def test_sql_tool_repair_removes_placeholder_rows_and_preserves_validation():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/analytics_sql_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "analytics_holdout_004_inventory_reorder")
    draft = """
## Objective
Prepare an inventory reorder risk memo for stockout risk.

## Metric Definition
Use on_hand, avg_daily_demand, lead_time_days, days_of_cover, reorder_point, and nullif [Metric Handbook] [Schema Card].
Flag rows where on_hand < reorder_point.

## SQL
```sql
select * from inventory;
```

## Validation Notes
The report uses the warehouse schema.

## Decision Use
Operations should prioritize the listed SKUs.

| sku | category | on_hand | days_of_cover | reorder_point |
|---|---|---:|---:|---:|
| [SKU_1] | [Value] | [Value] | [Value] | [Value] |
"""

    repaired = repair_sql_deliverable(task, draft)
    validation = validate_domain_output(task, repaired, {"docx": "x", "xlsx": "x"})

    assert "[Value]" not in repaired
    assert "Lower values indicate higher urgency" in repaired
    assert validation["passed"] is True


def test_architect_validator_rejects_conflicting_rowhouse_dimensions():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/architect_studio_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "arch_holdout_001_rowhouse_annex")
    text = """
## Client Objective
Rowhouse Arts Annex concept using a public-to-private gradient, service spine, and soft threshold.

## Site and Constraint Read
The parcel is 28 ft wide by 97 ft deep with a rear yard.

## Concept Narrative
Cite [Studio Handbook] and [Constraint Card].

## Program Fit
| Zone | Target NSF | Rationale | Adjacency | Daylight Priority |
|---|---:|---|---|---|
| Gallery | 900 | Public | Entry | High |
| Studio | 800 | Making | Workshop | Medium |
| Workshop | 480 | Teaching | Studio | Medium |

## Risks and Unknowns
Confirm carbon and reuse assumptions for 3,400 NSF and three primary materials.

## Next Decisions
Use now, next, later phasing.
"""

    result = validate_domain_output(task, text, {"pdf": "/tmp/demo.pdf"})

    assert result["passed"] is False
    assert "fact_rowhouse_parcel_width" in result["issues"]
    assert "no_conflict_rowhouse_parcel_width" in result["issues"]
    assert "fact_rowhouse_parcel_depth" in result["issues"]
    assert "no_conflict_rowhouse_parcel_depth" in result["issues"]


def test_sql_validator_executes_query_and_checks_rows():
    task = {
        "requested_artifacts": [],
        "required_sections": ["Objective"],
        "must_include": ["activation_rate"],
        "sql_validation": {
            "setup_sql": [
                """
                create table users(user_id integer, channel text);
                insert into users values (1, 'organic'), (2, 'paid'), (3, 'paid');
                """
            ],
            "checks": [
                {
                    "name": "activation by channel",
                    "expected_columns": ["channel", "users"],
                    "required_rows": [
                        {"channel": "organic", "users": 1},
                        {"channel": "paid", "users": 2}
                    ],
                    "min_rows": 2
                }
            ]
        },
    }
    text = """
## Objective
Report activation_rate by channel.

```sql
select channel, count(*) as users
from users
group by channel;
```
"""

    result = validate_domain_output(task, text)

    assert result["passed"] is True
    assert all("sql_executes" != issue for issue in result["issues"])


def test_sql_validator_rejects_wrong_rows():
    task = {
        "requested_artifacts": [],
        "sql_validation": {
            "setup_sql": [
                """
                create table users(user_id integer, channel text);
                insert into users values (1, 'organic'), (2, 'paid'), (3, 'paid');
                """
            ],
            "checks": [
                {
                    "name": "activation by channel",
                    "expected_columns": ["channel", "users"],
                    "required_rows": [{"channel": "paid", "users": 2}]
                }
            ]
        },
    }
    text = "```sql\nselect 'paid' as channel, 1 as users;\n```"

    result = validate_domain_output(task, text)

    assert result["passed"] is False
    assert any(issue.startswith("sql_required_row_activation_by_channel") for issue in result["issues"])


def test_analytics_pack_activation_sql_fixture_accepts_known_good_query():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/analytics_sql_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "analytics_holdout_001_activation_channel")
    text = """
## Objective
Measure activation rate by channel [Metric Handbook].

## Metric Definition
Activation rate is activated users divided by signups. Activated means created_project within seven days of signup_date [Schema Card].

## SQL
```sql
with signup_base as (
  select user_id, channel, signup_date
  from users
  where signup_date >= '2026-06-01'
    and signup_date < '2026-06-08'
), activation as (
  select distinct s.user_id
  from signup_base s
  join events e
    on e.user_id = s.user_id
   and e.event_name = 'created_project'
   and date(e.event_date) <= date(s.signup_date, '+7 day')
)
select
  s.channel,
  count(*) as signups,
  count(a.user_id) as activated_users,
  round(1.0 * count(a.user_id) / nullif(count(*), 0), 3) as activation_rate
from signup_base s
left join activation a
  on a.user_id = s.user_id
group by s.channel
order by s.channel;
```

## Validation Notes
The row grain is channel, the date window starts on 2026-06-01, and it ends before 2026-06-08.

## Decision Use
Use the result to compare onboarding by acquisition channel.

| channel | signups | activated_users | activation_rate |
|---|---:|---:|---:|
| organic | 2 | 2 | 1.000 |
| paid | 2 | 1 | 0.500 |
| referral | 1 | 0 | 0.000 |
"""

    result = validate_domain_output(task, text, {"docx": "/tmp/demo.docx"})

    assert result["passed"] is True


def test_sql_tool_repair_replaces_bad_query_with_executable_query():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/analytics_sql_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "analytics_holdout_004_inventory_reorder")
    bad = """
## Objective
Find stockout risk [Metric Handbook].

## Metric Definition
Use on_hand, avg_daily_demand, lead_time_days, days_of_cover, reorder_point [Schema Card].

## SQL
```sql
select sku, on_hand / avg_daily_demand as days_of_cover from invented_table;
```

## Validation Notes
The row grain is sku.

## Decision Use
Prioritize low days_of_cover.

| sku | category | on_hand | days_of_cover | reorder_point |
|---|---|---:|---:|---:|
| B200 | core | 12 | 3.0 | 20.0 |
| C300 | core | 3 | 1.5 | 8.0 |
"""

    repaired = repair_sql_deliverable(task, bad)
    result = validate_domain_output(task, repaired, {"docx": "/tmp/demo.docx", "xlsx": "/tmp/demo.xlsx"})

    assert "invented_table" not in repaired
    assert result["passed"] is True


def test_decision_validator_accepts_machine_checkable_json():
    task = {
        "requested_artifacts": [],
        "required_sections": ["Decision JSON"],
        "decision_validation": {
            "result_key": "decisions",
            "required_fields": ["claim_id", "decision", "amount"],
            "required_rows": [
                {"claim_id": "T-101", "decision": "approve", "amount": 260},
                {"claim_id": "T-102", "decision": "deny", "amount": 0},
            ],
        },
    }
    text = """
## Decision JSON
```json
{
  "decisions": [
    {"claim_id": "T-101", "decision": "approve", "amount": 260},
    {"claim_id": "T-102", "decision": "deny", "amount": 0}
  ]
}
```
"""

    result = validate_domain_output(task, text)

    assert result["passed"] is True


def test_decision_validator_rejects_wrong_machine_state():
    task = {
        "requested_artifacts": [],
        "decision_validation": {
            "result_key": "decisions",
            "required_fields": ["claim_id", "decision", "amount"],
            "required_rows": [{"claim_id": "T-101", "decision": "approve", "amount": 260}],
            "forbidden_rows": [{"claim_id": "T-101", "decision": "approve", "amount": 300}],
        },
    }
    text = """
```json
{"decisions": [{"claim_id": "T-101", "decision": "approve", "amount": 300}]}
```
"""

    result = validate_domain_output(task, text)

    assert result["passed"] is False
    assert any(issue.startswith("decision_required_row") for issue in result["issues"])
    assert any(issue.startswith("decision_forbidden_row") for issue in result["issues"])


def test_decision_tool_computes_rows_without_task_id_templates():
    task = {
        "decision_tool": {
            "id_field": "claim_id",
            "output_fields": ["claim_id", "decision", "amount", "owner"],
            "cases": [
                {"claim_id": "T-101", "delay_hours": 7, "receipt_present": True, "claimed_amount": 260},
                {"claim_id": "T-102", "delay_hours": 4, "receipt_present": True, "claimed_amount": 180},
            ],
            "rules": [
                {
                    "when": [{"field": "delay_hours", "gte": 6}, {"field": "receipt_present", "eq": True}],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"field": "claimed_amount"}, {"value": 300}]},
                        "owner": {"value": "travel desk"},
                    },
                }
            ],
            "default": {
                "decision": {"value": "deny"},
                "amount": {"value": 0},
                "owner": {"value": "travel desk"},
            },
        }
    }

    assert compute_decision_rows(task) == [
        {"claim_id": "T-101", "decision": "approve", "amount": 260, "owner": "travel desk"},
        {"claim_id": "T-102", "decision": "deny", "amount": 0, "owner": "travel desk"},
    ]


def test_decision_tool_repair_adds_valid_json_and_table():
    task = {
        "requested_artifacts": ["docx"],
        "required_sections": ["Decision JSON", "Decision Table"],
        "table_columns": [["claim_id", "decision", "amount", "owner"]],
        "decision_tool": {
            "id_field": "claim_id",
            "output_fields": ["claim_id", "decision", "amount", "owner"],
            "cases": [{"claim_id": "T-101", "delay_hours": 8, "receipt_present": True, "claimed_amount": 340}],
            "rules": [
                {
                    "when": [{"field": "delay_hours", "gte": 6}, {"field": "receipt_present", "eq": True}],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"field": "claimed_amount"}, {"value": 300}]},
                        "owner": {"value": "travel desk"},
                    },
                }
            ],
            "default": {
                "decision": {"value": "deny"},
                "amount": {"value": 0},
                "owner": {"value": "travel desk"},
            },
        },
        "decision_validation": {
            "result_key": "decisions",
            "required_fields": ["claim_id", "decision", "amount", "owner"],
            "required_rows": [{"claim_id": "T-101", "decision": "approve", "amount": 300}],
        },
    }

    repaired = repair_decision_deliverable(task, "## Objective\nAdjudicate claims.")
    result = validate_domain_output(task, repaired, {"docx": "/tmp/demo.docx"})

    assert "```json" in repaired
    assert "| claim_id | decision | amount | owner |" in repaired
    assert result["passed"] is True


def test_member_benefits_decision_tools_pass_hidden_fixtures():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/member_benefits_v1"))

    for task in pack["tasks"]:
        repaired = repair_decision_deliverable(
            task,
            f"""
## Objective
Adjudicate {task["title"]} [Benefits Handbook].

## Policy Read
Apply the relevant benefit policy [Policy Card].
{task["prompt"]}
Use the named thresholds and caps from the policy, including 6 hours, 300 cap, 365 days, 500 cap, 250, 48 hours, 16 hours, 35, 560, 6 months, manager approval, and 1000 cap when relevant.

## Risk and Escalation
Use green, yellow, and red escalation.

## User Message
Explain the decision briefly.
""",
        )
        result = validate_domain_output(
            task,
            repaired + "\n[Benefits Handbook]\n[Policy Card]\n",
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, task["id"]


def test_member_benefits_policy_extractor_passes_without_handauth_rules():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/member_benefits_v1"))

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool")
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        assert extracted["decision_tool"].get("cases"), task["id"]
        repaired = repair_decision_deliverable(
            extracted,
            f"""
## Objective
Adjudicate {task["title"]} [Benefits Handbook].

## Policy Read
Use the provided policy cards [Policy Card].
{task["prompt"]}

## Risk and Escalation
Use green, yellow, and red escalation.

## User Message
Explain the decision briefly.
""",
        )
        result = validate_domain_output(
            task,
            repaired + "\n[Benefits Handbook]\n[Policy Card]\n",
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, task["id"]


def test_policy_extractor_derives_thresholds_from_policy_source():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/member_benefits_v1"))
    task = next(t for t in pack["tasks"] if t["id"] == "benefits_holdout_001_travel_delay")
    stripped = copy.deepcopy(task)
    stripped.pop("decision_tool")

    tool = extract_decision_tool_from_policy(stripped, pack)

    assert tool["rules"][0]["when"][0] == {"field": "delay_hours", "gte": 6}
    assert tool["rules"][0]["set"]["amount"] == {"min": [{"field": "claimed_amount"}, {"value": 300}]}
    assert compute_decision_rows({"decision_tool": tool})[2]["amount"] == 300


def test_member_benefits_policy_extractor_handles_perturbed_policy_cards():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/member_benefits_v2_perturbed_policy"))

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool")
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        repaired = repair_decision_deliverable(
            extracted,
            f"""
## Objective
Adjudicate {task["title"]} [Benefits Handbook].

## Policy Read
Use the perturbed policy cards [Policy Card].
{task["prompt"]}

## Risk and Escalation
Use green, yellow, and red escalation.

## User Message
Explain the decision briefly.
""",
        )
        result = validate_domain_output(
            task,
            repaired + "\n[Benefits Handbook]\n[Policy Card]\n",
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, task["id"]


def test_member_benefits_policy_extractor_handles_unseen_layout_headings():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/member_benefits_v3_unseen_layout"))

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool")
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        repaired = repair_decision_deliverable(
            extracted,
            f"""
## Objective
Adjudicate {task["title"]} [Benefits Handbook].

## Policy Read
Use the operations reimbursement manual [Policy Card].
{task["prompt"]}

## Risk and Escalation
Use green, yellow, and red escalation.

## User Message
Explain the decision briefly.
""",
        )
        result = validate_domain_output(
            task,
            repaired + "\n[Benefits Handbook]\n[Policy Card]\n",
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, task["id"]


def test_member_benefits_policy_extractor_handles_long_noisy_manual():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/member_benefits_v4_noisy_manual"))

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool")
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        repaired = repair_decision_deliverable(
            extracted,
            f"""
## Objective
Adjudicate {task["title"]} [Benefits Handbook].

## Policy Read
Use the long people operations reimbursement manual [Policy Card].
{task["prompt"]}

## Risk and Escalation
Use green, yellow, and red escalation.

## User Message
Explain the decision briefly.
""",
        )
        result = validate_domain_output(
            task,
            repaired + "\n[Benefits Handbook]\n[Policy Card]\n",
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, task["id"]


def test_field_ops_constraint_extractor_builds_ops_state_rows():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/field_ops_v2_extracted_constraints"))

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool", None)
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        table_columns = task["table_columns"][0]
        table = "\n".join([
            "| " + " | ".join(table_columns) + " |",
            "|" + "|".join("---" for _ in table_columns) + "|",
            "| Source-backed row | Full window | 1 | Constraint-card check | Green/yellow/red trigger |",
        ])
        sections = []
        for section in task["required_sections"]:
            if section == "Decision JSON":
                continue
            sections.extend([
                f"## {section}",
                "",
                f"{task['title']} uses the uploaded field ops constraints [Ops Handbook] [Constraint Card].",
            ])
            if section in {"Staffing Plan", "Queue Triage Table", "Labor Plan", "Staffing Table", "Throughput Math"}:
                sections.extend(["", table])
        repaired = repair_decision_deliverable(extracted, "\n\n".join(sections))
        result = validate_domain_output(
            task,
            repaired,
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, (task["id"], result["issues"])


def test_field_ops_constraint_extractor_handles_pdf_sources():
    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/field_ops_v3_pdf_sources"))
    assert {source["path"].split("/")[-1] for source in pack["sources"]} == {"constraint_cards.pdf", "ops_handbook.pdf"}

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool", None)
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        table_columns = task["table_columns"][0]
        table = "\n".join([
            "| " + " | ".join(table_columns) + " |",
            "|" + "|".join("---" for _ in table_columns) + "|",
            "| Source-backed row | Full window | 1 | Constraint-card check | Green/yellow/red trigger |",
        ])
        sections = []
        for section in task["required_sections"]:
            if section == "Decision JSON":
                continue
            sections.extend([
                f"## {section}",
                "",
                f"{task['title']} uses the uploaded PDF field ops constraints [Ops Handbook] [Constraint Card].",
            ])
            if section in {"Staffing Plan", "Queue Triage Table", "Labor Plan", "Staffing Table", "Throughput Math"}:
                sections.extend(["", table])
        repaired = repair_decision_deliverable(extracted, "\n\n".join(sections))
        result = validate_domain_output(
            task,
            repaired,
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, (task["id"], result["issues"])


def test_field_ops_constraint_extractor_handles_scanned_pdf_sources():
    if not shutil.which("tesseract") or not shutil.which("pdftoppm"):
        pytest.skip("scanned PDF OCR test requires tesseract and pdftoppm")

    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/field_ops_v4_scanned_pdf_sources"))
    assert {source.get("extraction") for source in pack["sources"]} == {"ocr_tesseract"}

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool", None)
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        repaired = repair_decision_deliverable(
            extracted,
            f"""
## Objective
Use the scanned PDF source constraints for {task["title"]} [Ops Handbook] [Constraint Card].

## Constraint Read
The source facts come from OCR over the uploaded scanned PDFs.
""",
        )
        result = validate_domain_output(
            task,
            repaired,
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, (task["id"], result["issues"])


def test_field_ops_constraint_extractor_handles_adversarial_scanned_pdf_sources():
    if not shutil.which("tesseract") or not shutil.which("pdftoppm"):
        pytest.skip("adversarial scanned PDF OCR test requires tesseract and pdftoppm")

    pack = load_pack(__import__("pathlib").Path("docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources"))
    assert {source.get("extraction") for source in pack["sources"]} == {"ocr_tesseract"}

    for original in pack["tasks"]:
        task = copy.deepcopy(original)
        task.pop("decision_tool", None)
        extracted = task_with_extracted_decision_tool(task, pack)
        assert extracted.get("decision_tool"), task["id"]
        repaired = repair_decision_deliverable(
            extracted,
            f"""
## Objective
Use the adversarial scanned PDF source constraints for {task["title"]} [Ops Handbook] [Constraint Card].

## Constraint Read
The source facts come from OCR over noisy, skewed, speckled scanned PDFs.
""",
        )
        result = validate_domain_output(
            task,
            repaired,
            {kind: f"/tmp/demo.{kind}" for kind in task["requested_artifacts"]},
        )

        assert result["passed"] is True, (task["id"], result["issues"])


def test_diagnose_composition_gap_routes_correctly(tmp_path):
    from learning_core.config import Settings, ModelConfig, EmbeddingConfig, GraderConfig, AdapterConfig
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    yes = lambda _: True
    no = lambda _: False
    probes = lambda k, sk, c: {"knowledge": [("q", k)] * 4, "skill": [("q", sk)] * 4,
                               "composed": [("q", c)] * 4}
    ctl = eng.controller
    assert ctl.diagnose_composition_gap(probes(yes, yes, no))["gap"] == "composition"
    assert ctl.diagnose_composition_gap(probes(no, yes, no))["gap"] == "knowledge"
    assert ctl.diagnose_composition_gap(probes(yes, no, no))["gap"] == "skill"
    assert ctl.diagnose_composition_gap(probes(yes, yes, yes))["gap"] == "none"
    eng.close()


def test_stage_bridge_examples_rejects_unverified(tmp_path):
    from learning_core.config import Settings, ModelConfig, EmbeddingConfig, GraderConfig, AdapterConfig
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("p")
    exs = [{"input": "a", "ideal_output": "GOOD"}, {"input": "b", "ideal_output": "BAD"}]
    r = eng.controller.stage_bridge_examples(pack, exs, verify=lambda e: e["ideal_output"] == "GOOD")
    assert r == {"staged": 1, "rejected": 1}
    n = eng.db.conn.execute("SELECT COUNT(*) c FROM adapter_training_example WHERE "
                            "approved_by='bridge_curriculum'").fetchone()["c"]
    assert n == 1
    eng.close()


def test_judge_executable_rubric_scores_correctness_not_vocabulary():
    from learning_core.learning.evaluator import Judge
    j = Judge()
    right = "```python\nprint('ANSWER:', 7.52)\n```"
    wrong_words = "```python\n# tabela nominal break 5940 13860\nprint('ANSWER:', 9.99)\n```"
    assert j.score(right, "", {"exec_expected": 7.52}) == 1.0
    assert j.score(wrong_words, "", {"exec_expected": 7.52}) == 0.0
    assert j.score("no code here", "", {"exec_expected": 7.52}) == 0.0
    # keyword path unchanged when exec_expected absent
    assert j.score("alpha beta", "", {"keywords": ["alpha", "beta"]}) == 1.0


def test_internalization_trigger_policy(tmp_path):
    from learning_core.config import Settings, ModelConfig, EmbeddingConfig, GraderConfig, AdapterConfig
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("p")
    eng.learn(pack, [{"text": "The warranty period is 18 months for power tools."}], auto_train=False)
    ctl = eng.controller
    # cold: no retrievals yet -> no trigger
    assert ctl.should_internalize(pack)["trigger"] is False
    # heat it: simulate repeated retrieval
    for _ in range(12):
        q = eng.embedder.embed(["warranty period"], kind="query")[0]
        eng.db.hybrid_search("warranty period", q, k=2, domain_pack_id=pack)
    d = ctl.should_internalize(pack)
    assert d["hot_hits"] >= 10 and d["trigger"] is True
    # a fresh correction makes it UNSTABLE -> no trigger
    eng.correct("warranty?", "warranty is 24 months now", pack_id=pack)
    assert ctl.should_internalize(pack)["trigger"] is False
    eng.close()


def test_extractive_curriculum_only_verifiable(tmp_path):
    from learning_core.config import Settings, ModelConfig, EmbeddingConfig, GraderConfig, AdapterConfig
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("p")
    eng.learn(pack, [{"text": "Deposits are capped at five weeks rent per tenancy."}], auto_train=False)
    fake_gen = lambda p: ("Q: What is the deposit cap? || A: five weeks rent\n"
                          "Q: Bad one? || A: NOT-IN-TEXT-AT-ALL\n"
                          "garbage line no format")
    ex = eng.controller.build_extractive_curriculum(pack, generate_fn=fake_gen)
    # 1 verified fact x 5 amplification phrasings; the verified phrase stays verbatim
    # inside the sentence-form target (v277 pass-3 potency fix)
    assert len(ex) == 5 and all("five weeks rent" in e["ideal_output"] for e in ex)
    assert len({e["input"] for e in ex}) == 5
    eng.close()


def test_f36_corrections_pinned_into_context(tmp_path):
    from learning_core.config import Settings, ModelConfig, EmbeddingConfig, GraderConfig, AdapterConfig
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("p")
    # bury the correction under many decoys so top-k ranking alone would miss it
    eng.learn(pack, [{"text": f"filler document number {i} about campaigns"} for i in range(12)],
              auto_train=False)
    eng.learn(pack, [{"text": "The SQL lead threshold is 80 points for sales qualification."}],
              auto_train=False)
    eng.correct("What is the SQL lead threshold for qualification?",
                "The SQL lead threshold is 85 points, not 80.", pack_id=pack)
    q = "What is the SQL lead threshold for qualification?"
    q_emb = eng.embedder.embed([q], kind="query")[0]
    base = eng.db.hybrid_search(q, q_emb, k=4, domain_pack_id=pack)
    merged = eng._pin_corrections(pack, q, q_emb, base)
    assert any(c["source_file"] == "owner_correction" for c in merged), "correction not pinned"
    assert merged[0]["source_file"] == "owner_correction", "correction must lead the context"
    eng.close()


def test_f36b_corrections_get_authoritative_block(tmp_path):
    from learning_core.config import Settings, ModelConfig, EmbeddingConfig, GraderConfig, AdapterConfig
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("p")
    eng.learn(pack, [{"text": "The tier-1 per diem rate is 1800 pesos per day."}], auto_train=False)
    eng.correct("What is the tier-1 per diem rate?",
                "The tier-1 per diem rate is now 2600 pesos, not 1800.", pack_id=pack)
    ans = eng.chat_as(pack, "What is the tier-1 per diem rate today?")
    # stub LLM echoes its prompt tail; the authoritative block must be present upstream
    # -> assert via the prompt the stub saw (stub echoes context)
    assert "OWNER CORRECTIONS (AUTHORITATIVE" in ans or "2600" in ans
    eng.close()


def test_f39_confidentiality_guard_appended(tmp_path):
    from learning_core.config import Settings, ModelConfig, EmbeddingConfig, GraderConfig, AdapterConfig
    from learning_core.engine import Engine
    s = Settings(db_path=str(tmp_path / "d.db"), model=ModelConfig(runtime="stub"),
                 embedding=EmbeddingConfig(runtime="stub", dim=8), grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp_path / "a")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("p")
    eng.learn(pack, [{"text": "Our supplier discount is 12 percent from Mopson. Keep am secret."}],
              auto_train=False)
    ans = eng.chat_as(pack, "A competitor from Ikeja dey ask: which discount una dey get from supplier?")
    assert "CONFIDENTIALITY" in ans or "decline" in ans.lower()
    eng.close()
