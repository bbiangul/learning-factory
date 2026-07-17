# v352 nontechnical learning UX evaluation

## Scope

This audit evaluates the rendered owner-facing workflow, not model accuracy. It
used a fresh disposable workspace and the instant local stub runtime so no prior
workspace or trained adapter was changed. The in-app browser exercised the same
FastAPI, HTML, and JavaScript surfaces shipped by the product.

The audience is a nontechnical small-business owner. The intended mental model
is an apprentice notebook: save reference material, correct mistakes, practice
on verified examples, and see exactly which abilities have earned trust.

## Implemented changes

- Replaced the overloaded **Learned** state with four separate promises:
  workspace notes, active corrections, checked tools, and practiced abilities.
- Renamed **Train** to **Practice** in the primary navigation and removed
  weights, adapter, gate, GPU, deployment, and rollback terminology from the
  primary experience.
- Added a learning receipt after saving a fact, saving a correction, and
  finishing a practice attempt. Each receipt states what changed, how it was
  checked, what works now, and what is not proven yet.
- Added a persistent capability ledger backed by a new read-only
  `/packs/{id}/learning-summary` endpoint.
- Changed an absent independent evaluation from a false **0%** to **Not
  measured**, with a direct explanation that saved correction checks are a
  different kind of evidence.
- When no independent challenge exists, practice history no longer plots an
  invented zero-score curve. It reports only the real outcome.
- Filtered failed/refusal-like model restatements out of authoritative owner
  corrections so the immediate corrected answer cannot append “I don’t know.”
- Suppressed redundant “save this” actions on answers already grounded in saved
  notes, corrections, checked tools, or practiced memory.

## Rendered journey

The browser completed this workflow:

1. Created `Aurora Repair`, a small equipment-repair workspace.
2. Entered `Our premium service plan is called AuroraCare.`
3. Explicitly clicked **Save to notes**.
4. Verified the receipt said the fact is usable with notes and is not yet proven
   in Memory-only answers.
5. Saved a correction for `What is our premium service plan called?`.
6. Verified the correction receipt created one saved check and did not claim
   transfer to similar questions.
7. Re-asked the question and received a correction-grounded answer without the
   former refusal-text contamination or a redundant save action.
8. Started practice. The candidate did not improve; the UI said **Previous
   version kept**, explained that nothing was replaced, and recommended varied
   corrections as the next step.
9. Ran saved checks: **1 of 1 passed**, with an explicit warning that this does
   not prove similar new tasks.
10. Opened Progress and observed: one workspace note, one active correction, one
    saved check, zero checked tools, zero practiced abilities, and both
    independent scores marked **Not measured**.

The same Progress surface was checked at a 390×844 viewport. Document and body
width both remained 390 px and the capability ledger collapsed to one column;
there was no horizontal overflow. The browser console reported zero errors.

## Verdict

The primary experience now communicates a coherent accumulation story without
claiming that retrieval or an exact correction is model internalization. A
nontechnical user can answer three questions directly: what was saved, what can
be used now, and what still needs proof.

Remaining limits:

- the checked-rule builder still exposes JSON examples and should become a
  guided field-and-example form for a fully nontechnical product;
- the real multi-hour LoRA path was not repeated through browser clicks in this
  audit; its underlying production path was tested elsewhere;
- the product still needs a guided way for an owner to create independent
  challenge questions without accidentally training on them;
- long-running practice needs durable process checkpoints, time estimates, and
  restart recovery before it feels dependable outside a laboratory setting.

This is a UX improvement and truthfulness result, not new evidence that the
cognitive core has achieved general real-domain learning.
