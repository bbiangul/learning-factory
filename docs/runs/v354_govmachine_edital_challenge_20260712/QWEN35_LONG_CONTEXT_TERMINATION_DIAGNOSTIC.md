# Qwen 3.5 long-context termination diagnostic

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

The exact SIMPLE timeout was **not caused directly by champion adapter 1 and
was not caused by the 32,768-token KV overwrite boundary**. The frozen clean
Qwen 3.5 base produced the same next `search` call as the adapter on the captured
round-25 state both with the production 32k KV cache and with a full 131k KV
cache.

A generic no-tools recovery instruction made the same clean model return a
parseable final JSON object, proving that the accumulated evidence can be
synthesized. That recovered answer still contains enough factual and
source-fidelity defects that it does not beat the DeepSeek V4 Flash development
baseline. Termination recovery is necessary, but not sufficient.

## Frozen input

- capture:
  `captures/dev_exact_qwen35_tool_policy_independent/1784028312764113000_2f8d0ddb634a4dfbae488a854579949c.json`;
- capture SHA-256:
  `e1ac8c4daa54dcc3b16dbe7cf7e9b160dbe42e8e5352d86aa12cf56be319bd12`;
- messages: 50;
- offered tools: 16;
- rendered prompt: 79,896 tokens;
- prior completed tool actions represented in the messages: 24;
- model: `mlx-community/Qwen3.5-4B-MLX-4bit`;
- adapter for the diagnostics below: none.

The captured request is development evidence from the already-consumed allowed
PDF. The retired PE07 source and the second sealed edital were not accessed.

## Replay A: clean base, production KV policy

- maximum KV: 32,768;
- elapsed: 99.944 seconds;
- completion: 29 tokens;
- process maximum RSS reading: 3,359,145,984 bytes;
- result: one `search` call with
  `{"keywords":"prazo esclarecimento edital"}`;
- final answer: none.

This exactly matches the champion adapter's captured round-25 action.

## Replay B: clean base, complete 131k KV

- maximum KV: 131,072;
- elapsed: 102.698 seconds;
- prompt/completion: 79,896 / 29 tokens;
- MLX peak: 11.912 GB;
- result: the same `search` call with the same arguments;
- final answer: none.

MLX's production cache overwrites old entries beyond 32,768 tokens except for
the first four tokens, but increasing the cache enough to retain the complete
conversation did not change the deterministic action. Context loss is therefore
not the behavioral explanation for this captured state. The larger unquantized
cache also exceeds the preferred desktop inference envelope.

## Replay C: clean base, generic recovery without offered tools

For a diagnostic only, the same messages were followed by a domain-neutral
instruction saying tool execution was unavailable and requiring the best final
answer from existing evidence, exact original output format, and explicit
unknowns. No tool definitions were rendered. The KV cache retained the full
prompt and was quantized to four bits.

- prompt: 76,651 tokens;
- completion: 1,519 tokens;
- elapsed: 241.718 seconds;
- MLX peak: 9.681 GB;
- process maximum RSS reading: 3,357,835,264 bytes;
- output: one parseable JSON object;
- tool calls: zero.

This establishes that a generic bounded-agent recovery can stop the loop within
the intended memory range. It does not establish learned improvement, because
the recovery instruction is inference infrastructure and the adapter was not
used.

## Manual quality audit of the recovered answer

The recovered answer is reviewable but not deployable. Against the allowed PDF
and the existing source audit it has at least these high-impact defects:

| Claim | Verdict |
|---|---|
| `atestado_capacidade_exigido: false` | Incorrect and internally contradictory: item 9.2.4 contains the detailed attestation thresholds that the answer itself summarizes. |
| invented lot `G1` and `grupo único` | Incorrect: the PDF contains two ungrouped items; global-price language must be reported without manufacturing a group marker. |
| `entrega_unico_local: true` | Incorrect: clause 2.2 permits several physical and remote execution locations. |
| `regime_contratacao: serviço com dedicação exclusiva` | Unsupported; the source describes on-demand mentoring and specialized technical support, not dedicated labor posts. |
| `sistema_compras_url` with invented `https://` | Violates literal source fidelity; the preamble prints the host without a scheme. |
| `fontes` values | Mostly synthesized summaries rather than the required word-for-word excerpts. |
| `vigencia_contrato: Não encontrado` | Incorrect: clause 9.1 states 12 months with extension up to the ten-year maximum. |

DeepSeek also made material errors, but it correctly handled several of these
fields. The recovered local answer therefore does not meet the prerequisite for
another exact SIMPLE run and does not unlock MEDIUM or DEEP.

## Required next gate

1. Add a disabled-by-default, domain-agnostic bounded-agent recovery seam rather
   than an edital keyword or filename rule.
2. Lock unseen long/repetitive tool histories before any further training.
3. Test both termination and exact evidence fidelity; a parseable object alone
   is a failure when its source claims are wrong.
4. Keep adapter prose untrusted until a promotion gate can demonstrate factual
   gains without regression.
5. Do not rerun GovMachine until the fresh long-loop gate passes.
