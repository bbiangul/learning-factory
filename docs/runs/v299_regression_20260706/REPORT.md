# v299 — Regression re-run of the DeepSeek-v4-Pro legal head-to-head

**Trigger:** Bruno — "rerun some simulations comparisons with deepseek v4 pro
and so on to make sure no regression" — after the v296–v298 product changes
(unified suggest-only chat, teachable tools, supersede machinery, de-hardcoded
routing, F45–F62). **Protocol = v285 exactly:** same 8 frozen legal tasks
(seed-282 verdicts + 2 HELDOUT memos), same deterministic scorers, fresh empty
DB, current code; frontier lines reused from the pinned v282/v283 caches
(temp-0 DeepSeek is unaffected by our code).

## Final verdict (run 4)

| Metric | Pinned | v299 | Δ | Regressed |
|---|---|---|---|---|
| Legal mean (8 frozen tasks) | 0.984 (v285) | **0.984** | 0.000 | **NO** |
| Arm C correction persistence | 1.000 (v283) | **1.000** | 0.000 | **NO** |
| Limitations memo (known base-model floor) | 0.875 | 0.875 | 0.000 | — |
| Frontier reference (pinned) | fresh-paste 1.000 · amnesia 0.627 · correction-chat 0.889 | — | — | — |

## The regressions the re-run CAUGHT and fixed on the way (runs 1–3)

The exact-match end state was earned, not free — the rerun found **two real
regressions** that 815 unit tests and six personas had all missed:

1. **Run 1 (legal mean 0.222; all verdicts 0.0 at 0.0 s):** the unified chat's
   teach classification swallowed task prompts — a frozen legal review task was
   answered "Noted." My first fix (multi-line exemption) was WRONG — run 2
   reproduced 0.222 identically because the frozen prompts are single-line,
   602-char, multi-sentence blobs. Root cause named honestly: the F48 ack
   short-circuit had re-raised the stakes of intent classification, violating
   the suggest-only principle ("a classifier mistake costs a chip, never a
   misroute"). Fix: the ack now covers ONLY one-line / one-sentence / ≤200-char
   statements (the hallucinated-echo case it was built for); every other
   teach-classified turn gets a real answer plus the learn chip.
2. **Run 3 (verdict_1 = 0.0):** the citation-artifact cleanup stripped the
   empty array inside verdict JSON ('"violations": []' → '"violations":,'),
   breaking exactly the compliant-verdict case. Fix: empty brackets preceded by
   ':'/'=' are data, never citation junk.

Both fixes are locked in tests (the 600-char task-blob shape, the JSON-array
shape); suite 815 green.

## Confirmed clean (the changes under suspicion)

- **Supersede machinery** (v297–v298): arm C — /correct then three
  discriminating re-asks (flip, drop-violation, must-not-flip) — 3/3 at 1.000,
  matching the pin. The correction lifecycle is intact.
- **De-hardcoded routing** (v298): no misroutes on any frozen task in run 4.
- Memos and the known 0.875 base-model floor: byte-consistent with the pin.

## Open observation (operational, not correctness)

Occasional ~30× generation-latency spikes (one task ~920 s in run 4; three in
run 3; different tasks each time — not content-deterministic). Ruled out:
compute-router misfires, background training, client retries, output length.
Consistent with the repo's documented MPS allocator/thermal pressure behavior;
scores are unaffected (temp-0 outputs correct). Tracked as an ops note, not a
regression.

Artifacts: results.json (per-task texts, scores, latencies), server.log,
scripts/v299_regression_legal.py — now a standing regression kit (fresh DB +
pinned baselines) to re-run after any product-surface change.
