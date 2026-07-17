# GDPval Learning Factory Skeptical Review

Date: 2026-06-27

## Bottom Line

I am not fully sure in the broad sense.

The current evidence supports a narrower claim:

- A local, whole-system GDPval factory lane beats a weaker base prompt-only lane
  on fresh held-out tasks under a local automated judge.
- The cleanest promotion-grade result is file-aware v2: 8 attached-file tasks,
  mean judge delta +0.199, median delta +0.100, 6 wins, 1 loss, 1 tie, and 0
  artifact failures.
- The text-only v3+v4 batches corroborate content gains across 24 cases: mean
  judge delta +0.137, median +0.115, 15 wins, 4 losses, 5 ties, but the artifact
  gate failed with 8/24 failures in the official clean record.

The current evidence does not support the stronger claim:

- It does not prove weights-only model learning.
- It does not prove official GDPval leaderboard performance.
- It does not prove human-expert-grade deliverables.
- It does not eliminate overfit or adaptive selection risk.
- It does not prove the production learning controller can repeatedly improve
  without manual intervention.

Recommended claim wording:

> We have achieved a local whole-system proof signal. We have not yet achieved a
> reviewer-grade proof that the model itself learned, that the result generalizes
> beyond our local GDPval subset, or that the artifacts are expert-validated.

## What A Critical Reviewer Would Attack

### 1. Comparator fairness

The file-aware v2 proof compares:

- base: prompt only
- factory: prompt plus extracted attachment context plus artifact tools

That is a valid system comparison, but not a fair model-learning comparison. A
reviewer will say the factory won partly because it got access to the files and
file-writing tools, while the base did not.

Needed control:

- base prompt-only
- base plus extracted attachments, no document tools
- base plus extracted attachments plus minimal artifact wrapper
- factory full lane
- adapter-only lane

This isolates attachment access, artifact creation, skills, retrieval, and
weights.

### 2. Weights-only learning failed

Adapter-only on clean v3+v4:

- mean delta +0.046
- median delta +0.000
- 7 wins, 5 losses, 12 ties
- promotion gate failed

A reviewer will say the core "learning factory" did not yet compress learning
into the model. The current positive result is mostly orchestration, grounding,
and artifact production.

### 3. Sample size is too small

File-aware v2 has only 8 cases. Bootstrap uncertainty is wide:

- mean delta 95 percent bootstrap interval: roughly +0.057 to +0.354
- median delta 95 percent bootstrap interval: roughly +0.015 to +0.461
- win-fraction interval: roughly 0.375 to 1.000

The mean signal is encouraging, but the study is not large enough for a strong
external claim.

### 4. Selection risk

The file-aware script and manifest explicitly say the tasks were preselected for
fresh attached-file cases, one attachment where possible, diverse occupations,
and requested DOCX/PDF/XLSX artifacts.

Even if v2 was frozen before generation and had fresh task IDs, the selection
strategy was adaptively developed after prior failures. A reviewer can call this
benchmark construction after looking at the battlefield.

Needed fix:

- code freeze first
- generate a random or stratified manifest from all unused attached-file GDPval
  tasks with a public seed
- pre-register pass/fail criteria
- no code or prompt changes after the manifest is written

### 5. Local judge risk

Both scalar and pairwise grading use the local 12B judge family. Pairwise helps,
but it is not independent.

File-aware v2 pairwise result:

- 4 factory wins
- 0 base wins
- 4 ties
- agreement 0.500

The "no base wins" fact is useful, but agreement at 0.500 is weak. A skeptical
reader will ask for a second model judge, official GDPval grading, or blind human
review.

### 6. Artifact validation is shallow

The artifact gate checks that requested files exist, have the right broad type,
avoid obvious meta/refusal text, and include URLs when prompted.

It does not deeply verify:

- spreadsheet formulas
- workbook sheets
- PDF layout
- DOCX formatting
- whether numbers in generated files match the source attachment
- whether all rubric-required fields are present
- whether links and citations substantively support the claims

A reviewer could open the artifacts and find weak content despite a passing gate.

### 7. Attachment extraction is shallow

The file-aware lane extracts limited text from each attached file, typically up
to 2,500 characters per file and 5,500 total context characters.

That may miss:

- later workbook sheets
- formulas and cell references
- document tables
- PDF layout semantics
- hidden metadata
- long appendix content

This means the factory may be producing plausible deliverables rather than
grounded deliverables in harder cases.

### 8. Public benchmark contamination

The study uses the public `openai/gdpval` train split as local held-out data.
"Held-out" means held out from our local training/adaptation process, not private
or unseen by the base model during pretraining.

For a stronger proof we need an owned private domain pack, probably Brazilian
public procurement or another economically meaningful document workflow.

### 9. Post-hoc repair history

Artifact failures were discovered, cleaners were patched, and later repair runs
passed. That is good engineering, but it weakens any claim that earlier batches
were clean scientific evidence.

