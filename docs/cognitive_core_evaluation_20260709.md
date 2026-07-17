# Cognitive Core Evaluation — 2026-07-09

## Bottom line

The repository now supports a narrower but real claim:

> A fresh, fictional rule family that was absent from the base model and from
> production source code was acquired by the real local 4B model. With retrieval
> disabled and no rule text in the prompt, a LoRA moved a mechanically scored,
> disjoint held-out set from 21/48 to 46/48. A domain-neutral controller guard is
> needed to stop that adapter from applying the rule outside its learned scope.

This is evidence for an actual learning mechanism. It is not yet evidence that
the core can learn arbitrary domains, improve indefinitely, or beat frontier
models across real user work.

## What counted as learning

The audit rejected retrieval, exact replay, and benchmark-shaped success as
sufficient evidence. A positive weights result required:

- the held-out set and its labels frozen before model construction;
- mechanically generated labels, not author or LLM preference grading;
- disjoint train/held-out tuples and separate prompt templates;
- a weak, measured no-rule baseline;
- adapter-on evaluation with retrieval off and no rule text in the prompt;
- both output classes balanced globally and within each prompt family;
- raw prompts, completions, seeds, hashes, and failures persisted;
- negative scope, source-update, and general-retention controls.

## Results

| Run | Question | Result | Decision |
|---|---|---:|---|
| v312 attempt 1 | Is the protocol clean? | label order was class-blocked | stopped before training; inadmissible |
| v312 valid | Did weights acquire unseen Neral-v1 rule application? | 0.438 → **0.958** (46/48), retrieval off | positive |
| v312 scope | Does the adapter refuse undefined Tovan? | **0/16** UNKNOWN | fail |
| v312 update | Can an explicit v2 source override v1? | 12/16 (0.750) | pass at boundary |
| v312 retention | Coarse general controls | 6/6 → 5/6 | within registered tolerance |
| v313 adaptive | Can contrastive abstention be baked into the same LoRA? | positive 18/32 → 16/32; Zorren 16/16 UNKNOWN | gate rejected; abstention destroyed execution |
| v314 system | Keep v312 executor; put scope in controller | v1 46/48, undefined 16/16, v2 12/16, general 5/6 | composite pass |
| v315 hardcoding | Do named domains or eval tokens receive production privileges? | 6/6 checks | pass, with finite-audit caveat |

The two v312 rule failures were arithmetic/primality errors, not rule-recall
errors: the model stated the correct formula and policy but miscomputed
`27 + 2*9` and `27 + 2*16`. This supports the system's routing thesis: store a
low-entropy policy in weights, but execute brittle arithmetic through a verified
tool rather than trusting mental calculation.

## UI findings and fixes

The product was exercised in the in-app browser from a clean workspace as a
user would. The audit found and fixed:

1. six prewritten specialist profiles were active before teaching; production
   now starts domain-neutral and uses only persisted, induced playbooks;
2. tool plans depended on magic domain IDs; capabilities are now induced from
   supplied material and task surfaces;
3. browser-local workspaces survived a database reset; `GET /packs` now makes
   the server database authoritative;
4. questions in a novel domain received a misleading fact-learning chip; the
   short explicit-question rule was corrected;
5. corrections created memory and a regression check but no trainable example;
   owner corrections now stage approved weight-training examples;
6. the Train copy implied every document becomes weights; it now distinguishes
   source memory from eligible verified examples;
7. an unknown-policy refusal still offered to learn the sentence saying the
   definition was missing; scope refusals now show no misleading learn action.

The final UI smoke showed the controller answering an undefined Zorren request
with `VERDICT: UNKNOWN`, no learn chip, and no manual learn button. The correction
flow staged training, attempted a gate, rolled back a non-improving stub adapter,
and passed its saved regression check 1/1.

## Anti-hardcoding evidence

The v315 audit verifies:

- the default playbook set is empty;
- Engine inference uses only persisted user-induced playbooks;
- Engine contains no equality/dictionary switch on the repository's known
  domain IDs;
- v312/v313 names and evaluation tokens do not occur in production Python;
- repository domain names receive no cold-start privilege;
- two arbitrarily renamed, unseen domains induce equivalent slots and SQL tool
  capabilities from equivalent examples.

This falsifies concrete hardcoding explanations. No finite static or black-box
audit can prove that every possible form of overfit is absent.

## Current claim boundary

Supported:

- a real 4B weights update acquired one fresh, mechanically defined rule family;
- success transferred to disjoint tuples and prompt templates without retrieval;
- the controller can bound that capability to learned/inline-defined policy
  names without putting domain answers in code;
- failed adapters and failed scientific repairs are rejected and preserved;
- the UI can teach, correct, stage, gate, roll back, and expose provenance.

Not yet supported:

- “works in whatever domain” or universal domain acquisition;
- reliable multi-domain continual learning without interference;
- compounding improvement over months of organic human use;
- broad coding capability gain from small day-to-day correction volumes;
- superiority to frontier models under an independent real-user protocol;
- external validity, blind domain-expert review, or official GDPval comparability.

## Required next proof

The next run should be preregistered before seeing any outputs and use at least
three independently authored virgin domains:

1. a low-entropy private policy/rule domain;
2. a high-entropy coding or engineering task family with execution tests;
3. a professional artifact domain with human/domain-expert blind scoring.

Each domain should use hidden train/holdout generators or externally supplied
materials, three training seeds, paraphrase and counterfactual holdouts,
cross-domain negative controls, delayed retention checks, and a same-material,
same-time-budget frontier baseline. A credible “domain-general” milestone should
require at minimum:

- ≥0.25 absolute held-out gain in at least three independent domains;
- ≥0.90 unknown-scope refusal with ≤0.05 false-refusal on known work;
- ≤0.05 absolute regression on prior-domain and general controls;
- the productive layer identified by ablation (weights, retrieval, tool, skill,
  or loop), without calling retrieval alone “learning”;
- blind human/expert confirmation for open-ended artifacts.

## Reproduction

```bash
.venv/bin/python -m pytest
.venv/bin/python scripts/cognitive_core_unseen_domain_audit.py --phase corpus
caffeinate -is .venv/bin/python scripts/cognitive_core_unseen_domain_audit.py
.venv/bin/python scripts/cognitive_core_scope_repair_audit.py --phase corpus
caffeinate -is .venv/bin/python scripts/cognitive_core_scope_repair_audit.py
.venv/bin/python scripts/cognitive_core_system_scope_audit.py
.venv/bin/python scripts/cognitive_core_hardcoding_audit.py
```

Primary artifacts:

- `docs/runs/v312_cognitive_core_unseen_domain_20260709/`
- `docs/runs/v313_cognitive_core_scope_repair_20260709/`
- `docs/runs/v314_cognitive_core_system_scope_20260709/`
- `docs/runs/v315_cognitive_core_hardcoding_audit_20260709/`
