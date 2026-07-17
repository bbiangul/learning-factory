# GDPval Weights V3 Tool-LoRA Audit

Date: 2026-06-29

Run:

`docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights`

Manifest:

`docs/runs/gdpval_weights_manifest_20260629_v3_multiocc3_tool_weights.json`

Judge:

`unsloth/gemma-3-12b-it`

## What Changed

This run added the missing controls needed to answer whether learned weights need tools:

| lane | meaning |
|---|---|
| `base` | frozen Gemma 4 E4B-it, no factory help |
| `tools_only` | base output passed through artifact/file tools |
| `skill_only` | prompt skill only, no tools, no adapter |
| `adapter_only` | LoRA adapter only, no tools |
| `adapter_tools` | LoRA adapter plus artifact/file tools, no skill/retrieval |
| `full` | skill plus tools, no adapter |
| `full_with_adapter` | skill plus tools plus LoRA adapter |

The harness was also fixed so each occupation starts adapter training from a clean base. This avoids contaminating one occupation's sibling distillation with the previous occupation's active adapter.

Focused regression tests:

`60 passed`

## Judge Summary

| lane | mean judge score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.308 | - | - |
| `tools_only` | 0.339 | +0.031 | 1 |
| `skill_only` | 0.507 | +0.199 | 3 |
| `adapter_only` | 0.230 | -0.078 | 0 |
| `adapter_tools` | 0.549 | +0.241 | 2 |
| `retrieval_only` | 0.593 | +0.285 | 2 |
| `adapter_retrieval` | 0.285 | -0.023 | 1 |
| `full` | 0.540 | +0.232 | 2 |
| `full_with_adapter` | 0.603 | +0.295 | 3 |

Important caveat: retrieval was disabled, so `retrieval_only` and `adapter_retrieval` are not RAG evidence. They behaved as prompt perturbation controls and should not be used to claim retrieval improvement.

## Per-Case Contribution

| occupation | adapter only vs base | adapter+tools vs tools | full+adapter vs full | reading |
|---|---:|---:|---:|---|
| Lawyers | -0.057 | +0.614 | -0.515 | LoRA helped strongly when paired with tools, but hurt the full skill-guided lane. |
| Concierges | +0.037 | -0.166 | +0.555 | LoRA did not help the isolated tool lane, but rescued the full lane. |
| Software Developers | -0.212 | +0.182 | +0.151 | Judge showed gains, but static validator failed every lane; exclude from promotion. |

## Manual Eval Notes

Lawyers:

- Base and adapter-only outputs included refusal/meta language about not making PDFs.
- `tools_only` created a PDF but the judge still scored it like base, so file creation alone did not earn legal content quality.
- `adapter_tools` created a real PDF and jumped to 0.800 judge score.
- `full` was strongest at 0.886.
- `full_with_adapter` fell to 0.371 and contained placeholder-like county text, so this adapter should not be promoted for the full Lawyers lane.

Concierges:

- `tools_only` improved over base, but artifact validation flagged missing inline source/image URLs.
- `full_with_adapter` scored 0.833 and passed artifact validation.
- `full` scored only 0.278 despite structural score 1.000, showing structural scoring can false-positive on presentation/file shape.
- This is the strongest case for LoRA helping the complete factory surface in v3.

Software Developers:

- Structural scoring gave all lanes 0.000, but the judge gave nonzero scores. That was a structural false negative for content-like technical work.
- Manual inspection found likely OverpassQL corruption in every lane, including malformed headers such as `[out:json};`, placeholder/corruption markers, broken selectors, or weak node expansion.
- A static OverpassQL validator was added after the manual audit and failed every lane.
- The judge likely over-credited generic query shape and instructions. This case cannot count as a reliable win until the model produces a validator-passing query.

## Task-Specific Validator Result

Validator summary:

`docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights/task_validation_summary.md`

Implemented validator:

- `overpassql_static_v1`

Result:

- Validated tasks: 1
- Software Developers lanes passed: 0/9
- Common issues: malformed `[out:json]` headers, timeout below 120 or missing, missing `US:I`/`ref=40` selector, missing relation selector, missing node expansion, corruption markers, and unbalanced brackets.

Effect on evidence:

- Software Developers judge deltas are retained for transparency.
- They are not eligible for promotion claims.
- V3 promotion should be judged primarily as a harness/evaluator milestone, not a model-quality win on technical query tasks.

## What This Proves

Proved:

- Real PEFT LoRA adapters can be trained and hot-swapped locally for multiple occupations in one run.
- The harness can isolate weights alone from tools, and weights plus tools from tools alone.
- Weights alone are not sufficient on these artifact-heavy tasks.
- Learned weights can become valuable when paired with the tool surface.
- The factory can detect both positive and negative LoRA interactions, which is required for safe promotion/rollback.

Not proved:

- The base model has become reliably stronger through LoRA.
- The current rank-4, one-epoch, two-example adapter recipe is stable.
- The no-source retrieval controls prove RAG.
- The Software Developers judge scores survive task-specific validation.

## Promotion Decision

Global LoRA promotion: fail.

Reasons:

- `adapter_only` mean delta was negative: -0.078.
- `full_with_adapter` mean beat `full`, but per-case effects were inconsistent.
- Lawyers showed a large full-lane regression.
- Software Developers failed the new task-specific validator.

Experimental milestone: pass.

Reason:

- The run establishes the necessary contribution decomposition for user-facing reporting: model only, tools only, weights only, weights plus tools, full factory, and full factory with weights.

## Next Steps

1. Expand task-specific validators before promoting technical/code-like GDPval cases:
   - executable OverpassQL checks beyond the new static validator
   - required selector checks for route/network constraints
   - source URL/image URL checks for travel and presentation tasks

2. Rerun a v4 weights study with retrieval controls either disabled from the lane list or clearly separated as prompt perturbations when sources are empty.

3. Run a LoRA recipe sweep:
   - ranks 4, 8, 16
   - epochs 1, 2, 3
   - seeds 0, 1, 2
   - at least 3 sibling examples where available

4. Promote adapters only per occupation and per surface:
   - `adapter_tools > tools_only + 0.05`
   - `full_with_adapter > full + 0.05`
   - zero artifact validation failures
   - no manual validator failure
   - no large regression on any held-out case
