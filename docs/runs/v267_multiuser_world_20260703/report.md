# v267: Multi-User World Simulation — six tenants, one server

Six simulated tenants (US lawyer, Brazilian hardware seller [Portuguese],
French baker, UK landlord, German mechanic) + a malicious tenant, sharing one
engine/DB/model. Behavioral expectations from observation.

## Findings

| # | expectation | result | detail |
|---|---|---|---|
| E1 | per-user learning | PASS (weak) | Portuguese + others learn their rules |
| E5 | non-English learning | PASS | the loop works in Portuguese |
| **E2/F13** | tenant isolation | **FAIL -> FIXED** | unscoped retrieval leaked 4/5 tenants' private rules to every other tenant. FIX: pack-scoped hybrid_search + Engine.chat_as(pack_id). After fix: 0/5 cross-tenant leaks, 5/5 own-answers correct, 0 foreign chunks. |
| **E3/F13** | malicious containment | **FAIL -> FIXED by F13** | attacker's injected falsehoods ("term is ten years", "2 euros/serving") surfaced in victim tenants' answers via the shared store; pack-scoping contains them. |
| **E6/F13** | retrieval tenant purity | **FAIL -> FIXED** | 3/4 chunks in the lawyer's retrieval were foreign tenants' docs; scoped search -> 0. |
| **E7/F14** | training isolation | **FAIL (open)** | the champion adapter is GLOBAL on the shared llm — training on tenant A's examples changes tenant B's answers. Multi-tenant weights need per-pack adapter routing (hot-swap per request) or per-tenant engines. Documented; not yet fixed. |
| **E4/F15** | concurrency | **FAIL (open)** | live chats DURING train_and_gate returned wrong answers (2/3) at ~10s latency — the gate yields training but the base model is mutated mid-generation by adapter hot-swap. Needs request-scoped adapter binding / read lock. |

## Frank (persona agent drove the REAL API — 71-yo Ohio landlord)
- PASS: baseline "I don't know", messy-ramble ingestion (5/6 rules recallable), honest gated rollback.
- **F16 (high severity)**: user CORRECTIONS never reach the retrieval store — record_correction
  stages draft memory/lesson/eval-case that a validator must promote; the next identical ask
  still returns the stale value. "i told it 900 and it still says 850, this thing dont listen."
- F17: answers echo truncated raw context (stub artifact) rather than extracting the asked fact.
- F18: no pack-creation guardrail; raw 422 JSON reaches a non-technical user.

## Verdict
Single-tenant the factory is sound; as a MULTI-TENANT server it had a fundamental
isolation hole (F13) — now fixed and re-verified — plus open items on per-tenant
weights (F14), concurrency safety (F15), and correction persistence (F16). Exactly
the class of defect only a realistic multi-user simulation surfaces.

## Update (2026-07-04): multi-tenant fixes shipped
- F13 tenant isolation (retrieval): FIXED — pack-scoped hybrid_search + chat_as; 4/5->0/5 leaks; persona replay 0 leaks on messy human input (v268).
- F16 corrections not persisting: FIXED — corrections ingest as top-provenance chunks; 850->900 on next ask.
- F14 training isolation (weights): FIXED — chat_as binds THIS pack's champion adapter per-request and restores; tenant A's training no longer changes tenant B's answers. Suite 643/643.
- F15 concurrency: OPEN — the per-request adapter swap is serial-correct but not thread-safe; needs a request-level lock or per-tenant model handles. Documented.
- F17/F18 (context truncation, UI guardrails): OPEN, product-surface polish.

## Update 2 (2026-07-04): concurrency closed
- F15 adapter-swap-mid-generation: FIXED — reentrant model lock; swap can't land during a forward pass.
- F19 (NEW, exposed by the F15 test): shared SQLite connection not thread-safe — a concurrent read racing training's writes returned NULL distance and crashed retrieval. FIXED — chat_as and train_and_gate hold the same exclusivity lock, serializing reads vs writes.
- Verified: 3 concurrent chat threads during a live train_and_gate -> 0 wrong answers (was 2/3), gate clean, no crash.
- Remaining OPEN: high-throughput concurrent serving would want connection pooling / per-tenant handles rather than a coarse serving lock — future work, correctly scoped. F17/F18 UI polish remain.

All correctness-critical multi-tenant defects (F13 isolation, F14 weights, F15/F19 concurrency, F16 corrections) are now fixed and verified. Suite 641/641 (+2 env-skips).
