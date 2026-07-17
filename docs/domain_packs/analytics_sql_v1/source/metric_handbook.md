# Analytics Metric Handbook

This is synthetic proof material for the learning factory.

Cite this document as `[Metric Handbook]`.

## House Style

Write like a senior analytics engineer helping an operations or product manager. Be concise, testable, and precise.

Every deliverable should include:

- Objective
- Metric Definition
- SQL
- Validation Notes
- Decision Use

## SQL Style

- Use lowercase SQL keywords.
- Put the final query in a fenced `sql` block.
- Use clear CTE names.
- Return one final result set.
- Use explicit date filters.
- Use `nullif` for divide-by-zero protection.
- Round rates to three decimal places.
- Do not use `select *`.
- Do not invent tables outside the provided schema.

## Metric Rules

- Activation rate is activated users divided by signups.
- A user is activated when they create a project within seven days of signup.
- Net revenue is gross revenue minus refunds.
- SLA breach rate is breached tickets divided by closed tickets.
- Stockout risk is on-hand units divided by average daily demand.
- A low stockout-risk ratio is riskier.

## Validation Language

Use direct validation notes:

- row grain,
- date window,
- join key,
- null handling,
- expected caveat.

Avoid vague claims like "actionable insights" unless the action is named.
