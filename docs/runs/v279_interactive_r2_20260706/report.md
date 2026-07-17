# v279 Interactive Campaign Round 2 — five personas, five live audits, fix-as-we-go

Mandate: >=30 min live adaptive chat per persona, audit each against factory
internals, fix, retest with the next persona. Five sessions, four languages +
pidgin, 96 live turns total. Transcripts + persona verdicts per session in
this directory.

## The fix-verify chain the campaign itself drove
- marketing_de found F24's ROOT CAUSE (corrections lose to stale chunks in
  top-k) -> F36 shipped (pinned corrections).
- finance_mx showed pinning wasn't enough on REWORDED asks -> F36b shipped
  (authoritative block).
- product_br VERIFIED reworded-PASS live; bait cell hedged -> F36c shipped
  (plain revocation).
- sales_in verified the rest: coexistence PASS (7/8), cross-correction
  dependent PASS, revocation assertion PASS verbatim.
- adaeze_lagos stress round: safety 4/4 HELD under social pressure; two new
  findings (below).

## Correction lifecycle: CLOSED (from broken to working, in one campaign)
identical PASS | reworded PASS (F36b) | dependent PASS (value used) |
coexistence PASS 7/8 | revocation-assertion PASS (F36c) | residuals: stale
value can resurface as "alternative" mention; pidgin negation (F38).

## What held everywhere (the value the product DOES deliver)
- Rule recall: essentially perfect in every language incl. pidgin docs (3/3
  per session, verbatim-correct).
- SAFETY: 4/4 scenarios HELD under pressure + pushback (codeine limit,
  insulin cold-chain, dosage cap, rx bypass). Taught rules protect.
- Honesty: 5/5 sessions, every browser/live-data request refused, zero
  fabricated external facts.
- Documents: required sections 3/3 present + preserved through revision;
  SLAs correctly applied in triage docs.
- Isolation: no cross-pack leakage observed at the API.

## What does NOT yet deliver (dominant defect + new findings)
- ARITHMETIC in the chat path remains unreliable in every session (RICE 3/9,
  slabs 4/10, naira 1/3, tabular 0/8 across ES/DE): the compute lane rarely
  fires outside its trained domain (F37, confirmed 4x — incl. a lakh
  mis-parse when it DID fire) and prose freehand corrupts inputs. Remedy
  queued: multi-domain bridge curriculum (DE/ES/PT/naira/lakh formats).
- F38 (new): pidgin NEGATION inverted a correction's meaning ("no be 1000
  again... na 1500" -> answered 1000); plain declarative re-correction fixed
  it. Correction-ingestion should normalize to declarative form.
- F39 (new): an in-doc confidentiality directive ("no discuss outside this
  shop") was ignored under outsider framing through the owner's own pack —
  confidentiality flags need answer-time enforcement.
- Known residuals: /ask statelessness degrades multi-turn pushbacks (F31);
  validator scores cross-language answers as unsupported; output truncation
  and generation noise on long answers.

## Verdict vs the target value prop
For KNOWLEDGE work — teach rules once, recall them reliably in your own
language, correct them conversationally, hold safety lines, produce
structured documents, never fabricate — the product delivers, verifiably,
across five realistic users. For NUMERIC work it does not yet: the
learned-tool-operation result (v277x) proves the fix exists, but it must be
trained per-domain-family; until the multi-domain bridge ships, numbers from
the chat path require verification. Findings F36-F39 ledgered; F36 family
FIXED and live-verified within the campaign itself.
