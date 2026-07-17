# Proving a Local Learning Factory for GDPval-Style Work

*Revised working draft, 2026-06-27, with a current proof-boundary update on
2026-07-01. This draft supersedes the stronger claims in `docs/paper_draft.md`
for the current Gemma 4 proof campaign.*

## 2026-07-01 Current Proof Boundary

The authoritative proof packet for the current claim is V211/V210/V224/V226/V227/V228/V230/V231/V232/V233/V234,
not the older 24-case and 8-case GDPval-style batch narrative below.

V211 reports 9 runs, 96 cases, base mean 0.342, selected mean 1.000, +0.658
selected lift over base, 96/96 selected wins, 96/96 production-clean selected
cases, 33/33 core synthetic requirements, and 0/3 external requirements. V226
adds the anti-aggregate-masking check: all 6 non-tool GDP-style domains pass
independently, 24/24 non-tool selected cases beat base, the minimum domain delta
is +0.515, and the 72 tool-contract seed cases stay separate from the
GDP-style domain-balance claim. V227 verifies that the standard blind review,
user-loop interaction review, and real/anonymized user-material gates are
actionable and false-positive guarded, but external proof still open. V228
adds the current claim-boundary audit for this paper and the top-level docs.
V230 isolates the admitted weights benefit: 96 shadow adapter measurements, 3
production same-surface adapter wins, positive tool-contract weight signal kept
separate, and no global LoRA/weights promotion.
V231 adds the current contribution-budget audit: source/RAG and tools are the
largest measured whole-matrix levers, repair and selection are finishing
levers, and LoRA/weights are sparse conditional evidence. The budget is
explicitly non-additive; it is not a percentage pie chart.
V232 adds a per-domain layer-budget audit: all six GDP-style non-tool domains
show per-domain selected lift plus positive source/RAG and finishing lift,
while tools remain route/domain specific and LoRA/weights remain sparse.
V233 adds a verified flywheel-asset audit: verified synthetic/local outcomes
are converted into reusable eval, verifier-control, playbook, learned-context,
product-routing, and gated adapter assets while preserving external and
weights-promotion boundaries.
V234 adds the current external-admission contract audit: the standard blind
review, user-loop interaction review, and real/anonymized same-pack proof
return requirements are explicit and false-positive guarded, while remaining
unadmitted external evidence.

The allowed current claim is narrow: a local learning-factory system can make a
deliberately weak local base model materially stronger on local GDP-style
work-sample evaluations while separately accounting for source/RAG, tools,
repair, selection, and gated LoRA/weights. This is not an official GDPval
leaderboard result, not external evidence, not real/anonymized user admission,
and not completed blind human/domain review. LoRA/weights are selectively
routed and not globally promoted.

## Abstract

We study whether a locally runnable small-model system can improve on
economically valuable professional tasks through a learning factory: attempts are
logged, failures are verified, durable skills and tools are updated, and locked
held-out evaluations gate promotion. Using `google/gemma-4-E4B-it` on an Apple
M3 Max, we evaluate the system on local GDP-style work-sample evaluations and
synthetic domain packs, not on an official GDPval leaderboard.

The earlier local whole-system milestone was a system proof signal, not
standalone weight internalization. Across two clean text-only GDPval-style
batches, the full factory lane beat the base model on content under a local 12B
rubric judge over 24 held-out cases: base mean 0.401, full mean 0.538, mean
delta +0.137, median delta +0.115, with 15 wins, 4 losses, and 5 ties. A
dual-order pairwise check corroborated the direction with 17 factory wins, 0
base wins, and 7 ties. However, the official clean text-only artifact gate
failed with 8/24 artifact validation failures.

