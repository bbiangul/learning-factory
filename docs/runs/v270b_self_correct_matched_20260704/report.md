# v270b: matched-condition self-correction — the capability-ceiling result

v270 harvested WITH rules in context (39/40) but blind eval regressed
(0.167->0.0): we hypothesized the harvest was mismatched to deploy. v270b
tests the fix: harvest under the BLIND deploy condition.

## Result
- blind first-attempt BEFORE: 0.000
- self-correction harvested: **0/40** blind-correct programs — even with
  verifier feedback stating the correct answer, the correct band, and the
  correct deduction, the model could not produce correct blind code.
- (no harvest -> no training; the "after" is undefined.)

## Combined v270 + v270b conclusion (honest, load-bearing)
Two experiments bound the self-improvement-via-harvested-code loop:
1. WITH rules in context, self-correction fixes the model's code (39/40), but
   training on those fixes does not transfer to the blind condition and can
   degrade it (v270: 0.167->0.0).
2. BLIND, self-correction fails outright (0/40) — the 4B cannot write correct
   multi-branch tax-selection code without the rule table, even when told the
   answer.

Therefore: verified self-correction does NOT close a capability that is
beyond the base model's reach. You cannot bootstrap a skill the model
fundamentally cannot perform; the self-improvement loop is bounded by the
base model's capability floor. This is the honest limit of "self-detect + fix
+ retrain": it improves capabilities the model CAN do (rule recall — v256,
v265, v269 all show weight internalization of rules), but not ones it cannot
(robust blind multi-branch code generation).

## Consequence (routes the answer, consistent with the paper's thesis)
Multi-step computation is handled by LAYERED COMPOSITION — internalized rule
recall + retrieved rule table + executable tool (Section 7.2) — not by
self-improving code generation. And the RIGHT place to prove the
self-improvement / user-correction thesis is the RULE domain, where the model
is capable and internalization is established (v271, next).
