# Practice round 25 audit — first-action transfer works, premature final is guarded

## Verified intervention

- Eight examples, IDs 137–144, were added through the visible UI and selected
  exactly because they had zero prior attempts.
- Six checked sequences paired initial list/index actions with evidence-complete
  finals across litigation files, research datasets, and engineering drawings.
  Two plain corrections covered source-validation recovery and the distinction
  between technical warranty and monetary security.
- The selected cohort contained three tool calls, three final answers, and two
  plain corrections. It required no local action repetition. The global
  structural pass added 13 final repetitions to 60 accepted-lineage replay rows.
- Artifact: 81 rows, 162 updates, two epochs, `2e-6`, completion-only loss,
  16,384-token cap, continued from adapter 10.
- Train JSONL SHA-256:
  `d9f5bb8cfdbdae3555e11ea8a0c498457efa80e9e2774d0c2f13046a3ab82c0c`.
- Candidate adapter SHA-256:
  `e7786fb032cf49f79643e3d168eafb1a16c6e82bd2050de01d485ee226e0f9b0`.

## Evaluation result

The two new corrections raised the retrieval-assisted baseline
0.434590→0.436622 while the weights-only baseline remained 0.349224. This is
the intended separation between immediate memory learning and weight learning.

| Lane | Baseline | Candidate | Delta | Wins / losses | Matched-task gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.436622 | 0.404472 | -0.032151 | 2 / 5 | fail |
| Weights only | 0.349224 | 0.319106 | -0.030118 | 1 / 5 | fail |
| Inner checks | 42 | 43 | +1 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The catastrophic guard independently vetoed tasks 31 and 32 in both lanes.
Adapter 25 was rolled back and adapter 10 remained champion.

## What transferred

The intended first-action policy generalized. Task 23 stayed at 1.0 in both
lanes and emitted the correct `get_bundle_index({})` call. The training examples
used only invented `list_case_files`, `get_dataset_index`, and
`list_drawing_sheets` tools, so this transfer was not a memorized GovMachine
tool name. The category correction also preserved the exact distinction between
a technical/service warranty and a monetary guarantee on task 2. Task 13 whole
system improved 0.5→1 by preserving both conflicting adjustment mechanisms.

## Why it still failed

The paired finals did not teach the intermediate sufficiency decision. They
showed list results that already contained everything requested, so the model
over-generalized “a tool returned something” into “answer now.” On task 31 it
stopped after an insufficient search result rather than continuing to inspect
the source, dropping 0.5→0 in both lanes.

On task 32 the candidate preserved all substantive contract facts but emitted
prose instead of the required JSON schema. The mechanically scored result fell
0.8182→0 in both lanes. This is a real harness/UX defect, not merely a keyword
grader artifact: downstream software requires the requested structure.

Long-context tasks 40 and 41 remained at the adapter-10 repeated-search
baseline because this short cohort contained no range-read continuation. Task
36 retained its strong JSON output, showing the schema failure is state-specific
rather than uniform destruction.

## UX and sealed-test state

The visible Progress page keeps the deployed headline at 44% with notes and 37%
without notes, reports that the latest attempt did not replace the current
version, and leaves all 70 corrections active. No exact GovMachine harness was
run and the second sealed edital remains unread.

## Next generic intervention

The next checked sequences will explicitly cover three states in unrelated
domains: no inventory means list/index; an inventory or partial result that only
identifies a source means read that source; a sufficient read result means emit
the final answer in the exact requested JSON schema. This is state-machine
supervision, not procurement content injection.
