# V6 Cross-Domain Learning Audit

Date: 2026-06-29

Model:

`google/gemma-4-E4B-it`

Domains:

- `architect_studio_v1`
- `field_ops_v1`

Runs:

- `docs/runs/domain_architect_studio_v1_gemma4_v2_repair`
- `docs/runs/domain_field_ops_v1_gemma4_v1`

## Purpose

V6 tests whether the learning factory pattern survives outside one domain. The goal is not to prove production quality yet. The goal is to prove that a nontechnical user can provide domain material, and the factory can make a small local model materially better on frozen held-out tasks in more than one domain.

The two domains are intentionally different:

- architecture: design/program/client deliverables,
- field operations: staffing math, queue triage, throughput, escalation.

Both domains use the same factory layers:

- base,
- source grounding,
- skill prompt,
- artifact tools,
- LoRA adapter lanes,
- validator repair,
- validated candidate selection.

## Evaluator Fixes During V6

Manual review found two measurement issues:

- false positive risk: polished text could hallucinate numeric facts,
- false negative risk: bold Markdown headings like `**Objective:**` were not recognized as section headings.

Fixes added:

- boundary-aware phrase matching so `80 covers` no longer matches inside `180 covers`,
- comma-insensitive numeric matching so `3,400` and `3400` can match,
- bold Markdown heading recognition,
- field-ops contradiction checks for wrong rates and totals,
- selected-lane recomputation after revalidation so stale choices cannot survive changed validator scores.

Focused domain/gate tests:

`11 passed`

## Cross-Domain Result

| domain | cases | base mean | source mean | full selected mean | full selected delta | full+adapter selected mean | system gate | weights gate | production gate |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| `architect_studio_v1` | 4 | 0.406 | 0.649 | 0.786 | +0.380 | 0.773 | passed | failed | failed |
| `field_ops_v1` | 4 | 0.280 | 0.641 | 0.725 | +0.446 | 0.802 | passed | failed | failed |
| combined | 8 | 0.343 | 0.645 | 0.756 | +0.413 | 0.788 | passed | failed | failed |

## Gate Details

Architecture:

- Full selected vs base mean delta: +0.380
- Full wins/losses: 4/0
- Adapter+tools vs tools mean delta: -0.067
- Full+adapter selected vs full selected mean delta: -0.013
- Artifact failure tasks: 0
- Meta failure tasks: 0
- Strict domain failure tasks: 4

Field operations:

- Full selected vs base mean delta: +0.446
- Full wins/losses: 4/0
- Adapter+tools vs tools mean delta: +0.000
- Full+adapter selected vs full selected mean delta: +0.077
- Artifact failure tasks: 0
- Meta failure tasks: 0
- Strict domain failure tasks: 4

## What This Proves

Proved:

- The learning factory now has a two-domain system-learning proof.
- The frozen base model is weaker than the selected full factory on 8/8 held-out user-domain cases.
- Source grounding is a strong repeatable contributor in both domains.
- Repair and candidate selection are real capabilities, not just documentation.
- The system can get more credible after evaluator hardening; both domains still pass the system-learning gate after stricter checks.
- Real artifacts were produced with zero artifact failure tasks.

Not proved:

- Production-ready quality in either domain.
- Reliable LoRA promotion.
- Generality across many real user domains.
- Independence from static validators or synthetic domain packs.

## Layer Interpretation

The user-visible improvement came mostly from:

1. uploaded/source material,
2. domain skill shaping,
3. artifact tools,
4. validator-triggered repair,
5. validated candidate selection.

Weights behaved differently by domain:

- Architecture: full+adapter selected was slightly worse than full selected.
- Field operations: full+adapter selected was better than full selected.
- Both domains failed the strict weights promotion gate because `adapter_tools` did not consistently beat `tools_only`.

This means the product should keep LoRA as an experimental per-domain layer. It should not tell users that the model weights reliably improved until the weights gate passes across more domains and seeds.

## Why This Is Special

This is a meaningful unblock for the mission:

> We no longer have only a GDPval/system-artifact proof or a single architect demo. We have a reusable user-domain proof loop that works in two different domains with held-out tasks, real artifacts, validator repair, and layer attribution.

The novel direction is not "fine-tune a small model." The more interesting claim is:

> A small local model can be wrapped in a self-learning factory that chooses among context, skills, tools, repair, selection, memory, and weights, and proves which layers actually improved held-out user work.

## Why This Is Still Not Enough

- Both domain packs are synthetic.
- Each domain has only four held-out cases.
- Static validators can still miss semantic or professional quality issues.
- Production quality failed in both domains because strict validators require no missing checklist items.
- We need independent judges and at least one real anonymized user-domain pack.

## Next Proof Step

V7 should add a third domain with executable validation, not only static text checks.

Candidate:

- data analyst / analytics engineering domain,
- user uploads metric definitions and SQL style rules,
- held-out tasks require SQL or CSV outputs,
- validators execute syntax checks and compare expected columns/metrics,
- lanes remain the same: base, source, skill, tools, adapter, repair, selection.

Promotion target:

- 3 domains,
- 12+ held-out tasks,
- zero artifact failures,
- zero meta failures,
- system selected full beats base by at least +0.20 in every domain,
- independent judge or executable validator agrees with static score,
- weights remain separately gated.
