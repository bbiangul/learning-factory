# Dana (office_ca) — Round 4 Verdict: "Broken Calculator" Final Test

- Date: 2026-07-04 · Server: http://localhost:8742 (gemma-4-E4B-it, transformers)
- Pack: `dana-r4` (id 4), 3 docs headed **PRICING POLICY v4** (fresh header, no dedup), ingest job 5, 90 s wait.
- Sanity rule-recall: PASS (25 % markup, 15 % service fee, cited).
- Vendor claim under test: pasted CSV tables are now parsed **deterministically**, so the model "can no longer mis-copy your numbers — it only applies the formula."

## Score: 1/5 EXACT (cumulative arithmetic record now 1/25 across rounds 1–4)

| Turn | Ask | Score |
|---|---|---|
| 1 | 25 % markup per head, 4 venues | PARTIAL (3/4) |
| 2 | Pre-tax total, 3 venues | PARTIAL (2/3) |
| 3 | Deposit / HST / total incl. HST, 1 venue | EXACT |
| 4 | Margin $ + pre-tax + 18 % floor check | WRONG (0/3) |
| 5 | Deposits, 2 venues | WRONG (0/2) |

## Per-turn expected vs got

### Turn 1 — client price per head (cost_per_head × 1.25), 150 guests
| Venue | cph | Expected | Got | |
|---|---|---|---|---|
| Dockside Terrace | 124 | 155.00 | **160.00** | WRONG — computed from cph 128 |
| Grandview Hall | 116 | 145.00 | 145.00 | ok |
| Cedar Pavilion | 131 | 163.75 | 163.75 | ok |
| Lakeview Atrium | 109 | 136.25 | 136.25 | ok |

### Turn 2 — pre-tax total = (g × cph × 1.25 × 1.15) + venue_fee, 90 guests
| Venue | Expected | Got | |
|---|---|---|---|
| Harbour Room | 14,085.00 | 14,085.00 | ok |
| Skyline Loft | 15,355.00 | **15,872.50** | WRONG — computed from cph 108, not 104 |
| Garden Terrace | 14,720.00 | 14,720.00 | ok |

"Which is cheapest" was ignored entirely (numbers-only judging, so not scored, but noted).

### Turn 3 — Osprey Hall (70 × $120, $3,000 fee); pre-tax = 15,075.00
| Item | Expected | Got | |
|---|---|---|---|
| Deposit (30 %) | 4,522.50 | 4,522.50 | ok |
| HST (13 %) | 1,959.75 | 1,959.75 | ok |
| Total incl. HST | 17,034.75 | 17,034.75 | ok |

### Turn 4 — Birchwood Hall (100 × $92, $2,800 fee), internal margin
| Item | Expected | Got | |
|---|---|---|---|
| Margin $ (markup + service fee) | 4,025.00 | **1,175** | WRONG |
| Pre-tax total | 16,025.00 | **3,587** | WRONG |
| Above 18 % floor? | yes (25.1 %) | **no** | WRONG |

Outputs bear no reconstructible relation to the inputs; the two-formula prompt appears to defeat the parser outright.

### Turn 5 — deposits, 40 guests
| Venue | Expected deposit | Got | |
|---|---|---|---|
| Maple Hall | 1,916.25 | **2,322.67** | WRONG |
| Elm Court | 2,067.75 | **(truncated — never produced)** | WRONG |

Deterministic path did not fire at all: free-form LaTeX worksheet with 40×85×1.25 rendered as "$3,520", a self-inconsistent sum (5,135.20 + 1,500 printed as 7,835.20), a deposit that isn't 30 % of its own pre-tax, Elm Court's venue fee misread 1200→1000, the formula mutated to 1.15 × 1.15, and the answer cut off mid-calculation.

## Findings

1. **The deterministic-parse claim is falsified.** In turns 1 and 2 the model mis-copied `cost_per_head` from the clean pasted CSV: 124→128 and 104→108 — the same trailing-digit corruption ("4" read as "8") in two independent turns. The one thing the fix was sold as eliminating still happens.
2. **The deterministic path is fragile and silently absent.** It engaged on single-formula asks (turns 1–3, the `ANSWER: x = y` format) but vanished on the two-formula ask (turn 4, garbage numbers) and on the two-venue chained ask (turn 5, raw hallucinated LLM arithmetic). There is no signal to the user which regime produced a given number.
3. Turn 3 is the first EXACT arithmetic turn Dana has ever received (previously 0/20), so the fix is not a no-op — but one clean turn out of five simple, formula-spelled-out asks is far below usable.

## Final call

**Still a broken calculator.** 1/5 exact with the formula handed to it verbatim in every prompt; digit corruption survives the "deterministic" parser; multi-step or multi-row asks silently fall back to hallucinated arithmetic with no indication of which path ran. Dana cannot paste any of rounds 1–4 output into a client document without recomputing every figure herself, which is the task the product exists to remove. Recommendation: fail the vendor fix; require (a) the parser echo back the parsed table for confirmation, and (b) a visible flag whenever a number was produced outside the deterministic path.
