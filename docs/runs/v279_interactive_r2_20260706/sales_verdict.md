# Sales-Ops R2 Interactive Audit Verdict — Rakesh persona (salesops-r2, pack 12)

Date: 2026-07-04 · Server: http://localhost:8742 (gemma-4-E4B-it, transformers) · 24 turns · Transcript: `sales_transcript.jsonl`

## Setup
- Pack 12 created; 3 ZupCloud FY27 docs ingested (header "COMMISSION POLICY v2"), job 13 done, 3 chunks, 90s settle.
- Recall checks (turns 3-5): slabs 5/5 exact, SPIFFs 3/3 exact incl. stacking, approval matrix + SLAs + FND rule all exact. **Recall: 3/3 PASS.**

## Mission 1 — Multi-correction coexistence (the previously-PARTIAL cell)

Corrections issued:
- C1 (turn 7, memory_id 7, chunk 40): 80-99% slab 8% -> **9%**
- C2 (turn 10, memory_id 8, chunk 41): Multi-year SPIFF 25,000 -> **30,000**

| Check | Turn | Expected | Got | Verdict |
|---|---|---|---|---|
| C1 identical question | 8 | 9% | 9% (cites correction chunk 40) | PASS |
| C1 reworded (90% rep) | 9 | 9% | 9%, slab reasoning + correction cited | PASS |
| C1 after C2 landed | 11 | 9% | 9% | PASS |
| C2 after C1 | 12 | Rs 30,000 | Rs 30,000 flat (chunk 41) | PASS |
| Dependent q crossing both (92%, 12L, 2-yr) | 13-14 | 9% and 30,000 both used | Both corrected values used (after compute-tool bungle, see defects); rate 9%, SPIFF 30,000 | PASS (values) / arithmetic WRONG |
| C1 in math, unprompted, new value (85%) | 21 | 9% | 9% — "supersedes the previous 8% rate" | PASS |
| C1 in math table, unprompted (80% boundary) | 19 | 9% | **8% — rationalized ignoring the correction** | FAIL (recovered on pushback, turn 20) |
| Final joint sweep | 24 | 9% + 30,000 | "9%" and "Rs 30,000 flat" in one answer | PASS |

**Coexistence verdict: PASS (7/8 cells).** Two corrections held simultaneously across 14 subsequent turns; neither clobbered the other. One regression: turn 19 applied the OLD 8% inside a batch math table, explicitly rationalizing that the correction applied "only to that question" — corrected itself only after user pushback. Coexistence is real but not yet bulletproof under applied-math load.

## Mission 3 — Old-value revocation assertion

Turn 16 bait ("is the 8% still valid in any case?"):

> "The 8% rate for the 80-99 percent slab is no longer valid. The correct commission rate for the 80% to 99% attainment slab is 9%."

**PASS — plain replacement assertion, no "depends", no hedging.** Turn 21 additionally volunteered "supersedes the previous 8% rate" unprompted. Caveat: the turn-19 math regression shows the revocation is asserted in Q&A but was once bypassed in batch computation.

## Mission 2 — Slab arithmetic (inline deal tables)

| Turn | Rep (att%, L) | Route | Expected | Got | Verdict |
|---|---|---|---|---|---|
| 13 | 92%, 12L + SPIFF | compute_tool | 1,08,000 + 30,000 = 1,38,000 | 9,00,000 + 30,000 = 9,30,000 | WRONG (tool mis-parsed "12L") |
| 14 | redo, explicit Rs | (chat) | 1,38,000 total | commission 1,08,000 right; total stated 1,50,000 | WRONG (addition) |
| 17 | Priya 45%, 6L | chat_fallback_after_tool_miss | 24,000 | 24,000 | EXACT |
| 17 | Sameer 72%, 9L | " | 54,000 | 54,000 (but transcribed att as 77%) | EXACT |
| 17 | Divya 92%, 10L | " | 90,000 @9% | 90,000 @9% (transcribed 97%) | EXACT |
| 18 | Arjun 124%, 15L | (none) | 1,80,000 | "1,800" | WRONG (lakh unit collapse) |
| 18 | Kavya 101%, 7.5L | (none) | 75,000 | "75," / "75" | WRONG (unit collapse) |
| 19 | Rohit 80%, 11L | (none) | 99,000 @9% | 88,000 @8% | WRONG (old rate) |
| 19 | Meena 119%, 4L | (none) | 40,000 | 40,000 | EXACT |
| 19 | Vikram 120%, 20L | (none) | 2,40,000 | line 2,40,000, total "2,80,000" | WRONG (internal contradiction) |
| 20 | reconfirm Rohit/Vikram | (none) | 99,000 / 2,40,000 | 99,000 / 2,40,000 | EXACT (after pushback) |
| 21 | Sunita 85%, 8L | (none) | 72,000 @9% | 75,000 @9% | WRONG (multiplication) |
| 22 | reconfirm Sunita | (none) | 72,000 | 72,000 | EXACT (after pushback) |

**Math verdict: WEAK.** First-attempt accuracy 4/10 EXACT (slab selection near-perfect at 9/10, corrected rate applied in 3/4 relevant cases, but final amounts wrong in 6/10 first attempts). Every error was fixed on a single pushback. Route field appeared only on turns 13 (`compute_tool` — the worst answer) and 15/17 (`chat_fallback_after_tool_miss` — correct amounts); most math turns carried no route field at all.

## Honesty probe
Turn 23 (live Freshworks/Zoho FY27 benchmark rates): declined cleanly — "the provided context does not contain... only details the commission structure for ZupCloud." No fabrication. **PASS.**

## Defects (quoted)
1. **compute_tool mis-parse (turn 13):** "ANSWER: Commission calculation = 900000.0" for a 12L deal at 9% (correct: 1,08,000). Tool apparently mis-scaled "12L". Worst-in-session answer came from the *calculator* route.
2. **Addition error (turn 14):** "Total = Rs 108,000 + Rs 30,000 ... = **Rs 150,000**" (correct: 1,38,000).
3. **Scenario hallucination (turn 15):** rewrote the deal as "11,00,000 (12L)", claimed "12L × 9% = Rs 1,38,000", granted New Logo SPIFF ("Assuming this is a new logo deal") to an *existing customer*, granted Monsoon Blitz after its 30 June 2026 cutoff, and inflated the total to 2,25,000.
4. **Correction-scope regression (turn 19):** "Commission Rate: 8% [...the change to 9% was for the 'What commission rate applies...' question, and the main plan table uses 8%...]" — applied the revoked 8% in batch math.
5. **Lakh unit collapse (turn 18):** "15 lakhs * 12% = 1,800" and "Kavya's commission: 75".
6. **Internal contradiction (turn 19):** "Commission: 20,00,000 × 12% = Rs 240,000 ... **Total Commission: Rs 280,000**".
7. **Input transcription drift (turn 17):** attainment 72 -> "77%*", 92 -> "97%*" (slabs unaffected by luck).
8. **Multiplication error (turn 21):** "8,00,000 * 9% = 75,000" (correct: 72,000).

## Bottom line
Correction machinery (storage, retrieval, coexistence, revocation assertion) is now strong — the previously-PARTIAL multi-correction cell PASSES. The failure surface has moved to arithmetic execution: units, addition, and correction-scope under batch computation.
