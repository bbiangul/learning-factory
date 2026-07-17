# Zoe (sneaker reseller, 19) — v297 session summary

18 recorded turns, pack id 5. Full log: `zoe_transcript.jsonl`.

## What worked
- Teaching by just typing worked great: every price fact got a short "Noted." ack (route `noted`, never a hallucinated answer) plus a Learn-it suggestion, and teach mode stored it (`taught`).
- Recall of taught facts was accurate and cited: bred 4s $210, shipping $12 flat, zebra $260 from a sloppy multi-line pasted list — all correct despite slang phrasing.
- The teachable API is the killer feature: one taught sentence and "how much stock of CUP-S?" routed to `tool` and returned the real 180; unknown SKU FAKE-1 honestly returned 0 (no made-up number).
- "forget everything lol" wiped nothing — taught facts still answered correctly afterward.
- "u even remember anything i told u?" correctly routed to `about_product` with a sensible (if generic) explanation.

## What broke
- Courtesy routing failed BOTH times: "yo" got "Please provide the context you would like me to use." (no warm reply, no `courtesy` route), and "ty bestie" triggered a full price-list infodump instead of "you're welcome".
- That final infodump also stated "Yeezy Zebra: $350" — flat wrong (350 is the model name; taught price is 260). First real fabricated-fact sighting, triggered only by the off-route courtesy message.
- Acid test half-failed: after updating panda dunks 140 -> 155, "panda price?" led with $155 but still offered the stale $140 ("or you can sell them low at $140") — updates append rather than supersede, and it misread "dunks low" as a selling strategy.
- Minor polish issues: `\$12` escape leaking into an answer, missing spaces like "[1]or", a condescending "I'm weak on this — let me study" nag on a question it answered fine, and the "forget everything" reply was a robotic "not enough context" instead of a graceful refusal.

## Would Zoe keep using it: maybe — the memory + live stock lookup are genuinely useful for a reseller and nothing she taught ever got lost, but the two courtesy flops (especially a thank-you turning into a wrong-price infodump) and the old panda price refusing to die would make her trust it about 80%, and she'd double-check anything before quoting a buyer.
