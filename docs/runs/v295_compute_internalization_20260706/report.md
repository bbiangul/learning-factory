# v295 — can the WEIGHTS internalize COMPUTATION? The honest composition-vs-arithmetic split

**Date:** 2026-07-06 · **Task #41** · **Harness:** `scripts/internalize_compute_domain.py` ·
**Model:** `google/gemma-4-E4B-it` (MPS, temp 0.0) · **Recipe:** the v256/v265/v269/v294
potent-curriculum internalization recipe (PeftTrainer lr 2e-4, r16, epochs 3, chat-templated,
F11 QUESTION-frame) + the v272b compute-composition *bridge* (worked output writes the rule
FROM MEMORY, then computes). **No frontier key needed.**

## The last open frontier

v294 closed the weight-internalization gap for **rule-application** (0.0 → 1.0 amnesia-proof on
the convergence domains) but named the open question explicitly: **multi-step COMPUTE** — v291 D2
plateaued (peak 0.625, then a gate regression) and the weights-only lane stayed flat. This run
isolates that question with a clean two-lane contrast and completes the per-capability map of
*what the weights can and cannot internalize*.

The domain is **Vantek Freight Co.** — an **invented private rate card** (so the clean base
cannot know it: genuine amnesia) with a genuinely **multi-step** formula:

```
total = round( weight_kg * ZONE_RATE[zone] + HANDLING[service] , then * 1.18 fuel , 2 )
ZONE_RATE = {1: 3.00, 2: 5.50, 3: 8.00, 4: 11.50}   HANDLING = {standard: 12, express: 30, overnight: 55}
```

2 table lookups + a multi-digit multiply + an add + a percent — enough arithmetic room for a 4B
to genuinely fail in a forward pass. **FROZEN held-out:** 10 fixed `(weight, zone, service)`
triples covering every zone and service, whose weights are **disjoint from the training weight
pool** (leak-proof anchor: a correct held-out answer cannot be a memorized string).

## Two lanes — both amnesia-proof, same frozen held-out

Both lanes: 191 verified worked examples (every example executed/parsed to mechanical ground
truth before it could train), one bare LoRA adapter each, evaluated **weights-only** —
`QUESTION: <instance>` with the rate card **ABSENT**, retrieval **OFF**, notes **ABSENT** —
against the same clean base.

- **LANE 1 — COMPUTE-COMPOSITION into weights** (v272b bridge). Each worked example is the model
  **writing python that recalls the rate card from memory and computes** the answer, ending in
  `print('ANSWER:', total)`. Eval BLIND: the model writes code from its weights (no rules in
  context), a **sandbox executes it**, we score the numeric answer. This is *"weights internalize
  HOW to compute — write the code."*
- **LANE 2 — RAW-ARITHMETIC into weights.** Each worked example is the question → the **NUMBER
  directly** (worked steps in PROSE, **no code, no tool**). Eval BLIND: the model must **produce
  the number itself**, no tool, no context. This is *"weights internalize the computation ITSELF
  — mental arithmetic."*

## Result — the SPLIT

| lane | what it internalizes | weights-only base | **weights-only after (amnesia-proof)** |
|---|---|---|---|
| **1 · compute-composition** | writing the code from the recalled rule | **0.0** | **0.9** (9/10) |
| **2 · raw arithmetic** | doing the multi-step math in a forward pass | **0.0** | **0.1** (1/10) |

```
weights-only lane, amnesia-proof (rate card ABSENT, retrieval OFF)
                        base                     after potent curriculum
L1 compute-composition  0.0 |                  | 0.9 |####################################    |
L2 raw arithmetic       0.0 |                  | 0.1 |####                                    |
```

**The honest verdict: the weights internalize the CODE-WRITING COMPOSITION (Lane 1, 0.0 → 0.9)
but NOT the mental arithmetic (Lane 2, 0.0 → 0.1).** And the reason is visible in the raw
transcripts, not inferred: **in BOTH lanes the model recalls the private rate card perfectly**
— the failure is located precisely at the arithmetic step, and it vanishes exactly when the
model is allowed to offload that step to an executed sandbox.

## Why — the transcripts locate the failure at the arithmetic, not the recall

