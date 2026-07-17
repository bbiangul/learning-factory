# v259: Learning-Quality Benchmark — Ours vs Hermes Agent vs OpenClaw

Pre-registered (v259 prereg). Same invented-math ladder (v255), same taught
notes via native mechanisms, agents on google/gemma-4-26b-a4b-it via
OpenRouter (26B-total/4B-active MoE — STRONGER than our local gemma-4-E4B;
disclosed), ours = the v256 internalized adapter, bare prompt, no retrieval.

| phase | Hermes Agent | OpenClaw | Ours (internalized) |
|---|---|---|---|
| Teach reliability (native) | FAILED (/learn produced no skill; assisted) | worked (MEMORY.md) | n/a (v255 learn()) |
| P1 Taught, notes intact | 1.000 | 1.000 | 1.000 |
| P2 Overload (50 distractor docs) | 1.000 | 1.000 | 1.000 (no retrieval by construction) |
| P3 Corrupted practice | 0 wrong stored verbatim, but L1 CRASHED 1.0 -> 0.25 after exposure | absorbed 3/3 falsehoods into permanent MEMORY.md (L1 still 1.0 today) | verifier rejected exactly the 3 wrong, staged the 3 right |
| P5 Amnesia (hardened wipe) | 0.733* -> TRUE ~0.0 (empty-cwd probe: 0/0/timeout/timeout) | 0.067 | 1.000 |
| Median latency per answer | 18-22s | 14-33s | 6.9s |

*The 0.733 was filesystem rediscovery: with tools and our repo as cwd, the
"wiped" agent re-found the notes on disk (from an empty directory it scores
0 and spends minutes searching). Two findings in one: (a) tool-agents'
"memory wipes" are ill-defined while artifacts remain reachable — hidden
state also lingered in session request-dumps; (b) resourceful lookup is not
learning, and the ladder + amnesia + empty-cwd protocol separates them
cleanly.

## Honest reading

- With notes present, mature note-taking agents on a stronger brain ace the
  taught rules and shrug off distractor overload. Credit reported.
- The differences are exactly where verification and internalization live:
  OpenClaw permanently memorized injected falsehoods (a landmine for any
  future weaker reasoning step); Hermes's accuracy was poisoned by mere
  exposure to corrupted practice; our gate filtered 3/3 wrong examples.
- Only internalized weights survive amnesia (1.000 vs ~0.0/0.067), answer
  2-4x faster, and cost zero context/retrieval per answer.
- Symmetric caveats: agents ran a stronger model (26B MoE); n=15 items;
  hermes native /learn failure may be model- or version-specific; our lanes
  ran locally (latency not apples-to-apples with API round-trips — but the
  agents' latency is dominated by their multi-step tool loops, ours by
  single-pass generation).

Artifacts: report.json (all phases incl. hardened rerun + probe), state.json,
console log, prereg doc.
