# Real User Domain Pack Template

Purpose:

Create a pack that can prove the learning factory on real or anonymized user
material, not another synthetic demo.

Copy this folder, rename it to a domain id such as
`real_architect_studio_2026q3`, then replace every placeholder with material
from the user domain.

## Required Files

- `user_domain_manifest.json`: attestation that the material is real,
  anonymized or authorized, and split correctly.
- `source/`: user-provided standards, examples, policies, manuals, briefs, or
  other domain references. Current runner support is strongest for `.md` and
  `.pdf`.
- `training_examples.jsonl`: examples the factory may learn from.
- `heldout_tasks.json`: frozen evaluation tasks the factory must not train on.

## Minimum For Goal-Proof Intake

- At least 2 supported source files.
- At least 8 training examples.
- At least 16 held-out tasks.
- Held-out tasks must be GDP-style work samples: action-oriented prompts,
  supported requested artifacts (`docx`, `html`, `md`, `pdf`, `pptx`, `xlsx`),
  and at least 2 rubric items.
- No exact training/held-out prompt overlap.
- No obvious raw PII patterns.
- Explicit consent for evaluation use.
- An anonymization or authorization statement.

## Audit Command

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_real_user_pack_audit.py \
  --pack-dir docs/domain_packs/<your_real_pack> \
  --out docs/runs/<your_real_pack>_real_user_pack_intake_audit.json
```

Passing this intake audit is not the final proof. It only means the pack can
enter the same proof matrix, provenance, layer-isolation, claim-boundary, and
goal-status gates.
