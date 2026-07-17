# v275: Internalization vs Context Engineering — the frontier cell (Sonnet 5)

Instrument: invented-ops ladder (leak-proof; labels computed at eval).
Reference: our 4B bare adapter = 1.000 with NOTHING in context (v256).

| lane | L0 | L1 | L2 | L3 | L4 | mean |
|---|---|---|---|---|---|---|
| Sonnet prompt-only (leak check) | 0 | 0 | 0 | 0 | 0.333 | 0.067 |
| Sonnet + clean notes (perfect RAG) | 1.0 | 1.0 | 1.0 | 1.0 | 0.667 | 0.933 |
| Sonnet + notes buried in 24 distractor domains | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.000 |
| Sonnet + subtly DRIFTED note (one formula corrupted) | 1.0 | 0.5 | 0.0 | 0.333 | 0.667 | **0.467** |
| ours: weights only, no context at all (v256 ref) | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.000 |

## Findings (one prediction refuted, one confirmed)
1. REFUTED (registered before data): "frontier attention dilutes among
   look-alike distractors." It does not at this scale — Sonnet 5 found the
   right domain among 24 same-shaped invented domains perfectly. Attention
   dilution/crowding is a WEAK-MODEL failure mode (our 4B suffered it — F10
   lesson-crowding), not a frontier one, at 24-distractor scale.
2. CONFIRMED, and it is the heart of the difference: with ONE subtly
   corrupted line in otherwise-correct notes, Sonnet dropped 0.933 -> 0.467,
   faithfully applying the drifted formula. Context engineering TRUSTS ITS
   STORE — garbage in, gospel out. The identical corruption class was
   rejected 12/12 by our verification gate before it could reach weights
   (v261-C), and weights cannot be edited by a bad note afterward.

## The measured answer to "what is the difference"
- Context engineering = RENTED knowledge: instant to update, unlimited
  capacity, composes effortlessly (v270: rules-in-context 1.0 immediately) —
  but it must be delivered intact on every query, dies with the store
  (agents post-wipe 0.067/~0.0), pays tokens+latency per query (6.9s vs
  14-33s), and is believed AS-IS (0.933 -> 0.467 under one drifted line).
- Verified internalization = OWNED knowledge: expensive to acquire (training
  cycle), capacity-bounded (F12 interference), composition must be taught
  (v272b) — but it is always present (amnesia 1.000), has no retrieval or
  trust step to attack, and admits only what passed verification (0/12
  corruptions absorbed).
- The frontier does not change this trade-off; it just executes the context
  side brilliantly WHEN the store is correct. The failure axis that
  separates the two is TRUST IN THE STORE, not retrieval quality.

Caveats: n=15 items/lane, one model, one corruption pattern, single run.
