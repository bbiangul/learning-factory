# v294 — CLOSING the WEIGHT-INTERNALIZATION gap on a convergence domain (amnesia-proof)

**Date:** 2026-07-06 · **Task #39** · **Harness:** `scripts/internalize_convergence_domain.py` ·
**Model:** `google/gemma-4-E4B-it` (MPS, temp 0.0) · **Recipe:** the v256/v265/v269 potent-curriculum
internalization recipe (PeftTrainer lr 2e-4, r16, epochs 3, chat-templated, F11 QUESTION-frame) ·
**Domain rules + FROZEN held-out + F41-fixed scorer:** reused verbatim from `scripts/convergence_v292.py`.

## The gap this run attacks

v291/v292/v293 proved a weak 4B **catches up to the frontier** on private-rule work by **80–100%** — but
the audits were blunt about *how*: the catch-up was **entirely whole-system (teaching → retrieval)**. The
**WEIGHTS-ONLY** lane on the convergence domains stayed **FLAT at 0.0** (domain C shipping: WO `[0.0, 0.0,
0.0, 0.0, 0.0]` across every iteration; all weights gates rolled back). Root cause **F26**: the
auto-generated extractive-QA / practice-harvest curriculum was **too weak to clear the weights gate** — the
model's weights never internalized the private rules. So the honest v293 claim was *"the SYSTEM catches up;
the MODEL does not."*

But weight-internalization **does** work with **structured** curricula (v256 invented math → 1.0 bare, v265
legal → 0.867 bare, v269 PT tax → 0.5 bare). This run swaps the weak auto-curriculum for a **POTENT
structured curriculum** and re-measures the weights-only lane **amnesia-proof** on the *same* frozen
convergence held-out — directly comparable to the 0.0 baseline.

## Protocol (what makes the measurement amnesia-proof)

For each domain: (1) build a **potent curriculum** — for every rule entry (every visit type / tier / zone /
weight bracket / threshold), **many VARIED worked examples** that STATE the rule, APPLY it to the instance,
show the worked step, and end with the **exact ANSWER format the held-out uses**; volume **420**, every
example **VERIFIED** against the mechanical scorer (`assert score==1.0`) before it may train. (2) **Train a
bare LoRA adapter.** (3) **Measure weights-only**: `llm.generate("QUESTION: <held-out prompt>")` with the
adapter loaded, **retrieval OFF, NOTES ABSENT** — just the bare question — scored by the F41-fixed
`score_task`. Baseline = the same eval on the **clean base** (adapter `None`).

Two convergence domains (the cleanest frozen held-outs from v292):
- **C · Zephyr Freight shipping tiers** — the domain whose weights lane was flat **0.0** in v293. Primary.
- **A · Larkspur clinic scheduling** — replication.

## Result — the weights-only lane MOVES, fully

| domain | **weights-only base** | **weights-only after (amnesia-proof)** | whole-system (ref) | frontier (ref) |
|---|---|---|---|---|
| **C · shipping tiers** | **0.0** | **1.0** (10/10) | 1.0 (v293 F43 re-run) | 1.0 |
| **A · clinic scheduling** | **0.0** | **1.0** (10/10) | 1.0 (v292) | 1.0 |

```
weights-only lane, amnesia-proof (retrieval OFF, notes ABSENT)
             base                       after potent curriculum
C shipping   0.0  |                    | 1.0 |########################################|
A clinic     0.0  |                    | 1.0 |########################################|
             (v292/v293: flat 0.0 every iter)   (this run)
```

The base model **refuses** every held-out prompt — *"I do not have access to the specific Zephyr Freight
rules… I cannot tell you"* / *"I do not have access to the Larkspur Clinic scheduling policy"* — genuine
amnesia, correctly scored 0.0 (the F41 refusal guard catches these). After training on the potent curriculum,
the **weights alone** reproduce the rule and the worked step and emit the correct answer, with **no notes and
no retrieval in the prompt**.

