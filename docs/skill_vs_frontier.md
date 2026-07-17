# What a skill `.md` adds to a base 12B — and the gap to frontier (cloud experiment)

**Setup.** 6 GDPval tasks (3 Lawyers, 3 Nurse Practitioner; no input files, rubric present).
All on OpenRouter. Conditions: `base_12b` (google/gemma-3-12b-it, plain) · `skill_12b` (same +
the domain skill `.md` in `docs/skills/`) · `frontier` (anthropic/claude-opus-4.1, plain).
Neutral judge: google/gemini-2.5-pro (neither contestant).

## Two yardsticks — one is broken
**Absolute GDPval rubric scoring FLOORED everyone** (base 0.055 · skill 0.054 · **frontier 0.055**).
The rubrics demand reproduction of the exact *gold PDF deliverable* — file format, page limits,
machine-readable PDF, gold-specific names the model can't guess. When **frontier itself scores 0.05**,
the metric is measuring artifact mechanics, not content quality. Discarded as a discriminator.

**Pairwise win-rate (position-bias controlled, both orders, neutral judge) — the real signal:**

| comparison | result |
|---|---|
| **skill_12b vs base_12b** (what the `.md` adds) | skill wins **2/6**, base wins 1/6, **tie 3/6** → small, inconsistent, ~null at n=6 |
| **frontier vs skill_12b** (the residual gap) | frontier wins **6/6 (100%)**, both orders → decisive |

## Reading
- **A skill `.md` adds a modest, inconsistent bump here — not a transformation.** Net +1 task over 6,
  mostly ties. Why so small: `gemma-3-12b-it` is *already instruction-tuned* and produces well-structured
  memos unaided, so the skill's main lever (structure/format) is largely redundant on this base. The
  skill lane pays off most where the base does NOT already structure well, or on coverage/guardrail
  criteria — not on a strong instruct model's format.
- **Skills alone do NOT close the frontier gap. Frontier wins every task, both orders (6/6).** At n=6 a
  clean sweep is already meaningful (one-sided p≈0.016 vs a 50/50 null). The residual is **knowledge +
  reasoning + instruction-following fidelity** — none of which a markdown prompt supplies.

## Answer to "can we match frontier with skill prompts only?"
**No — not with skills alone, at 12B.** A skill `.md` governs *way-of-working* (how the deliverable is
shaped); it cannot supply (a) facts the base lacks → **RAG's job**, (b) raw reasoning depth → **bounded
by model size**, or (c) the artifact-production layer GDPval's gold rubrics reward → **a tooling layer,
not a prompt**. This is the routing thesis, measured: skill→markdown handles form; facts→RAG; tacit
way-of-working→weights; and a real capability/knowledge floor remains that scaffolding can't lift.

**Caveats:** n=6, single judged pass per order, one base model, one frontier model. Illustrative, not a
powered study. The 6/6 frontier sweep is robust; the skill effect is too small to call at this n.
Outputs + verdicts saved: `/tmp/skill_vs_frontier.json`, `/tmp/skill_vs_frontier_pairwise.json`.
