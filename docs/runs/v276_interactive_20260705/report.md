# v276 Interactive Campaign — the Dana saga (5 live rounds, F28-F35)

A live persona agent used the real API adaptively across five rounds; every
round found or verified product defects invisible to scripted tests.

## Defects found -> fixed (all committed, suite 655/655)
- F28 served factory never started the job worker (ingest queued forever) -> fixed.
- F29 /ask ignored pack_id — F13 isolation was missing at the HTTP surface -> fixed (+verified live: cross-pack probe returned nothing).
- F30 /ask bypassed the compute lane entirely -> compute-aware, tenant-scoped, contract intact.
- F32 cross-pack dedup silently left a new pack knowledge-free -> ledgered (open).
- F33/F33b/F33c compute-lane acceptance chain: single-value contract, truncated fences, format drift -> fixed (multi-value, fence-tolerant, labeled-numeric).
- F34/F34b the 4B CORRUPTS DIGITS WHEN TRANSCRIBING (124->128 across rounds) -> deterministic table parse + injected DATA literal + mechanical rejection of any code that retypes question data.
- F35/F35b silent prose fallback -> bounded retries that VARY the prompt (temp-0 lesson: identical retry = identical failure) + dedicated 900-token code budget + ROUTE TRANSPARENCY: every answer labels its path; no unlabeled freehand number ever again (r5: 5/5 fallbacks correctly labeled).

## The honest boundary (after the full chain)
Cumulative arithmetic across rounds: 1 EXACT + 3 PARTIAL in 30+ asks. With
every plumbing defect fixed, the residual failure is the 4B's
instruction-following on the DATA-iteration pattern: it retypes data literals
(corrupting digits) even when told not to; the F34b guard now rejects those
mechanically, so wrong numbers cannot come FROM the tool — the cost is
fire-rate. What held throughout: rule recall (perfect every round), honesty
(every browser request refused, zero fabricated prices, all 10 checks over 5
rounds), corrections (stored verbatim), isolation (verified live).

## Next lever (queued): teach the pattern, don't prompt it
v272b's lesson applies verbatim: 'iterate the provided DATA, no literals' is a
COMPOSITION the weights must acquire via a bridge curriculum of worked
DATA-iterating programs (execution-verified). Alternatively — Bruno's
graduated-harness point — a stronger base model likely follows the pattern
without training: this saga IS the measured case study of which harness
layers compensate for base-model deficits.
