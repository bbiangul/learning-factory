# v239 Owner-Session Simulation — Product Defects Found and Fixed

Date: 2026-07-01/02. The simulated 2h nontechnical-owner session (IT/programming
domain, real `google/gemma-4-E4B-it`, product `Engine` surface) was built to
verify the system "behaves as we expected, changing weights, ingesting data
across the other layers, playing in the playground." Before completing once, it
caught four real defects — three in the product, one in the session harness.
This is the strongest argument for the session methodology itself.

## F1. Champion adapter did not survive restart (product, fixed)

- Symptom: `promote_champion` persisted the champion in the adapter registry,
  but a restarted `Engine` never reloaded it — deployed weights silently
  reverted to base on every reboot.
- Caught by: stub dry-run, expectation `E4b_champion_state_persisted: FAIL`.
- Fix: `Engine._restore_champion_adapter()` at boot
  (`src/learning_core/engine.py`). Suite 636/636.

## F2. Product trainer could not train LoRA on Gemma 4 at all (product, fixed)

- Symptom: `PeftTrainer` suffix targets (`q_proj`...) matched Gemma 4's
  non-Linear `Gemma4ClippableLinear` wrappers -> `ValueError` inside
  `learn()`/`train_and_gate`. The trial scripts had a private workaround
  (`language_lora_targets`); the product path crashed.
- Caught by: first real session run, crash at minute ~10 (see
  `crashed_attempt1_ledger.jsonl` + console log).
- Fix: conservative target resolution in `PeftTrainer.train` — only when a
  suffix target hits a non-Linear wrapper, resolve to true Linear paths,
  preferring the text decoder (`src/learning_core/learning/trainer.py`).

## F3. Engine prompted instruct models without their chat template (product, fixed)

- Symptom: every Engine answer path (`chat`, `ask`, `measure`, repair-free
  generation) fed raw completion prompts to an instruction-tuned model.
  Outputs began with stray tokens, drifted across tasks (a request for
  `parse_duration` returned an incident postmortem), and 27 playground rounds
  verified only 2/162 coding attempts.
- Evidence of magnitude: on the SAME frozen held-out set and model, the
  pre-fix baseline was 0.075 (whole-system) / 0.075 (weights-only)
  (`attempt2_ledger_96min.jsonl`); after the fix the untrained baseline is
  0.575 / 0.600 (`session_ledger.jsonl`). The bug was costing ~0.5 absolute
  score before any learning began.
- Fix: `TransformersLLM._render_chat` applies the tokenizer chat template with
  a double-templating guard so already-rendered callers (trial scripts) are
  untouched (`src/learning_core/llm/gateway.py`).

## F4. Harness: convention-following code failed on a missing dependency (harness, fixed)

- Symptom: the domain conventions say "log with the structured logger"; the
  model dutifully `import structlog`; the test sandbox lacked it, so correct
  functions scored 0 on ImportError.
- Fix: sandbox `structlog` stub in the session harness so code is judged on
  its logic (`scripts/simulate_owner_session_it_domain.py`).

## F5. Training-example accumulation is unbounded and undeduplicated (product, mitigated in-session)

- Symptom: 26 playground rounds re-staged verified attempts for the same 6
  practice prompts -> 194 rows in `adapter_training_example`. Every
  `train_and_gate` call trains on ALL rows, so each learning cycle in a
  long-lived session gets slower and more memory-hungry than the last
  (~10 minutes of training per gate attempt by round 26).
- In-session mitigation: dedupe keeping the newest row per distinct input
  (194 -> 7). Product fix needed: a staging policy (dedupe on insert, or a
  recency/quality-capped training window).

## F6. A crash between adapter registration and the gate decision leaves dangling 'candidate' adapters (product, mitigated in-session)

- Symptom: interrupted `train_and_gate` runs left 8 adapters registered with
  status `candidate` forever — never promoted, never rolled back. A registry
  that feeds O-LoRA prior-champion logic and operator dashboards should not
  accumulate zombies.
- In-session mitigation: mark orphaned candidates `rolled_back`. Product fix
  needed: register-then-gate should be transactional, or boot should sweep
  candidates older than the newest gate decision.

## MPS cache flush before training (product, fixed)

- Long sessions accumulate MPS allocator cache from generation; the training
  spike on top repeatedly killed the process (four consecutive kills at
  `train_and_gate`). `PeftTrainer.train` now flushes the MPS cache before the
  optimizer loop; the gate completed on the next attempt.

## F7. Content routing is generation-sensitive and starved the RAG lane (product, open)

- Symptom: after the chat-template fix (F3), the router's LLM tiebreak began
  classifying the uploaded handbooks as STYLE/PROCEDURE: conventions, API
  guide, and the memo routed to `weights`, runbook and facts to `skill`, and
  ZERO items to `rag`/`agentic_rag` — the opposite of the project's own
  routing thesis (exact facts belong in retrieval). Retrieval only worked at
  all because the skill lane also stores a retrievable chunk and the interview
  context is embedded.
- Caught by: expectation `E1_docs_routed_to_rag: FAIL` in the completed
  session; routing decisions in `session_ledger.jsonl` (P1).
- Status: FIXED (2026-07-02). `Engine.learn` now dual-ingests substantive
  skill/weights-routed documents into the retrieval store
  (`applied["rag_reference"]`): the lane decides the specialized treatment,
  but reference material is always retrievable. Suite 636/636; the session's
  `E1_docs_routed_to_rag` expectation passes.
- Quantified impact (v240 segment-A revalidation,
  `docs/runs/v240_owner_session_f7_revalidation_20260702/`): with the fix,
  the same owner uploads move the frozen held-out set from 0.60 to 0.79
  whole-system (+0.19; weights-only flat at 0.6 as expected) and the locked
  bench from 0.167 to 0.917 — versus NO after-docs lift in v239. The largest
  in-session learning effect measured in this campaign, recovered by one
  routing fix that the session methodology exposed.

## F8. Temperature-0 generation silently sampled (product, fixed — found by the v245 legal session)

- Symptom: with `temperature=0`, the gateway omitted sampling args, so
  `model.generate` fell back to the model's shipped generation_config — which
  for Gemma 4 enables sampling. Every "deterministic" evaluation in the
  sessions was actually stochastic (explains repeated-baseline variance,
  e.g. 0.55 vs 0.625 on identical frozen tasks), and after ~100 minutes a
  NaN in bf16 logits reached `torch.multinomial` and crashed the session.
- Fix: explicitly `do_sample=False` at temperature<=0
  (`src/learning_core/llm/gateway.py`). Suite 636/636.

## Also observed (honest behavior, not defects)

- Retrieval-context distraction: with keyword retrieval, coding prompts pulled
  incident/interview chunks and the weak base sometimes followed the context
  instead of the request (pre-F3 this was rampant; post-F3 magnitude TBD in the
  completed session).
- The training gate worked as designed under weak signals: the second adapter
  (trained on distilled exemplars + few verified examples) was measured and
  ROLLED BACK rather than deployed (`attempt2_ledger_96min.jsonl`, minute 42).

## Method note

The kills that interrupted long runs motivated a segmented, resumable session
design (`--segment a|b|c` + `session_state.json`), which is itself the right
production shape: a learning session must tolerate interruption at any point
and resume from persisted state.
