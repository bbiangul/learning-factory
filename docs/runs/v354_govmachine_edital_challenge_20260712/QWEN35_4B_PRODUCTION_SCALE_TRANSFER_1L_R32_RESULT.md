# Qwen 3.5 4B production-scale transfer (one tail layer, rank 32) result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

Deployed by the product merit gate at 0.6964 in both lanes (clean base
0.4375), retention 12/12, training peak 8.80 GB. Per-task exactness is again
4/8, so the frozen nine-item rule is not met and the GovMachine rerun stays
blocked. Per the pre-registered interpretation in the rank-32 freeze,
**capacity is exhausted**: rank 16 → 32 moved the mean by +0.03 with the same
signature (finals partially right, one premature tool call — task 3 fixed,
task 4 newly regressed).

## Leaf-level finding: the promotion finals are not schema-fair

Applying the project's own H1R2 standard ("leaf-path equality cannot fairly
score a task that asks for concepts but does not declare exact JSON field
names or exact-copy requirements"), the four final-packet promotion tasks
fail that contract. Their system messages declare only the 16 top-level key
names. The nested shapes (`asset` as a three-field object, the per-element
keys of `readings`/`bounds`), the `verified` booleans, and the exact abstract
sentence template ("X may VERDICT; the checked METRIC satisfies its bound")
appear nowhere in the prompt, the tool results, or the training corpus —
training uses a different synopsis template. Roughly 9 of 42 expected leaves
per task are underivable from the task by construction, so a perfect
policy-follower that had never seen the authors' template could not reach
1.0.

The candidate ALSO misses derivable leaves: on task 1 it rendered `asset` as
a string instead of the reference's object and used different element keys in
`readings`, losing ~14 derivable leaves; on task 4 it opened one more tool
call instead of answering at all. So the residual gap is a genuine mixture:
(a) an unfair exactness component baked into the gate, and (b) a real,
fair-to-measure inconsistency in final-packet structure and answer-now
policy.

## Preserved evidence

- checkpointed database, integrity `ok`, SHA-256
  `4a50f521220aff36…` (full value in the campaign directory listing);
- gate JSON `job1_train_result.json`, SHA-256 `0671978058c97d00…`;
- champion adapter `adapters.safetensors`, SHA-256 `7d5a0c32e35f403e…`;
- trainer JSONL and preprocessing audit byte-identical to prior campaigns;
  prohibited-content scan zero hits;
- UI provenance: all imports and the single Practice start through the
  visible UI, byte-exact verified.

## Binding next step

As pre-registered: curriculum design, not capacity. The successor freeze
must fix both defects at once:

1. **Schema-fair evaluation** (H1R2 contract): every final-packet task —
   training and promotion alike — must declare the complete output
   specification in the system message (exact nested skeleton and the exact
   sentence template with placeholders), making every expected byte
   derivable and leaf-path equality a valid measure.
2. **Curriculum v2**: training pairs that practice literally instantiating a
   declared specification from verified tool evidence across varied unseen
   skeletons, plus more answer-now-after-sufficiency variety to eliminate
   the residual premature tool call.

The 24-example training budget, UI-only flow, one-Practice rule, 18 GiB
guard, one-tail-layer rank-32 recipe, and the rest of the nine-item ladder
(H1R2, long gate, fresh reload, retention, lineage) stay unchanged.
