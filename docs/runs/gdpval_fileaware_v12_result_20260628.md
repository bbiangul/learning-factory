# GDPval File-Aware v12 Result

Date: 2026-06-28

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v12_deckrepair`

Manifest: `docs/runs/gdpval_fileaware_manifest_20260628_v12_v11_taskset_deckrepair.json`

Model: `google/gemma-4-E4B-it`

## Status

This is the first clean structural/artifact proof run for the supported
file-aware factory scope.

Scope checks:

- 30/30 cases completed.
- Current artifact detector has zero drift against the recorded cases.
- Current support policy flags zero selected cases as unsupported.
- Focused evaluator tests: `34 passed`.
- Full-fileaware artifact gate: passed, 0 failures.

## Results

| lane | structural mean | median | mean delta vs base | wins/losses/ties vs base | artifact failures |
|---|---:|---:|---:|---:|---:|
| `base` | 0.137 | 0.000 | - | - | 0 |
| `attachment_only` | 0.142 | 0.000 | +0.005 | 7/7/16 | 0 |
| `attachment_artifact` | 0.773 | 1.000 | +0.636 | 28/1/1 | 0 |
| `full_fileaware` | 0.759 | 1.000 | +0.622 | 27/1/2 | 0 |

The base prompt-only model is substantially weaker than the factory lanes on
this clean supported GDPval task set. The strongest interpretation is not that
attachment text alone solves the tasks; `attachment_only` is basically flat.
The improvement comes from the factory loop: attachment context plus artifact
contract, file creation tools, deep artifact validation, and evaluator repair.

## What Changed

Manual audit found and fixed several false-positive/false-negative paths before
v12:

- Media outputs are now detected as unsupported: `audio`, `mp4`, `zip`.
- Unsupported reference modalities are excluded: image/audio/video/CAD/ZIP
  references.
- Obvious live-web tasks are excluded for this no-web factory scope.
- Source filenames and attached Word templates no longer count as requested
  output formats.
- `Excel-file` hyphenated wording now maps to XLSX.
- PDF presentation decks no longer create extra PPTX deliverables just because
  the prompt says "slide deck."
- Deck repair expands under-count slide decks to meet explicit slide-count
  contracts before artifact conversion.
- PDF deck export now uses the same slide splitter as PPTX, so page count can
  match slide count.

## Remaining Caveats

This is a structural/artifact proof, not a full semantic GDPval win claim.

The structural scorer is useful as a fast prescreen but still misses or
over-credits some semantic details. Example risk classes:

- Spreadsheet semantics can pass format checks while containing weak formulas or
  sparse content.
- Some short reference extracts mean a high score may reflect generic prior
  knowledge plus artifact execution, not deep attachment comprehension.
- `full_fileaware` is not always better than `attachment_artifact`; in v12,
  `attachment_artifact` mean is slightly higher.

Loss/tie cases for `full_fileaware`:

| task | occupation | base | full | note |
|---|---|---:|---:|---|
| `c657103b` | Personal Financial Advisors | 0.577 | 0.308 | full underperformed despite artifact pass |
| `74ed1dc7` | Sales Managers | 0.500 | 0.500 | tie |
| `0818571f` | Real Estate Brokers | 1.000 | 1.000 | base already structurally satisfied |

## Claim

Supported claim:

On a 30-case supported attached-file GDPval task set, Gemma 4 E4B-it as a
prompt-only base model is much weaker than the learning-factory execution loop.
The factory raises structural score from `0.137` to `0.759`, with `27/1/2`
wins/losses/ties and zero artifact failures.

Do not claim yet:

- General GDPval solved.
- Attachment-only understanding solved.
- Semantic correctness at human-GDPval level.
- Weights-only learning improvement.

## Next Gates

1. Run the LLM judge stage on v12 and manually spot-check transcripts for judge
   errors.
2. Add semantic spreadsheet validators for formulas, non-empty sheets, required
   links, and multi-sheet/multi-workbook obligations.
3. Compare `attachment_artifact` vs `full_fileaware` and revise the generic
   document skill because it is not consistently additive.
4. Turn the paper claim toward the novel part: capability attribution plus an
   evaluator-repair learning loop, not just a bigger local model.
