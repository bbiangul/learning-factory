# Judge transcripts — audit the local LLM-as-judge

Every LLM-judge call is logged here with its **full prompt + raw response + parsed verdict**, so the
judge is auditable and we can sample-review for mistakes (the win-rate and rubric scores are only as
trustworthy as the judge that produced them).

- `winrate_<judge>.jsonl` — pairwise win-rate judge. One row per task; `transcript` holds BOTH
  position orders (model=A and model=B) with the exact prompt and the judge's raw reply.
- `rubric_judge.jsonl` — the rubric YES/NO judge. One row per task with prompt + raw reply + verdicts.

**Review:** `PYTHONPATH=src .venv/bin/python scripts/judge_review.py` — defaults to showing the
position FLIPS (where the two orders disagreed = the judge is least reliable there). `--all` samples
agreements too; `--n K` sets the sample size; pass a path to review a specific file.

These are committed deliberately (backlog #4: persisted, reviewable artifacts — not `/tmp`).
