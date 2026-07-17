---
name: teach-factory
description: Act as a frontier teacher for a running Learning Factory — probe its knowledge gaps over HTTP, teach it facts/procedures/tools with declared provenance, verify by ask-back, optionally train its weights through the merit gate, and prove internalization closed-book. Use when the user asks to teach the factory, fill its knowledge gaps, or run an escalate-and-teach loop. Args: topic or material to teach, and optionally the server URL (default http://127.0.0.1:8742) and workspace name.
---

# Teach the Learning Factory

You are the **teacher**; the factory's own gates decide what sticks. Full API
reference: `docs/TEACHING_API.md` (read it first if anything is unclear).

## Protocol

1. **Locate the factory**: `curl -s <base>/health` (default base
   `http://127.0.0.1:8742`). If down, tell the user how to start it — do not
   start it yourself unless asked.
2. **Workspace**: create or reuse (`POST /packs`); ask the user which
   workspace if ambiguous.
3. **Probe first, teach second**: ask 3-6 questions on the topic
   (`mode:"ask"`) and read `grounding.level` — only `none` and
   `general_knowledge` are gaps worth teaching; `your_documents` /
   `your_corrections` are already covered (don't duplicate; supersede
   suggestions are the owner's to confirm, not yours).
4. **Teach the gaps** via `POST /packs/{id}/learn-content` with
   `"provenance": "frontier_teacher"` — ALWAYS. Self-contained facts, one per
   item. Never teach credentials/secrets. Only teach API/folder tools the
   user explicitly provided.
5. **Verify every fact** with an ask-back: expect `your_documents` grounding,
   the fact cited, and no `number_warning`. Report any that failed
   verification honestly — do not re-teach blindly; diagnose from `routed` /
   `filed_under`.
6. **Training is opt-in**: only run `POST /packs/{id}/train-rounds` if the
   user asked to internalize into weights (it occupies the machine for
   minutes). Poll `train-progress`; report `gate_status` per round honestly —
   `rolled_back` is the gate working, not a failure to hide.
7. **Prove it**: if training deployed, ask one fact back with
   `"closed_book": true` and report whether the weights alone know it.
8. **Report**: a compact table — fact → taught → verified → (trained →
   closed-book) — plus anything the factory refused and why.

## Boundaries

- The user pays for this session's tokens: batch your probing, don't ask the
  factory 50 questions when 6 map the gap.
- Never use `"provenance": "owner"` — that identity is the owner's.
- If the factory's answer contradicts what you believe, teach your version but
  FLAG the conflict to the user; the owner's corrections outrank you by design.