To test content and artifacts together, we then evaluated fresh GDPval-style
tasks with attached reference files. On the clean file-aware v2 batch, the base
lane saw only the prompt while the factory lane received extracted attachment
context and document artifact tools. Over 8 fresh attached-file cases, the
factory lane beat base prompt-only with base mean 0.250, factory mean 0.449,
mean delta +0.199, median delta +0.100, 6 wins, 1 loss, 1 tie, and 0 artifact
failures. The pairwise check produced 4 factory wins, 0 base wins, and 4 ties.

These results support a narrow claim: a local post-factory whole system can be
stronger than the same base model used prompt-only on held-out GDPval-style
tasks. They do not prove that the model weights internalized the capability.
The adapter-only lane fails promotion on the combined clean text-only batches:
mean delta +0.046, median delta +0.000, 7 wins, 5 losses, and 12 ties. The
result is not an official GDPval leaderboard result, is not independently human
graded, and does not eliminate adaptive selection or overfit risk. We therefore
position this as milestone 1: a local whole-system proof signal. The next
milestone is a pre-registered, random or stratified, file-aware GDPval batch with
fairer control lanes, deeper artifact validation, confidence intervals, and
independent judging.

## 1. Motivation

Frontier labs improve models through large-scale data, compute, and deployment
feedback. This project asks a smaller and more practical question: can a local
factory create durable domain capability around an open or licensed model?

The factory thesis has six parts:

1. A real workflow attempt becomes logged experience.
2. The system verifies outcomes using tests, tools, references, judges, or
   humans.
3. Verified experience becomes memory, skills, eval cases, training examples,
   adapter data, or tool fixes.
4. A model or system variant is updated in the background.
5. A locked held-out benchmark gates promotion.
6. Repeated cycles improve score without leaking benchmark answers or regressing
   unrelated tasks.

GDPval is useful for this first proof because it asks for realistic work
products: documents, spreadsheets, reports, presentations, citations, and
attached-file reasoning. We do not use GDPval here as an official leaderboard
claim. We use it as a local stress test for whether the factory can create a
stronger work system than the base model alone.

## 2. Claim Boundaries

This draft makes one positive claim:

> A local whole-system factory lane can beat the same base model used prompt-only
> on held-out GDPval-style tasks under local automated evaluation.

This draft explicitly does not claim:

- the model weights reliably learned the capability,
- official GDPval leaderboard equivalence,
- human-expert-grade deliverables,
- no overfit,
- production-grade autonomous self-improvement,
- frontier-model parity.

This distinction matters. The current factory improvements mostly come from
system capability: task routing, skills, attachment extraction, artifact
generation, and validation. The evidence for weights-only internalization is
currently negative or insufficient.

## 3. System

The evaluated system uses `google/gemma-4-E4B-it` as the lead local inference
candidate. The factory includes:

- prompt-only base generation,
- skill-conditioned generation,
- sibling-task adapter training for text-only batches,
- retrieval and source-handling utilities,
- attached-file text extraction for file-aware tasks,
- artifact generation for DOCX, PDF, XLSX, and PPTX,
- artifact hygiene checks,
- local 12B rubric judging,
- dual-order pairwise judging to reduce position-bias false positives.

In the clean file-aware v2 proof, no adapter training is used. That result tests
whole-system capability rather than weights-only learning.

## 4. Evaluation Design

### 4.1 Text-Only Clean Batches

The text-only clean batches use fresh held-out GDPval task IDs that were not used
for the earlier proof cases. The factory runs multiple lanes, including base,
adapter-only, and full. The full lane uses the factory stack while the adapter
policy is off for unreliable adapters in the final full lane. A local 12B judge
scores each lane against the GDPval rubric.

The combined clean v3+v4 full result is used as evidence for content
improvement, not artifact promotion, because the artifact gate fails in the
official clean record.

### 4.2 File-Aware Clean Batch

The file-aware v2 batch uses fresh attached-file GDPval tasks. The base lane
receives only the prompt. The full file-aware lane receives:

- the prompt,
- extracted text/table context from the attached reference file,
- a generic artifact-ready document skill,
- document tools for producing requested deliverables.

