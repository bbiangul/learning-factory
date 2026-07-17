# v253 Red-Team Review Consolidation (three hostile perspectives)

Date: 2026-07-02. Three independent adversarial reviews of
`docs/paper_learning_factory_20260701.md`: a statistics/methodology reviewer,
a self-evolving-agents domain expert, and an industry systems practitioner
(who verified claims against repo artifacts).

## Verdicts

- Statistician: main conference REJECT (~2-3/10); workshop lean-accept as
  methodology/negative-results piece; arXiv fine after mandatory edits.
- Domain expert: contributions must shrink 5 -> 3; related work was
  desk-reject-adjacent (zero self-evolution citations); "unusually honest
  paper, badly under-cited."
- Systems practitioner: "not vaporware — artifacts exist and numbers I
  checked match"; NO customer pilot on the production path as-is; the
  claim-boundary audit was found to be gating the OLD paper file.

## Fatal/major findings and their status

1. Selection/repair consume the scoring validators (headline circularity).
   FIXED IN TEXT (abstract disclosure; boundary block); EXPERIMENT PENDING:
   the no-learned-assets control (same loop, empty system) — queued.
2. Claim-boundary audit hardcoded the old paper path — every "audit green"
   for the new paper was vacuous. FIXED (audit now gates the new paper; the
   new paper initially FAILED it honestly, then was brought into compliance);
   DISCLOSED in the paper's contribution and limitations text.
3. Internal contradictions (single-family / 6-case pilot) survived the audit.
   FIXED; audit's phrase-level scope limit disclosed.
4. Related work cited zero self-evolution papers. FIXED (SEAL, Memento,
   SAGE, SkillOps, SEAGym, SEA-Eval, SEVerA, survey now cited with explicit
   non-novelty retractions).
5. Contributions 5 -> 3 (claim-boundary protocol; bounded frontier parity
   with same-loop control; owner-session instrument + F10). FIXED.
6. Memento baseline is a weakened variant. FIXED (renamed "success-only case
   bank"; cross-method conclusion bounded to the variant).
7. v250 cited as adjudicating while unfinished + informed threshold.
   FIXED IN TEXT (pending, deterministic-replication framing); RUN PENDING.
8. Production-path 1.000 is post-adaptation; 0.700 transfer is the primary
   estimate. FIXED IN TEXT.
9. answer_production is a prototype, not production engineering. FIXED IN
   TEXT.
10. Cost/latency claimed but never measured. DISCLOSED in limitations;
    MEASUREMENT PENDING.
11. F2/F3/F8 are self-inflicted integration bugs, not discoveries; F7/F10
    are the real findings. PARTIALLY REFLECTED (Section 10 leads with
    F10/F7); findings doc keeps full honest inventory.
12. Evidence chain not in version control. OPEN — requires the owner's
    decision to commit.
13. Statistical power: no CIs, clustered tiny n. DISCLOSED (11a); seeds/CIs
    PENDING.
14. Virgin-set author-as-contestant filter bias (Sonnet-solvable coding by
    construction). DISCLOSED here; third-party authoring PENDING.

## What all three reviews agreed is genuinely valuable

- The executable claim-boundary/falsification/admission protocol (including
  the irony that an external review had to find its own blind spot — which
  is itself the argument for external review).
- The v249 four-lane result with the same-loop deflationary control and the
  bounded parity claim it forces.
- The owner-session instrument and the F10 provenance-pollution finding.
- The above-field-norm honesty infrastructure (pre-registration, negative
  results in the abstract, walked-back claims).

## Queue

1. v250 deterministic compounding (running).
2. No-learned-assets control on the virgin sets (after GPU frees).
3. Cost/latency measurement table.
4. Owner session #3 (home architecture) + frontier comparison.
5. External gates (owner).
