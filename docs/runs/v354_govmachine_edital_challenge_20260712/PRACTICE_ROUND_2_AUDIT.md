# UI practice round 2 audit

Status: **rolled back** by the gate as it existed when job 2 ran.  
Candidate: `pack1-adapter2` (MLX QLoRA, 48 UI corrections, 96 steps).  
Held-out edital use: none. The sealed GovMachine test was not run against this
rejected candidate.

## Training health

- Recipe: rank 16, 16 layers, completion-only, 2 epochs, learning rate `1e-5`.
- Trainable parameters: 13.828M / 7.463B (0.185%).
- Loss: 3.051 at step 48 to 1.075 at step 96.
- Peak memory: 5.386 GB.
- Training examples: exactly 48; adapter data SHA-256
  `797f94b782bf64f13a071b5b358c58987db7c6837e341b23e034ecd3c52c6929`.
- Adapter weights SHA-256
  `a2cb4aaba435512acdb65125efa11c09df0c0d128baf9270927080b5b503ba8a`.
- A direct scan found none of the sealed edital filename, hash fragment, UASG,
  named entity or distinctive amounts in the adapter training directory.

Unlike round 1, this candidate did not degenerate into punctuation or repeated
tokens. It consistently produced short, grammatical final answers.

## Original gate result

| measure | clean base | candidate | result |
|---|---:|---:|---|
| independent challenges, whole system | 0.276 | 0.245 | nominal regression |
| independent challenges, weights only | 0.177 | 0.068 | nominal regression |
| exact saved checks | 29/48 | 35/48 | improvement |
| general retention probes | 11/12 | 11/12 | preserved; no passing probe regressed |

Whole-system task deltas: two wins, four losses, ten ties. Weights-only deltas:
one win, six losses, nine ties. The gate therefore refused deployment.

## Evaluation defect discovered

Every clean-base challenge completion was an unfinished decoded
`<|channel>thought` trace with no final channel. Those traces repeated rubric
keywords from the prompt and retrieved corrections, so the keyword grader gave
an unusable non-answer credit. The learned candidate emitted concise final
answers, but synonyms and omitted rubric phrases received no credit.

When the already-frozen raw completions are re-scored after treating an
unfinished thought channel as no deliverable, the challenge scores are:

| lane | clean base | candidate |
|---|---:|---:|
| whole system | 0.000 | 0.245 |
| weights only | 0.000 | 0.068 |

This is a generic evaluator correction, not a GovMachine rule: hidden reasoning
is not user-visible work. `visible_assistant_answer` now strips a closed think
envelope, selects a final channel when present, and scores an unclosed or
thought-only completion as empty. Exact/contains, deterministic North-Star and
LLM-judge paths use the same normalization. Focused tests pass.

The original job decision remains recorded as rolled back. It is not rewritten
after inspection.

## Manual fresh-bank review (tasks 9–16)

| task | whole-system learned answer | manual assessment |
|---:|---|---|
| 9 | says the declaration is an alternative and visit is optional | correct |
| 10 | says no monetary guarantee, but omits the present service warranty | incomplete |
| 11 | says missing dedicated VPN row alone is not an omission | correct |
| 12 | says absent from bundle and externally retrievable | substantially correct; omitted explicit “not proven unavailable” |
| 13 | identifies and quotes repactuation/IPCA mechanism conflict | correct |
| 14 | answers only “No” to using a checksum-mismatched ruling | directionally correct but insufficiently auditable |
| 15 | distinguishes illustrative staffing from operative minimum | correct |
| 16 | returns parseable JSON but the wrong requested keys | incorrect schema |

The weights-only lane showed the same learned direction but was generally less
complete. The candidate clearly learned useful distinctions and concise answer
behavior, but the warranty/validation completeness and exact-schema failures
are unacceptable for the GovMachine harness.

## Decision

- Keep `pack1-adapter2` rolled back.
- Do not run the sealed held-out edital.
- Tasks 9–16 are now development evidence and cannot be the final fresh proof.
- Repair the generic grader, add varied completeness/schema teaching examples,
  freeze a third independent challenge bank, and train from the clean base.
