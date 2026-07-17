# V27 Blind Review Packet Audit

Date: 2026-06-30

Status: review-ready packet created; human/expert review not yet completed

## Inputs

- Architect run:
  `docs/runs/domain_architect_studio_v1_gemma4_v3_constrained_production_selection`
- Founder-comms run:
  `docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v3_constrained_repair`

## Outputs

Packet directory:

`docs/runs/v27_blind_review_packet_architect_founder_20260630`

Files:

- `review_packet.md`: blinded A/B review packet for humans.
- `review_items.jsonl`: machine-readable blinded items.
- `answer_key.json`: sealed answer key mapping A/B choices to base/factory.
- `review_results_template.jsonl`: structured reviewer result template.

## Coverage

- Domains: 2
- Items: 8
- Architect cases: 4
- Founder-comms cases: 4
- Compared surfaces: prompt-only base vs user-visible factory-selected output

## QA Checks

- The review packet does not expose `factory_lane`, `factory_leaf_lane`,
  `selected_from`, `production_selected`, adapter lane names, or answer-key
  labels.
- Response order is randomized with seed `2606`.
- The sealed answer key preserves the selected factory lane and selected leaf
  lane for scoring after review.
- PDF/DOCX artifact responses are converted to reviewer-facing text before
  packet writing.
- Regression tests cover answer-label hiding, PDF object-syntax stripping, and
  answer-key scoring.

Focused tests:

```bash
.venv/bin/python -m pytest \
  tests/test_domain_learning_blind_review_pack.py \
  tests/test_domain_learning_blind_review_score.py -q
```

Result:

```text
4 passed
```

## What This Proves

- The open-ended architect and founder-comms domains now have a blind-review
  path that can test usefulness, style/workflow fit, factual grounding, and
  willingness to send or iterate.
- The result is no longer dependent only on local validators for those two
  subjective domains once reviewers fill the template and the scoring script is
  run.
- A manual packet QA found a real reviewer-facing artifact issue: generated PDF
  text extraction leaked PDF object syntax. The packet builder now strips that
  syntax before review.

## What This Does Not Prove

- It does not yet prove human/expert preference because no completed reviewer
  decisions have been collected.
- It does not prove real-user-domain performance because both included domains
  remain synthetic.
- It does not prove weights learning. The compared factory output may come from
  sources, tools, repair, constrained selection, or adapter-assisted candidates,
  and the global weights gate remains failed.

## Next Gate

Collect at least two independent blinded reviews for the 8-item packet, score
them with:

```bash
.venv/bin/python scripts/domain_learning_blind_review_score.py \
  --answer-key docs/runs/v27_blind_review_packet_architect_founder_20260630/answer_key.json \
  --review-results docs/runs/v27_blind_review_packet_architect_founder_20260630/review_results_filled.jsonl \
  --out-json docs/runs/v27_blind_review_packet_architect_founder_20260630/review_score.json \
  --out-md docs/runs/v27_blind_review_packet_architect_founder_20260630/review_score.md
```

Promotion threshold proposal:

- No missing review items.
- Factory decisive win rate at least 70%.
- No domain where base has more decisive wins than factory.
- Any factory losses receive manual failure labels before updating the proof
  claim.