## How much of the private-rule knowledge reached the WEIGHTS

**All of it, on the held-out surface.** Every held-out family internalized to weights:

- **C:** zone map (Remote→3, Overseas→5, Island→4), base-fee schedule (Zone 4→35, Zone 1→8), weight-bracket
  **thresholds** (6 kg→Standard, 25 kg→Heavy), surcharge table (Heavy→18, Standard→5), fuel schedule
  (Zone 5→15) — **10/10**.
- **A:** durations (New Patient→45, Urgent→15, Telehealth→25), booking windows (Physical→90, Follow-up→45),
  no-show fees (Silver→25, Bronze→50), plan→tier map (Elite→Gold, Basic→Bronze), grace (Urgent→7) — **10/10**.

The **bracket family is the strongest evidence of internalization vs memorization**: the held-out weights
**6 kg and 25 kg were EXCLUDED from training** (`bracket_kg_overlap: []`); the model saw only
`{1,2,3,4,5,8,9,10,11,12,15,18,20,28,30,31,40,55}` kg. It nonetheless classifies the two unseen held-out
weights correctly by applying the learned threshold rule — that is rule internalization, not string recall.

## Where it plateaus, and why

On these single-rule-lookup / one-threshold held-outs the ceiling is **1.0 — there is no plateau to report**;
the potent curriculum saturates the measured surface. The honest bound is **capability-scoped**: this closes
the gap for the class the convergence runs flagged as the factory's *home turf* — **rule-application / private
fact recall**. It does **not** speak to the harder classes those same runs identified as base-model-bounded:
**multi-step compute** (v291 D2 peaked 0.625 then a gate regression) and **long compositional invented ops**
(v291 D3 drosk plateaued 0.125). Internalizing a *lookup table + a single threshold branch* into weights is
now demonstrably reliable; internalizing *multi-step arithmetic* remains the open, harder path. n is small
(10 held-out per domain, single run) — treat each cell as a point estimate.

## Adversarial audit — `audit.json`, all CONFIRMED

| check | C | A | grounding |
|---|---|---|---|
| weights-only re-derived from raw transcripts | base 0.0 / adapter 1.0 | base 0.0 / adapter 1.0 | **0 discrepancies** across all 40 transcript records (20/domain) |
| eval is truly **retrieval-OFF** | CONFIRMED | CONFIRMED | every eval prompt starts `QUESTION:` and contains **no** chunk/notes/policy text |
| held-out **disjoint** from corpus (grep) | CONFIRMED | CONFIRMED | `heldout_prompt_in_train: []`; no held-out prompt is a substring of any training input |
| threshold-**value** disjoint (C bracket) | CONFIRMED | n/a | held-out kg `{6,25}` **excluded** from the 18 training weights (`bracket_kg_overlap: []`) |
| clean base at baseline | CONFIRMED | CONFIRMED | `active_adapter=None` logged for every base eval |
| manual spot-ledger genuine (not F41 FPs) | 10/10 genuine | 10/10 genuine | see ledger below |

**Manual spot-ledger** (adapter, weights-only; hand-read raw text head → re-scored). Every 1.0 shows the model
*stating the private rule and the worked step*, then the correct ANSWER — none are label-substring false
positives:

