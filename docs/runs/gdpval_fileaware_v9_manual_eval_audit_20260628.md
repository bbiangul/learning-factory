# GDPval File-Aware v9 Manual Eval Audit

Date: 2026-06-28

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v9_preregistered`

Model: `google/gemma-4-E4B-it`

## Bottom line

The v9 run is useful evidence, but it is not a clean final proof.

Manual review found real evaluator false positives in the run-time artifact
detector. Three media-production tasks were incorrectly treated as DOCX tasks
when v9 was generated. Current code now relabels exactly those cases as
unsupported media:

| task | occupation | v9 recorded | current detector | manual reading |
|---|---|---:|---:|---|
| `ff85ee58` | Audio and Video Technicians | `docx` | `audio` | WAV final mix |
| `e222075d` | Film and Video Editors | `docx` | `mp4` | H.264 MP4 commercial |
| `38889c3b` | Audio and Video Technicians | `docx` | `zip`, `audio` | ZIP bundle with WAV master/stems |

The focused evaluator regression suite now has `27 passed` tests covering these
cases, optional source URLs, reference filename stripping, and deep artifact
inspection.

## Structural Results

All 30 v9 cases:

| lane | mean | median | delta mean vs base | wins/losses/ties vs base |
|---|---:|---:|---:|---:|
| `base` | 0.303 | 0.167 | - | - |
| `attachment_only` | 0.284 | 0.056 | -0.020 | 7/4/19 |
| `attachment_artifact` | 0.644 | 0.633 | +0.340 | 24/0/6 |
| `full_fileaware` | 0.613 | 0.595 | +0.309 | 23/0/7 |

Manually clean supported-artifact pass subset, excluding the three unsupported
media cases plus two true artifact/URL failures:

| lane | mean | median | delta mean vs base | wins/losses/ties vs base |
|---|---:|---:|---:|---:|
| `base` | 0.305 | 0.167 | - | - |
| `attachment_only` | 0.303 | 0.278 | -0.002 | 7/3/15 |
| `attachment_artifact` | 0.652 | 0.667 | +0.347 | 20/0/5 |
| `full_fileaware` | 0.635 | 0.600 | +0.330 | 20/0/5 |

This is strong directional evidence that the factory makes the weak base usable
for file delivery. It is not yet evidence that attachment understanding alone
improved, because `attachment_only` is flat against base.

## False Positives Found

1. Unsupported media tasks counted as supported DOCX outputs.
   - Root cause: artifact detection defaulted to DOCX when it failed to detect
     media deliverables.
   - Fix: detect `audio`, `mp4`, and `zip` media bundles, and exclude unsupported
     kinds from clean manifests.

2. Structural scoring over-rewards spreadsheet shape.
   - `f2986c1f` pharmacy XLSX receives structural 1.0, but full output contains
     mostly `NA` fields and no MedlinePlus link. Attachment-artifact output has
     MedlinePlus-looking URLs but uses generic/hallucinated medications rather
     than proving image-grounded pill identification.
   - `5a2d70da` CNC tooling XLSX receives structural 1.0 but uses placeholder
     supplier links such as `[Link to Supplier A]`.
   - Current artifact URL validation catches the full-lane failures, but deeper
     semantic validators or judge/manual review are required.

3. File extraction can be too weak to support the claimed source-grounded result.
   - `46b34f78` extracted only 68 characters of reference context. A full-lane
     improvement there mostly proves document/tool execution and generic domain
     priors, not actual attachment grounding.

## False Negatives Checked

The URL validator previously over-fired on optional open-source image language.
Regression coverage now confirms that optional image language does not require
mandatory URLs. Generic "source" wording inside document columns also no longer
forces URL validation.

The deep artifact validator opens generated DOCX/XLSX/PDF/PPTX/PNG files and
catches empty or unreadable files plus simple page/slide count mismatches. This
reduces false positives from "path exists" checks.

## Claim Discipline

Allowed claim from v9 after audit:

The learning factory can turn a weak prompt-only local model into a much better
artifact-producing system on supported GDPval attached-file tasks. On the
manually clean 25-case subset, `full_fileaware` improves structural score by
`+0.330` over base with `20/0/5` wins/losses/ties and zero artifact-gate
failures.

Not allowed yet:

- Do not claim the learned/file-aware factory has solved general GDPval.
- Do not claim attachment-only understanding improved over base.
- Do not claim semantic correctness from structural score alone.
- Do not count unsupported media tasks as failures or successes for the current
  artifact factory.

## Next Gates

1. Run judge/manual adjudication on a clean supported subset.
2. Pre-register a corrected manifest excluding `png`, `mp4`, `audio`, and `zip`.
3. Run the remaining completely unused clean tasks as a small prospective sanity
   check. Only 3 such tasks remain after excluding all prior file-aware manifests.
4. Add semantic validators for high-risk spreadsheet cases: required URL cells,
   non-placeholder links, non-`NA` key fields, and multi-workbook/count
   requirements.
5. Treat the novel contribution as an attribution protocol and factory loop:
   base vs attachment-only vs attachment-artifact vs full-fileaware, with
   evaluator repair from manual audit.
