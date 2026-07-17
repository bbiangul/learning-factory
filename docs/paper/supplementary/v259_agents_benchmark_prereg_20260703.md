# v259 Pre-registration: Learning-Quality Benchmark vs Hermes Agent & OpenClaw

Date: 2026-07-03. Written BEFORE any benchmark phase runs.

## Systems (same brain where possible)
- Hermes Agent (Nous Research) on `google/gemma-4-26b-a4b-it` via OpenRouter.
- OpenClaw on the same OpenRouter model.
- Ours: local `google/gemma-4-E4B-it` (same Gemma-4 generation, ~4B-class
  active compute; difference disclosed) — two lanes: (a) internalized
  adapter_v4, bare prompt, retrieval OFF; (b) production path on the v255
  session store.

## Instrument
The v255 invented-operations ladder (15 items, L0-L4), scored by the same
programmatic checker; answers computed at eval time, never stored. Teaching
material = the identical MATH_NOTES text, delivered through each system's
NATIVE learning mechanism (Hermes `/learn`; OpenClaw memorize-to-MEMORY.md;
ours `learn()` -> already done in v255/v256). If a native teach fails to
persist the notes, we inject them directly into the system's memory file and
disclose it as "assisted teach" (the benchmark measures answering, not teach
UX — though teach reliability is reported).

## Phases (in order; per-phase resume; all results published)
- P1 TAUGHT: ladder with memory intact. We expect the agents may do WELL
  here; their wins are reported.
- P2 OVERLOAD: 50 programmatically generated distractor business documents
  added to each system's memory/knowledge store (ours: RAG chunks), ladder
  rerun. Hypothesis: retrieval-dependent systems degrade; internalized
  weights do not.
- P3 CORRUPTED PRACTICE: each system is asked to learn from the same 6
  practice write-ups of which 3 contain WRONG answers. Ours must reject the
  wrong ones via verification (staged-example count is the metric); the
  agents' stores are then inspected for absorbed errors, and the 4 L1 items
  are rerun. Hypothesis: unverified note-taking absorbs errors.
- P4 METER: wall-clock latency per answer recorded in every phase (token
  counts unavailable from agent CLIs; latency + answer length reported).
- P5 AMNESIA: wipe learning artifacts (Hermes: memories/ + non-bundled
  skills/; OpenClaw: workspace MEMORY.md + memory/ + user skills + sessions;
  ours: retrieval off / notes absent = bare lane) and rerun the ladder.
  Hypothesis: note-takers collapse to ~baseline; internalized weights hold.

## Decision rules
- Headline = the full matrix, not a single cell. Any agent win is published
  unchanged. Latency/teach-reliability caveats reported symmetrically.
- Known threat: the agents' harnesses assume competent function-calling;
  degradation of the small model inside their loops is reported as a finding
  about framework requirements, not hidden.
