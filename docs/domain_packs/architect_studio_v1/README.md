# Architect Studio V1 Domain Pack

Purpose:

Prove the user-level learning-factory story:

> A nontechnical architect uploads examples, standards, and corrections. A small model learns the studio's way of working and improves on new, held-out architecture deliverables.

This pack is deliberately self-contained. It uses artificial project constraints and a studio handbook, not live building-code claims. That keeps the proof focused on domain learning, source grounding, artifact production, validation, and promotion gates.

## Files

- `source/studio_handbook.md`: the studio's writing style, design heuristics, and deliverable standards.
- `source/constraint_cards.md`: artificial constraints used by training and held-out tasks.
- `training_examples.jsonl`: user-approved examples the factory may learn from.
- `heldout_tasks.json`: frozen evaluation tasks the factory must not train on.

## Proof Question

Can the factory make `google/gemma-4-E4B-it` better at this architect's domain on held-out tasks through:

- source grounding,
- distilled skill/memory,
- artifact tools,
- LoRA adapters,
- validators and gates?

## Promotion Rule

Do not promote a learned layer globally. Promote only if it improves the same user surface:

- source-grounded output beats base,
- tool-enabled output beats source-free tools,
- adapter+tools beats tools-only,
- full+adapter beats full,
- validators pass,
- no large held-out regressions.
