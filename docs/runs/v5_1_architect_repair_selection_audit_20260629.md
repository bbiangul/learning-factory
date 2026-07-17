# V5.1 Architect Repair and Selection Audit

Date: 2026-06-29

Domain pack:

`docs/domain_packs/architect_studio_v1`

Run:

`docs/runs/domain_architect_studio_v1_gemma4_v2_repair`

Gate:

`docs/runs/domain_architect_studio_v1_gemma4_v2_repair/domain_gate.md`

Model:

`google/gemma-4-E4B-it`

## Purpose

V5 proved that a nontechnical architect domain pack can improve held-out outputs, but it failed the system-learning gate because one output contained meta/copy language. V5.1 adds two factory behaviors:

- validator-triggered repair for full lanes,
- validated candidate selection so repair is accepted only when it beats the original candidate.

This is closer to the user product: the architect does not choose between LoRA, RAG, repair, and tools. The factory generates candidates, checks them, and keeps the strongest safe candidate.

## Evaluator Hardening

Manual review found a false-positive risk: the rowhouse output looked polished but hallucinated source facts by describing a `28 ft` by `97 ft` parcel instead of the source-backed `24 ft` by `92 ft` parcel.

The architect validator was tightened before this audit:

- rowhouse `must_include` now includes `24 ft` and `92 ft`,
- `expected_facts` checks accepted source-backed facts,
- `expected_facts` also rejects conflicting dimensions such as `28 ft wide` and `97 ft deep`,
- existing records were revalidated against the stricter validator.

Focused test result after this change:

`11 passed in the focused domain/gate subset after selector and validator fixes`

## Result Summary

| lane | mean static domain score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.406 | - | - |
| `source_grounded` | 0.649 | +0.243 | 4 |
| `skill_only` | 0.521 | +0.115 | 4 |
| `tools_only` | 0.426 | +0.020 | 2 |
| `adapter_only` | 0.418 | +0.012 | 1 |
| `adapter_tools` | 0.359 | -0.047 | 0 |
| `full` | 0.729 | +0.323 | 4 |
| `full_repaired` | 0.677 | +0.271 | 3 |
| `full_selected` | 0.786 | +0.380 | 4 |
| `full_with_adapter` | 0.719 | +0.313 | 4 |
| `full_with_adapter_repaired` | 0.773 | +0.367 | 4 |
| `full_with_adapter_selected` | 0.773 | +0.367 | 4 |

## Gate Result

- Full selected vs base mean delta: +0.380
- Full selected wins/losses: 4/0
- Adapter+tools vs tools mean delta: -0.067
- Full+adapter selected vs full selected mean delta: -0.013
- Artifact failure tasks: 0
- Strict domain failure tasks: 4
- Meta failure tasks: 0
- System score gate passed: true
- System learning gate passed: true
- Weights gate passed: false
- Production quality gate passed: false

## What Was Selected

| task | selected full candidate | selected full+adapter candidate | reading |
|---|---|---|---|
| Rowhouse Arts Annex | `full` | `full_with_adapter` | repair regressed badly; selector correctly kept original |
| Riverside Micro-Clinic | `full_repaired` | `full_with_adapter_repaired` | repair improved exact compliance |
| Warehouse Coworking Conversion | `full` | `full_with_adapter_repaired` | repair helped adapter lane but not the non-adapter full lane |
| Youth Library Wing | `full_repaired` | `full_with_adapter_repaired` | repair improved compliance but still missed strict details |

## What This Proves

Proved:

- The learning factory can improve a small local model on a user-specific held-out domain after evaluator hardening.
- Source grounding, distilled skill, tools, repair, and selection together produce a much stronger user-visible answer than the frozen base model.
- The repair layer is not blindly trusted; when repair damages the rowhouse output, the selector keeps the original.
- The system can remove meta-language failures: V5 had one meta failure, V5.1 has zero.
- Artifacts are still produced successfully: zero artifact failure tasks.

Not proved:

- Production-ready architect quality.
- That LoRA/weights are useful in this architect domain.
- That the static validator is sufficient for design judgment.
- That this generalizes beyond one artificial domain pack.

## Manual Review Notes

The stricter audit found both good and bad news:

- Rowhouse remains weak: it misses exact site facts, target area, required next-decision sections, and material/phasing language.
- Micro-clinic is the strongest case, but still misses exact `4,200` and area-table details.
- Warehouse is directionally good but misses explicit feasibility/risk/decision sections and structural-survey language.
- Youth library is close but misses exact program numbers and required risk wording.

The validator is directionally useful, but still limited. It catches missing headings, missing exact facts, conflicting rowhouse dimensions, artifact presence, and meta language. It does not yet judge architectural quality, spatial coherence, real code compliance, or whether the area math is internally consistent.

## Interpretation

This is not "more of the same." It adds an important factory behavior:

> validator-backed candidate selection.

That is a user-visible learning-system capability, not just another prompt. The system now learns that a repair pass can help some tasks and hurt others, and it routes per task instead of promoting a lane globally.

The result is unblocking for the mission because the factory now has a safer operating pattern:

1. generate with domain context,
2. repair against validator feedback,
3. compare original vs repaired candidate,
4. keep the stronger candidate,
5. keep weights behind a separate promotion gate.

The result is not yet novel enough as a paper claim by itself. The novelty becomes stronger when repeated across multiple domains with independent judges and held-out tasks that were not hand-tuned after failures.

## Next Steps

1. Add independent architecture-quality judging:
   - source fidelity,
   - program/math consistency,
   - spatial logic,
   - client usability,
   - professional tone.

2. Add stronger deterministic validators:
   - exact area schedule extraction,
   - heading normalization,
   - contradiction checks for source-backed numeric facts,
   - risk/decision coverage checks.

3. Repeat the same user-domain proof in two more domains:
   - a document-heavy business/operator domain,
   - a technical domain with executable validators.

4. Treat LoRA as experimental:
   - no architect-domain weights promotion,
   - next LoRA attempt should use more training examples and compare selected full vs selected full+adapter across multiple seeds.

5. Move from artificial domain packs to anonymized real user material before making a strong external claim.
