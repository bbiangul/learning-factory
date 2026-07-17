# Teaching the Learning Factory — API guide for agents and harnesses

This document is written for **LLM agents** (Claude Code, Codex, or any
harness that can call HTTP) acting as a **teacher** for a running Learning
Factory. You bring knowledge; the factory's own gates decide what sticks.

Base URL: the running server, e.g. `http://127.0.0.1:8742`. All bodies JSON.

## The teach loop (the recipe)

```
1. CREATE or find a workspace          POST /packs {"name","occupation"}     -> {id}
2. PROBE what it knows                 POST /packs/{id}/ask {"question","mode":"ask"}
     read `grounding.level`:  your_documents / your_corrections /
     trained_weights / general_knowledge / none  <- gaps are "none"/"general"
3. TEACH facts and procedures          POST /packs/{id}/learn-content
     {"items":[{"text":"..."}], "auto_train": false,
      "provenance": "frontier_teacher"}          <- ALWAYS declare who you are
4. VERIFY by asking back               POST /packs/{id}/ask ... 
     expect grounding "your_documents" + the fact cited; expect
     `number_warning` absent (numbers are checked against sources)
5. CORRECT what came back wrong        POST /packs/{id}/correct
     {"question","correction"}                   <- corrections are pinned
6. TRAIN into weights (optional)       POST /packs/{id}/train-rounds {"rounds":2}
     poll GET /packs/{id}/train-progress until done:true — the merit gate
     deploys ONLY on measured improvement and rolls back honestly
7. PROVE internalization               POST /packs/{id}/ask
     {"question", "mode":"ask", "closed_book": true}   <- weights only,
     no retrieval: this is the amnesia-proof test of what was truly learned
```

## Rules a good teacher follows

- **Declare provenance.** Content you teach is `"provenance": "frontier_teacher"`
  — it ranks below the owner's own documents and corrections by design. Never
  impersonate the owner (`"owner"` provenance is theirs).
- **Teach self-contained facts.** One fact per item, phrased to stand alone
  ("The X fee is 12 euros."), not conversation fragments. Multi-line documents
  are fine as single items.
- **Verify with the ask-back, trust the gates.** The factory supersedes stale
  facts (restatements auto; paraphrases user-confirmed), guards numbers, and
  gate-checks training. If your teaching didn't stick, the response tells you
  why (`routed`, `filed_under`, `replace_suggestions`, gate status).
- **Don't teach secrets or credentials.** Content containing API keys is
  refused at teach time.
- **Respect the tools lane.** Teaching "call http://host/api?x={x} and read
  the y field" creates an EXECUTABLE tool (host-pinned, read-only files,
  sandboxed) — only teach endpoints the owner told you about.

## Response fields you should read

| Field | Meaning |
|---|---|
| `grounding.level` | where the answer came from (see step 2) |
| `teach_suggestion` | the factory itself thinks this turn was teachable |
| `number_warning` | a number in the answer is in NO source — treat as suspect |
| `replace_suggestions` | your teaching may replace an older fact — the OWNER confirms, not you |
| `filed_under` | which lanes your teaching landed in |
| `train-progress.rounds[].gate_status` | deployed / rolled_back / no_examples — honest per round |

## One-shot example (curl)

```bash
PID=$(curl -s -X POST $B/packs -d '{"name":"clinic","occupation":"clinic"}' \
      -H 'Content-Type: application/json' | jq .id)
curl -s -X POST $B/packs/$PID/learn-content -H 'Content-Type: application/json' \
  -d '{"items":[{"text":"Standard consultation is 45 minutes and costs 60 euros."}],
       "auto_train": false, "provenance": "frontier_teacher"}'
curl -s -X POST $B/packs/$PID/ask -H 'Content-Type: application/json' \
  -d '{"question":"how long is a standard consultation?","mode":"ask"}'
# -> expect: "...45 minutes... [1]" with grounding.level = "your_documents"
```

The reverse direction (the factory escalating to a frontier teacher on its
own gaps) is mode 2: set `LEARNING_TEACHER_API_KEY` (+ optional
`LEARNING_TEACHER_MODEL`) and the product offers a consent-gated "Ask my
teacher" on no-grounds answers; the teacher's answer is labeled 🎓 and can be
learned locally in one click — escalate once, own it forever.
