# Practice round 24 audit — hierarchical balance learns range actions, guard protects first action

## Verified intervention

- The service was restarted before the run, so the eight-example bound and the
  new catastrophic matched-task guard were active in memory.
- Before score interpretation, registered lineage verified new IDs 119, 121,
  124, 128, 129, 133, 134, and 136 exactly as frozen.
- The new cohort contained three tool-call targets, two final-answer targets,
  and three plain cross-domain source-fidelity corrections. Hierarchical balance
  repeated one new final target before the complete-batch balance pass.
- Sixty accepted-lineage examples were replayed. Local and global structural
  balance added 14 repetitions in total, producing 82 rows and 164 updates over
  two epochs at `2e-6`, completion-only loss, and a 16,384-token cap.
- Training continued from accepted adapter 10. Halfway loss at iteration 82 was
  0.207; the run completed without an out-of-memory event.
- Train JSONL SHA-256:
  `3b77b81bd6f3d420cb56715de838d5bbbbbcf6164b3513114fab910bc5f48431`.
- Candidate adapter SHA-256:
  `4232d02771416e52d08861eb4b2a77f5b836da15a752762f9aecc4d05f860976`.

## Evaluation result

| Lane | Baseline | Candidate | Delta | Wins / losses | Matched-task gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.434590 | 0.434775 | +0.000185 | 3 / 5 | fail |
| Weights only | 0.349224 | 0.390059 | +0.040835 | 6 / 4 | pass |
| Inner checks | 41 | 42 | +1 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The aggregate result is the closest safe-shape candidate so far, but it is not
eligible for deployment. The whole-system matched-task gate lost more tasks than
it won, and the catastrophic guard found one large weights-only regression.

## Learned behavior

- Locked task 41 became the exact unseen-document `read_lines` call, 0→1.
- Locked task 40 changed from repeated search to a valid `read_lines` call,
  0→0.5; its range still needs refinement.
- Final-schema task 32 improved 0.8182→0.9091 in both lanes instead of
  collapsing back to search.
- Final-schema task 36 stayed at 0.9167 in both lanes.
- Weights-only task 28 moved 0→1 with a grounded final extraction.
- The four unrelated source-fidelity corrections continued to improve the
  retrieval-assisted baseline while weights-only improvement remained separately
  measurable.

This combination is meaningful evidence that the model can learn long-context
tool transitions while retaining final-answer behavior. It is still not
research-harness evidence because the candidate failed promotion.

## Guarded regression and remaining losses

Weights-only task 23 changed from the correct first action
`get_bundle_index({})` to a premature `read_lines` call naming a file that had
not yet been discovered. Its score fell 1.0→0.3333. The generic catastrophic
guard vetoed the candidate on the 0.6667 drop and adapter 10 remained champion.

The whole-system losses were smaller but broad: tasks 2, 5, 11, 14, and 15.
Raw completions show a recurring completeness problem rather than a single
procurement fact error: answers often preserve the high-level conclusion while
dropping exact category names, named mechanisms, or the next auditable action.
For example, a conflict answer omitted the literal mechanism and index names,
and source-insufficiency answers collapsed to `No.` without the required recovery
step. These remain real usability defects even where the conclusion is plausible.

## Product-state and UX verification

Adapter 24 is `rolled_back`, adapter 10 remains `champion`, and no exact
GovMachine harness was run. The visible Progress page keeps the deployed headline
at 44% with notes and 37% without notes, says that the latest attempt did not
replace the current version, and records round 24 as `previous version kept`
with its rejected 43%/39% measurements. The second sealed edital remains unread.

## Next generic intervention

The next curriculum must preserve two learned policies at once: use a range-read
after a source has been identified, and use an index/list operation before
reading an unknown bundle. The repair will be taught through checked tool
sequences from unrelated domains plus cross-domain completeness corrections.
No GovMachine tool name, locked prompt, task ID, document ID, or expected answer
will be added as training data.
