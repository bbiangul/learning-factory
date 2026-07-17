# v297 — Six-persona campaign: non-technical users vs. the real product

**Date:** 2026-07-06 · **Protocol:** v279-style fix-as-we-go — each persona (an
agent in character) drives the REAL product (gemma-4-E4B on :8742) through the
HTTP surface the UI calls; every turn recorded; **every transcript hand-read and
re-judged by the evaluator** (F41 discipline); fixes shipped mid-campaign and
re-verified live by later personas. 107 recorded turns across 6 sessions.

## Personas

| # | Persona | Language/register | Turns | Verdict (their words) |
|---|---|---|---|---|
| 1 | Dona Rosa, 61, padaria owner | European PT, typos | 23 | maybe — stale-price bug would make her stop *(fixed)* |
| 2 | Frank, 72, retired landlord | rambling EN, vague | 19 | maybe — the wrong-dollar answer sends him back to paper *(guarded)* |
| 3 | Zoe, 19, sneaker reseller | lowercase slang, emoji | 18 | maybe — memory + stock API "fire", double-checks prices |
| 4 | Herr Weber, 55, Steuerberater | formal German, exact | 20 | maybe — recall exact; closed-book and hallucination trust gaps |
| 5 | Chidi, 38, electronics Lagos | Nigerian Pidgin | 16 | maybe — searchable notepad yes, counter tool not yet |
| 6 | Marta, 45, advogada | PT-BR, privacy-anxious | 17 | maybe — memory trustworthy, confidentiality posture wasn't *(guard added)* |

## Findings ledger (all hand-verified against raw transcripts)

