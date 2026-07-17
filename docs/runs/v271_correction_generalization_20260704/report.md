# v271: User corrections GENERALIZE to the class — via weights, not notes

The "proven by user request" experiment. Invented rule zorp(a,b) = a+b if
even sum, else a*b; adapter deliberately UNDER-taught (even branch only);
a user corrects 20 odd-sum cases; measured on 12 DISJOINT odd-sum cases the
corrections never touched (partitioned pool, disjoint by construction).

| arm (same 20 corrections) | corrected cases | GENERALIZATION cases (never corrected) |
|---|---|---|
| A baseline (under-taught) | 0.000 | 0.000 |
| B retrieval-patch (F16 notes) | 0.100 | **0.000** |
| C weights-learning | 1.000 | **0.583** |

## Findings
1. USER CORRECTIONS ARE A LEARNING SIGNAL, NOT JUST A PATCH: routed to
   weights, 20 corrections lifted the never-corrected class from 0.0 to
   0.583 (7/12) — the model inferred the odd-branch RULE from instance
   corrections and applied it to cases the user never mentioned.
2. NOTES CANNOT DO THIS: the same corrections as retrievable chunks
   generalized 0.0 — and barely fixed even the corrected instances (0.1;
   the model failed to apply retrieved "zorp(a,b)=X" notes reliably).
   The patching-vs-learning distinction is now measured, not asserted.
3. Partial, honestly: 0.583 not 1.0 — 20 instance-corrections teach the rule
   imperfectly (vs 1.0 when the rule is taught directly with worked
   examples, v256). Instance corrections are a weaker teacher than worked
   rules; the product should convert corrections INTO worked examples
   (record_correction already stages exactly this) before training.

## Product implication
The correction pipeline (F16: correct -> retrievable now) + this result =
two-tier response to user feedback: immediate retrieval patch for the exact
question TODAY, staged training example so the NEXT gated training cycle
generalizes the correction to the class. Both tiers are already wired in the
product (correct() + train_and_gate); v271 proves the second tier delivers
real class-level learning.

Caveats: n=12 gen-set, single run, invented rule (leak-proof by design),
scorer = exact integer match.
