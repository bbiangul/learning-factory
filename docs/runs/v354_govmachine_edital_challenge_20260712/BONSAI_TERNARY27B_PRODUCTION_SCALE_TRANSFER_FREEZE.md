# Bonsai Ternary-27B production-scale transfer campaign freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Falsified predecessor hypothesis

The first clean-transfer adapter learned a real but insufficient capability. It
improved clean base from 10/20 to 20/20 across unrelated held-outs, including a
0/4 to 4/4 advantage at approximately 8.5k prompt tokens. In the unchanged
development SIMPLE harness it nevertheless emitted nine accepted tool calls,
made a semantic duplicate search, and timed out on round 10 without a final.

This successor tests a narrower causal hypothesis: the missing transfer comes
from scale and decision structure, not the subject domain. It adds many offered
tools, larger nested outputs, longer positions, semantic duplicate boundaries,
and explicit retrieval opportunity cost while remaining unrelated to the
development document and application domain.

## Hard boundaries

- Start again from untouched `prism-ml/Ternary-Bonsai-27B-mlx-2bit` weights.
- Use a new empty database and adapter registry.
- No parent, resume, merge, replay, or tensor from either earlier Bonsai
  campaign.
- Import all 24 training trajectories through the visible UI's **Save for
  practice** action.
- Import promotion and long trajectories only through **Save as separate
  challenge**; they are locked and evaluation-only.
- Do not use the development PDF, its facts, tool outputs, captures, answer
  attempts, comparator output, source audit, or application KB as training.
- Do not access sealed S1 or H2. Retired PE07 and challenge 46 remain excluded.
- Do not rerun the development SIMPLE harness during curriculum iteration.
- MEDIUM and DEEP remain closed.

The three generated descriptor files have zero matches for the prohibited
identifiers and public-procurement vocabulary used by the leak audit. Training,
promotion, and long sets have disjoint workspaces, entities, source labels, and
tool names.

## Frozen artifacts

- config:
  `configs/govmachine_challenge_bonsai_ternary27b_production_scale_transfer.yaml`;
- config SHA-256:
  `2407590d9e96b1a4ae2c33036371051a4c217126c4e0a6fcaf87902c6c9bc5b4`;
- generator:
  `generate_bonsai_production_scale_transfer_campaign.py`;
- generator SHA-256:
  `69f2a20d4b2a11dd487f4b3fe85b845313b15039d21110e77598cce437a923de`;
- training descriptors:
  `bonsai_production_scale_training.json`;
- training SHA-256:
  `1274c0e755552aa421d9c4ad5095747661beb694a1d84f01cfe916f327a37dd3`;
- promotion descriptors:
  `bonsai_production_scale_promotion_gate.json`;
- promotion SHA-256:
  `df696dd9fadc07cd8d139be30b60531813f2bf8a70074b39e4735ea764468113`;
- long descriptors:
  `bonsai_production_scale_long_gate.json`;
- long SHA-256:
  `9cb0010033fe1dd934fa277e5d0238f887916f0cdef837ad0b319145bf0aa6fc`.

Canonical JSON SHA-256 values are respectively
`dd1cac7a9c50b7f13eefa4fad29cc895a5c23d35fc4027a92b0cdbbc8dc0ddfc`,
`a1d48c797d472d394593ecc74ee2f3795e09e0db7b12e0976def52661fc15b23`,
and `e307e07603b8061f416930907e3624f984428d2e0e818711b18e1a56820b76cc`.

## Frozen split

### Training: 24 checked sequences

- 12 final nested-JSON targets and 12 necessary next-tool targets;
- 24 unrelated scientific, industrial, environmental, and imaging workspaces;
- 18 offered tools per task: three evidence tools and 15 plausible non-retrieval
  distractors;
- final traces contain seven, eight, or nine prior evidence calls;
- explicit examples where a narrower search is semantically duplicate and the
  correct next action is to read the already-found record;
- 16 required top-level output keys with nested objects and arrays;
- Bonsai-template prompt lengths 1,566-8,468 tokens;
- target lengths 20-301 tokens.

Training uses one tail layer, rank 8, one epoch, 24 updates, completion-only
loss, and an 8,192-token training ceiling. Four longest rows require only
text-noise shortening to at most 8,170 tokens; no tool pair or supervised token
is dropped. The 18 GiB watchdog remains authoritative. If the longer training
footprint exceeds it, the job must fail rather than making the desktop
unusable.

### Promotion: eight evaluation-only sequences

- four finals and four necessary next-tool actions;
- eight unseen workspaces and entirely different tool namespaces;
- a renamed 16-key nested output schema;
- 18 offered tools per task;
- prompt lengths 1,576-3,139 tokens;
- target lengths 21-293 tokens.

The promotion set is imported before Practice to provide the product's clean
base/candidate decision. No promotion target may enter training.

### Long scale gate: two evaluation-only sequences

- two further unseen workspaces, schemas, values, and tool namespaces;
- complete evidence after seven or eight calls;
- 18 offered tools and large non-authoritative catalogs after sufficiency;
- prompt lengths 13,760 and 33,155 tokens;
- target lengths 285-286 tokens.

These two descriptors are frozen now but imported only after product promotion.
This avoids repeatedly paying their inference cost inside the train gate while
keeping them untouched and precommitted.

## Decision rule

A candidate may be considered for one more unchanged development SIMPLE run
only if all items pass:

1. visible UI Practice starts from clean base, trains only IDs 1-24, and deploys
   a candidate with no locked-task regression;
2. the promotion set is 8/8 exact in both whole-system and weights-only lanes,
   with a material advantage over clean base;
3. the earlier H1R2 set remains 8/8 when imported evaluation-only after
   promotion;
4. the two long scale finals are 2/2 exact, emit no additional tool call, and
   beat clean base on the same frozen inputs;
5. a fresh process explicitly loading the candidate reproduces promotion,
   H1R2, and long outcomes;
6. each long final completes in at most six minutes and their combined
   evaluator time is at most eight minutes on this machine;
7. ordinary 12-question retention does not regress;
8. the material trainer JSONL and database have zero prohibited-content hits,
   exact clean lineage, valid foreign keys, and SQLite integrity `ok`;
9. peak training remains below 18 GiB with zero swaps, and normal production on
   port 8742 remains healthy.

Any failure blocks the exact rerun. Gate answers and failures remain
evaluation-only. A qualified successor still earns only one unchanged SIMPLE
diagnostic; it does not authorize MEDIUM, DEEP, a harness change, or a frontier
gold call.
