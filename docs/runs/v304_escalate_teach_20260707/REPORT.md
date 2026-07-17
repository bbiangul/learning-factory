# v304 — Escalate-and-teach: the frontier as occasional teacher, two modes

**Bruno's design:** (1) APIs + documentation + a skill so harnesses like Claude
Code/Codex can teach the factory; (2) an env-keyed internal loop so the factory
can escalate its own gaps to a frontier model — consent-gated.

## Mode 1 — harness-as-teacher (shipped + live-validated)
- `docs/TEACHING_API.md`: the teach-loop recipe written for LLM consumption
  (probe by grounding level → teach with DECLARED provenance → verify ask-back
  → optional gated training → closed-book proof), the teacher's rules
  (never impersonate owner provenance; self-contained facts; no secrets; the
  factory's gates decide), and the response fields a teacher must read.
- `.claude/skills/teach-factory/SKILL.md`: /teach-factory runs that protocol.
- **Live validation, teacher = Claude Code itself**: probe → 🤷 gap; teach as
  frontier_teacher → filed; ask-back → "A standard consultation is 45 minutes
  [1]", grounding your_documents, number guard clean.

## Mode 2 — internal teacher (shipped; flow tested with mocked frontier)
- `LEARNING_TEACHER_API_KEY` (+ `LEARNING_TEACHER_MODEL`, default
  deepseek/deepseek-v4-pro). Absent ⇒ the feature is invisible.
- A 🤷 no-grounds answer carries a teacher SUGGESTION — never an automatic
  call: escalation spends the owner's money and sends their question to a
  third party, so the click is the consent. `/ask-teacher` returns the answer
  + a self-contained TEACH restatement + the actual cost; grounding 🎓
  "teacher", never confusable with owner data.
- One-click "Learn it locally" files the teachable fact with provenance
  frontier_teacher (ranked below the owner's documents and corrections — F10),
  so the escalation happens ONCE per gap: **escalate once, own it forever** —
  the economics of v303 applied to knowledge acquisition.
- 5 tests: env gating (409 unconfigured), suggestion-not-call, mocked flow,
  provenance persistence, TEACH-line parsing. Live frontier call pending the
  owner's key consent.

Suite: 833 passed.

---

## Addendum: mode 2 proven LIVE (owner-consented key, DeepSeek v4 Pro)

Real knowledge, real money, full cycle on the live product:

| Act | Result | Cost |
|---|---|---|
| Gap | "demurrage free time, Port of Rotterdam?" → 🤷 no-grounds + teacher chip (no silent spend) | $0 |
| Click → escalation | DeepSeek v4 Pro: "5 calendar days after discharge…", TEACH restatement including its own caveat ("confirm with the terminal/carrier") | **$0.000409 (billed)** |
| Learn locally | teachable filed, provenance frontier_teacher (skill + reference lanes) | $0 |
| Re-ask | "…5 calendar days after discharge [1, 2]" — your_documents grounding, cited, teacher chip gone | **$0, permanently** |

**Escalate once, own it forever — measured: one $0.0004 teacher call converts a
permanent gap into a €0.00002-per-answer local fact.** Known refinement noted:
on re-ask, grounding reports your_documents; the chunk's frontier_teacher
provenance is stored and ranked correctly but not yet surfaced as ancestry in
the grounding chip.