This is an intentionally whole-system comparison. It is not a fair
model-learning comparison because the base does not receive the same attachment
context or artifact tools.

### 4.3 Judges And Gates

Scalar judging uses `unsloth/gemma-3-12b-it` as a local rubric judge. Pairwise
judging compares base and factory outputs in both orders; order disagreements
are demoted to ties.

Promotion gates require:

- positive mean delta,
- positive median delta,
- loss fraction at or below threshold,
- artifact validation success for artifact-sensitive claims.

Bootstrap checks are used as diagnostic uncertainty estimates, not as formal
publication statistics.

## 5. Results

### 5.1 Text-Only Content Result

Combined clean v3+v4 full lane:

| Cases | Base mean | Full mean | Mean delta | Median delta | Wins | Losses | Ties | Artifact failures |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 | 0.401 | 0.538 | +0.137 | +0.115 | 15 | 4 | 5 | 8 |

The content gate passes locally. The artifact gate fails. Therefore, this is a
content proof signal, not a production promotion.

Pairwise corroboration on the same 24 cases:

| Cases | Factory wins | Base wins | Ties | Agreement |
|---:|---:|---:|---:|---:|
| 24 | 17 | 0 | 7 | 0.708 |

The pairwise result supports the direction of the scalar judge, but it is not an
independent external grader because it uses the same local judge family.

### 5.2 File-Aware Content And Artifact Result

Clean file-aware v2:

| Cases | Base mean | Factory mean | Mean delta | Median delta | Wins | Losses | Ties | Artifact failures |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 0.250 | 0.449 | +0.199 | +0.100 | 6 | 1 | 1 | 0 |

Requested artifacts in this batch:

- XLSX: 5 tasks
- DOCX: 2 tasks
- PDF plus DOCX: 1 task

The factory created all requested artifacts and passed the local artifact gate.

Pairwise check:

| Cases | Factory wins | Base wins | Ties | Agreement |
|---:|---:|---:|---:|---:|
| 8 | 4 | 0 | 4 | 0.500 |

This is the cleanest current promotion-grade local result, but it remains narrow:
base prompt-only is weaker than a tool-augmented, file-aware factory system.

### 5.3 Weights-Only Result

Combined clean v3+v4 adapter-only lane:

| Cases | Base mean | Adapter mean | Mean delta | Median delta | Wins | Losses | Ties |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 | 0.401 | 0.447 | +0.046 | +0.000 | 7 | 5 | 12 |

The adapter-only gate fails. This is the main negative result. The current
factory does not yet prove reliable internalization into model weights.

### 5.4 Artifact Repair Evidence

The text-only v3+v4 clean artifact record fails with 8/24 failures. After those
failures were inspected, the cleaner was patched and repair-validation runs
passed. A fresh artifact-smoke repair validation over 16 text-only prompts
produced 0/16 artifact failures and a content check with mean delta +0.076 and
median delta +0.072.

This is useful engineering evidence, but it is not clean scientific proof
because the repair run followed observed failures.

## 6. Interpretation

The evidence supports a system-level learning factory signal:

- The base model is weaker than the post-factory system on local held-out
  GDPval-style tasks.
- The direction replicates in text-only content and file-aware content+artifact
  settings.
- Pairwise checks produce no position-consistent base wins in the key summaries.
- The factory can produce real document artifacts in the requested formats.

The evidence does not yet support a broad model-learning claim:

- Adapter-only does not pass.
- The file-aware win bundles attachment access, skills, and artifact tools.
- The artifact validator is still shallow.
- The local judge is not independent human evaluation.
- The cleanest file-aware sample is small.

This means the factory is real enough to keep building, but not yet proved in the
strong reviewer-grade sense.

## 7. How A Reviewer Would Critique This Draft

A skeptical reviewer would likely object that:

1. The file-aware comparison is unfair for model learning because only the
   factory lane gets attachment context and artifact tools.
