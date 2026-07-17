# PAPER FREEZE — publication reference version

Frozen: 2026-07-05, commit 89000eb9 (tag: paper-v1-freeze).
This tag is the exact repository state behind docs/paper/PAPER.md,
PAPER_SUBMISSION.md, REPRODUCE.md and all cited artifacts, with both
claim-boundary audits green and the v281 publishability fixes applied
(verdict: FIX-then-GO, executed).

Rules of the freeze:
- Publication (arXiv/workshop) references THIS TAG. If later work changes
  results or claims, either publish from the tag unchanged or consciously
  re-freeze (new tag paper-v2-freeze + updated audits) — never silently.
- Development continues on main; nothing after the tag alters the frozen
  papers' claims unless a re-freeze is declared.
- To inspect/build the frozen version: git checkout paper-v1-freeze

## v2 freeze — 2026-07-05 (tag: paper-v2-freeze)

Re-freeze declared consciously per the rule above. v1 (tag paper-v1-freeze,
commit 89000eb9) remains the prior reference and is untouched.

What changed since v1:
- Added Section 7.7 "Head-to-head with a frontier model under real usage
  (v282-v285)" to the paper of record (docs/paper/PAPER.md, mirrored from
  docs/paper_final_20260703.md): 8 mechanically-scored legal tasks + a coding
  suite, both sides, DeepSeek v4 Pro with the rulebook pasted per prompt vs
  the factory answering from learned rules, deterministic judges only.
  Frontier wins the single frozen instant (fresh-paste 1.000 vs 0.984; coding
  30/30 vs 25/30); the factory wins across time (no re-paste 0.984 vs 0.627;
  drift; correction 1.000 vs 0.889) at $0 marginal cost.
- Added the adversarial-audit arc: an 82-item hand-judged re-audit (v284)
  corrected 4 keyword false-positives net against ourselves and found+fixed a
  cross-tenant adapter-bleed in Engine.ask that had deflated the factory's own
  score; the clean re-run (v285) hit the audit's forensic prediction exactly
  (0.984). Framed as the honest-claims protocol operating on our own favorable
  result.
- Added a matching compressed paragraph (Section 5.6) to the submission recut
  (docs/paper/PAPER_SUBMISSION.md); no new claims beyond the paper of record.
- Artifact map updated with v282-v285 run dirs. These results are OUTSIDE the
  frozen V211-V234 packet, same bridge-result status as Sections 6.5-6.8.

Both claim-boundary audits (--doc on PAPER.md and on PAPER_SUBMISSION.md, plus
the default-docs run covering paper_final_20260703.md) verify green. Audit
artifacts regenerated at this tag: docs/runs/paper_package_audit.json,
docs/runs/paper_package_audit_submission.json, and
docs/paper/supplementary/claim_boundary_audit.json (now includes the
model-learning grounding check added after v1).

To inspect/build v2: git checkout paper-v2-freeze

## v2.1 freeze — 2026-07-05 (tag: paper-v2.1-freeze)

Reviewer framing fixes only; every number unchanged. v2 (tag paper-v2-freeze)
remains the prior reference and is untouched.

What changed since v2 (docs/paper/PAPER.md, mirrored byte-identical from
docs/paper_final_20260703.md):
- Top boundary block now enumerates ALL outside-packet sections — Sections
  6.5-6.8, 7.6 and 7.7 (v265-v285) — as later single-run follow-on stress
  tests of the audited core, matching the body.
- Limitations (Section 10) extends the bridge-domain caveat to v270-v285
  explicitly: self-improvement (6.7), experiential (6.8), trust-in-store
  (7.6), and head-to-head (7.7) are single-run, small-n, partly scorer- or
  environment-bound, outside the audited packet, not external proof.
- Section 7.7 table: factory column relabeled as the clean re-run
  (cap-fixed, adapter-bleed-fixed; original bug-run 0.863->0.930 corrected),
  with a footnote pointing to v284/v285 — the re-run supplements, not
  replaces, the original artifacts.
- Introduction gains a self-framing paragraph: long-form artifact-heavy
  systems paper in research-diary form, machine-audited throughout, with
  PAPER_SUBMISSION.md as the compressed thesis-centered companion; the
  contribution is the attribution discipline + executable honesty machinery.
