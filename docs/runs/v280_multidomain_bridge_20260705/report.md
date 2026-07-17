# v280: Multi-domain bridge — the surprise: the PARSER was the transfer blocker

| family (3 fresh cases each) | v277x single-domain adapter | multi-domain adapter |
|---|---|---|
| venue (EN, trained domain) | 1.000 | 1.000 |
| de_budget | 0.333 | 0.333 |
| es_viaticos | 0.333 | 0.333 |
| in_lakh | 0.667 | 0.667 |
| ng_naira | 0.667 | 0.667 |
| mean | 0.600 | 0.600 |

## Findings (honest)
1. THE REAL UNLOCK WAS THE PARSER FIX, not more training: with 2-column
   tables parseable (this run's product fix — the old >=2-comma rule silently
   bypassed DATA injection), the ORIGINAL v277x adapter already transfers at
   0.6 mean across unseen languages/formats — the personas' in-session
   "non-transfer" (0/8 tabular) was largely the parser gap plus the
   since-fixed acceptance chain. F37 is substantially re-attributed to
   plumbing.
2. Multi-domain training added NOTHING measurable on this bench (identical
   per-family scores, n=3/family) — the residual failures repeat in the same
   cases under both adapters, suggesting structural/per-case causes (scoring
   format, specific case shapes) rather than missing domain knowledge.
   Flagged for a focused look before drawing a stronger conclusion; n is
   small.
3. Pattern-level conclusion strengthened: the learned DATA-iteration
   behavior IS format-general once the deterministic plumbing admits the
   data — reinforcing the layered thesis (deterministic guards + learned
   pattern), and Bruno's graduated-harness framing: fix the pipes before
   training more.

Caveats: n=3/family, single run; multi-domain adapter not deployed anywhere
(no gate run); identical-scores anomaly deserves a per-case diff.