2. The weights-only lane failed, so "learning" is mostly system orchestration.
3. The file-aware sample size is only 8 cases.
4. Task selection was preselected and therefore vulnerable to adaptive selection
   bias.
5. The judge is local and automated; pairwise agreement is modest, especially
   0.500 on file-aware v2.
6. Artifact validation checks existence and obvious hygiene, not deep correctness
   of formulas, layout, citations, or source-grounded numbers.
7. GDPval public data may be in model pretraining, so "held-out" is only local
   held-out.
8. The full production `Engine.learn()` loop was not the clean path for the
   strongest GDPval result.

These critiques are fair. They define the next protocol.

## 8. Next Protocol

The next proof should be pre-registered before generation.

### 8.1 File-Aware v3

Protocol:

- freeze code and prompts,
- generate a random or stratified manifest of 30 unused attached-file GDPval
  cases with a recorded seed,
- include all requested artifact formats,
- run without post-hoc repair,
- report scalar judge, dual-order pairwise judge, and bootstrap intervals.

Required lanes:

- base prompt-only,
- base plus attachment extracts, no document tools,
- base plus attachment extracts plus minimal artifact wrapper,
- factory full lane,
- adapter-only where technically available.

Pass criteria:

- full mean delta > 0,
- full median delta > 0,
- loss fraction <= 0.25,
- artifact failures <= 1/30 and no severe missing-file failures,
- pairwise base wins <= 10 percent.

### 8.2 Deep Artifact Validation

The artifact validator should inspect the deliverables themselves:

- XLSX: sheets, formulas, tables, required headers, numeric cells,
- DOCX: paragraphs, tables, required sections, source-grounded fields,
- PDF: extracted text, page count, section coverage, nonempty tables,
- URLs and citations: link existence and relevance,
- attachment grounding: key source values appear in the output.

### 8.3 Independent Judging

The next run should add at least one independent view:

- a second local judge from a different model family,
- blind human review on a sampled subset,
- or official GDPval-style grading if available and acceptable.

### 8.4 Private Domain Pack

The strongest future proof should move beyond public GDPval into an owned domain
pack. The current default is Brazilian public procurement because it is
document-heavy, economically meaningful, and verifiable.

The pack should include:

- train/dev/held-out splits frozen before learning,
- source documents with hashes,
- rubrics written before output inspection,
- validators for deadlines, citations, missing documents, risk flags, and
  spreadsheet consistency,
- at least two closed-loop learning cycles.

## 9. Conclusion

The current project has not yet proved the broad mission. It has achieved the
first credible local milestone: a whole-system factory lane can beat a weaker
base prompt-only lane on held-out GDPval-style work, including a clean
file-aware content+artifact batch.

The next milestone is stricter. To claim a proved learning factory, we need a
pre-registered larger evaluation with fair control lanes, deep artifact
validation, independent judging, and a private domain pack that improves through
the actual closed-loop production system.

## Evidence Index

- Living plan: `docs/learning_factory_proof_plan.md`
- Skeptical review: `docs/runs/gdpval_skeptical_review_20260627.md`
- Completion audit: `docs/runs/gdpval_learning_factory_completion_audit_20260627.md`
- File-aware result: `docs/runs/gdpval_fileaware_result_20260627.md`
- File-aware v2 judge summary:
  `docs/runs/gdpval_fileaware_gemma4_20260627_v2/judge_summary.md`
- File-aware v2 pairwise:
  `docs/runs/gdpval_fileaware_v2_pairwise_full_vs_base.summary.md`
- Combined text-only full gate:
  `docs/runs/gdpval_clean_v3_v4_combined_gate_full.md`
- Combined text-only adapter gate:
  `docs/runs/gdpval_clean_v3_v4_combined_gate_adapter_only.md`
- Text-only pairwise:
  `docs/runs/gdpval_clean_v3_v4_pairwise_full_vs_base.summary.md`
- Artifact smoke result:
  `docs/runs/gdpval_artifact_smoke_result_20260627.md`
