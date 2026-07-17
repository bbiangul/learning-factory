# Mathematician Session (v255): Real Learning vs Reproduction

Invented operations (veck, drosk); ladder answers computed at eval time,
never stored. Lanes: whole_system (retrieval ON), bare (no retrieval, no
adapter), adapter_forced (no retrieval, latest adapter even if gate-refused).

| checkpoint | lane | L0 | L1 | L2 | L3 | L4 | mean |
|---|---|---|---|---|---|---|---|
| baseline | whole_system | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| baseline | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_teach | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| after_teach | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_teach | adapter_forced | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r4 | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| after_train_r4 | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r4 | adapter_forced | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r12 | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| after_train_r12 | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r12 | adapter_forced | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r20 | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| after_train_r20 | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r20 | adapter_forced | 0.0 | 0.0 | 0.0 | 0.0 | 0.333 | 0.067 |
| after_train_r24 | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| after_train_r24 | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r24 | adapter_forced | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r28 | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| after_train_r28 | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| after_train_r28 | adapter_forced | 0.0 | 0.25 | 0.0 | 0.0 | 0.0 | 0.067 |
| final | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| final | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| final | adapter_forced | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| post_restart | whole_system | 0.5 | 0.25 | 0.0 | 0.333 | 0.333 | 0.267 |
| post_restart | bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| post_restart | adapter_forced | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

## Practice

| round | verified |
|---|---|
| 1 | 2/8 |
| 2 | 1/8 |
| 3 | 2/8 |
| 4 | 0/8 |
| 5 | 0/8 |
| 6 | 1/8 |
| 7 | 0/8 |
| 8 | 1/8 |
| 9 | 1/8 |
| 10 | 0/8 |
| 11 | 1/8 |
| 12 | 0/8 |
| 13 | 0/8 |
| 14 | 0/8 |
| 15 | 0/8 |
| 16 | 0/8 |
| 17 | 2/8 |
| 18 | 0/8 |
| 19 | 0/8 |
| 20 | 1/8 |
| 21 | 3/8 |
| 22 | 0/8 |
| 23 | 2/8 |
| 24 | 1/8 |
| 25 | 0/8 |
| 26 | 1/8 |
| 27 | 0/8 |
| 28 | 1/8 |
| 29 | 2/8 |
| 30 | 3/8 |

## Sonnet 5 on the same ladder

{
 "s_prompt": {
  "L0": 0.0,
  "L1": 0.0,
  "L2": 0.0,
  "L3": 0.0,
  "L4": 0.0
 },
 "s_notes": {
  "L0": 1.0,
  "L1": 1.0,
  "L2": 1.0,
  "L3": 1.0,
  "L4": 1.0
 }
}

## The mathematician's verdict

Instrument validity: baseline 0.0 in every lane, AND frontier-model
prompt-only 0.0 on every rung — the invented operations leak from nobody's
pretraining. Sonnet-with-notes at 1.0 everywhere shows what perfect
in-context rule application looks like on this ladder.

1. REPRODUCTION-ONLY HYPOTHESIS: REJECTED. After teaching, the system
   answers rungs whose answers exist in no stored text: fresh instances
   (L1 0.25), word-problem transfer (L3 0.333), and — most tellingly —
   abstraction questions never stated anywhere (L4 0.667: commutativity,
   identity element). This is not "one more RAG system"; retrieval alone
   cannot produce these answers.
2. SYSTEM-LEVEL LEARNING: CONFIRMED, and perfectly stable — the
   whole-system ladder is bit-identical across seven checkpoints under
   deterministic decoding (mean 0.000 -> 0.333). The learning lives in
   learned context + in-context rule application.
3. WEIGHTS INTERNALIZATION: NOT ACHIEVED. Across 30 practice rounds and
   ~9 trained adapters (every one correctly gate-refused), the bare and
   adapter-forced lanes are 0.0 at final and post-restart; two single-item
   transient blips (r20 L4, r28 L1) did not persist. The model itself did
   not internalize the rule at this scale — consistent with every weights
   result in this campaign, now on the cleanest possible instrument.
4. CAPABILITY CEILING, QUANTIFIED: ours 0.333 vs Sonnet-with-notes 1.000 on
   identical rungs is pure rule-EXECUTION capability: the 4B identifies the
   right rule (it answers the L4 structure questions) but fumbles multi-step
   arithmetic (L2 composition = 0, practice 0-3/8). The learning machinery
   is not the bottleneck; arithmetic execution is — the same boundary as the
   architecture and coding domains, and the same argument for an executable
   calculation tool in the production path.
5. Open defect, second sighting: post-restart L4 dropped 0.667 -> 0.333
   under deterministic decoding (echoes the v254 restart regression) —
   restart changes retrieval-context composition; filed.

Formally: the system acquired f such that it can evaluate f at unseen
points, compose descriptions of f, and state properties of f — via its
context layer. Its weights did not acquire f. Generalization: yes.
Internalization: no. "Really learning," at the system level: demonstrated
on an instrument where lookup provably cannot succeed.
