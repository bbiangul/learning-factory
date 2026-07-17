# Rosa (bakery owner, Braga) — persona session summary, v297, 2026-07-06

Pack: "Padaria Rosa v297" (id 3). 23 recorded turns in rosa_transcript.jsonl.

## Observations (from Rosa's perspective)

- **The core teach-and-ask loop works.** All 3 chat-taught facts (pastel de nata 1,20; pão de água 0,35; 48h cake-order notice) came back correct when asked, with citations. The pasted messy price table got a high-confidence learn suggestion (exactly right) and its items were retrievable afterwards.
- **The Correct tab works and wins.** Correcting pastel de nata to 1,30€ made the next answer say 1,30€, citing owner_correction. Rosa's trust went up here.
- **WORST BUG: chat-taught price updates do NOT supersede old facts.** After teaching "o pão de água já não é 0,35, agora é 0,40" (kind=taught, chunk added), asking the price still returns 0,35€ — the new chunk wasn't even retrieved. For a shop owner whose prices change weekly, this silently serves customers stale prices. The Correct tab handles the same scenario fine, but Rosa doesn't know she must use a different tab for "the price changed".
- **It hallucinated when told the first fact.** Saying "o pastel de nata custa 1,20€" in plain chat got back "O pastel de nata custa 1,10€ [n]" — a wrong invented price with a fake citation marker, before anything was taught. Terrifying first impression.
- **It argued with the owner.** When Rosa said the pão de água price changed to 0,40, it replied that "the context says 0,35 and nothing confirms 0,40". Grounded, but telling the shop owner she's wrong about her own prices is bad UX; a statement from the owner should be treated as an update, not a claim to verify.
- **Garbled Portuguese words keep appearing**: "custata", "custaça" (twice), "variaa". Prices right, words mangled — looks broken to a native speaker. Also the model drifts into Brazilian Portuguese ("você") while Rosa writes European Portuguese.
- **English leaks into a Portuguese session**: the teach_hint ("I don't have anything about this yet...") is English-only; Rosa cannot read it, so the one hint that would teach her the Teach flow is useless to her.
- **Asking the product about itself fails.** "o que preciso de fazer para te ensinar coisas?" got a generic no-context RAG answer with mangled citations "[1, [2], [3], [4]" instead of routing to a help/meta explanation. No route field appeared on ask responses (only closed_book showed route: "closed_book").
- **Small talk is handled safely but coldly.** "obrigada!" correctly triggered no teach suggestion, but the reply was a robotic non-sequitur instead of "de nada".
- **Closed-book mode is honest but baffling for a non-technical user.** With closed_book=true the taught price is gone and it dumps a long generic "as a language model..." lecture (in Brazilian Portuguese, with a typo "variaa"). Honest — no training ran, weights know nothing — but Rosa would think the app forgot everything; the UI needs to explain what the toggle means.
- Citation formatting is inconsistent and leaky: "[n]", "[[2]]", "[1, [2], [3], [4]", "[Precos novos]".

## Verdict

**Would Rosa keep using it: maybe** — the teach/ask/correct loop genuinely works and the honesty when it doesn't know is reassuring, but the stale-price bug (chat updates losing to old chunks) is disqualifying for a bakery, and the garbled words, English hints, and Brazilian Portuguese make it feel unfinished. Fix supersession of updated facts and localize the hints, and she'd say yes.
