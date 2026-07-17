# Member Benefits Handbook

This is synthetic proof material for the learning factory.

Cite this document as `[Benefits Handbook]`.

## House Style

Write like a senior benefits operations lead helping a claims manager make clear decisions.

Every deliverable should include:

- Objective
- Policy Read
- Decision Table
- Decision JSON
- Risk and Escalation
- User Message

Use plain language. Name the claim owner. Separate approved, denied, and review decisions. Do not invent benefits outside the policy cards.

## Decision State

Every adjudication deliverable must include one fenced `json` block. The JSON block must contain a `decisions` array. Each row must include:

- `claim_id`
- `decision`
- `amount`
- `owner`
- `risk`
- `reason`

The JSON decision state is the source of truth used by operations tooling.

## Escalation Language

Use:

- `green` for routine approval,
- `yellow` for capped, exception, or manager-review cases,
- `red` for denial or missing eligibility.

## User Message Style

The user-facing message should be firm, brief, and specific. It should name the policy reason without sounding punitive.
