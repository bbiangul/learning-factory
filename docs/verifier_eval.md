# Verifier precision/recall (backlog #12)

Labelled real vs fabricated items, live Crossref/DDG. 'positive' = flagged REAL.

## verify_citations — Jaccard threshold sweep

| Jaccard | precision | recall | F1 | (real→real / fake→real) |
|--------:|----------:|-------:|---:|--------------------------|
| 0.3 | 0.56 | 0.50 | 0.53 | 5/10 real, 4/10 fake |
| 0.4 | 0.88 | 0.70 | 0.78 | 7/10 real, 1/10 fake |
| 0.5 | 1.00 | 0.60 | 0.75 | 6/10 real, 0/10 fake |
| 0.6 | 1.00 | 0.40 | 0.57 | 4/10 real, 0/10 fake |
| 0.7 | 1.00 | 0.30 | 0.46 | 3/10 real, 0/10 fake |
| 0.8 | 1.00 | 0.10 | 0.18 | 1/10 real, 0/10 fake |

**Best F1 at Jaccard=0.4 (current default 0.6).**

## verify_products — token-in-results

- precision 0.80, recall 1.00, F1 0.89
- real flagged real: 8/8; fabricated flagged real (FALSE POS): 2/6

## Interpretation (honest — supersedes earlier "verifies at 1.0" claims)

**verify_citations:** the auto-picked "best F1 at 0.4/0.3" is the WRONG objective — for a
fact-checker, **precision matters far more than recall** (certifying a *fabricated* citation as real
is the dangerous error; failing to confirm a real one is merely conservative). The precision-first
operating point is **Jaccard = 0.5: precision 1.00 (never certifies a fabrication), recall 0.60**.
The old default 0.6 is strictly dominated (same precision, recall 0.40). **Default changed to 0.5.**
- **Real limitation:** even at 0.5, recall is only ~0.60 — ~40% of *real* citations are wrongly
  flagged unverified (false negatives), mostly because Crossref doesn't return an exact title match.
  So "grounded deliverables verify at 1.0" was FALSE; real citations verify ~0.6.
- **The numbers are themselves noisy:** recall at 0.3 was 0.90 in run 1 and 0.50 in run 2 (live
  Crossref variance). Treat these P/R as ±0.1 estimates, not constants. A DOI-based check would be
  far more stable (backlog).

**verify_products:** keying on the digit-bearing SKU code (not the last word) improved precision
**0.73 → 0.80** (fabricated SKUs passing: 3/6 → 2/6), recall 1.00. **Still imperfect:** ~1/3 of
fabricated SKUs pass (their code fragment coincidentally appears in results). The "AKG EW-DMR40"
catch was real but not representative — the verifier is a *useful flag, not a reliable gate*.

**Bottom line:** both fact-checkers have **perfect-ish precision only at the cost of recall**
(citations) or **leak ~1/3 of fabrications** (products). They reduce, but do not eliminate,
fabrication — consistent with backlog #13 (existence ≠ support) and #14 ("fabrication is retrieval"
is too absolute).
