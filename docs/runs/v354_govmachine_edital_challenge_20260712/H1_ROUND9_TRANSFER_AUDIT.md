# H1 transfer round 9 audit

Run: Learning Factory practice job `9`, started through the visible Practice UI
on 2026-07-14.

Decision: **refused; `pack1-adapter4` remains champion**.

## Frozen inputs and lineage

- Candidate: `pack1-adapter6`
- Parent: `pack1-adapter4`
- New examples: exactly `178-189` (the 12-file frozen multi-document
  curriculum)
- Optional champion replay: `1, 31, 101, 148, 173, 176`
- Deferred examples: 16
- Candidate lineage: the 24 champion IDs plus exactly `178-189`
- H1 challenges: `47-52`, evaluation-only and absent from candidate lineage
- Preprocessing: 32 rows, zero changed rows, maximum 1,449 tokens at the
  frozen 1,536-token limit

## Resource audit

- 32/32 optimizer updates completed.
- 14 adapter tensors updated; 62 frozen parent tensors preserved.
- MLX-reported peak: `5.594 GB`.
- Independently sampled combined parent+trainer RSS peak: `6.55 GB`.
- Adapter artifact SHA-256:
  `64b8ce0a2fd4ec34c584947e1588cfc8b114b10a66a81e86757aee32b9a57b8a`.

This run did not reproduce the former 73-118 GB allocation bug.

## Gate result

The current 50-task baseline was `0.711667` whole-system and `0.705000`
weights-only. The candidate scored `0.691667` and `0.685000`.

- H1 exact wins: `0/6`
- H1 exact losses: `0/6`
- Generic retention: `12/12` before and after
- Inner checks: `29/29` before and after
- Material regression: challenge `19`, from `1.0` to `0.0`
- Promotion: correctly vetoed by both the merit gate and the catastrophic-task
  regression guard

The adapter registry's older `0.808712/0.801136` score for adapter4 was measured
before the six new zero-scoring H1 tasks were added. The comparable round-9
baseline is the 50-task `0.711667/0.705000` value above.

## What transferred and what did not

The exact H1 scorer remained at zero because required JSON paths were not
learned reliably after one exposure per new final-answer row. There was one
visible semantic movement: challenge 49 changed from an incorrect generic
procurement structure to the correct *menor preço por item / empreitada por
preço unitário* interpretation, but still used incompatible keys and item
structure, so it earned no exact leaf credit.

Challenges 47, 48, 50, and 51 were effectively unchanged. Challenge 52 became
shorter but still missed the Annex A/Annex E contradiction and still treated
the adhesion quantity ambiguity unsafely. No H1 fact or answer will be copied
into training.

## Root cause found in generic continual replay

The 12 new examples all supervise final synthesis after tool evidence. The
six-row replay sampler selected one initial tool-call row (`148`) but no
continuation tool-call row. Global action balancing then repeated row `148`
fourteen times to match final-answer count. This was action-balanced but not
conversation-stage-balanced.

Challenge 19 tests a continuation read after a search result. Adapter6 stopped
and returned the search summary instead of calling `read_dispatch_event`, which
explains the sole 1.0-to-0.0 regression. The failure is structural and
domain-agnostic: deterministic replay must preserve plain, initial-call,
continuation-call, and final-answer states before action oversampling.

The next run must not start until that generic replay defect is fixed and
covered by tests. The exact GovMachine harness remains gated off.

