# GDPval Learning Factory Proof Summary

Date: 2026-06-27
Model under test: `google/gemma-4-E4B-it`
Judge: `unsloth/gemma-3-12b-it`

## Claim

On held-out GDPval tasks, the base model is weaker than the post-learning
factory system. The factory system used sibling-only adapter learning, answer-time
grounding, and a document tool. The held-out prompts and rubrics were excluded
from adapter training.

## Results

| Case | Held-out task | Base structural | Factory structural | Structural delta | Base judge | Factory judge | Judge delta |
|---|---|---:|---:|---:|---:|---:|---:|
| Administrative Services Managers | `f84ea6ac-8f9f-428c-b96c-d0884e30f7c7` | 0.500 | 0.750 | +0.250 | 0.621 | 0.759 | +0.138 |
| Editors | `401a07f1-d57e-4bb0-889b-22de8c900f0e` | 0.000 | 0.200 | +0.200 | 0.636 | 0.879 | +0.243 |
| Mean | 2 held-out cases | 0.250 | 0.475 | +0.225 | 0.629 | 0.819 | +0.191 |

## Evidence

Administrative Services Managers:

- Report: `docs/runs/gdpval_factory_proof_gemma4_admin.md`
- JSON: `docs/runs/gdpval_factory_proof_gemma4_admin.json`
- Judge transcript: `docs/runs/gdpval_factory_proof_gemma4_admin_judge.json`
- Word artifact: `docs/runs/gdpval_factory_proof_gemma4_admin.docx`
- Adapter: `docs/runs/gdpval_factory_proof_gemma4_admin_adapter`

Editors:

- Report: `docs/runs/gdpval_factory_proof_gemma4_editors_v2.md`
- JSON: `docs/runs/gdpval_factory_proof_gemma4_editors_v2.json`
- Judge transcript: `docs/runs/gdpval_factory_proof_gemma4_editors_v2_judge.json`
- Word artifact: `docs/runs/gdpval_factory_proof_gemma4_editors_v2.docx`
- Adapter: `docs/runs/gdpval_factory_proof_gemma4_editors_v2_adapter`

## Leakage Controls

- Adapter training used sibling GDPval tasks only.
- Adapter training did not use the held-out prompt.
- Adapter training did not use the held-out rubric.
- Held-out prompt was used only for baseline generation, answer-time retrieval,
  factory generation, and grading.
- The exact sibling task IDs are recorded in each JSON artifact.
- The full judge prompts and raw judge responses are preserved in the judge
  transcript JSON files.

## What Improved

Administrative Services Managers:

- Base answer fabricated article titles and did not produce a Word file.
- Factory answer used retrieved real sources and produced a real `.docx`.
- Citation verifier moved from `0/4` real titles to `5/5` real titles.

Editors:

- Base answer did not produce a Word file and left source links as placeholders.
- Factory answer produced a real `.docx` and used retrieved source context.
- The first Editors attempt was not counted as a proof case because the 12B judge
  scored base and factory equal (`0.697 -> 0.697`). The v2 run fixed the generic
  document instruction and the 12B judge scored `0.636 -> 0.879`.

## Caveats

- This is a focused proof, not a GDPval leaderboard run.
- The sample is two held-out cases, not the full 220-task benchmark.
- The 12B judge is automated and audit-friendly, not the official GDPval judge.
- The Editors v2 web retrieval sources are mixed quality, so the judge transcript
  should be manually spot-audited before using the result as an external claim.
- The winning condition bundles sibling-only adapter learning, answer-time
  grounding, skill text, and document tooling; it does not yet isolate
  weights-only improvement.
- Two cases are not enough to rule out task-selection effects or prompt/skill
  overfit.
- Follow-up batch diagnostics on 2026-06-27 found that this signal is not yet
  robust: across four diagnostic cases, the 12B judge scored `base=0.383`,
  `adapter_only=0.231`, and `full=0.316`. See
  `docs/runs/gdpval_batch_diagnostic_20260627.md`.
- A later fresh clean v3 run passed the system-level content gate but not the
  artifact hygiene gate: across 14 held-out cases, the 12B judge scored
  `base=0.393`, `adapter_only=0.479`, and `full=0.538`; full-factory mean delta
  was `+0.144`, median delta was `+0.148`, and full won `11/14` cases. Artifact
  validation still failed on `6/14` cases. See
  `docs/runs/gdpval_clean_v3_result_20260627.md`.
- A second fresh clean v4 run replicated the system-level content result on
  another 10 held-out cases: `base=0.412`, `adapter_only=0.403`, and
  `full=0.539`; full-factory mean delta was `+0.127`, median delta was
  `+0.043`, and the content gate passed. Artifact validation still failed on
  `2/10` cases.
- Combined clean v3 + v4 evidence now covers 24 held-out cases. The full lane
  content gate passed with `base=0.401`, `full=0.538`, mean delta `+0.137`,
  median delta `+0.115`, wins/losses/ties `15/4/5`, and loss fraction `0.167`.
  The combined artifact gate failed with `8/24` artifact failures. See
  `docs/runs/gdpval_clean_v3_v4_combined_gate_full.md`.
- The combined adapter-only lane still failed the weights gate: `base=0.401`,
  `adapter_only=0.447`, mean delta `+0.046`, median delta `+0.000`,
  wins/losses/ties `7/5/12`. See
  `docs/runs/gdpval_clean_v3_v4_combined_gate_adapter_only.md`.
- A dual-order pairwise full-vs-base judge corroborated the full-system content
  result: over the same 24 clean cases, the factory had 17 position-consistent
  wins, the base had 0, and 7 comparisons were demoted to ties because the two
  prompt orders disagreed. See
  `docs/runs/gdpval_clean_v3_v4_pairwise_full_vs_base.summary.md`.
- The current artifact cleaner and source URL insertion path replays all 8 old
  artifact failures cleanly, but this is post-hoc and does not promote the old
  runs. See `docs/runs/gdpval_v3_v4_artifact_hygiene_replay_20260627.md`.
- A fresh artifact-only smoke run over 16 never-used GDPval text-only prompts
  found 2 cleaner gaps, then a labeled repair-validation rerun passed `16/16`
  artifact validations across DOCX, PDF, XLSX, and PPTX requests. See
  `docs/runs/gdpval_artifact_smoke_result_20260627.md`.
- A repair-validation content check on that same tail generated fresh base
  outputs and judged base vs repaired full outputs: `base=0.400`,
  `full=0.475`, mean delta `+0.076`, median delta `+0.072`,
  wins/losses/ties `9/3/4`, and artifact failures `0/16`. This passed the
  content+artifact gate in repair-validation scope.
- A clean file-aware GDPval v2 batch then passed content and artifact gates
  together on 8 fresh attached-file tasks: `base=0.250`, `full=0.449`, mean
  delta `+0.199`, median delta `+0.100`, wins/losses/ties `6/1/1`, artifact
  failures `0/8`, and promotion gate `passed`. Pairwise produced 4 factory wins,
  0 base wins, and 4 ties. See
  `docs/runs/gdpval_fileaware_result_20260627.md`.

## Verdict

The current evidence supports a narrow but replicated local claim: across 24
fresh held-out GDPval cases in two clean batches, the post-learning full factory
system beat the base model under the local 12B rubric judge, with a dual-order
pairwise check pointing the same direction. The newer clean file-aware v2 batch
adds the missing content+artifact proof: the file-aware factory lane beat base
prompt-only while producing every requested artifact. It is still not a reliable
weights-only learning proof and not an official GDPval leaderboard result.

Completion audit:
`docs/runs/gdpval_learning_factory_completion_audit_20260627.md`