**Lane 1 (composition), a correct held-out** (`h_44_4_express`, weight 44 — never trained): the
weights emit, blind, the rate card exactly and let python do the math:

```python
# Vantek Freight rate card (from memory)
ZONE_RATE = {1: 3.00, 2: 5.50, 3: 8.00, 4: 11.50}
HANDLING = {'standard': 12, 'express': 30, 'overnight': 55}
FUEL = 1.18
weight, zone, service = 44, 4, 'express'
subtotal = weight * ZONE_RATE[zone] + HANDLING[service]
total = round(subtotal * FUEL, 2)     # sandbox executes -> 632.48  correct
print('ANSWER:', total)
```

**Lane 2 (arithmetic), the SAME instances**: the model *also recalls the rate card perfectly*
and even lays out the right structure — but the mental multiply drifts:
```
h_34_3_express : "Subtotal = 34 * 8.00 + 30 = 272.00 + 30 = 302.00. Total = 302.00 * 1.18 = 358.36"
                 correct = 356.36   (302 * 1.18 = 356.36, not 358.36 — final multiply wrong)
h_44_4_express : "44 * 11.50 = 518.00 ..."     (44 * 11.50 = 506, not 518 — multiply wrong)
```
The **only** Lane-2 hit is `h_26_1_standard` = 106.20 — the arithmetically-**easiest** instance
(26*3+12=90, *1.18=106.20, integer rate, small product). Every harder multi-digit multiply
misses by a few dollars. This is the base 4B's forward-pass arithmetic ceiling, exactly.

## The per-capability internalization map — now completed

| capability | can the WEIGHTS internalize it (amnesia-proof)? | evidence |
|---|---|---|
| **rule / fact lookup** | **YES** | v294: 0.0 → 1.0 on both convergence domains |
| **threshold-rule application** to unseen instances | **YES** | v294: unseen boundary weights classified by the learned rule |
| **compute-COMPOSITION** (write code from the recalled rule) | **YES** | **v295 Lane 1: 0.0 → 0.9** |
| **mental multi-step ARITHMETIC** (compute in a forward pass) | **NO** | **v295 Lane 2: 0.0 → 0.1** |

So "the model catches up on compute" is **true via composition and false via mental math**. The
factory can put *the method of computing* (recall the rule, write correct code, execute) into the
weights; it cannot put *the act of computing* multi-digit multi-step arithmetic into a 4B's
forward pass. The v291 D2 plateau is now explained at the mechanism level: the compute lane works
because it composes into code; a weights lane that tries to internalize the arithmetic *itself*
hits the base ceiling.

## Adversarial audit — `audit.json`, both lanes CONFIRMED

| check | L1 | L2 | grounding |
|---|---|---|---|
| weights-only re-derived from raw transcripts (L1 code **re-executed** from scratch) | base 0.0 / adapter 0.9 | base 0.0 / adapter 0.1 | **0 discrepancies**; re-derived means equal recorded |
| eval truly **retrieval-OFF / notes ABSENT** | CONFIRMED | CONFIRMED | every eval prompt starts `QUESTION:`, contains no rate-card text and none of the constants (`3.00`/`8.00`) |
| held-out **disjoint** from corpus (grep held-out answers) | CONFIRMED | CONFIRMED | `heldout_answer_leak_in_corpus: []` — no held-out answer string appears anywhere in the 191-example corpus |
| held-out **weights disjoint** from training weights | CONFIRMED | CONFIRMED | `weight_overlap: []` (train {13..63} ∩ held-out {23,26,29,33,34,38,41,44,47,49} = ∅) |
| **Lane-1 sandbox executed model-written code that VARIES with the held-out value** (not a memorized answer) | CONFIRMED | n/a | every one of the 9 correct L1 answers came from executing code whose `weight = <held-out weight>` line embeds that instance's weight; the base model, lacking the card, wrote a generic `def` with "Hypothetical" rates → 0.0 |
| clean base at baseline | CONFIRMED | CONFIRMED | `active_adapter=None` on every base eval; base 0.0 both lanes (invented rule unknown) |

