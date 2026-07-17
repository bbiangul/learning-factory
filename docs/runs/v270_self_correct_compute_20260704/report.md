# v270: Self-correcting compute loop — honest negative + design lesson

Bruno's idea: let the factory notice its own wrong code, self-correct against
the practice verifier, harvest the verified-correct trajectories, retrain, so
first-attempt code improves. We tested whether this teaches generalizing
correct-code-writing (fixing the v269b wrong-bracket bug) vs memorizing.

## Results

| condition | before (v269 adapter) | after (self-corrected adapter) |
|---|---|---|
| in-loop practice self-correction | attempt-1 wrong on most | **39/40 reached verified-correct after feedback** |
| eval WITH rules in context | 1.000 | 1.000 (already at ceiling — no headroom) |
| eval BLIND (weights-only, no rules) | 0.167 | **0.000 (regressed)** |

## Honest reading (a negative, kept)
1. In-session self-correction WORKS: with verifier feedback the model fixes
   its own wrong tax-compute code — 39/40 practice instances reached correct.
2. The with-context eval was already saturated (1.000 before), so this run
   cannot demonstrate a training-driven improvement there — no headroom.
3. The blind eval (the real generalization test, matching v269b's failure
   condition) got WORSE, not better. Root cause: the harvested programs were
   generated WITH the rules in context, so training on them reinforced
   context-dependent code patterns and induced MORE reliance on seeing the
   rule table — the opposite of robust blind code-writing.

## The design lesson (load-bearing for the self-improvement thesis)
Verified self-correction improves IN-LOOP performance, but harvesting-and-
training only yields generalizing weight-level improvement if the harvested
trajectories match DEPLOY conditions. Training on with-context solutions buys
with-context skill (already ceiling), not blind skill, and can degrade it.
This qualifies the self-improvement claim: "self-detect + fix + retrain" is
not automatically learning — the harvest must be collected under the
conditions you want to generalize to. It also reinforces the layered thesis:
robust multi-step code-writing is a capability boundary of the 4B, not
something verified self-training closed here.

Consequence for v271 (user-correction generalization): harvest and evaluate
under matched conditions, and test on the RULE domain (where internalization
is established) rather than the harder code-writing domain.
