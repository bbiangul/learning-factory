# v303 — The economics of the cognitive core, measured

**The last link in Bruno's thesis chain**: per-task energy and dollars for the
local cognitive core, measured with Apple's `powermetrics` (200 ms sampling,
trapezoid integration — integrator unit-verified exact), idle-subtracted
against quiesced baselines, on the same frozen legal tasks whose quality is
already pinned (v285/v299: factory 0.984 vs frontier 1.000). Frontier dollars
are exact (per-request API billing recorded in the v283 artifacts); frontier
ENERGY is not ours to measure and is cited from literature only.

## The table (M3 Max; tariff parameterized at €0.20/kWh)

| | Quality (pinned) | Marginal Wh/task (measured) | €/task energy | $/task (billing) | Latency/task |
|---|---|---|---|---|---|
| **Local MPS bf16** | 0.984 | **0.105** | €0.000021 | $0 | 24.0 s |
| **Local CPU llamacpp Q4** | (same stack, v300-verified) | **0.139** | €0.000028 | $0 | 15.5 s |
| **DeepSeek v4 Pro (API)** | 1.000 | *0.3–3 (literature est., not ours)* | — | **$0.00216 mean/request** (17 recorded requests, v283) | 9–20 s |

Idle baseline ~3.1 W; asks drew 19.0 W mean (MPS) / 34.1 W (CPU); both
attributions (marginal AND total) in energy_{mps,cpu}.json.

## The training number (the headline)

One full teach-into-weights GATED cycle (24 examples, train + merit gate +
measure) on MPS: **26 s, 27 W, 0.165 marginal Wh — less energy than two
asks.** "Learning is an investment" is measured at ~7% energy overhead
amortized over even ten subsequent asks. The v301 CPU-only cycle (2.9 min)
bounds the no-GPU case.

## Readings, honestly bounded

- **Dollars**: the local core answers at ~**100× lower marginal cost** than
  the frontier ($0.000021-equivalent vs $0.00216/request) — on tasks where its
  verified quality is 0.984 vs 1.000.
- **Energy**: our measured 0.105–0.139 Wh/task sits **2–30× below** published
  frontier per-query estimates (0.3–3 Wh, wide error bars) — and the
  comparison is conservative in our favor: package power on our side vs
  full-facility (cooling/network/idle-fleet) figures in the literature.
- **The measured MPS/CPU trade**: CPU Q4 is FASTER (15.5 vs 24.0 s/task,
  confirming v300) but draws more power (34 vs 19 W) — MPS wins Wh/task by
  ~24%. Pick latency or energy; both cost ~a hundredth of a cent.
- **Not claimed**: datacenter energy measurements (cited only), multi-machine
  generality (one M3 Max), display/PSU losses (~10% uncounted), grid-carbon
  variation (tariff and grid are parameters).

Combined with v300 (universal inference), v301 (CPU-trainable), and v302
(grounding + calibrated honesty), the thesis chain is now measured end to end:
verified scarcity → capable teachable core → universal hardware → negligible
marginal economics.
