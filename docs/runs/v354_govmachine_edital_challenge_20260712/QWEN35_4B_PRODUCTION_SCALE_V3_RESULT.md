# Qwen 3.5 4B production-scale v3 result — first 8/8 promotion, ladder still blocked

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

The v3 candidate is the **first in the entire challenge to pass the promotion
gate**: 8/8 exact in both the whole-system and weights-only lanes (clean base
0.4375), deployed by the product merit gate, retention 12/12, training peak
9.5 GB, and the result **reproduces 8/8 exactly in a fresh process** loading
the adapter explicitly.

The nine-item ladder still blocks the GovMachine rerun on two items:

- **H1R2: 4/8** (clean base 3/8 — improved, no regression, but below the
  8/8 bar);
- **long gate: 1/2** — the 33,155-token final is byte-exact and the
  13,760-token final scores 0.988 (41/42 leaves), both within time limits
  (15.5 s and 37.1 s; combined evaluator well under eight minutes), clean
  base 0/2.

Per the unrelaxed decision rule this candidate is retired and remains
evaluation-only.

## Fresh-process gate artifacts

- `v3_promotion_fresh_candidate.json` — 8/8, mean 1.0, 29.4 s;
- `v3_h1r2_fresh_candidate.json` — 4/8, mean 0.643;
- `v3_h1r2_fresh_base.json` — 3/8, mean 0.375;
- `v3_long_gate_fresh_candidate.json` — 1/2, mean 0.988;
- `v3_long_gate_fresh_base.json` — 0/2, mean 0.0;
- checkpointed campaign database, integrity `ok`, SHA-256
  `cf957ff1369757ef8f502873e761b2bf5407b64c80ae9c…` (full value:
  `cf957ff1369757ef8f502873e761b2bf5407b64c80ae3c264ea45b8e99b9aac3`);
- champion adapter SHA-256
  `d3278024bdf886689a43da864b6700d438eaaf674027dd9e234a2b071c2f526d`;
- prohibited-content scan of trainer JSONL: zero hits;
- all 18 locked evaluation tasks (8 promotion, 8 H1R2, 2 long) imported
  through the visible UI after promotion, byte-exact verified.

## Measured residual defects (all in generalization, none in the gates)

1. **Call-count overfit** (H1R2 task 9): every v3 training final follows 7-9
   evidence calls; H1R2 finals come after exactly 2. The candidate opened
   another tool instead of answering.
2. **Quotation-mark copying** (H1R2 tasks 10, 13): values byte-correct except
   the model preserved the evidence's own quotation marks
   (`"\"02 (DUAS) horas\""` vs `"02 (DUAS) horas"`). v3 never trained
   quote-stripping because its evidence never quotes values.
3. **Declared-label mapping** (H1R2 task 14): the contract declares finite
   uppercase labels; the model paraphrased lowercase judgments.
4. **`<metric>` name/value ambiguity** (long task 17): at 13k tokens the
   sentence template's `<metric>` was filled with the reading (0.22) instead
   of the metric name; the other 41 leaves were exact.

## Binding next step

Curriculum v4, frozen separately, training corpus only — all evaluation
artifacts (v3 promotion gate, H1R2, v3 long gate) stay byte-locked so the
bars are unchanged:

- final-packet tasks at varied prior-call counts (2, 3, and 7-9) so answering
  is keyed to evidence sufficiency, not call count;
- evidence that quotes some values while targets keep them unquoted;
- compact six-key contract finals with declared uppercase label sets that
  must be copied, not paraphrased (generic English domains, zero H1R2
  vocabulary);
- placeholder-style variety across training families so name/value binding
  is learned rather than memorized.

Same backbone, one-tail-layer rank-32 recipe, UI-only flow, single Practice
start, unrelaxed ladder.
