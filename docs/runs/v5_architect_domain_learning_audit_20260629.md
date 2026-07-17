# V5 Architect Domain Learning Audit

Date: 2026-06-29

Domain pack:

`docs/domain_packs/architect_studio_v1`

Run:

`docs/runs/domain_architect_studio_v1_gemma4_v1_smoke1`

Manifest:

`docs/runs/domain_architect_studio_v1_manifest_20260629.json`

Gate:

`docs/runs/domain_architect_studio_v1_gemma4_v1_smoke1/domain_gate.md`

Model:

`google/gemma-4-E4B-it`

## User Story Tested

An architect uploads:

- a studio handbook,
- constraint cards,
- six approved example deliverables.

The factory then evaluates four frozen held-out tasks:

- Rowhouse Arts Annex concept memo
- Riverside Micro-Clinic feasibility memo plus area schedule
- Warehouse Coworking Conversion constraint matrix
- Youth Library Wing client presentation

The user does not need to know about LoRA, RAG, validators, or artifact pipelines. The system is responsible for choosing and measuring the learning layers.

## Result Summary

| lane | mean static domain score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.367 | - | - |
| `source_grounded` | 0.624 | +0.257 | 3 |
| `skill_only` | 0.550 | +0.183 | 4 |
| `tools_only` | 0.382 | +0.015 | 1 |
| `adapter_only` | 0.374 | +0.007 | 0 |
| `adapter_tools` | 0.404 | +0.037 | 0 |
| `full` | 0.739 | +0.372 | 4 |
| `full_with_adapter` | 0.764 | +0.397 | 4 |

## Gate Result

- Full vs base mean delta: +0.372
- Full wins/losses: 4/0
- Adapter+tools vs tools mean delta: +0.022
- Full+adapter vs full mean delta: +0.025
- Artifact failure tasks: 0
- Strict domain failure tasks: 4
- Meta failure tasks: 1
- System score gate passed: true
- System learning gate passed: false
- Weights gate passed: false
- Production quality gate passed: false

## What This Proves

Proved:

- The user-domain benchmark loop works end to end.
- A small local model can be evaluated before and after domain learning layers.
- Uploaded source documents helped: `source_grounded` improved +0.257 over base.
- Distilled studio skill/memory helped: `skill_only` improved +0.183 over base.
- The full factory helped strongly: `full` improved +0.372 and won 4/4 held-out tasks.
- Real artifacts were produced for all requested full-lane deliverables.
- The system can expose the improvement in user terms without requiring the user to understand the layers.

Not proved:

- The outputs are production-ready for a real architect.
- LoRA/weights are a meaningful contributor in this first architect run.
- The full+adapter lane is enough better than full to promote the adapter.
- The static validator is sufficient for architectural quality.

## Interpretation

This is the first strong evidence for the global learning-system story:

> The factory can take a user-specific domain pack and improve a small model on held-out work in that domain.

The improvement came mostly from source grounding plus distilled skill plus artifact tools, not from weights. That is acceptable for the mission because the user does not care which layer learned. The system should learn through any safe layer available.

However, the current run is not yet a production-quality proof. The strict validator failed every full lane because it requires a high threshold and exact deliverable compliance. One full output also retained meta-language. Those are repair/cleanup problems, not evidence against the learning signal.

## Why This Is Special

- It shifts the proof from GDPval occupation slices to a concrete user-domain journey.
- It shows how a nontechnical user's examples and standards become a measurable benchmark.
- It separates system learning from weights learning.
- It gives us a reusable template for other domains: legal, finance, operations, engineering, research, and design.

## Why It Is Not Enough

- The architect pack is artificial.
- The benchmark has only four held-out tasks.
- Static scoring can reward keyword compliance.
- A real architect should review output quality.
- The LoRA adapter did not pass the weights contribution gate.

## Next Steps

1. Add a domain-specific repair pass:
   - remove meta-language,
   - enforce exact headings,
   - enforce required tables,
   - fill missed numeric constraints.

2. Rerun the four held-out tasks after repair.

3. Add human/LLM judge review for architectural quality, not only static compliance.

4. Replace or complement artificial constraints with anonymized real architect samples.

5. Repeat the same V5 pattern in two more domains:
   - document-heavy professional domain,
   - technical/validator-heavy domain.
