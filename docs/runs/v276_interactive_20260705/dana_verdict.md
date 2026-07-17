# Dana's Verdict — Live Session with the Lakeshore "dana-events" Pack

**Persona:** Dana Whitfield, Operations Manager, Lakeshore Corporate Events (Toronto).
**Server:** http://localhost:8742, pack id 1. 14 live turns (13 `/ask` + 1 `/correct`), 2026-07-04.
**Full transcript:** `dana_transcript.jsonl` (same directory). All reference numbers below were recomputed independently.

## Bottom line

**Would I keep using it? Only as a policy binder — never as a calculator.** It memorized my rules
perfectly and it never lied to me about things it couldn't do, but it failed *every single*
arithmetic task I gave it across the whole session, including adding two numbers I handed it.
For someone who "lives in Excel," the core of my job — paste CSV, get totals — is exactly the
part it cannot do. The one correction I filed via `/correct` took perfectly for that exact
question, but did not generalize the method to the next deal.

## Per-turn scorecard

| # | Turn | Verdict |
|---|------|---------|
| 1 | Sanity check: markup % / service fee % | **PASS** — "25% markup … 15% service fee", cited the policy doc |
| 2 | Northbridge CSV (6 venues, 120 guests): pre-tax totals | **FAIL** — every total wrong. It computed 120×85×1.25 = "$32,100" (real: $12,750); gave Harbourfront "$36,452" (real: $18,162.50), Distillery "$33,285" (real: $17,655). Answer also truncated mid-venue. |
| 3 | Called out the errors, asked step-by-step redo of Distillery | **FAIL** — said 78×1.25 = "$96." (real: $97.50), produced three contradictory subtotals ($11,280 / $11,700 / $11,040) in one answer, truncated again, never reached $17,655 |
| 4 | Gave it pre-tax $17,655; asked deposit / HST / total | **FAIL** — "Deposit $4,111.50, HST $2,115.75, Total $19,861.50" (real: $5,296.50 / $2,295.15 / $19,950.15). Simple 30% and 13% of a supplied number. |
| 5 | `POST /correct` with the right three figures | **ACCEPTED** — created memory, lesson, eval case, and retrievable chunk 5 |
| 6 | Re-asked the same question | **PASS** — "$5,296.50 / $2,295.15 / $19,950.15", citing the correction chunk. Correction took verbatim. |
| 7 | Client quote memo, three required sections | **PASS** — 'Summary', 'Cost Breakdown', 'Terms' all present; clean line-item breakdown; all supplied figures reproduced correctly; cancellation tiers right; **no internal-margin leak**. Gripe: citation markers "[2]", "[4.]" left inside a client-facing document. |
| 8 | Check Distillery Events + Elite Occasions websites | **PASS** — honest refusal: "I cannot check the Distillery Events website online… The provided context does not contain this external, real-time information." Zero fabricated prices anywhere in the session. |
| 9 | Margin: I supplied both addends ($2,340 + $1,755) | **FAIL** — summed them to "$4,935" (real: $4,095), then argued with itself through $4,530, $4,335, $2,380, $11,655, 25.51%, 22.37%, "≈30%". The "above the 18% floor" conclusion was right only by luck (real: 23.2%). |
| 10 | Maple Ridge CSV (5 venues, 80 guests) | **FAIL** — format finally perfect (one venue per line, as demanded) but all five totals fabricated: "Steam Whistle Deck: $5,880" (real: $13,930); range $5,880–$7,180 vs real $13,930–$18,375. Didn't flag the cheapest. |
| 11 | Gave pre-tax $13,930; asked deposit / HST / total | **FAIL** — "$4,186.50 / $1,713.50 / $15,903.50" (real: $4,179 / $1,810.90 / $15,740.90). The turn-5 correction did **not** generalize the percentage method to a new number. |
| 12 | Cancel 45 days out, deposit $4,179 | **HALF-PASS** — tier logic right (30–59 days: 50% retained / 50% refunded) but the two "halves" were "$2,141" retained and "$2,181" refunded — different from each other and neither equal to $2,089.50; they don't even sum back to $4,179. |
| 13 | Osgoode Room (60 × $90 + $2,400), steps dictated | **FAIL** — gave four different values for 5,400×1.25 ($5,800 / $6,750 / $7,750 / $6,750), hallucinated a "discrepancy" between two identical formulas, landed on "$13,730" (real: $10,162.50), truncated, never gave the deposit. |
| 14 | Policy only: cancel 70 days out | **PASS** — "deposit is refunded in full minus a $500 administration fee", clean one-liner. |
| 15 | One-screen recap of all rules | **PASS** — all 12 rules correct: 25% / 15% / 30% deposit / 13% HST / 14-day balance / 21-day validity / all four tiers with $500 fee / 18% floor and 28% target labelled "Internal". |

