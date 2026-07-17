# Strict GDPval File-Aware Audit - 2026-06-28

## Status

We have a much stronger proof than v12, but the clean final rerun should be v17.

The strongest current evidence is:

- v15 strict 30-case run: `docs/runs/gdpval_fileaware_gemma4_20260628_v15_strict_exclude_manual`
- v16 XLSX repair run: `docs/runs/gdpval_fileaware_gemma4_20260628_v16_xlsx_repair4`

## What Changed

Manual review found evaluator false negatives and false positives in the earlier proof:

- Rubric-required artifacts were missed when the prompt alone did not mention them.
- Multiple same-format deliverables were collapsed into one file.
- Format examples like `('.xlsx')` were stripped as if they were source filenames.
- One-cell XLSX files passed as valid workbooks.

Repairs now covered by focused tests:

- Rubric-aware requested-artifact detection.
- Duplicate artifact count detection and generation (`docx_2`, `pdf_2`, etc.).
- Source/negative-format guards to avoid false positives.
- Strict XLSX inspection requiring substantive cells.
- Prose-to-XLSX fallback that creates an outline workbook instead of a one-cell shell.

Focused tests: `47 passed`.

## v15 Results

Manifest: `docs/runs/gdpval_fileaware_manifest_20260628_v15_strict_exclude_manual.json`

Selection notes:

- Stratified random sample of 30 supported file-aware GDPval tasks.
- Excluded manually audited/repair IDs from v12-v14.
- No supported clean file-aware task was truly never-manifested in this workspace; the clean pool had 101 supported tasks and all 101 had appeared in some prior manifest. This is a limitation for a pure never-seen claim.

Structural generation:

| lane | mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| base | 0.234 | - | 0 |
| attachment_only | 0.289 | +0.055 | 0 |
| attachment_artifact | 0.762 | +0.528 | 0 |
| full_fileaware | 0.771 | +0.537 | 0 |

LLM judge:

| lane | mean | delta vs base | wins/losses/ties | artifact failures |
|---|---:|---:|---:|---:|
| base | 0.261 | - | - | - |
| attachment_only | 0.396 | +0.135 | 19/3/8 | n/a |
| attachment_artifact | 0.600 | +0.339 | 27/0/3 | 0 |
| full_fileaware | 0.584 | +0.323 | 25/1/4 | 0 before stricter XLSX revalidation |

After tightening XLSX validation, v15 had 5 artifact-lane failures from one-cell workbooks. Only one affected `full_fileaware` (`17111c03`). That means the old v15 aggregate direction is still useful, but the artifact-clean claim needed repair.

## v16 Repair Results

v16 reran the four affected XLSX cases after the prose-to-XLSX fallback fix.

Strict validation:

- 4/4 cases passed artifact validation.
- Repaired XLSX files had substantive nonempty cells, e.g. `17111c03` full-fileaware had 88 nonempty cells instead of 1.

LLM judge:

| lane | mean | delta vs base | wins/losses/ties | artifact failures |
|---|---:|---:|---:|---:|
| base | 0.172 | - | - | - |
| attachment_artifact | 0.448 | +0.275 | 3/0/1 | 0 |
| full_fileaware | 0.420 | +0.248 | 4/0/0 | 0 |

The key repaired loss, `17111c03`, moved from a v15 full-fileaware judge loss (-0.180) to a v16 win (+0.229).

## What We Proved

We proved that a local Gemma 4 E4B-it file-aware factory can be materially stronger than the base prompt-only model on GDPval-style tasks requiring attachment use and real deliverable files.

The clearest measured claim:

- Base model is weak when it lacks attachment context and artifact tools.
- File-aware factory lanes are much stronger, especially `attachment_artifact`.
- The improvement survives stricter artifact validation and LLM judging.

This is not just "more of the same": the proof exposed and repaired evaluator blind spots that would otherwise create false positives. The most important new evidence is not only a higher score, but a tighter measurement system that catches missing hidden deliverables, duplicate-file requirements, and empty spreadsheet shells.

## What We Did Not Prove Yet

- We have not proven weights-only self-learning. The win is a whole-system factory win: attachment extraction, prompting, artifact conversion, validation, and model inference.
- We have not yet run one single clean 30-case v17 after the XLSX fallback repair. v15 + v16 together are strong, but a critic will ask for one fresh consolidated run.
- The judge is local and model-based, not a human GDPval grader.
- The supported clean pool was already manifest-covered in this workspace, so the v15 sample is not a pristine never-manifested holdout.

## Critique Anticipation

Likely critiques:

- "The evaluator over-rewards file existence." Response: stricter validation now checks rubric-hidden files, duplicate files, PDF/PPTX structure, and substantive XLSX content. More content validators are still needed.
- "The factory tuned on failures." Response: v15 excluded manually audited/repair IDs, but no clean never-manifested pool remained. v17 should be declared as consolidated regression evidence, not untouched holdout evidence.
- "Attachment-artifact beats full-fileaware." Agreed. The generic skill sometimes hurts. The current lead lane is `attachment_artifact`, not always `full_fileaware`.
- "Some wins are packaging, not reasoning." Partly true. The strongest novelty is the factory integration. Next work should add content-specific validators and learning from failure traces.

## Next Step

Run v17: same strict evaluator, same exclusion policy, after XLSX fallback repair, as one consolidated 30-case generation + judge pass. Then manually audit all losses/ties and a random sample of wins.
