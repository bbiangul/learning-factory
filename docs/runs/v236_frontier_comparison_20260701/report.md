# Frontier Comparison Result (pre-registered v236)

Judge: `google/gemini-2.5-pro` | n=24 held-out cases, 6 domains

| comparison | L3 (factory) wins | frontier wins | tie |
|---|---|---|---|
| L3_vs_L1 | 3 | 6 | 15 |
| L3_vs_L2 | 0 | 24 | 0 |

| lane | validator full mean | content-only mean | strict pass |
|---|---|---|---|
| L1 | 0.404 | 0.424 | 0/24 |
| L2 | 0.781 | 0.819 | 0/24 |
| L3 | 1.0 | 1.0 | 24/24 |

## Reading (full pre-registered run, supersedes report_pilot.md)

Both pre-registered hypotheses hold on the deterministic reading, now at
n=24 across all 6 domains with zero exclusions:

- H1: the factory-selected weak local system beats frontier prompt-only on
  every case's validator contract (1.00 vs 0.404).
- H2: it also beats the frontier model given the exact same sources on the
  contract that matters most — strict pass: 24/24 vs 0/24. Opus-with-sources
  writes substantively better prose (judge prefers it 24/24) and reaches
  0.78-0.82 on validators, but never once satisfies the domain's full
  acceptance checks (exact rows, executable SQL, required structures,
  forbidden-term discipline, artifact contracts).

The split finding is therefore robust: verifiable domain correctness belongs
to the learned system; fluent prose belongs to the frontier. Per-domain
pairwise vs prompt-only Opus adds nuance: the factory wins or ties every
extraction/decision domain, while the judge prefers Opus prose on the two
style-centric domains (founder comms, finance recon) even without sources —
consistent with a general-purpose judge weighing fluency over contract
fidelity. Which axis matters for paid deliverable work is precisely the
question the open blind human/domain-expert review is designed to answer.

Caveats: single judge family (gemini-2.5-pro, dual-order controlled);
factory artifacts were produced with file tooling the frontier lanes lack
(the content-only reading controls for this: L2 0.819 vs L3 1.0); L2 context
included full pack sources, not a tuned RAG pipeline.
