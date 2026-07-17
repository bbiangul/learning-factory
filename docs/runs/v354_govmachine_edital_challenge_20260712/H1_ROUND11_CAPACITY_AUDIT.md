# H1 transfer round 11 capacity audit

Run: Learning Factory practice job `11`, started through the visible Practice UI
on 2026-07-14.

Decision: **stopped by memory guard; no candidate registered; adapter 4 remains
champion**.

## Verified execution

- Cohort: exactly examples `190-201`.
- Rows: 33; zero preprocessing changes; maximum 1,499 tokens.
- Replay actions: 15 final answers and 15 tool calls across rows `71`, `72`,
  `148`, and `151`; initial/continuation stages remained balanced.
- Parent: adapter 4.
- Capacity change: two of four LoRA layers trainable, rank 8.
- Requested updates: 64.

## Resource result

- Iteration 8: loss `0.520`, MLX peak `8.559 GB`.
- Iteration 16: loss `0.384`, MLX peak `9.401 GB`.
- A later long row raised physical footprint to `13.8 GiB`.
- The 13 GiB watchdog exited the trainer with code 70 before the next report.
- Independently sampled process RSS peaked at 4.774 GB combined, confirming
  that ordinary RSS substantially undercounts Metal/unified allocations.

The failed partial artifact is retained as `pack1-adapter8` for audit, but it is
not self-contained, registered, evaluated, or eligible for deployment. No H1 or
GovMachine harness score was consumed.

## UI result

The visible Practice UI translated the failure to: “Practice reached this
computer’s safety memory limit and stopped. Nothing was changed.” It did not
show the traceback, claim learning succeeded, or imply that the champion was
replaced.

## Consequence

Two trainable tail layers at 1,536 tokens are outside the chosen local safety
envelope. The next capacity experiment returns to one trainable layer and uses
more low-memory updates instead of more activation-heavy layers.
