# Qwen 3.5 learned-stop repair follow-up freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before importing the follow-up split.

## Fixed hypothesis

Train a new adapter from champion adapter 1 on eight new long-loop finalization
examples. A learned stop is accepted only after at least two prior tool calls.
KV cache quantization begins only after 32,768 tokens so ordinary short prompts
remain unquantized. The rejected adapter 3 is not resumed or interpolated.

## Frozen provenance

- generic gateway SHA-256:
  `a06e0ab098822653324ced82edcb78b2c772b231e0c73efd25a2b43c879d1746`;
- generic configuration SHA-256:
  `ec946edf24357dca00a4b7e19f70117fd35e63ab9833ea82fc7a105da8bc9913`;
- training config SHA-256:
  `bb5d9fa72a238da9dcd94768bd1b8626b0260f4d9df19fbd44b18e9dc8a50d34`;
- eventual serving config SHA-256:
  `764375e8863ab1f4a4858ce5a80b1ff7556eb278a64f167ed6dd2d69157a3a77`;
- fresh campaign descriptor SHA-256:
  `0284edbbb8ff5ea43254b1a166e669de21913c80e0b8d284645be1a8322d11f1`;
- pre-import database SHA-256:
  `04c129fe49c8b2f1c23c0f4902c9847a728cf713a701925973e03ed47b6ec16f`.

The follow-up uses the same frozen deterministic builder but sixteen new
domains, forty-eight new tool names, new entities, metrics, values, decisions,
and source references. Training and challenge splits are disjoint. No
GovMachine or edital content is present.

## Gates

Normal controller gates remain authoritative. Additionally:

- candidate must finalize at least 7/8 new challenges exactly;
- candidate must produce at least 5/8 genuine fresh gains;
- task 19 must remain an exact read call;
- no existing task may cross the catastrophic regression threshold;
- inner must remain 29;
- retention must be 12/12 in both lanes;
- peak training memory must remain <=17 GB.

Challenges are imported first and examples second through the visible UI. Start
practice is clicked once. No manual promotion and no exact GovMachine run.
