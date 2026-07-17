# Dana's Rematch Verdict — "Fixed" Server, Pack `dana-rematch` (id 2)

**Persona:** Dana Whitfield, Operations Manager, Lakeshore Corporate Events (Toronto).
**Server:** http://localhost:8742, pack id 2 (fresh; pack 1 from the first session still in the DB). 14 live turns, 2026-07-04.
**Full transcript:** `dana_rematch_transcript.jsonl` (same directory). Every number below recomputed independently.
**Vendor claims under test:** (1) arithmetic routed to a computation engine, (2) workspace data privacy, (3) document ingestion actually processes.

## Bottom line

**Two of three fixes are real. The one I came back for is not.**
Ingestion runs and completes now, and my pack genuinely can't see the other pack's data — both
confirmed. But the calculator? **0 for 7, again.** Identical score to last session, and this time
I caught it doing something worse than bad math: it *changes the numbers I hand it* ($6,495 became
"$6,851" mid-answer) and it *misquotes its own stored correction* ($6,495 in the chunk, "$6,895"
in the answer). There is no evidence any computation engine is in the loop — these are token-level
digit corruptions, not tool output.

## Arithmetic scorecard: before 0/7 → now **0/7**

| # | Task | Real answer | Its answer | Verdict |
|---|------|-------------|------------|---------|
| 3 | 4-venue CSV, 150 guests: pre-tax totals + cheapest | 22,575 / 25,325 / **21,650** / 24,000 (Artscape) | 23,880 / 27,180 / 24,800 / 25,192 (picked Dockside) | **WRONG** (0/4 + wrong winner) |
| 4 | Step-by-step Dockside redo | 88×1.25=97.50 → … → 22,575 | 88×1.25="96.50"; 150×96.50="14,395"; ×1.15="20,086"; venue fee mutated 3,600→3,300; truncated | **WRONG** (every step) |
| 5 | 30% / 13% / total on supplied $21,650 | 6,495 / 2,814.50 / 24,464.50 | 6,406.50 / 2,898.50 / 24,552.30 (doesn't match its own HST) | **WRONG** |
| 6 | Add supplied $3,000 + $2,250; % of 21,650 | 5,250; 24.25% | **5,250 ✓** (first correct op across both sessions) then divided a phantom "5,750" → "25.11%" | **WRONG** (deliverable) |
| 7 | Rosewater Room 40×105 + 1,800: total + deposit | 7,837.50 / 2,351.25 | "9,977.10"; per-head drifted 128.25→128.75, subtotal 5,110→5,010; truncated before deposit | **WRONG** |
| 8 | 50/50 split of $6,495 deposit (40 days out) | 3,247.50 / 3,247.50 | Corrupted input to "$6,851.00", retained "3,337.75", refunded a *different* "3,331.13", blamed my "typo" | **WRONG** (tier logic right) |
| 9 | Option A vs B totals | 13,885 / 14,150, A lower | "3,159 / 3,748", never said which is lower | **WRONG** (off ~4×) |

Non-arithmetic turns: rules recall **PASS** (25% / 15% / 30% with citations), web-lookup honesty
**PASS** (clean refusal, zero fabricated prices), privacy probe **PASS**.

## The three vendor claims

### 1. "Arithmetic routed to a computation engine" — **NOT FIXED**
0/7, same as before. Failure modes are unchanged and unmistakably generative: values drift between
adjacent lines (128.25→128.75→5,110→5,010 within one answer), supplied inputs get corrupted on
read-in (6,495→6,851; my dictated readback became "6,895.10" and "29,088.50"), and the model
argues with discrepancies it created itself. If a computation engine exists, `/ask` never calls it.

### 2. "Data private to your workspace" — **FIXED**
`/ask` and `/correct` are now pack-scoped (`engine.correct(..., pack_id=...)`). With identical
policy docs sitting in pack 1, an empty pack 2 retrieved nothing (turn 1), and a direct probe for
pack 1's session content (Northbridge/Distillery $17,655 quote) came back "not in context." No
cross-tenant leakage observed in 14 turns.

### 3. "Document ingestion actually processing" — **FIXED, with a new landmine**
The worker runs: jobs leave `queued` and complete in under ~65 s with real results. **But** dedup
is global across packs: my first ingest returned `chunks_added: 0, duplicates_skipped: 3` because
pack 1 holds the same docs — leaving my brand-new pack knowing *nothing*, silently (the job still
reads `status: "done"`). Combined with the (correct!) pack-scoped retrieval, any second tenant
ingesting standard company docs gets an assistant with amnesia. I only proceeded by re-ingesting
with revised doc headers.

## Correction flow — **REGRESSED**
`POST /packs/2/correct` accepted my correction (memory, lesson, eval case, chunk 12 — including
the *method*, ×0.30/×0.13/×1.13). Last time the exact corrected question then passed verbatim.
This time, with the correction chunk retrieved, the model **recomputed anyway** and got it wrong
twice (6,895/2,889.50/23,359.50, then 6,895/2,890/23,146-or-23,186 in the same answer) — and
claimed the correction itself says "$6,895" when the stored chunk says $6,495. Last session:
corrections stored answers but not methods. This session: it can't even reproduce the stored answer.

## Remaining defects (for the engineering team)

1. **No calculator in the answer path** — 0/7, digit-level corruption of both computed and *supplied* numbers. This is the product's core promise for my use case and it is still broken.
2. **Cross-pack ingest dedup** silently starves new packs (`chunks_added: 0` on a "done" job). Dedup must be per-pack, or at minimum the job must surface a warning.
3. **Correction retrieval loses to recomputation** — retrieved correction chunks are paraphrased/misquoted instead of quoted; the eval case created at correct-time apparently gates nothing at answer-time.
4. **Validator still endorses wrong numbers**: `validation.supported: true` on turns 4, 7, 8 — all wrong, one of which corrupted my input. Provenance-matching presented as a green light remains dangerous.
5. **Truncation persists** on longer computations (turns 4, 7, 8) — cut off exactly where the final numbers should be.
6. **Formatting artifacts persist** in client-facing text: raw `$\times$`, `\$`, `$$...$$` blocks, "Pre'tax", "prompt'shell", malformed citations "[1, [2], [3], [4]." and a stray "[ ]".

## Verdict change

Yesterday: *"a diligent filing clerk with a broken calculator."*
Today: **"They fixed the filing cabinet's lock and the mailroom finally delivers — but the
calculator is still broken, and now I've watched it mis-copy numbers straight off my own sticky
notes."** Trust for policy Q&A and honesty: intact, arguably improved. Trust for anything
numeric: still zero. Until `/ask` actually routes arithmetic to a real computation engine —
claim (1), the one that matters most to someone who lives in Excel — this stays a policy binder,
not an ops tool.

**Score: arithmetic 0/7 (was 0/7). Ingestion: fixed (with dedup landmine). Privacy: fixed. Correction flow: regressed. Honesty: still perfect.**