The official clean text-only v3+v4 artifact record remains failed. The repair
validation is useful as dev evidence, not clean promotion evidence.

### 10. "Self-learning" remains partially unexercised

The cleanest file-aware proof did not use adapter training. It did not run the
full production `Engine.learn()` loop with automatic failure mining, training,
gating, deployment, rollback, and remeasurement.

It proves the factory can assemble a stronger system lane. It does not yet prove
closed-loop autonomous self-improvement.

## What I Would Say Publicly

Safe:

- "We have a local proof signal that the post-factory whole system is stronger
  than the base prompt-only model on held-out GDPval-style tasks."
- "The strongest clean result is attached-file GDPval v2, where the system lane
  beat base prompt-only while producing all requested artifacts."
- "The weights-only lane has not passed, so the learning is not yet reliably
  internalized into the model."

Unsafe:

- "We proved Gemma 4 learned the domain."
- "We solved GDPval."
- "This is official GDPval performance."
- "There is no overfit."
- "The factory is production-ready."

## Next Experiments To Make The Claim Harder To Critique

### Experiment A: Pre-registered file-aware v3

Purpose: remove adaptive selection and small-n concerns.

Protocol:

- freeze code and prompts
- generate a stratified random manifest of 30 unused attached-file GDPval cases
- include all requested artifact types, not only easy-looking cases
- no repairs after manifest generation
- judge with scalar rubric and dual-order pairwise
- report bootstrap intervals

Required lanes:

- base prompt-only
- base plus attachment extracts
- base plus attachment extracts plus artifact wrapper
- factory full lane
- adapter-only, if available

Pass criteria:

- full lane mean delta > 0
- full lane median delta > 0
- loss fraction <= 0.25
- artifact failures <= 1/30, with zero severe missing-file failures
- pairwise base wins <= 10 percent

### Experiment B: Artifact deep validation

Purpose: replace "file exists" with content verification.

Validators:

- XLSX: open workbook, count sheets, detect tables, formulas, numeric cells, and
  required headers
- DOCX: extract paragraphs/tables, verify required sections and source-grounded
  fields
- PDF: extract text and page count, verify requested sections and nonempty
  tables
- URL/citation: verify links are real and relevant where possible
- attachment grounding: check that key values from the source file appear in the
  output

Pass criteria:

- no missing requested file
- no empty or placeholder-heavy artifact
- all mandatory sections detected
- source-grounded numeric checks pass for spreadsheet tasks

### Experiment C: Independent judging

Purpose: reduce local judge bias.

Options:

- second local judge from a different model family
- blind human review on 10 to 15 sampled cases
- official GDPval-style grader if available

Pass criteria:

- independent judge direction agrees with local judge on mean improvement
- no human-audited catastrophic artifact failures

### Experiment D: Private domain pack

Purpose: avoid public benchmark contamination and prove domain frontier value.

Default domain: Brazilian public procurement.

Pack:

- 30 train/dev cases
- 30 locked held-out cases
- source documents frozen with hashes
- task rubrics written before model outputs are inspected
- validators for deadlines, citations, missing documents, risk flags, and
  spreadsheet consistency

This becomes the real "learning factory" proof, because it is owned, verifiable,
economically meaningful, and harder to dismiss as benchmark luck.

### Experiment E: Closed-loop production exercise

Purpose: exercise the actual self-learning system rather than only scripts.

Required path:

- failed episode is logged
- verifier extracts lessons
- training/eval examples are produced
- adapter or skill update is generated
- gate runs on locked holdout
- candidate is promoted or rejected
- rollback path is tested
- score history is persisted

Pass criteria:

- two cycles improve the same domain pack without manual case repair
- at least one improvement is attributable to a durable learned artifact:
  adapter, skill, validator, or memory entry

## Revised Confidence

| Claim | Confidence | Reason |
|---|---:|---|
| Local whole-system GDPval signal | medium-high | Positive clean signals in text-only content and file-aware content+artifact batches |
| Base prompt-only weaker than factory system | medium-high | File-aware v2 and text v3+v4 both show positive mean/median deltas |
| Artifact path can be made reliable | medium | v2 passed, but validation is shallow and prior failures required patches |
| No overfit | low-medium | Fresh frozen tasks help, but selection was adaptive and public |
| Weights-only learning | low | Adapter-only gate failed |
| Official/external GDPval proof | low | Not official, not human graded |
| Production self-learning proof | low-medium | Mechanisms exist, but clean GDPval proof used scripts more than full controller |

## Decision

Do not treat the broad mission as scientifically complete yet.

Treat the current result as milestone 1:

> Local whole-system proof signal achieved.

The next milestone should be:

> Pre-registered, random/stratified, file-aware GDPval v3 with fair control
> lanes, deeper artifact validation, confidence intervals, and independent
> judging.

The mission is proved only after that survives without post-hoc repairs, and the
private domain pack shows repeated improvement through the closed-loop factory.
