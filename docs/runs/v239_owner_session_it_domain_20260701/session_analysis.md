# v239 Owner-Session Analysis — What 122 Instrumented Minutes Proved

Date: 2026-07-02. Session: simulated nontechnical owner, IT/programming
domain, real `google/gemma-4-E4B-it` on MPS, product `Engine` surface,
segmented/resumable across interruptions. Raw evidence: `session_ledger.jsonl`
(+ two archived earlier-attempt ledgers), `session_summary.json`,
`session_report.md`, `session.db`, `product_findings.md`.

## 1. The learning machinery works end to end on the product surface

12 of 14 distinct expectations PASS, observed live with the real model:

- Owner uploads route across layers in one `learn()` call; exemplars staged
  to the weights lane; an interview playbook induced from the owner's three
  examples (E2/E3/E4).
- The underspecified "handle the incident" request triggered specialist
  questions; the owner's answers persisted; the same request then answered
  from learned context without re-asking (E5) — and still did after a full
  engine restart (E6). Learning-vs-lookup, demonstrated on the product path.
- 26 playground rounds, 156 coding attempts, each verified by actually
  executing unit tests: 89 verified (57%), all staged as training examples;
  failures logged as episodes and mined into lessons (E9).
- 12 adapters trained and gated across the session. The promotion gate
  refused all 12 (E3/E3b) — under weak training signal the gate protected
  production every single time. Zero bad deploys in 2 hours of autonomous
  weight-training attempts is the gate doing exactly its job.
- Champion/registry state stayed consistent across restart (E4b); session
  length 122 min (E0); practice did not collapse (E7).

## 2. The honest negative: no in-session held-out lift (E8 FAIL)

The frozen 5-task held-out set stayed flat: baseline 0.55-0.625, after-docs
0.60, late-session 0.625, final 0.44 (a 5-task eval has ±0.1+ noise; the
band is flat). Why, layer by layer:

- Weights: 7 deduped examples cannot move a 4B; every adapter was correctly
  rejected. Consistent with the standing weights finding (V70, v235).
- RAG: the router starved it (finding F7) — the handbooks never entered the
  retrieval store as reference chunks, so held-out memo tasks could not cite
  what was never ingested.
- Skill/lessons: mined lessons landed in skill text/chunks and plausibly
  drive the mid/late 5/6 practice rounds, but the effect is within noise.

## 3. The biggest lift of the session came from fixing the product, not training it

On identical frozen tasks and the same model, the pre-fix product baseline
was 0.075; after the chat-template fix it is ~0.6. The batch trial scripts
always templated correctly, so only a product-surface session could catch
this. Same for the champion-reload bug, the Gemma-4 LoRA-target crash, the
MPS training-spike kills, unbounded example accumulation, and dangling
candidate adapters: seven defects (`product_findings.md`), all found by
simulating a user rather than running a benchmark.

## 4. Reading for the paper

An instrumented long-horizon owner session is a *verification instrument* for
learning systems: it (a) proved every learning-layer mechanism live, (b)
exposed seven defects invisible to batch evaluation, and (c) honestly
measured that with a weak base, tiny verified example sets, and a starved
retrieval lane, two hours of autonomous practice does not yet move a frozen
held-out set — while the promotion gate prevents every regression from
reaching production. The identified unlock order for in-session lift: fix F7
(reference docs must reach RAG), grow the verified example pool beyond
duplicates, then revisit weights.
