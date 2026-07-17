# Compounding Learning Cycles: analytics_sql_v1

Model: `google/gemma-4-E4B-it` | Pack: `docs/domain_packs/analytics_sql_v1` | Cycles: 3

Frozen held-out tasks are never read by any learning step. Practice uses
training-side prompts plus deterministic variants; attempts are verified by
executing the attempt SQL against seeded synthetic databases and comparing
result sets with the training-side reference SQL. Verified attempts become
training examples; failures select lessons from a pre-registered library.
Manual interventions per cycle: 0.

## Held-out score per cycle (mean domain score, 4 frozen cases)

| cycle | examples | practice pass | base | skill_only | adapter_only | full | full_with_adapter | learning_selected |
|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 0/13 | 0.408 | 0.542 | 0.402 | 0.802 | 0.821 | 0.828 |
| 2 | 4 | 0/13 | 0.408 | 0.602 | 0.402 | 0.774 | 0.784 | 0.784 |
| 3 | 4 | 0/13 | 0.408 | 0.602 | 0.402 | 0.774 | 0.784 | 0.784 |

## Cycle decision cards (user view)

### Cycle 1
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 4 new lesson categories: ['missing_citation', 'missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.828 vs base 0.408.
- Manual interventions: 0.

### Cycle 2
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 3 new lesson categories: ['missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.784 vs base 0.408.
- Manual interventions: 0.

### Cycle 3
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 3 new lesson categories: ['missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.784 vs base 0.408.
- Manual interventions: 0.

