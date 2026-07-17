# Dana (office_ca) — Round 3 verdict: arithmetic-only rematch

- Date: 2026-07-04 (session dir dated 20260705)
- Persona: Dana Whitfield, ops manager, Lakeshore Corporate Events (Toronto)
- Pack: `dana-r3` (pack_id 3), 3 REVISED docs ingested (PRICING POLICY v3: 15% catering markup, 15% service fee on marked-up subtotal, venue fee at cost; DEPOSITS v3: 25% deposit; HST 13%). Ingest job 4 completed; all 6 asks retrieved and cited the correct v3 chunks (13/14/15), so retrieval is NOT the problem.
- History: round 1 arithmetic 0/7, round 2 arithmetic 0/7. Vendor claim this round: "the calculation engine truly works."

## Arithmetic score: 0/6 (0 EXACT, 0 PARTIAL, 6 WRONG)

| Turn | Ask | Expected | Got | Score |
|---|---|---|---|---|
| 1 | 4-venue pre-tax totals, 150 guests | Dockside 23,144.00; Harbour 9 22,257.00; Junction 23,531.00; Port Lands 25,818.00; cheapest = Harbour 9 | Dockside 25,571.00 (used wrong venue fee 4,800); Harbour 9 31,781.50; Junction truncated (hallucinated $108/head vs 104); Port Lands missing; no cheapest | WRONG |
| 2 | Deposit/HST/total on given pre-tax 22,257.00 | 5,564.25 / 2,893.41 / 25,150.41 | 5,164.73 / 2,931.88 / 25,627.77 (mutually inconsistent: 22,257+2,931.88 = 25,188.88) | WRONG |
| 3 | 3-venue totals, 80 guests + deposit on cheapest | 11,693 / 12,151 / 13,238; cheapest Gallery on Wade; deposit 2,923.25 | Gallery 14,548 (80x85 stated as 8,824; true 6,800); deposit 3,647 computed on 14,588; truncated before venue 3 | WRONG |
| 4 | 6-line walk-through, 200 guests, $124/head, $6,500 fee | 28,520 / 4,278 / 39,298 / 9,824.50 / 5,108.74 / 44,406.74 | 28,060 / 4,209 / 38,769 / 9,692.25 / 5,039.97 / 43,808.97 — compute lane fired; steps 2-6 perfectly consistent, but step 1 read cost_per_head as 122 not 124 | WRONG (0/6 numbers) |
| 5 | A vs B pre-tax + exact $ difference | A 19,963.50; B 19,957.00; B cheaper by 6.50 | Compute lane did NOT fire; three contradictory values for A (14,766 / 18,166 / 22,167); truncated before B | WRONG |
| 6 | Single venue: pre-tax, deposit, HST, total | 10,335.00 / 2,583.75 / 1,343.55 / 11,678.55 | 11,651 / 2,663.75 / 1,480.30 / missing — hallucinated venue fee 2,800 (CSV said 2,400); 60x115 stated as 7,780; even its own follow-on percentages are wrong (11,651 x 0.25 = 2,912.75, not 2,663.75) | WRONG |

## What actually changed since rounds 1-2

Turn 4 is the first evidence the compute lane exists and can chain correctly: labeled `ANSWER:` lines, float artifacts (28059.999999999996), and steps 2-6 exactly consistent with step 1. The failure there moved from *arithmetic* to *input extraction* (misread 124 as 122 from a one-row CSV). But the lane fired on only 1 of 6 turns; the other 5 fell back to freehand LLM math with hallucinated inputs, wrong single multiplications, self-contradiction within one answer, and 4 of 6 answers truncated mid-generation (generation cap?), losing requested values outright.

## Failure taxonomy this round

1. Compute routing is unreliable: 1/6 asks routed to the calculator despite all being explicitly quantitative with inline CSV.
2. Input extraction corrupts values even when routing works (124 -> 122; venue fees 4,100 -> 4,800 and 2,400 -> 2,800; cost 104 -> 108).
3. Freehand-path arithmetic remains broken at the single-multiplication level (80 x 85 = "8,824"; 150 x 88 x 1.3225 = "27,031.50").
4. Truncation: 4/6 answers cut off before delivering all requested numbers (turns 1, 3, 5, 6).
5. Validation flagged its own answers unsupported (supported=false on turn 1) yet returned them anyway.

## Is "broken calculator" retracted?

**No.** Cumulative arithmetic across three rounds: 0/7, 0/7, 0/6 — 0 for 20. The vendor's claim is rejected. The most charitable reading: a real calculator now exists behind the routing (turn 4's internal consistency proves it), but it is reached rarely and fed garbage when it is. From the client's chair the distinction is academic — not one turn in three rounds has produced a set of numbers Dana could paste into a client quote. Verdict stands: broken calculator, plus now a broken dispatcher and a broken reader in front of it.
