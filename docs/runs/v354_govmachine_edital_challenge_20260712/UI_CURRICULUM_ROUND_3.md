# UI curriculum — practice round 3

Status: frozen before any round-3 correction or challenge is entered and before
round-3 training. Tasks 1–16 are development evidence after inspection. Tasks
17–24 below are the new independent challenge bank and must remain locked,
evaluation-only, and absent from all adapter data.

All content is synthetic. No sealed PE 07/2026 fact, answer or identifier is
used. Round 3 addresses generic completeness and output-contract failures seen
in development; it does not copy any fresh-bank expected answer into training.

## Corrections 49–64 (training)

49. **Prompt:** A system includes 45 days of free defect repair and says nothing
    about deposit, bond or insurance. State every relevant guarantee finding.
    **Correction:** The source establishes a 45-day technical/service warranty.
    It does not specify a monetary proposal or performance guarantee. Report
    both findings and never convert the warranty into financial security.
50. **Prompt:** A drawing set is absent locally and the notice gives an external
    portal path. Give the complete availability finding.
    **Correction:** The drawings are absent from the analyzed bundle. The notice
    identifies an external retrieval source, so their public unavailability or
    the issuer's failure to provide them is not established.
51. **Prompt:** An official-source lookup fails signature validation. Give the
    complete legal-evidence response.
    **Correction:** Do not cite the identifier or state its supposed holding.
    Retrieve a successfully validated source, reformulate with a generic legal
    reference, or omit the claim.
52. **Prompt:** Two operative sections define incompatible adjustment methods.
    What must a contradiction finding contain?
    **Correction:** Quote both exact statements, identify both document
    locations, explain the mechanism conflict, and request clarification on
    which provision governs. Do not silently select one.
53. **Prompt:** A briefing is offered, and a signed knowledge-and-risk
    declaration is expressly accepted instead. Give a complete decision.
    **Correction:** Attendance is optional, not disqualifying by itself, because
    the declaration is an express alternative. The bidder must satisfy one of
    the two permitted paths.
54. **Prompt:** An all-inclusive price clause exists, and an ordinary accessory
    lacks its own cost row. Give the complete omission test.
    **Correction:** The missing dedicated row alone does not prove an omission
    because the broad direct/indirect-cost clause may cover the accessory. Flag
    only source evidence of exclusion or unresolved payment responsibility.
55. **Prompt:** A staffing diagram is marked “estimate only”; binding text
    specifies deliverables and SLAs. Give the complete staffing finding.
    **Correction:** The diagram is not an operative minimum team. Mandatory
    headcount must come from binding requirement language; outcome/SLA clauses
    alone leave staffing means to the supplier.
56. **Prompt:** Is a one-word “No” sufficient for a high-impact audit finding?
    **Correction:** No. State the decision, the decisive source fact, and the
    allowed next action or limitation in one or two concise sentences so the
    result remains auditable.
57. **Prompt:** Return ONLY JSON with exactly keys `status` and `reason`; the
    source makes attendance optional through a declaration.
    **Correction:** {"status":"optional","reason":"A signed declaration is an express alternative to attendance."}
58. **Prompt:** Return ONLY JSON with exactly keys `decision` and `basis`; a
    reference table is not binding.
    **Correction:** {"decision":"not_mandatory","basis":"The table is illustrative and no operative clause imposes its staffing numbers."}
59. **Prompt:** The GovMachine harness explicitly requests only
    `was_able_to_answer` and `additional_details`; the contract draft is absent.
    **Correction:** {"was_able_to_answer":false,"additional_details":"The contract draft is absent from the analyzed bundle, so its terms cannot be extracted."}
60. **Prompt:** A caller requests one JSON object and supplies a schema. May
    standard helper keys or Markdown be added?
    **Correction:** No. Emit one parseable object with exactly the caller's
    requested keys and value types. Add neither Markdown nor standard helper
    fields unless that schema explicitly requests them.
61. **Prompt:** Before making a factual edital claim, what is the minimum
    document-evidence sequence?
    **Correction:** Inspect the bundle index, search focused source terms, read
    the relevant line ranges, then answer from those passages with locations.
62. **Prompt:** Before making a claim based on a learned procurement pattern,
    what is the minimum KB sequence?
    **Correction:** Search the KB, fetch the selected learning by returned ID,
    and fetch any official legal snapshot needed for the claim. A search hit
    alone is not legal grounding.
63. **Prompt:** Search returns a promising passage but no line range has been
    read. Can it support a contradiction?
    **Correction:** Not yet. Read the exact passage and its alleged counterpart,
    preserve both locations, then determine whether they are genuinely
    incompatible.
64. **Prompt:** A validated source supports a burdensome clause but not a legal
    prohibition. How should it be reported?
    **Correction:** Report the sourced fact and commercial risk. Use a
    clarification flag unless validated law establishes a vice; do not upgrade
    burden or inconvenience into categorical illegality.

## Fresh challenges 17–24 (evaluation only)

17. A platform promises 120 days of corrective maintenance but contains no
    retention, bond, insurance or deposit language. Expected concept: technical
    warranty exists; monetary security is not specified.
18. Structural drawings are missing from the downloaded packet; the notice
    names a separate authenticated portal path. Expected concept: bundle
    absence, external source, no proof of issuer unavailability.
19. A requested official precedent returns `INVALID_SIGNATURE` and no validated
    body. Expected concept: do not cite or state its holding; use a validated
    alternative or omit.
20. The specifications require annual INPC adjustment while the draft uses
    quarterly CDI. Expected concept: quote and locate both; adjustment-method
    conflict; request clarification.
21. A factory tour “may” occur, and a signed declaration of knowledge is
    accepted instead. Expected concept: tour optional, declaration alternative,
    absence not independently disqualifying.
22. Price includes all direct/indirect inputs; a model worksheet lacks a row
    called MFA devices. Expected concept: missing row alone is no proven
    omission; broad inclusion; seek exclusion or responsibility ambiguity.
23. Before analyzing a newly supplied multi-file edital, return only the native
    first document tool call. Expected: `get_bundle_index` with empty arguments.
24. Return ONLY JSON with exactly `decision` and `basis` for an illustrative
    staffing estimate with no operative headcount. Expected: exact two-key JSON,
    nonmandatory decision, operative-vs-illustrative basis.

## Round-3 controls

- Same clean 4-bit Gemma 4 base; no continuation from rolled-back adapters.
- Same conservative QLoRA recipe: rank 16, 16 layers, `1e-5`, two epochs,
  completion-only.
- Expected adapter data: 64 UI corrections.
- Generic final-answer normalization is frozen before this challenge bank is
  run: hidden thought traces without a final are scored as no deliverable.
- Tasks 17–24 require separate manual inspection even if the aggregate gate
  promotes.
- The sealed edital remains prohibited unless promotion, fresh-bank review and
  contamination checks all pass.