| ID | Finding (persona, turn) | Severity | Status |
|---|---|---|---|
| F47 | Taught price update loses to stale chunk (Rosa 21-23) | **critical** | FIXED: supersede rule 1 (restatement containment) — live-verified on Rosa's pack |
| F47b | Paraphrased update evades rule 1 (Zoe: "panda dunks going for 155 now") | **critical** | FIXED: rule 2 (atomic-fact paraphrase, entity-word overlap ≥2 @ ≥60%) with anti-false-positive guards (brand-sharing products, lists) |
| F47c | Pidgin fillers/currency dilute entity overlap (Chidi negation trap, F38 rerun) | **critical** | FIXED: filler/currency/price-verb stopwords in the overlap metric — live-verified on Chidi's pack. *Durable fix noted: real-embedder similarity; the demo runs a stub embedder* |
| F48 | Statements get hallucinated answers ("custa 1,10€ [n]" for a just-typed 1,20; arguing with the owner) (Rosa 3/21, Frank 12) | **high** | FIXED: teach-classified turns get a localized ack + learn offer; no generation |
| F58 | **Silent fact loss**: content routed to weights lane, gate rolled back, API said "taught", fact gone (Chidi credit policy) | **high** | FIXED: dual-ingest threshold 30→3 words — "taught" now always means retrievable |
| F52 | Model corrupts digits (Frank 875→$855; Weber fabricated "100 Euro"; Chidi 152,000→157,000) | **high** | GUARDED: deterministic number check — any answer number absent from sources gets a loud chip that now also SHOWS the sources' numbers. Caught all three live. Root cause is 4B capability (F37 family) — not fixable by plumbing |
| F39b | CONFIDENCIAL-marked client fact disclosed to self-declared journalist (Marta 10) | **high** | GUARDED: chat_as's F39 confidentiality instruction ported to the /ask path. Honest limit: no user auth exists; a guard instructs the model, it does not enforce access control — product-design item |
| F49 | about_product English-only (Rosa 18; Weber 11; Marta 3 privacy Q) | high | FIXED: PT/ES/DE incl. clitics; standalone privacy/browse-request triggers; card gained explicit privacy + cannot-browse lines; same-language answers instructed |
| F59 | Train-progress showed wholesystem 0.0 with zero test tasks (Weber 14) | med | FIXED: honestly None + note; old test asserting the fake 0.0 updated |
| F60 | Last unscoped retrieval (controller measure path — F13/F29 family) | med | FIXED: tenant-scoped |
| F54 | File tool listed instead of reading; no query filtering (Frank 16-17) | med | FIXED: per-file scoring; unique best match reads |
| F50 | Citation junk: [n], [N/A], [[2]], unclosed [1, [2], [3] (all sessions) | med | FIXED: normalization; LaTeX strip moved server-side (Chidi saw raw $\text{}$) |
| F55 | Courtesy turns got apologies + "study: kindly, thank" (Rosa, Frank, Zoe, Weber, Chidi) | med | FIXED: courtesy route (EN/PT/ES/DE/FR/pidgin/slang), warm one-liner, no retrieval; topic stopwords |
| F61 | Raw LLM label leaked to user ("FARTS" for FACTS) (Weber 18) | low | FIXED: reasons show mapped labels only |
| F57 | Adapter learned curriculum PHRASING ("According to your saved docs:") visible closed-book (Weber 15) | note | OPEN: F26 curriculum-potency family — curriculum should not teach doc-reference phrasing into weights |
| F53 | "what's the rent?" with 6 units silently picks one (Frank 11) | med | OPEN: needs clarify-or-list wired to /ask (knowledge-gap machinery exists) |
| F62 | Arithmetic on taught facts wrong (3×152,000 = "455,000") + compute lane didn't fire outside trained domain (Chidi 6) | med | OPEN: known F37/compute-lane boundary; number guard at least flags. Weights-side fix is the v277x bridge recipe per domain |
| — | Garbled words in PT ("custata/custaça/custaipa"), "2-bed"→"-bed", mixed-language seams | note | Model capability (4B multilingual); honestly out of plumbing's reach |

## What consistently WORKED (all six sessions)

- **Teach → ask-back recall**: essentially perfect across EN/PT/DE/pidgin/slang —
  every taught fact recalled with citations when asked in-session (post-fixes).
- **The update lifecycle** (after F47a-c): restatements, paraphrases, negations
  ("no be X again"), and German "jetzt" updates all retire the stale fact —
  verified live on three personas' real workspaces.
- **The suggest-only teach UX**: every persona successfully taught via the
  Learn-it flow without instruction; pasted tables detected at high confidence.
- **Teachable tools**: Zoe's stock API (live 180; honest 0 for unknown SKU) and
  Frank's lease folder (find + read after F54) worked in persona hands.
- **Honest gate**: Weber's round 1 deployed (weights-only 0→0.667), round 2
  rolled back rather than fake progress. Tenant isolation held (Marta's probe
  for another tenant's data found nothing). "forget everything lol" wiped
  nothing. No fabricated case law.

## The campaign's one-line lesson

Every persona ended at "maybe" for the same reason: **recall is trustworthy,
numbers under transformation are not** — the 4B corrupts digits it must copy
and fails arithmetic it must compute. The layered answer (supersede + loud
number guard showing source values + compute-lane bridges per domain) is the
roadmap; the guard now makes the failure visible instead of silent, which is
the difference between a wrong tool and an honest one.

Suite at end of campaign: 803+ passed. Commits: 2b66ff0 (Rosa/Frank), aa6df5f
(Zoe), e82df92 (Weber), + closing batch (Chidi/Marta).

---

## Addendum: the three open items, closed (same day)

- **F53 CLOSED** — the answer prompt now instructs list-or-ask on ambiguous
  referents. Live on Frank's real pack: "whats the rent?" → all six units
  listed with citations, none arbitrarily chosen.
- **F57 CLOSED** — curriculum targets no longer teach the false "According to
  your saved docs" claim; the honest wrapper ("— that is what I have learned")
  keeps sequence length without fabricating a source.
- **F62 CLOSED** — (a) the compute router now recognizes quantity-purchase
  shapes ("buy 3 … how much"), and (b) any computational ask the tool cannot
  run carries a compute_caution with the sources' raw numbers instead of
  letting confident mental arithmetic stand alone. Live on Chidi's real pack:
  "if customer buy 3 tecno spark 20, how much be that?" → route compute_tool,
  ANSWER: total_cost = **456000** — the correct 3 × 152,000, executed by the
  sandboxed tool. The campaign's central weakness (numbers under
  transformation) now either computes exactly or warns loudly with the truth
  attached.

Final suite: 805+ passed.
