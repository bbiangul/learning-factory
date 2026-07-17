# GDPval File-Aware V3 Manual Evaluation Audit

Date: 2026-06-28

## Why This Exists

The user explicitly asked for a careful manual review of the local evaluator to
avoid false positives and false negatives. The first clean v3 generation attempt
was stopped after manual inspection found evaluator problems.

## Aborted Run

- Run directory:
  `docs/runs/gdpval_fileaware_gemma4_20260628_v3_preregistered`
- Manifest:
  `docs/runs/gdpval_fileaware_manifest_20260627_v3_preregistered.json`
- Status: aborted during case 4
- Reason: evaluator/artifact-request contamination found manually

This run must be treated as development evidence, not clean proof.

## Manual Findings

### Finding 1: Reference File Extensions Caused False Artifact Requests

Case `3c19c6d1` asks for a PowerPoint monthly project report. The prompt lists
attached `.docx` and `.xlsx` reference files. The old artifact detector read
those reference filenames as requested output formats, so the manifest classified
the case as `docx+xlsx+pptx` instead of `pptx`.

Case `788d2bc6` asks for a modern PDF presentation deck. The prompt references
`SERVICESV5.docx` as supporting documentation. The old artifact detector
classified the case as `pdf+docx+pptx` instead of `pdf`.

Impact:

- false artifact failures are possible,
- manifest artifact-signature strata are contaminated,
- generation may create unnecessary extra files,
- results could overstate or understate artifact quality.

Fix:

- `requested_artifacts()` now strips likely reference-file lines before detecting
  requested deliverable formats.
- Regression tests cover the PowerPoint-with-reference-files case and the
  PDF-deck-with-reference-docx case.

### Finding 2: Structural Score Can Overcredit Shallow Decks

Case `788d2bc6` requested approximately 15-18 slides. The generated full lane
produced readable files, but deep artifact inspection showed only 6 PPTX slides
in the extra PPTX artifact and 2 PDF pages in the generated PDF. The structural
score was still relatively high because it mostly checks broad format/criterion
coverage, not exact deck/page/slide count.

Impact:

- local structural score can be a false positive for layout/length requirements,
- local judge must inspect or be supplemented by artifact-derived counts,
- human/manual review remains necessary for deck/page-heavy tasks.

Fix needed next:

- added rubric/prompt-aware artifact checks for slide/page count when the prompt
  or rubric specifies a count range,
- `validate_artifact_output(..., deep=True, rubric=...)` now flags PDF/PPTX count
  mismatches such as a 2-page PDF deck for a 15-18 slide request.

### Finding 3: Missing Image Source URLs May Be Too Blunt

Case `788d2bc6` asks for open-source images. The validator flagged
`missing_inline_source_or_image_url`. That is directionally reasonable because no
image provenance was supplied, but the issue label is blunt: the prompt asks for
open-source images, not necessarily inline source URLs.

Impact:

- this is probably a true failure, but the validator should distinguish "image
  provenance missing" from "explicit URL missing."

Fix needed next:

- split `missing_inline_source_or_image_url` into clearer issue categories:
  `missing_explicit_url` and `missing_image_provenance`.

### Finding 4: V4 Manifest Still Contained Source/Output Ambiguity

After the first artifact-parser fix, manual spot-checking v4 found additional
source/output ambiguities:

- A PDF report request with an attached `.docx` template was still labeled as
  DOCX.
- A PowerPoint request with attached PDF and Excel sources was still labeled as
  PDF+XLSX+PPTX.
- An Excel tracker request using attached Word protocols was labeled DOCX+XLSX
  instead of XLSX.

Fix:

- artifact detection now strips concrete source filenames while preserving
  nearby output instructions,
- source phrases such as "using the attached Word document" and "attached PDF
  file contains" are removed before output-format detection,
- output-intent phrases such as "deliver in word" and "deliver in excel" are now
  recognized.

V4 is also treated as contaminated/dev evidence.

## Decision

Do not continue the original v3 run or the v4 manifest. Use the corrected v5
manifest:

`docs/runs/gdpval_fileaware_manifest_20260628_v5_preregistered_evalfix2.json`

## Regression Tests Added

- `tests/test_gdpval_factory_batch.py::test_requested_artifacts_ignore_reference_file_extensions_for_powerpoint_prompt`
- `tests/test_gdpval_factory_batch.py::test_requested_artifacts_pdf_deck_is_not_pptx_or_reference_docx`
- `tests/test_gdpval_factory_batch.py::test_requested_artifacts_preserve_multi_output_request`
- `tests/test_gdpval_factory_batch.py::test_requested_artifacts_pdf_report_with_attached_docx_template`
- `tests/test_gdpval_factory_batch.py::test_requested_artifacts_powerpoint_ignores_attached_pdf_and_excel_sources`
- `tests/test_gdpval_factory_batch.py::test_requested_artifacts_excel_tracker_ignores_attached_word_protocols`
- `tests/test_gdpval_factory_batch.py::test_requested_artifacts_explicit_multi_deliverable_package`
- `tests/test_gdpval_fileaware_batch.py::test_deep_artifact_validation_flags_pdf_deck_count_mismatch`
