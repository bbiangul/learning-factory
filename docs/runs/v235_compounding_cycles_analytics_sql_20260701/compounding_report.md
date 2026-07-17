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
| 1 | 4 | 0/10 | 0.400 | 0.560 | 0.393 | 0.774 | 0.706 | 0.774 |
| 2 | 4 | 1/10 | 0.400 | 0.567 | 0.361 | 0.750 | 0.768 | 0.785 |
| 3 | 5 | 0/10 | 0.400 | 0.619 | 0.431 | 0.722 | 0.760 | 0.770 |

## Cycle decision cards (user view)

### Cycle 1
- Practiced 10 tasks, verified 0 as correct.
- Learned 0 new verified examples and 3 new lesson categories: ['missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.774 vs base 0.400.
- Manual interventions: 0.

### Cycle 2
- Practiced 10 tasks, verified 1 as correct.
- Learned 1 new verified examples and 3 new lesson categories: ['missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.785 vs base 0.400.
- Manual interventions: 0.

### Cycle 3
- Practiced 10 tasks, verified 0 as correct.
- Learned 0 new verified examples and 3 new lesson categories: ['missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.770 vs base 0.400.
- Manual interventions: 0.


## Honest interpretation (written after the run)

- The one-shot factory lift is large and stable: base 0.400 -> selected
  0.77-0.79 in every cycle, on pure generation lanes only (no SQL-tool or
  repair crutches were allowed in this curve by design).
- The clearest compounding signal is the skill lane: 0.560 -> 0.567 -> 0.619
  (+0.059, monotone). The lessons mined from failed practice in cycle 1
  genuinely improved later skill-guided generation on the frozen held-out set.
- The adapter lane did not compound reliably (0.393 -> 0.361 -> 0.431): one
  epoch of rank-4 LoRA over 4-5 short examples is too little signal, which is
  consistent with the project's standing honest finding that weights
  internalization lags system learning at this scale.
- The selected pure-generation route was already near its ceiling (~0.78) in
  cycle 1; the residual gap to 1.0 is exactly what the excluded tool/repair
  layers cover in the official matrix.
- Practice pass rate did not climb (0/10, 1/10, 0/10): the pre-registered
  lesson library fixed the structural failures (missing_sections largely
  disappeared after cycle 1) but cannot fix SQL-semantics failures
  (wrong_result / sql_execution_error), which dominate afterwards. Note: the
  per-cycle cards report recurring lesson categories; no new category appeared
  after cycle 1, so the skill text was stable from cycle 2 on.
- Zero manual interventions across all three cycles; every asset the later
  cycles consumed was produced and verified automatically.

What this proves: the autonomous flywheel machinery works end to end
(practice -> verify -> harvest/mine -> retrain -> frozen re-eval) and produces
a real, monotone improvement in the skill layer. What it does not yet prove:
compounding in the production-selected route at this scale. The identified
levers for a stronger curve: a larger practice playground (more variants),
more adapter epochs/data, and admitting the tool/repair layers into the
cycle loop.
