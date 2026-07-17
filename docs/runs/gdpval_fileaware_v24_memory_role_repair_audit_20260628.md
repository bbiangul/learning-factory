# GDPval File-Aware V24 Memory and Role-Repair Audit

Date: 2026-06-28

## Scope

This note extends the V21/V22 proof with the remaining supported GDPval file-aware tasks after excluding V21, V22b/V22d, V23, and explicit manual repair/audit tasksets.

The V24 pool has 14 cases:

- 7 XLSX
- 4 DOCX
- 3 PDF

This is a small leftover slice, not a fresh external benchmark. Treat it as a targeted stress test of the learning factory, not as a final generalization claim.

## What Changed

Evaluator hardening:

- Fixed slide-count parsing for word numbers and "presentation with N slides" forms.
- Fixed false-positive same-format file counts where repeated rubric mentions of one workbook/PDF were incorrectly treated as multiple required files.
- Preserved true same-format multi-file detection when the prompt/rubric declares distinct roles.
- Tightened role-label matching so one weak token no longer satisfies "external account return guidelines."
- Added thin-file rejection for required same-format outputs.

Learning-factory capability:

- Added `memory_fileaware`: full factory plus general memory from prior failures.
- Added `selective_memory_fileaware`: task-relevant retrieved memory bullets only.
- Added role-wise artifact repair: when validation detects missing/thin same-format role files, the factory decomposes the task into per-file role generations, then assembles and revalidates the artifacts.

## V23 Memory Pilot

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v23_memory_pilot12`

After revalidation:

- Base structural mean: 0.280
- Full structural mean: 0.777, artifact failures: 2
- Memory structural mean: 0.765, artifact failures: 0

Judge:

- Base mean: 0.391
- Full mean: 0.599, delta +0.207, artifact failures: 1 in original summary
- Memory mean: 0.573, delta +0.182, artifact failures: 0, promotion gate passed

Interpretation:

- Memory improved artifact reliability in this pilot.
- Memory did not improve average structural score over full.
- It was not yet proof that memory improves semantic capability.

## V24 Initial Remaining-Slice Run

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v24_selective_memory_remaining14`

After file-count false-positive fix:

- Full structural mean: 0.816, artifact failures: 1
- Blanket memory structural mean: 0.766, artifact failures: 1
- Selective memory structural mean: 0.816, artifact failures: 1

The single real artifact failure was:

- `69a8ef86`: two required DOCX outputs, but the second role was missing/thin.

## V24c Strict Replay

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v24c_strict_split_replay`

Judge:

- Full: mean 0.376, delta +0.169, 7/4/3 wins/losses/ties, artifact failures 1, promotion gate failed.
- Blanket memory: mean 0.479, delta +0.271, 9/2/3, artifact failures 1, content gate passed but artifact gate failed.
- Selective memory: mean 0.326, delta +0.118, 5/2/7, artifact failures 1, content gate passed but artifact gate failed.

Interpretation:

- Blanket memory materially improved semantic score on this slice.
- Selective memory avoided some blanket-memory damage but underperformed blanket memory overall.
- Artifact failure still blocked promotion.

## V24f Role-Wise Repair

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v24f_role_artifact_repair_69a8`

Target:

- `69a8ef86`, the remaining two-DOCX failure.

Result:

- Full: artifact failures 0, judge delta +0.297.
- Blanket memory: artifact failures 0, judge delta +0.391.
- Selective memory: artifact failures 0, judge delta +0.391.

Why this is special:

- The factory learned to decompose a multi-file requirement into per-role generation jobs.
- The fix was validator-triggered and task-structure-aware, not a manual artifact edit.

Why it is not special:

- It is a targeted repair on a known failing case.
- It adds extra inference cost.
- It is not parameter/weights learning.

## V24g Consolidated Remaining-Slice Result

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v24g_remaining14_role_repaired`

Structural:

- Base: 0.277
- Full: 0.816, delta +0.538, artifact failures 0
- Blanket memory: 0.766, delta +0.489, artifact failures 0
- Selective memory: 0.816, delta +0.538, artifact failures 0

Judge:

- Base mean: 0.208
- Full: mean 0.391, delta +0.183, 7/4/3, loss fraction 0.286, promotion gate failed
- Blanket memory: mean 0.477, delta +0.269, 9/2/3, loss fraction 0.143, promotion gate passed
- Selective memory: mean 0.350, delta +0.143, 6/2/6, loss fraction 0.143, promotion gate passed

Interpretation:

- The strongest V24g lane is `memory_fileaware`.
- It passed both content and artifact gates on the remaining 14-case slice.
- The ordinary full factory did not pass content gate because it had too many judge losses.

## Contribution Split

Weights:

- 0% in V23/V24. No adapter, LoRA, or fine-tuning was used.

RAG/retrieval:

- No vector RAG was used.
- The system used extracted attachment context from GDPval reference files.
- The new `selective_memory_fileaware` lane is deterministic memory retrieval from a hand-authored failure-memory document, not vector retrieval.

Tools and deterministic artifact layer:

- Major driver of structural gains.
- File conversion, deep artifact validation, cardinality repair, file-count detection, and role-wise artifact repair are responsible for most artifact reliability.

Memory:

- V23: improved artifact reliability, but not mean structural score.
- V24g: blanket memory became the best semantic lane, passing promotion with zero artifact failures after role-wise repair.
- Selective memory reduced some risk but was not the strongest lane in V24g.

Learning behavior:

- The system learned through failure-driven changes to validators, prompts, memory, and repair/control flow.
- It did not learn through weight updates.
- The strongest new behavior is validator-triggered decomposition: detect a failed multi-file requirement, split it into per-role jobs, generate separately, assemble, and revalidate.

## Remaining Critiques

- The 14-case V24 pool is small and comes after extensive GDPval exploration.
- The judge is still a local model judge, not a human gold audit.
- Several spreadsheet and real-estate cases still show low semantic scores despite valid artifacts.
- V24g is a system-level proof, not a base-model improvement proof.
- The role-wise repair loop increases inference cost.

## Next Steps

1. Run the role-wise repair loop on a larger fresh external file-aware benchmark.
2. Add a spreadsheet calculation/extraction lane for tasks where semantic failure comes from wrong numbers, not formatting.
3. Add a second independent judge or manual audit for all V24g losses and low-score ties.
4. Start a true weights lane only after the tool/memory lanes have stable labels and failure classes.
