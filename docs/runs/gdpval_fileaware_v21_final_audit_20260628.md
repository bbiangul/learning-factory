# GDPval File-Aware Learning Factory V21 Final Audit

Date: 2026-06-28

## Bottom Line

We now have a stronger, reviewer-facing proof for the whole-system learning factory:

- Lead candidate: `google/gemma-4-E4B-it`
- Evaluation: 30 GDPval file-aware cases from the strict v15 manifest, with repaired strict artifact validation
- Baseline: same base model, prompt only, no attachment extracts and no artifact tools
- Lead factory lane: attachment extracts + generic document skill + artifact tools

The lead `full_fileaware` lane beats the base model in aggregate and passes the strict artifact gate on all 30 cases.

This proves a whole-system capability improvement, not a weights-only self-learning claim.

## Final V21 Results

Run directory:

`docs/runs/gdpval_fileaware_gemma4_20260628_v21_consolidated_strict_repaired`

### Structural / Mechanical Gate

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| base | 0.267 | - | 0 |
| attachment_only | 0.271 | +0.005 | 0 |
| attachment_artifact | 0.800 | +0.534 | 1 |
| full_fileaware | 0.801 | +0.535 | 0 |

Interpretation:

- Attachment text alone barely helps.
- Artifact/tool capability is the major jump.
- The lead full lane has 0 strict artifact failures after evaluator hardening.
- The remaining artifact failure is only in the non-lead `attachment_artifact` lane for `0353ee0c`.

### Judge Gate

Judge: `unsloth/gemma-3-12b-it`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| base | 0.276 | - | - | - | - | - |
| full_fileaware | 0.500 | +0.225 | +0.173 | 20/3/7 | 0 | True |

Interpretation:

- The full factory improves the average judge score by +0.225 over the base model.
- It wins 20/30 cases, ties 7/30, and loses 3/30 at `eps=0.05`.
- Promotion gate passed with loss fraction 0.10, under the configured max 0.25.

## What Was Fixed In The Evaluator

The earlier evaluator was too permissive. Manual review found false positives, and the gate was hardened before accepting V21.

Fixed checks:

- Rubric-hidden artifacts are detected, not just prompt-visible file requests.
- Source-file mentions no longer create fake output-artifact requirements.
- Negated/alternative formats like "not PDF" or "Word or PDF" are guarded.
- Same-format duplicate requirements now require distinct artifact content.
- Role-labeled duplicate files now need distinct early role content, such as Arena vs Meeting Room or training deck vs scenarios.
- One-cell XLSX files are rejected; prose-only XLSX fallbacks now create substantive outline workbooks.
- Multi-file artifact generation now receives explicit same-format role labels from the rubric.
- Lane filtering was added so repair and judge passes can target specific lanes without rerunning controls.

Focused tests:

`PYTHONPATH=src .venv/bin/pytest tests/test_gdpval_factory_batch.py tests/test_gdpval_fileaware_batch.py`

Result:

`49 passed`

## Manual Critique Review

Likely critique: "You counted duplicate files as separate deliverables."

Answer: This was true in v17 and was fixed. V17 had cloned DOCX/PDF files for multi-file requirements. V21 rejects duplicate content and requires role-distinct artifacts.

Likely critique: "Structural scoring is too shallow."

Answer: Agreed. Structural score is only a mechanical smoke test. The final claim rests on strict artifact validation plus a separate judge pass. The judge found 3 semantic losses and 7 ties, so the result is not a rubber stamp.

Likely critique: "This is not self-learning in model weights."

Answer: Correct. The proof is whole-system learning factory capability: file ingestion, task decomposition, artifact contracts, document generation, and validation around a fixed base model.

Likely critique: "The manifest is not a pristine never-seen holdout."

Answer: Correct. V21 is a repaired consolidation over the v15 manifest plus targeted multi-file repairs. It is strong evidence, but the next publication-grade step is a fresh locked holdout manifest with the hardened evaluator already in place.

## Remaining Weaknesses

Semantic losses in judge pass:

- `58ac1cc5` Project Management Specialists: base 0.645, full 0.539, delta -0.106
- `bb863dd9` Sales Representatives, Technical and Scientific Products: base 0.258, full 0.196, delta -0.062
- `fd6129bd` Project Management Specialists: base 0.721, full 0.581, delta -0.140

Near-tie / weak cases:

- `a73fbc98` Recreation Workers: artifact gate fixed, but judge delta is only +0.023
- Several workbook-style cases scored 0/0 under the judge, suggesting judge extraction/rubric matching is still imperfect.

## Claim We Can Make

We have proved that the current local learning factory, using Gemma 4 E4B-it as the base inference model, is substantially stronger than the prompt-only base model on a GDPval-style file-aware artifact-production benchmark.

We have not yet proved universal dominance, autonomous weights-level self-improvement, or a publication-grade fresh holdout result.

## Next Step

Run a fresh v22 locked holdout after all evaluator hardening, with no post-hoc repair loop, and require:

- 30-50 new file-aware supported tasks
- zero full-lane strict artifact failures
- judge mean delta greater than +0.15
- loss fraction below 0.20
- manual audit of all losses and all multi-file cases