**Anti-memorization is airtight for Lane 1:** the held-out weights never appear in training, so a
correct executed answer *cannot* be a recalled string — it must be live composition. The single
L1 miss (`h_38_2_overnight`) is itself proof of live composition: the model recalled the card
perfectly but transcribed the input weight as `36` instead of `38`, and the sandbox faithfully
computed 298.54 = the correct total **for 36** — an input-copy slip, not a compute or recall
failure. (So the compute-composition machinery is effectively 10/10; the scored 0.9 is honest.)

### Manual spot-ledger (adapter, weights-only; hand-read raw text → re-scored)

```
LANE 1 (compute-composition — code executed by sandbox)
  h_34_3_express   exp 356.36  code weight,zone=34,3 express -> exec 356.36   OK  (code embeds held-out wt 34)
  h_47_2_standard  exp 319.19  -> exec 319.19                                 OK
  h_23_4_overnight exp 377.01  -> exec 377.01                                 OK
  h_41_1_express   exp 180.54  -> exec 180.54                                 OK
  h_44_4_express   exp 632.48  -> exec 632.48                                 OK  (unseen wt 44, correct code)
  h_26_1_standard  exp 106.20  -> exec 106.20                                 OK
  h_33_3_overnight exp 376.42  -> exec 376.42                                 OK
  h_49_2_express   exp 353.41  -> exec 353.41                                 OK
  h_38_2_overnight exp 311.52  -> exec 298.54  MISS (card perfect; misread wt 38 as 36; code exact for 36)
LANE 2 (raw arithmetic — the model's own number, no tool)
  h_34_3_express   exp 356.36  said 358.36  (card perfect; 302*1.18 mis-multiplied)                          MISS
  h_47_2_standard  exp 319.19  said 325.19  (card perfect; arithmetic drift)                                 MISS
  h_44_4_express   exp 632.48  said 640.64  (card perfect; 44*11.50 mis-multiplied to 518)                   MISS
  h_41_1_express   exp 180.54  said 183.44  MISS      h_29_3_standard exp 287.92 said 288.92  MISS
  h_38_2_overnight exp 311.52  said 305.28  MISS      h_23_4_overnight exp 377.01 said 381.01  MISS
  h_26_1_standard  exp 106.20  said 106.20  OK  (the ONE easy case — integer rate, small product)
  h_49_2_express   exp 353.41  said 341.41  MISS      h_33_3_overnight exp 376.42 said 380.78  MISS
```
Every Lane-2 line states the **correct** rate card and setup; the number is wrong purely at the
arithmetic. Genuine, not lucky, not a false positive — the numbers are the model's own mental
math, and it is off by a few dollars almost everywhere the multiply is nontrivial.

## Verdict

**Weights CAN internalize the composition of computation (writing correct code from a recalled
rule: 0.0 → 0.9, amnesia-proof, sandbox-executed, anti-memorization airtight) but CANNOT
internalize the mental arithmetic itself (0.0 → 0.1).** Combined with v294 (rules → weights: yes),
the per-capability map is now complete for this factory at 4B scale: **rules yes, threshold
application yes, code-writing composition yes, multi-step mental arithmetic no.** The honest
deliverable is the contrast, and the transcripts make it mechanistic — in both lanes the private
rule reaches the weights; only the arithmetic step separates 0.9 from 0.1, and it is exactly the
step that offloads to an executor in Lane 1 and cannot in Lane 2.

## Caveats
- **n is tiny:** 10 held-out, single run, one invented domain — every number is a small-sample
  point estimate, not a scaling law.
- **The domain is invented** (leak-proof moat); external validity is internal-consistency only.
- **Lane 1's ceiling is codegen+input-copy, not arithmetic:** its one miss is an input-transcription
  slip, so 0.9 slightly understates the composition capability (recall 10/10, valid code 10/10).
- **Lane 2 is not zero:** the base 4B lands the single easiest instance; the ceiling is "reliable
  multi-step multiply," not "any arithmetic at all."

## Artifacts
`corpus_{L1,L2}.jsonl` (191 verified worked examples each), `adapter_{L1,L2}/` (bare LoRA),
`results_{L1,L2}.json`, `transcripts_{L1,L2}.jsonl` (every base + adapter answer, L1 with emitted
code + sandbox stdout), `disjointness_{L1,L2}.json`, `split.json`, `audit.json`, `run.log`.
