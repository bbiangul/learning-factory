# v278: Experiential agentic learning — try, fail, learn, succeed, IMPROVE

Bruno's loop, measured end to end. Tasks act on a real filesystem environment
(write computed report files, find files by content in a dir tree, merge
CSVs); the ENVIRONMENT is the only judge — no scorer, no judge model, no
circularity.

| stage | result |
|---|---|
| base first-attempt (12 fresh tasks) | 0.083 (1/12) |
| practice with env-failure feedback (36 tasks, <=3 tries) | 25/36 solved — most on attempt 2 |
| harvest | 25 of the model's OWN successful trajectories |
| train on own experience (deploy-matched, x3 rep) | trained, gated path |
| **first-attempt on the same fresh tasks, after** | **0.750 (9/12)** |

## Findings
1. The failure loop WORKS in-session: environment verdicts ("report.csv was
   not created", "wrong set: missing [...]", stderr) convert a 1/12 first-try
   model into a 25/36 finisher. Persistence + feedback = capability, live.
2. Experience becomes WEIGHTS: training on the model's own 25 hard-won
   trajectories lifted first-attempt success 0.083 -> 0.750 on fresh unseen
   instances — a 9x jump, judged solely by the environment. The learning is
   from its own doing, not from designer-authored examples.
3. In-run curve was flat (9/12 first third vs 8/12 last third) — no
   within-run drift at temp 0 without training; the gains come from the
   TRAINING step, not accumulation in context.
4. Completes the taxonomy of what the recipe teaches: rules (v256/v265/v269),
   compositions (v272b), tool-operation contracts (v277x), and now PROCEDURES
   OVER AN ENVIRONMENT (v278) — in every case, the weights acquire what
   verified data demonstrates, and here the data is the model's own verified
   experience.

Caveats: three task families, n=12 eval, single run; trajectories harvested at
temp 0 (limited diversity); environment tasks are small-scale file ops.
