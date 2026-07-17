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
| 1 | 4 | 0/13 | 0.395 | 0.534 | 0.375 | 0.760 | 0.749 | 0.795 |
| 2 | 4 | 0/13 | 0.395 | 0.569 | 0.369 | 0.762 | 0.748 | 0.778 |
| 3 | 4 | 0/13 | 0.395 | 0.585 | 0.364 | 0.741 | 0.793 | 0.793 |

## Cycle decision cards (user view)

### Cycle 1
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 4 new lesson categories: ['missing_citation', 'missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.795 vs base 0.395.
- Manual interventions: 0.

### Cycle 2
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 2 new lesson categories: ['sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.778 vs base 0.395.
- Manual interventions: 0.

### Cycle 3
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 3 new lesson categories: ['missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.793 vs base 0.395.
- Manual interventions: 0.


## Honest interpretation (v2 ablation: epochs 4, rank 8, 13-item playground)

Comparison against v235 (epochs 1, rank 4, 10 items), same protocol:

- REPLICATED: the skill lane compounds monotonically in both runs
  (v235: 0.560 -> 0.619, +0.059; v238: 0.534 -> 0.585, +0.051). Lessons mined
  from verified practice failures reliably improve later skill-guided
  generation on the frozen held-out set, across independent configurations.
- CONFIRMED NEGATIVE: 4x epochs and 2x rank did not unlock weights
  compounding — adapter_only is flat-to-declining (0.375 -> 0.364), and
  practice verification dropped to 0/13 every cycle (vs 1 verified pass in
  v235), consistent with the project's standing finding that naive
  self-distillation-style training overfits small example sets: the stronger
  adapter pushed outputs toward memo style and away from SQL correctness.
- The selected pure-generation route stays at its no-tools ceiling
  (~0.78-0.80) in both runs.

Conclusion for the paper: lesson/skill compounding is a replicated effect;
weights compounding does not appear at 4-example scale under either gentle or
aggressive LoRA configs. The remaining untested lever is a materially larger
verified-example pool (the v239 owner session produced 89 verified attempts —
but concentrated on 6 unique prompts, which is exactly the dedup-vs-diversity
gap; a wider playground is the next experiment, not more epochs).
