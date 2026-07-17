# v277 Internalization-Trigger Arc — final report (4 passes on real campaign data)

Question (Bruno): when is the ideal trigger to internalize, does it exist, did
we exercise it? Answer: policy designed from measured evidence, shipped into
the controller, exercised end-to-end on the v274 campaign's real sales_in pack.

| pass | what happened | gate | why (all four rollbacks CORRECT) |
|---|---|---|---|
| 1 | all 7 packs evaluated | not fired | unstable — every user had JUST corrected; policy refuses to bake in settling values (v271/F16 lesson enforced) |
| 2 | settled -> fired, 81 raw facts | rolled back | under the v258 factorial volume floor |
| 3 | amplified 5x -> 415 examples | rolled back | 0 gate tasks existed — gate couldn't SEE improvement (F25) -> self-authored holdout shipped |
| 4 | holdout split + sentence targets, 375 ex / 8 tasks | rolled back | gate SAW improvement (ws 0.25->0.375) but weights-only stayed ~0: generic curriculum potency below merit bar |

## Closed
- Trigger policy (hot + stable + feasible; gate arbiter): shipped, unit-tested,
  exercised. The stability guard and volume guard both fired correctly live.
- Self-authored held-out gate tasks (F25): shipped — the autonomous loop now
  measures itself.
- User burden confirmed: drop knowledge once; the factory generates, formats
  (F11), verifies (extractive = answer literally in source), amplifies, and
  self-gates. No regression ever deployed: champion protected 4/4 times.

## Open (F26): generic-curriculum POTENCY
375 amplified extractive QA from messy chat-taught one-liners internalize
0-1/8 held-out facts in this 4B — far below the structured domain generators
(v265: 390 worked examples -> 0.867; v256: coverage-designed -> 1.0). The
factorial's lesson was volume AND format AND coverage; the generic extractive
path has volume only. Candidate levers (not chased, to avoid metric-hunting):
LLM-authored worked paraphrases per fact, per-fact repetition schedules,
coverage-aware fact selection, more epochs for small packs.

Bottom line: the WHEN (trigger) is solved and safe; the HOW-WELL for fully
generic knowledge is the next optimization frontier. Structured generators
remain the potent path today.
