# Simulated Owner Session — IT/Programming Domain (v239)

Model: `google/gemma-4-E4B-it` | elapsed: 122 min | product surface: `Engine` (learn / knowledge-gap / chat / train_and_gate / restart)

## Held-out evolution (frozen 5-task set, never used in learning)

| checkpoint | t (min) | held-out whole-system | held-out weights-only | bench ws | bench wo |
|---|---|---|---|---|---|
| baseline | 5.4 | 0.625 | 0.375 | 0.417 | 0.417 |
| baseline | 10.4 | 0.55 | 0.575 | 0.500 | 0.500 |
| after_docs | 24.8 | 0.6 | 0.6 | 0.500 | 0.500 |
| after_practice_train | 62.3 | 0.6 | 0.55 | 0.500 | 0.500 |
| late_session | 116.9 | 0.625 | 0.375 | 0.417 | 0.417 |
| final | 122.1 | 0.44 | 0.4 | 0.500 | 0.500 |

## Playground practice (verified by executed tests)

| round | verified | staged as training examples |
|---|---|---|
| round1 | 3/6 | 3 |
| round2 | 4/6 | 4 |
| round3 | 3/6 | 3 |
| round4 | 2/6 | 2 |
| round5 | 4/6 | 4 |
| round6 | 4/6 | 4 |
| round7 | 2/6 | 2 |
| round8 | 3/6 | 3 |
| round9 | 2/6 | 2 |
| round10 | 4/6 | 4 |
| round11 | 4/6 | 4 |
| round12 | 5/6 | 5 |
| round13 | 3/6 | 3 |
| round14 | 4/6 | 4 |
| round15 | 4/6 | 4 |
| round16 | 3/6 | 3 |
| round17 | 3/6 | 3 |
| round18 | 2/6 | 2 |
| round19 | 5/6 | 5 |
| round20 | 5/6 | 5 |
| round21 | 4/6 | 4 |
| round22 | 3/6 | 3 |
| round23 | 5/6 | 5 |
| round24 | 4/6 | 4 |
| round25 | 2/6 | 2 |
| round26 | 2/6 | 2 |

## Weights lane (adapter registry)

- `pack1-adapter1` status=rolled_back sha256=a5f85df36e48305f bytes=18192384
- `pack1-adapter2` status=rolled_back sha256=90f01d161dc2d49e bytes=18192384
- `pack1-adapter3` status=rolled_back sha256=b3228afc617c0874 bytes=9115400
- `pack1-adapter4` status=rolled_back sha256=17c003a08f6d41a2 bytes=9115400
- `pack1-adapter5` status=rolled_back sha256=4982f3f1bc622bde bytes=9115400
- `pack1-adapter6` status=rolled_back sha256=b45a1e3ade0d7b2f bytes=9115400
- `pack1-adapter7` status=rolled_back sha256=d5cf90a2a9697462 bytes=9115400
- `pack1-adapter8` status=rolled_back sha256=e78b3bedc0abe3ff bytes=9115400
- `pack1-adapter9` status=rolled_back sha256=ec5b69e509cc85b4 bytes=9115400
- `pack1-adapter10` status=rolled_back sha256=9b7003484dd6dbcc bytes=9115400
- `pack1-adapter11` status=rolled_back sha256=2e2ca3715c2d095d bytes=9115400
- `pack1-adapter12` status=rolled_back sha256=571ad4d7847a8685 bytes=9115400

## Expectations

- E1_docs_routed_to_rag: FAIL
- E2_weights_examples_staged: PASS
- E3_adapter_trained_and_gated: PASS
- E4_playbook_learned: PASS
- E10_wholesystem_not_worse: PASS
- E5_ask_then_answer_from_learned_context: PASS
- E9_lessons_mined_from_failures: PASS
- E9_lessons_mined_from_failures: PASS
- E9_lessons_mined_from_failures: PASS
- E3b_second_adapter_distinct_weights: PASS
- E9_lessons_mined_from_failures: PASS
- E6_context_survives_restart: PASS
- E4b_champion_state_persisted: PASS
- E8_heldout_not_worse_than_baseline: FAIL
- E7_practice_no_collapse: PASS
- E0_session_length_2h: PASS

Full event stream: `session_ledger.jsonl`; machine summary: `session_summary.json`.
