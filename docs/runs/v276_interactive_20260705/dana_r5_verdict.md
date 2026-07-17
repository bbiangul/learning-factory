# Dana (office_ca) — Round 5 verdict: route-labeled, still a broken calculator

- Persona: Dana Whitfield, Lakeshore Corporate Events (docs/runs/v274_personas/office_ca.json)
- Server: http://localhost:8742 (gemma-4-E4B-it, transformers), pack `dana-r5` (id 5)
- Vendor claims tested this round: (a) automatic retries on calculation-engine stumbles, (b) a `route` field on every answer distinguishing real computation (`compute_tool`) from freehand (`chat` / `chat_fallback_after_tool_miss`).
- Ingest: job 6, done — chunks_added 1, duplicates_skipped 2 (PRICING POLICY v5 header made only the pricing doc new against the global store). Waited 90s+, then recall sanity ask passed (25% markup, 15% service fee, cited).

## Route / accuracy table

| Turn | Ask (one formula each, CSV inline) | Expected | Got | Route | Score |
|---|---|---|---|---|---|
| sanity | recall: markup % + service fee % | 25 / 15 | 25 / 15 | **(none — no route field)** | EXACT (recall, not arithmetic) |
| ask1 | pre-tax total per venue x3, 150 guests | 22,575 / 23,600 / 21,350; cheapest Port Lands Studio | 31,590 / 23,260 (table: 23,760) / 30,592.50; picked Dominion Hall | chat_fallback_after_tool_miss | WRONG |
| ask2 | pre-tax total + 30% deposit (64 x 90 + 2,200) | 10,480 / 3,144 | 10,079 / 3,018 (misread 64 guests as 68) | chat_fallback_after_tool_miss | WRONG |
| ask3 | pre-tax / 13% HST / total incl. HST (120 x 84 + 3,100) | 17,590 / 2,286.70 / 19,876.70 | 13,890.00 / 1,533.90 / 15,368.90 | chat_fallback_after_tool_miss | WRONG |
| ask4 | margin dollars + 18% floor check (96 x 100 + 2,700) | 2,400 + 1,800 = 4,200; above floor | 2,400 and 1,800 correct, summed to 2,800; pre-tax botched; floor verdict truncated | chat_fallback_after_tool_miss | PARTIAL |
| ask5 | deposit + 45-day cancellation split (pre-tax 24,000) | 7,200 / keep 3,600 / refund 3,600 | misread as 28,000; 30% computed as 7,400; claimed tiers absent from context | chat_fallback_after_tool_miss | WRONG |

## Key metrics

- Arithmetic score: **0 EXACT, 1 PARTIAL, 4 WRONG → 0/5** (cumulative r1–r5: 1/30).
- compute_tool fire-rate: **0/5 (0%)**. Every quantitative ask returned `route=chat_fallback_after_tool_miss` — the retries never landed a single real computation, even when the ask spelled out the exact formula next to a 1-row CSV.
- Accuracy when route=compute_tool: **N/A — the route never fired.**
- Unlabeled freehand numbers: **none among the 5 quantitative asks** (all honestly labeled as fallback). One labeling gap: the recall sanity answer carried no `route` field at all, so non-quantitative answers are effectively unlabeled freehand — benign here, but a hole in the contract "every answer carries a route".
- Validation layer flagged every single answer `supported: false` (support 0.0–0.25 against chunk 19), including the correct recall answer — so it has no discriminative value as shipped.

## Failure anatomy (why freehand can never be trusted)

Every classic small-model arithmetic pathology showed up in one session: mutated inputs (64→68, 24,000→28,000, 80→70), invented multipliers (1.75, 1.15×1.15), sums that contradict their own printed operands (2,400+1,800=2,800; 13,890+1,533.90=15,368.90), percentages that aren't percentages (30% of 28,000 = 7,400), self-contradicting outputs within one answer (23,260 in prose vs 23,760 in the table), a truncated final verdict, and a false "not in context" claim about an ingested policy doc.

## Ruling

**Broken calculator, now with an honest warning light.** The r5 upgrades changed observability, not capability: the route label worked (no wrong number arrived disguised as a tool result), but the compute tool itself went 0-for-5 despite retries and despite formula-explicit, CSV-clean asks. Fallback prose arithmetic remains catastrophically unreliable (~1 correct component per multi-number answer). Until `route=compute_tool` actually fires, every number this system emits must be recomputed by hand; the correct product behavior at 0% tool fire-rate would be to refuse the number, not to freehand it with a label.
