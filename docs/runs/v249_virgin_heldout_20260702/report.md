# Virgin Held-Out Evaluation (v249): 4 lanes, locked adversarially-authored tasks

Author: Sonnet 5 (tasks) | labels computed mechanically | lock sha256 `1493402109a08cb4...`

## legal (n=10)

| lane | mean |
|---|---|
| ours (weak 4B + production loop) | 1.0 |
| Sonnet 5 prompt-only | 0.5 |
| Sonnet 5 + sources | 0.989 |
| Sonnet 5 + sources + OUR loop (control) | 1.0 |

| task | ours | s_prompt | s_sources | s_loop |
|---|---|---|---|---|
| vlegal_01 | 1.0 | 0.333 | 1.0 | 1.0 |
| vlegal_02 | 1.0 | 0.667 | 1.0 | 1.0 |
| vlegal_03 | 1.0 | 0.333 | 1.0 | 1.0 |
| vlegal_04 | 1.0 | 0.667 | 1.0 | 1.0 |
| vlegal_05 | 1.0 | 0.333 | 1.0 | 1.0 |
| vlegal_06 | 1.0 | 0.667 | 1.0 | 1.0 |
| vlegal_07 | 1.0 | 0.667 | 1.0 | 1.0 |
| vlegal_08 | 1.0 | 0.667 | 1.0 | 1.0 |
| vlegalmemo_1 | 1.0 | 0.111 | 1.0 | 1.0 |
| vlegalmemo_2 | 1.0 | 0.556 | 0.889 | 1.0 |

## it (n=7)

| lane | mean |
|---|---|
| ours (weak 4B + production loop) | 0.405 |
| Sonnet 5 prompt-only | 0.939 |
| Sonnet 5 + sources | 0.98 |
| Sonnet 5 + sources + OUR loop (control) | 1.0 |

| task | ours | s_prompt | s_sources | s_loop |
|---|---|---|---|---|
| vit_01 | 0.833 | 1.0 | 1.0 | 1.0 |
| vit_02 | 0.0 | 1.0 | 1.0 | 1.0 |
| vit_03 | 0.0 | 1.0 | 1.0 | 1.0 |
| vit_04 | 0.0 | 1.0 | 1.0 | 1.0 |
| vit_05 | 0.0 | 1.0 | 1.0 | 1.0 |
| vit_06 | 1.0 | 1.0 | 1.0 | 1.0 |
| vitmemo_1 | 1.0 | 0.571 | 0.857 | 1.0 |

## No-learned-assets control (the circularity bound)

Same production loop, factory-fresh engine (no documents, lessons, context,
or adapters), same virgin tasks:

| domain | empty system + loop | ours (with assets) | Sonnet prompt-only |
|---|---|---|---|
| legal | 0.522 | 1.000 | 0.500 |
| IT | 0.020* | 0.405 | 0.939 |

The validator-in-the-loop machinery alone does NOT saturate the checkers:
on legal it matches frontier-prompt-only (format compliance without rule
knowledge — verdict JSONs parse but guess), and the learned assets account
for +0.478. *The IT cell is dominated by the knowledge-gap guard: an empty
system correctly asks clarifying questions instead of answering coding
requests it has no basis for, so it measures the ask-gate, not generation.
