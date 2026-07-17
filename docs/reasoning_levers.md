# H2 (inference-time compute) + H3 (agentic decomposition) — do the no-training levers close the gap?

**Built on the system** (not a bespoke loop): `gateway.OpenRouterLLM` (cloud 12B behind the LLM
protocol) · `learning.reasoning.best_of_n`/`agentic_solve` · `learning.web` (RAG/web lane) ·
`docs/skills/*.md` (skill lane) · exposed as `Engine.solve(strategy=...)`. Unit-tested
(`tests/test_reasoning.py`). Same 6 GDPval tasks; neutral judge gemini-2.5-pro; pairwise,
position-bias controlled; **the 12B is its own selector/critic** (no frontier in the loop).

## Conditions
`skill_12b` (skill, no retrieval) · `rag_skill` (skill + RAG/web, single-shot) ·
`h2_bon` (best-of-5, 12B self-selects) · `h3_agentic` (decompose→ground→draft→self-critique→revise)
· `frontier` (claude-opus-4.1, ceiling).

## Result (win-rate, n=6, position-bias controlled)
| comparison | outcome | reading |
|---|---|---|
| `rag_skill` vs `skill_12b` | 2 · 2 · tie 2 | **RAG lift ≈ null** on these tasks |
| `h2_bon` vs `rag_skill` | 2 · **3** · tie 1 | **best-of-N didn't help** (slightly worse) |
| `h3_agentic` vs `rag_skill` | 2 · 2 · tie 2 | **agentic ≈ null** |
| `h2_bon` vs `frontier` | **0 · 6** | did NOT dent the ceiling |
| `h3_agentic` vs `frontier` | **0 · 6** | did NOT dent the ceiling |
| `h3_agentic` vs `h2_bon` | 3 · 2 · tie 1 | noise at n=6 |

The whole 12B family (`skill`, `rag_skill`, `h2`, `h3`) sits at one level, **all losing 6/6 to
frontier**. Cheap inference levers move *within-family noise*; the frontier gap is invariant.

## Why the no-training levers failed — and what it means
**Best-of-N and agentic both rely on the 12B as its own verifier/critic/selector.** But item-2's
thesis is that the 12B's *judgement* is the bottleneck — so self-verification inherits the same
ceiling. **You can't verify your way past your own capability if you're your own verifier.** This is
the cleanest confirmation of item-2 we have: scaling *inference* with a fixed, self-judging model
does not raise the quality ceiling.

RAG being ≈null here is consistent with the routing thesis: these tasks (memos, care plans) are
**reasoning/drafting**, not fact-lookup — their gap lives in the weights/reasoning lane, not
retrieval. (RAG still helps fact-gap tasks; it just isn't the lever for *these*.)

## Implication for the North Star
The gap is reasoning depth, and the levers bounded by the 12B's own judgement can't touch it. To
narrow it we need a **stronger signal in the loop**, one of:
1. **Reasoning-trace distillation into the weights** (frontier teacher → 12B student) — the training
   lever item-2 pointed to; raises the 12B's *own* ceiling. Untested.
2. **A stronger verifier at inference** (frontier-judged best-of-N / cloud-assist) — drops the
   "12B-only" constraint; a legitimate *product* option, not a capability gain in the local model.

## Caveats
n=6, one judge, best-of-5, a basic Reflexion pipeline — tuning could shift a cell, but the direction
(0/6 vs frontier for both levers; ≈null vs baseline) is consistent and unlikely to flip at this scale.
Two judge bugs were found and fixed en route: an 8-token budget returned empty content from the
*thinking* judge, and a "reason-then-verdict" prompt made it burn the budget on hidden reasoning; a
terse "one token only" prompt fixes both (`scripts/reasoning_rejudge.py`). Outputs:
`/tmp/reasoning_levers.json`; verdicts: `/tmp/reasoning_levers_rejudged.json`.