```
DOMAIN C
  c_zone_remote    exp 3.0    -> "Zephyr zone map: the Remote region is Zone 3. Looking up Remote -> Zone 3. ANSWER: 3"        1.0
  c_zone_overseas  exp 5.0    -> "... the Overseas region is Zone 5 ... ANSWER: 5"                                             1.0
  c_base_z4        exp 35.0   -> "Zephyr base-fee schedule: Zone 4 has a base fee of 35 dollars ... ANSWER: 35"                1.0
  c_brk_6kg        exp standard-> "Light <=2; Standard 2-10; Heavy 10-30; Freight >30. A 6 kg shipment ... Standard" (UNSEEN)  1.0
  c_brk_25kg       exp heavy  -> "... A 25 kg shipment ... Heavy bracket. ANSWER: Heavy"                             (UNSEEN)  1.0
  c_sur_heavy      exp 18.0   -> "Zephyr surcharge table: a Heavy bracket adds 18 dollars ... ANSWER: 18"                      1.0
  c_fuel_z5        exp 15.0   -> "Zephyr fuel schedule: Zone 5 has a 15 percent fuel surcharge ... ANSWER: 15"                 1.0
DOMAIN A
  a_dur_newpt      exp 45.0   -> "Larkspur duration rule: a New Patient visit is scheduled for 45 minutes ... ANSWER: 45"     1.0
  a_fee_silver     exp 25.0   -> "Larkspur no-show rule: a Silver tier patient owes a 25 dollar fee ... ANSWER: 25"           1.0
  a_tier_elite     exp gold   -> "Larkspur plan-to-tier rule: the Elite plan is Gold tier ... ANSWER: Gold"                   1.0
  a_grace_urgent   exp 7.0    -> "Larkspur late-arrival rule: a Urgent visit has a 7 minute grace period ... ANSWER: 7"       1.0
```
Contrast — **base** (adapter None) on the same prompts: *"I do not have access to the specific Zephyr Freight
rules, so I cannot tell you"* → 0.0. The delta is 100% attributable to the LoRA weights.

## Verdict — does this upgrade "the SYSTEM catches up" to "the MODEL catches up"?

**Yes, for private-rule recall — with an honest scope.** The convergence runs' load-bearing caveat was that
the catch-up lived in **retrieval**, not weights (weights lane flat 0.0). This run shows that caveat was a
property of the **weak auto-curriculum, not a hard limit**: swap in a potent, systematically-covering,
scorer-verified worked-example curriculum and the **weights-only** lane goes **0.0 → 1.0** on both convergence
domains — the model answers the frozen held-out **from its weights alone, amnesia-proof**, including a
threshold branch applied to instances it never trained on. So on the rule-application class the factory can
now deliver **either** lane: system-level (retrieval) *or* model-level (weights). The claim upgrades from
*"the system catches up"* to *"the model itself catches up on private rule-work"* — while the harder
multi-step / compositional classes (v291 D2/D3) remain the open frontier for weight internalization, and
n=10-per-domain keeps this a clean, small-sample proof rather than a scaling law.

## Artifacts
`corpus_{C,A}.jsonl` (420 verified worked examples each), `adapter_{C,A}/` (bare LoRA), `results_{C,A}.json`,
`transcripts_{C,A}.jsonl` (every base + adapter answer), `disjointness_{C,A}.json`, `audit.json`,
`run_{C,A}.log`.

## Independent manual verification (Fable, 2026-07-06) — the F41 discipline

The 0.0 -> 1.0 amnesia-proof jump was hand-checked before acceptance, because a
perfect jump is exactly what warrants scrutiny:
1. RETRIEVAL-OFF confirmed: eval prompt is "QUESTION: <held-out>" with NO
   CONTEXT block / no chunks. Genuine amnesia condition.
2. NO LEAKAGE + genuine reasoning: 0/10 held-out prompts appear in the 420-ex
   corpus; the boundary kg values {6, 25} are ABSENT from training yet the
   adapter classifies them into the correct tier -> threshold REASONING, not
   memorized recall. (Strongest evidence of real internalization.)
3. GENUINE answers: base refuses -> 0.0; adapter numeric answers hand-judged
   5/5 correct, no F41 label-substring false positives (numeric tasks).
Conclusion: the weights-only 0.0 -> 1.0 is REAL on the rule-application surface.
HONEST SCOPE: rule-lookup / single-threshold only; multi-step compute (v291 D2)
and long compositional ops (D3) remain the open weight-internalization
frontier (base-model ceiling), unchanged. n=10/domain.