- Language sweep: proving/proves/proven replaced with showing/bounding
  language outside quoted-artifact text; boundary tokens (e.g. "external
  proof still open") untouched.

All three claim-boundary audits verify green at this tag (--doc PAPER.md,
--doc PAPER_SUBMISSION.md, and the default-docs run); audit artifacts
regenerated: docs/runs/paper_package_audit.json,
docs/runs/paper_package_audit_submission.json,
docs/paper/supplementary/claim_boundary_audit.json.

To inspect/build v2.1: git checkout paper-v2.1-freeze

## History scrub (2026-07-05)

Before open-sourcing, a hardcoded OpenRouter API key (a since-revoked fallback
in scripts/bridge_data_iteration.py) was purged from ALL git history via
git filter-branch, then backup refs, reflogs, and internal checkpoint refs were
deleted and the object store repacked+pruned. Verified: zero reachable objects
contain the key; the key blob no longer exists in the object database.

Consequence: EVERY commit hash changed. The freeze TAGS (paper-v1-freeze,
paper-v2-freeze, paper-v2.1-freeze) were automatically re-pointed by the rewrite
and remain the AUTHORITATIVE references — use the tag names, not any commit hash
documented above (older hashes in this file predate the scrub and no longer
exist). The frozen papers are byte-identical to pre-scrub (claim-boundary audit
re-verified green at paper-v2.1-freeze after the rewrite). A full pre-scrub
backup bundle was retained off-repo.

## v3 freeze — 2026-07-06 (tag: paper-v3-freeze)

Re-freeze declared consciously per the rule above. v1 (tag paper-v1-freeze),
v2 (tag paper-v2-freeze), and v2.1 (tag paper-v2.1-freeze) remain the prior
references and are untouched.

What changed since v2.1 (docs/paper/PAPER.md, mirrored byte-identical from
docs/paper_final_20260703.md):
- Added Section 7.8 "Convergence to the frontier over a learning life, and
  weight internalization (v291-v294)" to the paper of record. It reframes the
  head-to-head from a SNAPSHOT to a TRAJECTORY — the frontier as a fixed line
  (DeepSeek v4 Pro, policy pasted, one frozen held-out) and the factory as a
  rising curve measured after each teach/practice/train iteration from the base
  4B floor. v291 gives the per-capability profile (rule-application 0.0->0.8 /
  80% gap-closed after the F41 scorer correction; multi-step compute plateaus
  at a 0.625 peak then a merit-gate regression; the private-invented moat
  crosses the no-def frontier line). v292/v293 REPLICATE across four invented
  private-rule domains (all 78-100% gap-closed, TWO crossing to full frontier
  parity: clinic 100%, shipping 100% after the F43 router fix). v294 closes the
  weight-internalization gap: with a potent structured curriculum the
  weights-only lane goes 0.0 -> 1.0 AMNESIA-PROOF (retrieval off, notes absent)
  on two rule domains, with held-out boundary values ABSENT from training
  (reasoning, not recall) — upgrading "the system catches up" to "the model
  catches up" on rule-work, while multi-step compute / long composition remain
  the open weight-internalization frontier (base ceiling).
- Honest-protocol-in-action recorded inline: F41 (a scorer substring
  false-positive caught by hand-review, not the automated audit; curve
  corrected), F42 (route-quality gate guard rolling back a lane-regressing
  adapter live), F43 (router precision fix, 44%->100% on shipping). n small
  (10-12/domain), single runs, invented/leak-proof.
- Added a matching compressed paragraph (Section 5.7) to the submission recut
  (docs/paper/PAPER_SUBMISSION.md); no new claims beyond the paper of record.
- Artifact map updated with the v291-v294 run dirs. These results are OUTSIDE
  the frozen V211-V234 packet, same bridge-result status as Sections 6.5-6.8.

All three claim-boundary audits verify green at this tag (--doc PAPER.md,
--doc PAPER_SUBMISSION.md, and the default-docs run covering
paper_final_20260703.md), including the model-learning grounding check. Audit
artifacts regenerated: docs/runs/paper_package_audit.json,
docs/runs/paper_package_audit_submission.json,
docs/paper/supplementary/claim_boundary_audit.json.

To inspect/build v3: git checkout paper-v3-freeze
