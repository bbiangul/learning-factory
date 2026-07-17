# Learning Factory Proof Completion Audit

Date: 2026-06-27

Revision note: this audit should be read together with
`docs/runs/gdpval_skeptical_review_20260627.md`. The local whole-system
milestone is achieved, but the broader scientific mission remains open: we have
not proved weights-only learning, official GDPval performance, independent human
quality, or closed-loop production self-improvement.

## Objective

Prove the learning factory by showing held-out GDPval cases where the base model
is meaningfully weaker than the post-factory system, while preserving artifact
quality and avoiding overfit.

## Requirements And Evidence

| Requirement | Evidence | Status |
|---|---|---|
| Held-out GDPval cases | Frozen manifests: `docs/runs/gdpval_batch_manifest_20260627_clean_v3.json`, `docs/runs/gdpval_batch_manifest_20260627_clean_v4.json`, `docs/runs/gdpval_fileaware_manifest_20260627_v2.json` | passed |
| Base weaker than post-factory system | Text-only clean v3+v4: mean judge delta `+0.137`, median `+0.115`; file-aware v2: mean delta `+0.199`, median `+0.100` | passed |
| Artifact quality preserved | File-aware v2 artifact failures `0/8`; created XLSX, DOCX, and PDF+DOCX artifacts in `docs/runs/gdpval_fileaware_gemma4_20260627_v2/artifacts/` | passed locally |
| Avoid overfit | Manifests frozen before generation; file-aware v2 used fresh task IDs with no overlap with file-aware v1; no adapter training; no per-case repairs after viewing v2 outputs; pairwise check produced 0 base wins | passed locally |
| Multiple measurement views | 12B rubric judge plus dual-order pairwise checks; file-aware v2 pairwise had 4 factory wins, 0 base wins, 4 ties | passed locally |
| Weights-only internalization | Combined adapter-only clean v3+v4 median delta `+0.000`, gate failed | not claimed |
| Official GDPval leaderboard equivalence | Local subset, local automated judge, no official GDPval grader | not claimed |

## Completion Decision

The local whole-system learning-factory milestone is achieved:

- On clean held-out text-only GDPval batches, the full system beat base on
  content but had artifact failures.
- On a clean held-out attached-file GDPval v2 batch, the full file-aware factory
  beat base prompt-only while preserving artifact quality.
- The result uses frozen manifests, fresh task IDs, artifact validation, rubric
  judging, and pairwise corroboration.

The proof remains scoped and should not be treated as final proof of the broader
mission:

- It is a local GDPval proof, not an official leaderboard result.
- It proves whole-system factory capability, not reliable weights-only learning.
- It uses a local automated judge; human or official grading would strengthen
  but is not part of this local completion claim.
- It does not eliminate adaptive selection or overfit risk.
- It does not yet prove the production `Engine.learn()` loop can repeatedly
  improve a domain without manual repair.
