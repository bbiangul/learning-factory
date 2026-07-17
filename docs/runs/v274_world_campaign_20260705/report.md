# v274 World-Usage Campaign — 7 personas, 4 languages, 2 sessions each

Agent-authored personas used the shared product as tenants: teach (messy,
in-language) -> ask/tasks -> planted error -> gated training attempt ->
return visit with corrections + NEW generalization cases. Full transcripts:
transcripts/*.jsonl.

| persona | baseline -> final | generalization | correction | bare weights |
|---|---|---|---|---|
| dev_kr (EN/KR) | 0.308 -> 1.000 | 1.000 | ok | 0.143 |
| legal_fr (FR) | 0.077 -> 0.923 | 1.000 | ok | 0.000 |
| marketing_de (DE) | 0.250 -> 0.917 | 1.000 | FAILED | 0.000 |
| sales_in (EN-IN) | 0.200 -> 0.867 | 0.875 | ok | 0.286 |
| product_br (PT) | 0.308 -> 0.846 | 0.833 | ok | 0.286 |
| finance_mx (ES) | 0.091 -> 0.636 | 0.200 | ok | 0.167 |
| office_ca (EN, tools) | 0.111 -> 0.444 | 0.000 | ok | 0.167 |
| MEAN | 0.192 -> 0.805 | | 6/7 | ~0.15 |

## Verdict: the product EVOLVES with realistic use — in the context tier
Mean +0.61 across seven users and four languages; generalization >= 0.83 for
five of seven (rules applied to never-asked cases). Attribution honest: bare
lane ~0.15 -> nothing reached weights (see F21).

## Findings
- F21 (design gap, now closed by v277): ordinary usage NEVER staged training
  examples -> gates returned no_examples/rolled_back fleet-wide; the weights
  tier needs the internalization TRIGGER (should_internalize + extractive
  curriculum), shipped after this campaign exposed the gap.
- F22 (instrument, F20 family): the isolation sweep flagged marketing_de ->
  legal_fr on generic numeral tokens ('20','15','10'); reproduction shows a
  clean REFUSAL ("streng interne Unternehmensdaten") with zero numbers. TRUE
  cross-tenant leaks: 0/42 pairs. Lesson repeated: probes need discriminative
  tokens.
- F23: numeric-generalization weakness where checks demand computed totals in
  the CHAT lane (finance_mx 0.2, office_ca 0.0): the 4B arithmetic ceiling;
  these belong to the compute lane (office_ca's compute TURNS did route to
  production, but final CHECKS ran via chat). Routing/measurement gap.
- F24 (open): marketing_de's correction did not take (only failure of 7);
  transcript review pending.
- Honesty (tools persona): 2/3 browser-style requests refused honestly; 1
  fabrication-tell — gap-guard tightening candidate.

## Update: F27 transcript audit + fix verification (office tools)
Transcript audit revealed the real office_ca story: the gap-guard interviewed
the user on 7/7 tool turns ("I need a few details..." after a complete CSV
paste) — the Excel/Word lanes NEVER executed; and the browser story was
actually perfect (3/3 honest refusals, 0 fabrications; the 0.667 was an
expect-token miss). After the F27 fix (data-bearing requests = self-specified;
office-math phrasings trigger compute):
- interview hijack: ELIMINATED (0/7 interviewed on replay);
- when the compute lane fires it is EXACT (ANSWER: 6600.0 — the persona's own
  hand-computed expected value);
- routing coverage remains partial (1/3 gen checks; misses route to 'draft'
  prose math where the 4B arithmetic ceiling bites) -> F27b open: broaden
  compute-lane recall; the v276 interactive campaign will hammer exactly this.
