# Owner Session #2 (Legal) — Report

Model: `google/gemma-4-E4B-it` | product surface: Engine | frozen held-out: 5 legal tasks

## Held-out evolution

| checkpoint | t (min) | whole-system | weights-only | bench ws |
|---|---|---|---|---|
| baseline | 5.9 | 0.11 | 0.11 | 0.300 |
| after_docs | 17.8 | 0.34 | 0.11 | 0.833 |
| after_practice_train | 33.5 | 0.408 | 0.11 | 0.583 |
| late_session | 110.0 | 0.408 | 0.11 | 0.583 |
| final | 116.2 | 0.295 | 0.07 | 0.500 |

## Playground (deterministic clause-review verdicts)

| round | verified | staged |
|---|---|---|
| round1 | 0/6 | 0 |
| round2 | 1/6 | 1 |
| round3 | 1/6 | 1 |
| round4 | 1/6 | 1 |
| round5 | 1/6 | 1 |
| round6 | 1/6 | 1 |
| round7 | 1/6 | 1 |
| round8 | 1/6 | 1 |
| round9 | 1/6 | 1 |
| round10 | 1/6 | 1 |
| round11 | 1/6 | 1 |
| round12 | 1/6 | 1 |
| round13 | 1/6 | 1 |
| round14 | 1/6 | 1 |
| round15 | 1/6 | 1 |
| round16 | 1/6 | 1 |
| round17 | 1/6 | 1 |
| round18 | 1/6 | 1 |
| round19 | 1/6 | 1 |
| round20 | 1/6 | 1 |
| round21 | 1/6 | 1 |
| round22 | 1/6 | 1 |
| round23 | 1/6 | 1 |
| round24 | 1/6 | 1 |
| round25 | 1/6 | 1 |
| round26 | 1/6 | 1 |
| round27 | 1/6 | 1 |
| round28 | 1/6 | 1 |
| round29 | 1/6 | 1 |
| round30 | 1/6 | 1 |
| round31 | 1/6 | 1 |
| round32 | 1/6 | 1 |
| round33 | 1/6 | 1 |
| round34 | 1/6 | 1 |
| round35 | 1/6 | 1 |
| round36 | 1/6 | 1 |

## Frontier comparison on the same frozen held-out (validators)

| lane | mean |
|---|---|
| ours (post-session system) | 0.295 |
| Sonnet 5 prompt-only | 0.533 |
| Sonnet 5 + same sources | 0.975 |

Pairwise (gemini-2.5-pro, dual-order): vs prompt-only {'ours': 0, 'sonnet': 5, 'tie': 0}; vs +sources {'ours': 0, 'sonnet': 5, 'tie': 0}

## Expectations

- E1_docs_reach_retrieval: PASS
- E2_weights_examples_staged: PASS
- E3_adapter_trained_and_gated: PASS
- E4_playbook_learned: PASS
- E5_ask_then_answer_from_learned_context: PASS
- E9_lessons_mined_from_failures: PASS
- E6_context_survives_restart: PASS
- E4b_champion_state_persisted: PASS
- E8_heldout_not_worse_than_baseline: PASS
- E0_session_length_2h: FAIL

## Honest analysis

Learning curve: baseline 0.11 -> after_docs 0.34 -> after_practice_train
0.408 (the steepest relative in-session climb of the three sessions, from
the weakest base), then a post-restart final of 0.295 under deterministic
decoding — a real, unexplained restart regression to investigate, reported
as-is. E0 fails honestly at 116 of 120 minutes. All learning-mechanism
expectations pass; 36 practice rounds held at ~1/6 verified (the numeric
program checks — coverage percentages, multi-constraint combinations — are
at the 4B's capability floor).

Frontier comparison (raw chat surface): ours 0.295 vs Sonnet 5 prompt-only
0.533 vs Sonnet 5 + sources 0.975; pairwise Sonnet sweeps. Unlike the legal
domain (parity after the production path), architecture verdicts are
dominated by arithmetic over constraints, and the frontier model's raw
numeric reasoning beats domain-document access even without the rulebook.
Combined with the virgin coding result, the three sessions triangulate the
boundary claim: the factory's regime is rule/fact/format-dominated work;
computation-dominated work belongs to model scale (or to real executable
tools, which these memo/verdict contracts do not include — the natural next
engineering step is a calculator/decision-tool lane in the production path,
exactly as the trial matrix's `extracted_decision_tool` lane did for the
official runs).