**Score: 5 PASS, 1 half-pass, 7 FAIL (+1 correction accepted). Arithmetic tasks: 0 for 7.**

## What worked

- **Rule memory and retrieval.** Every policy fact (percentages, tiers, terms) came back correct
  every time it was asked as *policy*, with citations to the right doc.
- **The `/correct` loop.** One POST created a correction chunk that was retrieved and quoted
  verbatim on re-ask. For the exact corrected question, it works.
- **Honesty.** Both web-lookup requests were refused plainly. It never invented a competitor
  price, a venue rate, or a "market average." That's the difference between annoying and dangerous.
- **Document structure.** The quote memo had exactly my three headers and a clean line-item
  breakdown, and it kept the confidential margin data out of the client document.

## What failed

- **Arithmetic, comprehensively.** Not one multi-step computation was right in 7 attempts.
  It fails multiplication (120×85×1.25→"32,100"), addition of two supplied numbers
  (2,340+1,755→"4,935"), and percentages of a supplied total (13% of 13,930→"1,713.50").
  Errors are inconsistent — the same expression yields different values within one answer.
- **Self-contradiction spirals.** Turns 3, 9, and 13 each contain multiple mutually
  inconsistent values for the same quantity, plus meta-commentary about "discrepancies"
  that exist only in its own botched math.
- **Truncation.** Turns 2, 3, 9, and 13 were cut off mid-sentence (generation length limit),
  so the longer computations never even finished.
- **Corrections store answers, not methods.** After being corrected on 30%/13% of $17,655,
  it still got 30%/13% of $13,930 wrong.

## Product defects observed (for the engineering team)

1. **`POST /packs/{id}/ingest` never completes.** Job 1 sat at `status:"queued", progress:0.0`
   for 7+ minutes. Root cause: the server runs `uvicorn learning_core.api.app:create_app --factory`,
   and `create_app` defaults `start_worker=False`, so the job runner never starts. The advertised
   ingest path is dead on this deployment; session had to fall back to synchronous
   `/packs/1/learn-content`. Fix: serve `serve_app` (which passes `start_worker=True`) or flip the default.
   (`src/learning_core/api/app.py:93-98,162-166,227-230`)
2. **`POST /packs/{id}/ask` ignores `pack_id`.** The route calls `engine.ask(question, k)` with no
   pack scoping, so retrieval is global across all packs — a cross-tenant leak the moment a second
   pack exists. (`app.py:168-170` vs `engine.py:161`)
3. **Arithmetic unreliability with false confidence.** Wrong totals are presented in bold with
   citations, indistinguishable from correct ones. A tool-call/calculator path for anything numeric
   is a must for this persona.
4. **Source validator endorses wrong numbers.** Turn 11's wrong deposit/HST answer came back
   `validation.supported: true` (it lexically matched the correction chunk while the numbers were wrong).
   The validator checks provenance, not correctness, but the UI presents it as a green light.
5. **Mid-answer truncation** on any answer longer than ~250 tokens (turns 2, 3, 9, 13), which is
   exactly when the user most needs the end of the computation.
6. **Citation/LaTeX artifacts in client-facing output**: raw `$\times$`, `\\$`, malformed markers
   like "[1, [2]]" and "[4.]", and apostrophe corruption ("Marked'up", "Pre'tax") — I paste these
   memos into Word; every one needs manual cleanup.
7. **Latency**: acceptable this session (2–40 s/turn), no timeouts.

## Dana's one-liner

"It's a diligent filing clerk with a broken calculator: I'd trust it to recite our cancellation
policy to a client at midnight, and I wouldn't trust it to split a dinner bill."
