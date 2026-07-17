# Reasoning-trace distillation corpus — the high-quality weights-lane fuel

**Why this exists.** The weights lane needs the domain's *way-of-working / reasoning* (item-2), and
QUALITY dominates at low quantity (recipe study). The 4B failed because it self-distilled *mediocre*
exemplars. The fix: distil a strong teacher's **reasoning traces** — the DeepSeek-R1-distill method.

**Teacher.** `deepseek/deepseek-v4-flash` (same V4 generation as Pro, exposes the `reasoning` field,
~10× faster — Pro was >6 min/call, impractical). Reasoning bounded (`reasoning.max_tokens=1200`) so
each call is ~35 s and the trace is right-sized; answer budget left for a full deliverable.

**Build.** `scripts/distill_traces_deepseek.py` — for each TRAIN GDPval task (held-out reserved,
anti-leak), capture the teacher's `(reasoning, answer)`; 4 temperature-varied samples/task; 8 workers.

## The corpus
| | |
|---|---|
| examples | **97** (from 100 calls, 3 empty-answer skips) |
| occupations | **15** (Lawyers 12 · Police Supervisors 12 · Software Devs 11 · Financial/Nurse/Advisor 8 each · 9 more at 4–6) |
| reasoning traces | **97/97 substantive** (avg 2.9K chars ≈ 720 tok) |
| answers | avg 9.1K chars (full deliverables) |
| target (`ideal_output`) | `<reasoning>…</reasoning>` + answer, capped → **median ~1,786 tokens** (trainable @ maxlen 2048) |
| held-out (eval-only) | **30 tasks**, never distilled |

## Shape (plugs straight into the weights lane)
Each record: `{occupation, task_id, sample, input, reasoning, answer, ideal_output, *_chars}`.
The trainer consumes `{input, ideal_output}` directly (same as `adapter_training_example`).
`ideal_output` teaches the student to **reason then answer** — the lever no prompt/RAG could provide.

## Status / next
Corpus = GPU-independent prep, **done**. Remaining: (1) turnkey training+eval script (reads this
corpus → 12B LoRA via `PeftTrainer` → gate → eval held-out vs base vs frontier); (2) provision a GPU
(local 12B training thrashes — see docs/e2e_loop_4b.md). Backup of the first 19-example pass:
`/tmp/distill_traces_19.json`.
