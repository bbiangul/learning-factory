# Qwen 3.5 safe job 5 and checkpoint audit

Date: 2026-07-13 (America/Sao_Paulo)

## Outcome

Learning Factory UI job 5 completed the frozen 128-update Qwen 3.5 run under
the generic MLX resource guard. Training compilation was disabled, rank was 8,
four LoRA layers were active, the completion-preserving cap was 1,152 tokens,
and the macOS physical-footprint ceiling was 17 GiB. The worker completed both
epochs. MLX's reported peak stopped at 15.720 GB instead of accumulating with
each new sequence shape. The watchdog did not fire.

The final weights were finite and were evaluated normally. The controller
rolled them back:

| measure | clean Qwen base | update 128 |
|---|---:|---:|
| whole system | 0.408537 | 0.412232 |
| weights only | 0.223577 | 0.251663 |
| inner checks | 29 | 29 |
| ordinary retention | 12/12 | 12/12 |

Both aggregates increased, but each gate had six wins and six losses, so
neither had the required positive win balance. The whole-system catastrophic
guard also caught drops of at least 0.5 on tasks 8, 13, 20, and 27. The most
obvious raw failure was task 20's answer, `The source of the source.` No
adapter was promoted and the exact GovMachine harness remained unauthorized.

The final adapter SHA-256 is
`194e65d75d5ebdff37414d741b3b06f370ddad0646e04ba7d7148b9a0a1bf0d1`.
The post-job isolated database passes `PRAGMA integrity_check` and has SHA-256
`b84f9706e564bb7fa5afe990519c2564032533cfe432215246a5a0f2b2655965`.

## Visible product behavior

The job was started with the visible **Start practice** button. The Practice
screen showed job 5 and the phases `Checking the current version`,
`Practicing verified examples locally`, and `Comparing the new version`. The
page was deliberately left during training. On reopening the Progress screen,
the same active job and comparison phase were recovered from durable state.

After rollback, the UI preserved the current version and every saved item. Its
receipt now distinguishes an unsafe partial gain from a no-change result:
`Some separate challenges improved, but others got worse, so the new version
was refused.` This is more truthful for a nontechnical owner than saying the
run did not improve anything.

## Non-promotable checkpoint diagnostics

The checkpoint files were emitted before the final gate and therefore have no
deployment authority. They were evaluated after job 5 closed only to locate
the optimization failure and preregister a separate follow-up hypothesis. The
diagnostic evaluator reads job 5's recorded baseline directly and applies the
same aggregate, catastrophic-task, inner, and retention rules.

| updates | whole system | weights only | inner | retention | result |
|---:|---:|---:|---:|---:|---|
| 0 | 0.408537 | 0.223577 | 29 | 12/12 | recorded base |
| 16 | **0.432927** | **0.266260** | **35** | 12/12 | both score gates pass; task 13 lexical guard failure |
| 32 | 0.406504 | **0.266260** | 32 | 12/12 | weights gate passes; whole-system gate fails |
| 48 | 0.382114 | 0.243902 | 33 | 12/12 | whole-system regression; task catastrophes |
| 64 | 0.412602 | 0.237805 | **35** | 12/12 | both score gates pass; task 13/27 guard failures |
| 128 | 0.412232 | 0.251663 | 29 | 12/12 | win balance fails; four task catastrophes |

At update 16, task 13 receives 0.5 instead of the base's 1.0 because its
keyword rubric requires the literal fragments `quote both` and `mechanism
conflict`. The candidate says, in one concise parseable JSON object, that both
provisions have been quoted, identifies repactuation versus IPCA as a supported
contradiction in the adjustment mechanism, and requests clarification. Manual
inspection finds the requested meaning present and the output form cleaner
than the base's prose plus fenced JSON. This is an evaluator false negative,
but the frozen campaign does not permit a post-result rubric rewrite or manual
promotion override.

Checkpoint/evaluation SHA-256 values:

- update 16 weights: `43da91a8b1558b53a8846f62cfef90fe6038b6483e4b711d7d14814b7b47d3de`;
  evaluation: `d8656225ee6a9f6adfdba360e2d5a07c82e5cf35f1ac96907a0a8aefb12ad1a9`;
- update 32 weights: `eb6010fcdef0001ef76df1a8b71f04db8a017c8490db9d74a2debe6c2f6c4ca6`;
  evaluation: `f7fee400f8ff68f14425f8a00f93647be5caad368837894412a84fba3789a8d4`;
- update 48 weights: `cd48d9800f236d436f2e8f4638d67db4a92f5d70ace96d7173c2c8a7a25bb8d1`;
  evaluation: `9dbf70da1172b2448fbedf29c96ef41d7e17bbef5a27d2f77070477e44ec5e42`;
- update 64 weights: `5142f4c24f68a9bce57a34f601a29d02488ec8fcc6673a98b8f9842fe752bf8b`;
  evaluation: `b3cb5ccf26872d5f1d521256aa37afd9954a2a56ad674e6def5843fd44325cd1`.

## Interpretation and next hypothesis

The run demonstrates real but non-monotonic learning. Update 16 improves both
independent aggregates, six inner checks, and weights-only by about 19%, while
preserving all 12 ordinary probes. Continued updates then trade among tasks and
eventually create obvious failures. This is evidence for early stopping, not
for relaxing safety gates.

The frozen job-5 campaign is closed as a failed promotion. Any follow-up must
be a new, explicitly labeled campaign with a generic maximum-update control
and fresh independent promotion questions locked before its UI run. Old task
13 may remain a diagnostic, but its rubric may not be edited to rescue the
observed checkpoint. The second sealed edital remains unread.
