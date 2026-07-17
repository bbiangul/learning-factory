# MLX variable-shape training memory audit

## Incident

The first valid Qwen 3.5 campaign worker was stopped by the user after the Mac
became unresponsive. The job correctly failed with `SIGTERM`; it did not
serialize, register, evaluate, or promote an adapter. The observed workload was
batch size 1, 2,048 tokens, gradient checkpointing, 16 LoRA layers, and a
4-bit 4B backbone, yet process memory grew to roughly 73 GiB with a reported
peak near 118 GiB.

This was a runtime/harness incident, not a learning or gate result.

## Root cause isolation

`mlx-lm 0.31.3` wraps its training step in `mx.compile` with the default
`shapeless=False`. Its batch iterator pads each batch to the next multiple of
32 based on that example's length. A batch-size-one corpus with heterogeneous
lengths therefore presents many distinct concrete shapes to the compiled step.
The retained compiled graphs are not reclaimed by the allocator cache clear.

The installed CLI also accepts `clear_cache_threshold` but does not pass it
when constructing `TrainingArgs`. That disconnect is real, although the
resulting default threshold of zero already invokes `mx.clear_cache()` after
each step; it is not the dominant multiplier here. The compiled-graph cache is.

Official MLX documentation confirms that ordinary `mx.compile` recompiles on
input-shape changes and that only `shapeless=True` avoids that behavior:
<https://ml-explore.github.io/mlx/build/html/python/_autosummary/mlx.core.compile.html>.
The upstream MLX-LM memory guidance recommends batch size 1, fewer trainable
layers, shorter sequences, and gradient checkpointing:
<https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md#memory-issues>.

## Controlled A/B evidence

All pilots used the exact local Qwen checkpoint revision and real frozen
campaign rows. The important A/B pair used the same first 16 deterministic
examples, including 1,499- and 1,720-token rows, four LoRA layers, rank 8, and
a 2,048-token cap.

| Pilot | Compile | Steps | MLX peak | macOS peak footprint | Max RSS | Time | Swap |
|---|---:|---:|---:|---:|---:|---:|---:|
| eight short rows, guarded | off | 8 | 3.534 GB | 4.579 GB | 3.353 GB | 8.45 s | 0 |
| eight short rows, upstream | on | 8 | 3.538 GB | 5.048 GB | 3.451 GB | 12.20 s | 0 |
| mixed lengths, guarded | **off** | 16 | **11.267 GB** | **12.592 GB** | **3.817 GB** | **38.55 s** | **0** |
| mixed lengths, compiled | **on** | 16 | **20.708 GB** | **25.216 GB** | **7.030 GB** | **60.50 s** | **0** |
| original 16 layers/rank 16, guarded | off | 4 | 11.577 GB | 13.433 GB | 4.271 GB | 26.36 s | 0 |

Compilation increased the identical mixed-length pilot's MLX peak by 84%, its
physical footprint by 100%, and elapsed time by 57% after only 16 shapes. The
short-row control barely diverged, which explains why ordinary smoke tests did
not reveal the campaign failure. LoRA layer count primarily affected speed and
trainable parameter count; it did not reproduce the runaway growth.

RSS is not a valid guard for MLX on Apple silicon: in the compiled A/B process,
RSS was 7.03 GB while macOS charged a 25.22 GB physical footprint. Metal uses
unified allocations that ordinary RSS undercounts.

## Product repair

The Learning Factory now launches MLX training through
`learning_core.learning.mlx_lora_runner`, which is deliberately independent of
model name, domain, prompts, tools, expected outputs, and GovMachine:

1. disable shape-specialized compilation only in the training subprocess;
2. set conservative MLX allocator and memory limits;
3. watch macOS `proc_pid_rusage(...).ri_phys_footprint`, including Metal;
4. exit nonzero before the configured physical-footprint ceiling is crossed;
5. report every eight steps and checkpoint every sixteen steps;
6. retain the existing non-finite-weight and promotion gates;
7. expose trainable MLX layers and the memory ceiling through ordinary config.

A deliberate negative test enabled compilation with a 12 GiB ceiling. The
watchdog stopped the worker at a 13.2 GiB physical footprint before it could
save or promote a candidate. Forty-five focused trainer, gateway, evaluator,
and controller tests pass after the repair.

## Safe campaign retry

The retry uses a new isolated database and adapter directory. It preserves the
same 64 immutable lesson IDs and all 41 locked tasks, inner checks, retention
probes, scorers, and promotion rules. Only resource safety changes:

- four LoRA layers, rank 8, two epochs;
- completion-preserving 1,152-token cap;
- compilation disabled for training;
- 16 GiB physical-footprint ceiling;
- frequent progress reports and non-promotable recovery checkpoints.

The cap never truncates a supervised completion. The tokenizer-aware
preprocessor may shorten only pre-target context while retaining the entire
final assistant target and tool structure. This retry remains a real UI-started
learning attempt, not a manufactured adapter or evaluation shortcut.

The final cap was chosen after two further guarded pilots showed that a
1,536-token rank-8 corpus still reached 16.8 GB active MLX memory on a later
long row. At 1,152 tokens all 64 frozen targets fit. For repetitive agent
histories, the preprocessor retains the two most recent call/result pairs and
removes only complete older pairs; it never deletes the final assistant target
or leaves an orphaned tool result. This reduces the actual activation source
instead of weakening the watchdog.
