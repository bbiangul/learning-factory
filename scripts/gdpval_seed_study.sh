#!/usr/bin/env bash
# Multi-seed generalization study (backlog #5): is the +0.06 weights-only transfer real or noise?
# Runs Exp 3 (Lawyers, clean knowledge-bound) across N seeds: each = self-distil + inject domain
# knowledge + train LoRA(seed) + measure held-out (weights-only) + control, then 12B-judge.
# Aggregates mean ± CI and applies the "clears the control noise band" decision rule.
set -e
cd "$(dirname "$0")/.."
GEN=unsloth/gemma-3-4b-it
JUDGE=unsloth/gemma-3-12b-it
SEEDS="${SEEDS:-0 1 2 3 4}"

for S in $SEEDS; do
  echo "=== SEED $S: generate ==="
  LC_MODEL=$GEN PYTHONPATH=src .venv/bin/python scripts/gdpval_generalize.py \
    --occupation "Lawyers" --control "Registered Nurses" --hold 2 \
    --knowledge 8 --anchors 4 --epochs 3 --seed "$S" --tag "seed$S"
  echo "=== SEED $S: judge ==="
  LC_JUDGE=$JUDGE PYTHONPATH=src .venv/bin/python scripts/gdpval_judge_generalize.py \
    "/tmp/generalize_lawyers_gemma-3-4b-it_seed$S.json"
done

echo "=== AGGREGATE ==="
PYTHONPATH=src .venv/bin/python scripts/gdpval_seed_aggregate.py \
  "/tmp/generalize_lawyers_gemma-3-4b-it_seed*_judged.json"
echo "SEED STUDY DONE"
