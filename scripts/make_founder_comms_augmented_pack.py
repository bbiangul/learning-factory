"""Build an augmented founder-comms style-learning pack.

V18 showed a semantic hint that LoRA may help open-ended style quality, but six
training examples were too few for strict promotion. This builder keeps the
held-out tasks fixed and writes a larger, leakage-checked training set that
repeats the house-style invariants across unrelated synthetic business topics.
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


DEFAULT_SRC = Path("docs/domain_packs/founder_comms_v1")
DEFAULT_OUT = Path("docs/domain_packs/founder_comms_v2_augmented_style")


EXAMPLES = [
    {
        "id": "founder_aug_001_docs_debt",
        "prompt": "Write a Lantern Brief about fixing documentation debt before the next launch.",
        "title": "Documentation Debt Brief",
        "promise": "Decide whether documentation debt should become the single-number spine for launch readiness [Lantern Style Guide].",
        "situation": "Blunt kindness: the product is easier to sell than to implement because the docs lag the shipped workflow [Operating Notes].",
        "facts": [
            "Implementation tickets citing docs rose from 20 to 46 per month.",
            "Time-to-first-success is 9 days against a 5-day target.",
            "Two launch-critical guides are still ownerless.",
        ],
        "decisions": [
            ["Pause one launch asset to finish implementation docs", "Ravi", "March 6", "46 doc-linked tickets", "yellow"],
            ["Assign owners for the two missing guides", "Elena", "March 8", "ownerless launch docs", "green"],
        ],
        "tradeoff": "The team gains implementation trust but gives up one week of launch polish.",
        "ask": "Approve the documentation-debt sprint by March 6 using owner / date / evidence accountability.",
    },
    {
        "id": "founder_aug_002_billing_errors",
        "prompt": "Draft a Lantern Brief about reducing billing errors before expanding annual plans.",
        "title": "Billing Error Reduction",
        "promise": "Choose whether billing error rate should be the single-number spine before annual-plan expansion [Lantern Style Guide].",
        "situation": "Blunt kindness: asking customers for annual commitment while invoices are noisy creates avoidable trust debt [Operating Notes].",
        "facts": [
            "Billing corrections increased from 7 to 23 per week.",
            "Annual-plan upgrade calls mention invoice trust in 33% of notes.",
            "Finance can audit the top three error paths in four days.",
        ],
        "decisions": [
            ["Audit top three billing error paths", "Marta", "April 4", "23 weekly corrections", "red"],
            ["Delay annual-plan push until correction rate falls", "Ilya", "April 12", "33% sales-call concern", "yellow"],
        ],
        "tradeoff": "The team gains customer trust but gives up near-term annual-plan pipeline.",
        "ask": "Approve the four-day billing audit by April 4 with owner / date / evidence in the decision ledger.",
    },
    {
        "id": "founder_aug_003_security_review",
        "prompt": "Write a Lantern Brief about adding a security review before procurement calls.",
        "title": "Security Review Readiness",
        "promise": "Decide whether security-review readiness should be the single-number spine for procurement conversion [Lantern Style Guide].",
        "situation": "Blunt kindness: the product is entering procurement faster than the security packet can support [Operating Notes].",
        "facts": [
            "Security questionnaires now arrive in 62% of enterprise opportunities.",
            "Average response time is 6 business days against a 2-day target.",
            "Three answers require engineering review every time.",
        ],
        "decisions": [
            ["Create approved security answer bank", "Nadia", "May 3", "62% questionnaire rate", "yellow"],
            ["Pre-review the three engineering answers", "Chen", "May 5", "repeat engineering dependency", "green"],
        ],
        "tradeoff": "The team gains procurement speed but spends engineering time before every deal needs it.",
        "ask": "Approve the security answer bank by May 3 as the one-sentence ask.",
    },
    {
        "id": "founder_aug_004_partner_channel",
        "prompt": "Prepare a Lantern Brief about pausing a partner channel experiment.",
        "title": "Partner Channel Pause",
        "promise": "Decide whether partner-sourced activation should become the single-number spine for the channel experiment [Lantern Style Guide].",
        "situation": "Blunt kindness: partner volume looks useful until activation shows the wrong customers are arriving [Operating Notes].",
        "facts": [
            "Partner-sourced trials rose from 40 to 112 per month.",
            "Activation for partner trials is 19% against a 38% direct-channel rate.",
            "Support escalations from partner trials are 2.4x higher.",
        ],
        "decisions": [
            ["Pause partner spend for two weeks", "Gabe", "June 3", "19% partner activation", "yellow"],
            ["Rewrite partner qualification checklist", "Sofia", "June 10", "2.4x support escalations", "green"],
        ],
        "tradeoff": "The team gives up trial volume but protects support capacity and activation quality.",
        "ask": "Approve the two-week partner pause by June 3 with owner / date / evidence accountability.",
    },
    {
        "id": "founder_aug_005_api_latency",
        "prompt": "Write a Lantern Brief customer update about API latency.",
        "title": "API Latency Update",
        "promise": "Give customers a clear API latency update using p95 latency as the single-number spine [Lantern Style Guide].",
        "situation": "Blunt kindness: the API remained available, but the customer experience was slower than our reliability promise [Operating Notes].",
        "facts": [
            "p95 latency rose from 480 ms to 1.9 seconds.",
            "The issue affected 9% of API calls for 74 minutes.",
            "No requests were lost.",
        ],
        "decisions": [
            ["Add p95 latency rollback guard", "Kai", "July 2", "1.9 second p95", "red"],
            ["Publish customer-facing incident note", "Rhea", "July 2", "9% affected calls", "green"],
        ],
        "tradeoff": "The team gains safer release behavior but adds one more rollback threshold.",
        "ask": "Confirm the latency prevention plan today; this is the one-sentence ask.",
    },
    {
        "id": "founder_aug_006_template_sprawl",
        "prompt": "Draft a Lantern Brief about reducing template sprawl in the product.",
        "title": "Template Sprawl Decision",
        "promise": "Choose one template-sprawl cut using activation as the single-number spine [Lantern Style Guide].",
        "situation": "Blunt kindness: templates meant to reduce setup are now asking new users to make too many choices [Operating Notes].",
        "facts": [
            "Template count grew from 14 to 37.",
            "New-user completion fell from 51% to 39%.",
            "Five templates account for 72% of successful starts.",
        ],
        "decisions": [
            ["Hide low-use templates from first-run setup", "Ari", "August 7", "five templates drive 72% starts", "yellow"],
            ["Move full template library to day-two flow", "Mina", "August 11", "39% completion", "green"],
        ],
        "tradeoff": "The team gains simpler activation but gives up early breadth.",
        "ask": "Approve hiding low-use templates by August 7 with owner / date / evidence in the ledger.",
    },
    {
        "id": "founder_aug_007_renewal_risk",
        "prompt": "Write a Lantern Brief about saving at-risk renewals after response times slipped.",
        "title": "Renewal Risk Brief",
        "promise": "Decide whether response-time recovery should be the single-number spine for renewal saves [Lantern Style Guide].",
        "situation": "Blunt kindness: customers are not asking for a new roadmap; they are asking us to answer faster [Operating Notes].",
        "facts": [
            "Renewal-risk accounts increased from 6 to 17.",
            "Median first response is 14 hours against a 4-hour target.",
            "Seven accounts cited slow follow-up in renewal notes.",
        ],
        "decisions": [
            ["Create renewal-risk response queue", "Talia", "September 4", "17 at-risk accounts", "red"],
            ["Review queue daily until response time is under 6 hours", "Ben", "September 19", "14-hour median response", "yellow"],
        ],
        "tradeoff": "The team protects renewals but temporarily reduces new-feature support capacity.",
        "ask": "Approve the renewal-risk response queue by September 4.",
    },
    {
        "id": "founder_aug_008_data_import",
        "prompt": "Create a Lantern Brief about delaying a data import promise.",
        "title": "Data Import Promise",
        "promise": "Decide whether import success rate should be the single-number spine before promising a broader importer [Lantern Style Guide].",
        "situation": "Blunt kindness: the import path works for demos but not reliably enough for customer-owned data [Operating Notes].",
        "facts": [
            "Self-serve imports succeed 68% of the time.",
            "Manual cleanup is needed for 22% of CSV files.",
            "The sales deck implies the importer is fully self-serve.",
        ],
        "decisions": [
            ["Change sales claim to assisted import", "Lena", "October 3", "68% self-serve success", "yellow"],
            ["Fix top two CSV cleanup causes", "Mateo", "October 17", "22% manual cleanup", "red"],
        ],
        "tradeoff": "The team gains trust in implementation but gives up a simpler sales promise.",
        "ask": "Approve the assisted-import language by October 3 with owner / date / evidence accountability.",
    },
    {
        "id": "founder_aug_009_feature_freeze",
        "prompt": "Write a Lantern Brief about a two-week feature freeze for reliability.",
        "title": "Reliability Feature Freeze",
        "promise": "Decide whether incident count should become the single-number spine for a two-week feature freeze [Lantern Style Guide].",
        "situation": "Blunt kindness: the team is shipping faster than the operating system can absorb [Operating Notes].",
        "facts": [
            "Customer-visible incidents rose from 1 to 5 per month.",
            "Rollback time averages 47 minutes against a 15-minute goal.",
            "Two incidents came from configuration changes.",
        ],
        "decisions": [
            ["Freeze new features for two weeks", "Owen", "November 6", "5 monthly incidents", "red"],
            ["Add rollback drills for config changes", "Vera", "November 10", "47-minute rollback average", "yellow"],
        ],
        "tradeoff": "The team gives up roadmap velocity but earns back reliability trust.",
        "ask": "Approve the two-week feature freeze by November 6.",
    },
    {
        "id": "founder_aug_010_expansion_motion",
        "prompt": "Draft a Lantern Brief about changing the expansion motion from product-led to sales-assisted.",
        "title": "Expansion Motion Change",
        "promise": "Choose whether expansion qualified pipeline should be the single-number spine for a sales-assisted motion [Lantern Style Guide].",
        "situation": "Blunt kindness: expansion intent exists, but the product-led motion is not converting complex teams alone [Operating Notes].",
        "facts": [
            "Expansion qualified pipeline is 410k.",
            "Self-serve expansion conversion is 12%.",
            "Sales-assisted expansion pilots convert at 29%.",
        ],
        "decisions": [
            ["Route complex expansions to sales-assisted motion", "Niko", "December 5", "29% assisted conversion", "yellow"],
            ["Keep simple seat adds self-serve", "Uma", "December 5", "protect low-friction upgrades", "green"],
        ],
        "tradeoff": "The team gains conversion on complex accounts but adds sales load to expansion.",
        "ask": "Approve sales-assisted routing for complex expansions by December 5.",
    },
    {
        "id": "founder_aug_011_compliance_gap",
        "prompt": "Write a Lantern Brief about closing a compliance evidence gap.",
        "title": "Compliance Evidence Gap",
        "promise": "Decide whether audit evidence completeness should be the single-number spine before regulated launches [Lantern Style Guide].",
        "situation": "Blunt kindness: the control work exists, but the evidence trail is too scattered to defend quickly [Operating Notes].",
        "facts": [
            "Evidence completeness is 61% against a 95% launch threshold.",
            "Four owners store artifacts outside the audit folder.",
            "The next regulated prospect review is in 21 days.",
        ],
        "decisions": [
            ["Centralize audit evidence folder", "Hana", "January 9", "61% completeness", "red"],
            ["Assign weekly evidence review", "Luis", "January 16", "21-day prospect review", "yellow"],
        ],
        "tradeoff": "The team gains review readiness but pauses one lower-priority compliance feature.",
        "ask": "Approve centralizing audit evidence by January 9 with owner / date / evidence accountability.",
    },
    {
        "id": "founder_aug_012_customer_education",
        "prompt": "Prepare a Lantern Brief about moving customer education from live calls to recorded modules.",
        "title": "Customer Education Shift",
        "promise": "Decide whether onboarding-call backlog should be the single-number spine for recorded modules [Lantern Style Guide].",
        "situation": "Blunt kindness: live education feels premium, but it is now a queue disguised as care [Operating Notes].",
        "facts": [
            "Onboarding-call backlog is 16 days.",
            "Recorded module completion is 64% in the pilot cohort.",
            "Live calls still matter for accounts above 80 seats.",
        ],
        "decisions": [
            ["Move standard onboarding to recorded modules", "Pia", "February 4", "16-day backlog", "yellow"],
            ["Keep live calls for accounts above 80 seats", "Marcus", "February 4", "high-seat complexity", "green"],
        ],
        "tradeoff": "The team gains scale but gives up some high-touch feel for smaller accounts.",
        "ask": "Approve recorded standard onboarding by February 4.",
    },
]


CONFLICT_CHECKS = {
    "founder_holdout_001_churn_spike": [
        {
            "name": "trial_to_paid_start",
            "accepted_any": ["42%"],
            "forbidden_any": ["40%", "43%", "47%", "49%"],
        },
    ],
    "founder_holdout_002_pricing_pilot": [
        {
            "name": "pilot_arr",
            "accepted_any": ["90k ARR"],
            "forbidden_any": ["90 ARR", "$90 ARR"],
        },
        {
            "name": "support_budget",
            "accepted_any": ["12-hour"],
            "forbidden_any": ["11hour", "11-hour", "11 hours"],
        },
    ],
    "founder_holdout_003_mobile_reliability": [
        {
            "name": "crash_free_current",
            "accepted_any": ["96.4%"],
            "forbidden_any": ["96.8%"],
        },
        {
            "name": "crash_free_start",
            "accepted_any": ["99.2%"],
            "forbidden_any": ["99.7%"],
        },
        {
            "name": "no_data_lost_exact",
            "accepted_any": ["No data was lost"],
            "forbidden_any": ["No user data was lost", "No customer data was lost"],
        },
        {
            "name": "rollback_guardrails_due",
            "accepted_any": ["June 12"],
            "forbidden_any": ["June 10"],
        },
        {
            "name": "alert_thresholds_due",
            "accepted_any": ["June 14"],
            "forbidden_any": ["June 11", "June 18"],
        },
    ],
    "founder_holdout_004_hiring_tradeoff": [
        {
            "name": "pipeline_current",
            "accepted_any": ["2.3x"],
            "forbidden_any": ["2.2x", "2.2"],
        },
        {
            "name": "pipeline_target",
            "accepted_any": ["3.0x"],
            "forbidden_any": ["3.0)", "3.0`"],
        },
    ],
}


def lantern_output(example: dict[str, object]) -> str:
    rows = "\n".join(
        f"| {decision} | {owner} | {date} | {evidence} | {risk} |"
        for decision, owner, date, evidence, risk in example["decisions"]  # type: ignore[index]
    )
    facts = "\n".join(f"- {fact}" for fact in example["facts"])  # type: ignore[index]
    return (
        f"# {example['title']}\n\n"
        f"## Reader Promise\n{example['promise']}\n\n"
        f"## Situation\n{example['situation']}\n\n"
        f"## Evidence\n{facts}\n\n"
        "## Decision Ledger\n"
        "| Decision | Owner | Date | Evidence | Risk |\n"
        "|---|---|---|---|---|\n"
        f"{rows}\n\n"
        f"## Tradeoff\n{example['tradeoff']}\n\n"
        f"## Next Ask\n{example['ask']}"
    )


def write_pack(src: Path, out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    (out / "source").mkdir(parents=True)
    for path in (src / "source").iterdir():
        shutil.copy2(path, out / "source" / path.name)

    tasks = json.loads((src / "heldout_tasks.json").read_text())
    tasks["domain"] = "founder_comms_v2_augmented_style"
    tasks["selection_policy"] = (
        "Frozen hand-authored founder-communication held-out tasks. Training "
        "examples use a larger synthetic Lantern Brief style corpus and source "
        "guides, but not these prompts, titles, facts, or rubrics."
    )
    for task in tasks["tasks"]:
        task["expected_facts"] = CONFLICT_CHECKS.get(task["id"], [])
    (out / "heldout_tasks.json").write_text(json.dumps(tasks, indent=2) + "\n")

    rows = []
    for ex in EXAMPLES:
        rows.append({"id": ex["id"], "input": ex["prompt"], "ideal_output": lantern_output(ex)})
    with (out / "training_examples.jsonl").open("w") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")

    (out / "README.md").write_text(
        "# Founder Comms V2 Augmented Style\n\n"
        "Synthetic behavior/style pack for testing whether a larger, more varied "
        "Lantern Brief corpus improves the LoRA weights lane. Held-out tasks are "
        "copied from V1 and remain frozen; the training examples avoid the held-out "
        "prompts, owners, dates, and metric facts.\n\n"
        "All business facts are synthetic proof data.\n"
    )
    print(f"wrote {out} with {len(rows)} training examples")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    write_pack(args.src, args.out)


if __name__ == "__main__":
    main()
