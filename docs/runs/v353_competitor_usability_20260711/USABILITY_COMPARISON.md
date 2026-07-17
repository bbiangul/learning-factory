# v353 usability comparison: Learning Factory, Hermes Agent, and OpenClaw

Date: 2026-07-11

## Question

Which product has better usability, especially for a nontechnical owner who
wants an assistant that becomes better through day-to-day teaching?

## Method and evidence boundary

This is not a symmetric hands-on benchmark.

- Learning Factory was exercised end to end in the in-app browser on a fresh
  workspace. The test covered workspace creation, saving a fact, correcting an
  answer, re-asking, a practice rollback, saved checks, the progress ledger, a
  mobile viewport, and browser-console errors. The result is recorded in
  `../v352_nontechnical_ui_ux_20260711/UX_EVALUATION.md`.
- Hermes Agent and OpenClaw were evaluated from their current official product
  documentation and repositories. They were not installed or connected to paid
  model providers in this run. Their scores are therefore a product/documentation
  audit, not a claim that their complete live flows were reproduced here.

The products also make different promises. Hermes Agent and OpenClaw are broad
agent shells around selectable models. Learning Factory is a narrower research
product intended to prove measurable capability acquisition by a small local
core. Treating all persistent memory as model learning would make the comparison
misleading.

Official sources consulted:

- [Hermes Agent repository](https://github.com/NousResearch/hermes-agent)
- [Hermes quickstart and Desktop installer](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/getting-started/quickstart.md)
- [Hermes skills guide](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/guides/work-with-skills.md)
- [Hermes web dashboard](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/web-dashboard.md)
- [Hermes security guide](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/security.md)
- [OpenClaw getting started](https://docs.openclaw.ai/start/getting-started)
- [OpenClaw Control UI](https://docs.openclaw.ai/control-ui)
- [OpenClaw memory overview](https://docs.openclaw.ai/concepts/memory)
- [OpenClaw Skill Workshop](https://docs.openclaw.ai/tools/skill-workshop)
- [OpenClaw exec approvals](https://docs.openclaw.ai/tools/exec-approvals)

## What each product means by learning

| Product | Persistent mechanism | What the user experiences | Does it prove tiny-model internalization? |
|---|---|---|---|
| Learning Factory | notes/retrieval, exact corrections, verified symbolic skills, and gated LoRA adapters | explicit teaching, correction, practice, checks, deployment or rollback | Sometimes. Only retrieval-off, disjoint evaluation of an adapter supports this claim; notes and corrections do not. |
| Hermes Agent | curated memory, session search, user profile, and agent-authored procedural skills | the agent remembers the owner and offers to save successful workflows as skills | No by itself. These are persistent context and procedures used by the selected underlying model. |
| OpenClaw | plain Markdown memory, memory search, optional dreaming/consolidation, and governed skill proposals | the assistant remembers facts, distills notes, and can turn a conversation into a reviewable skill | No by itself. These mechanisms improve future context and procedure selection without demonstrating changed base-model weights. |

Hermes and OpenClaw have real adaptive value. The distinction is attribution:
they make a capable model better equipped with saved context and procedures;
Learning Factory is attempting to show that a weak local core itself acquired a
new capability. The latter is a harder claim and is not yet broadly proven by
this repository.

## Usability scorecard

Scores are 1 (poor) to 5 (excellent) for the stated nontechnical-owner audience.
They measure product usability, not model intelligence.

| Dimension | Learning Factory | Hermes Agent | OpenClaw | Reason |
|---|---:|---:|---:|---|
| First-run setup | 2 | 3 | 3 | All still require local installation and a model/provider decision. OpenClaw has the clearest guided CLI onboarding and opens its dashboard at the end. Hermes recommends a downloadable Desktop installer on macOS and Windows, then guides provider selection; its Linux and advanced paths still expose the shell. Learning Factory asks the owner to clone a repository and run Python/Uvicorn. |
| Immediate daily usefulness | 2 | 4 | 5 | OpenClaw and Hermes offer broad tools, automations, and messaging channels. Learning Factory is intentionally narrow and has no mature phone/channel story. |
| Teaching discoverability | 5 | 4 | 3 | Learning Factory puts Teach, Correct, Practice, and Progress in the primary navigation. Hermes often offers to preserve a successful workflow. OpenClaw supports “remember this” and `/learn`, but its learning machinery is less central to the ordinary chat surface. |
| Feeling of accumulation | 5 | 4 | 4 | Learning Factory visibly increments notes, corrections, checks, and practiced abilities. Hermes compounds memory and skills during work. OpenClaw exposes durable notes, skill proposals, and a Dream Diary, but these are more operator-oriented concepts. |
| Evidence and claim clarity | 5 | 2 | 3 | Learning Factory says what changed, how it was checked, and what remains unproven, and uses `Not measured` rather than an invented score. Neither competitor's default loop independently tests whether a newly saved memory or skill transfers to disjoint tasks. OpenClaw gains a point for plain files, reviewable dreaming output, and governed proposals. |
| Correction and rollback | 5 | 3 | 4 | Learning Factory applies an owner correction immediately, creates a saved check, and keeps the previous adapter when practice fails. Hermes supports editing memory and updating skills but does not present a comparable learning receipt or independent promotion gate. OpenClaw's Skill Workshop has inspect/apply/reject/quarantine and rollback metadata. |
| Learning-state inspectability | 5 | 3 | 4 | Learning Factory's capability ledger uses owner language. Hermes can browse and toggle skills, but its dashboard is still largely an administration surface. OpenClaw explicitly stores memory as editable Markdown and exposes skills, sessions, tasks, dreams, and approvals in Control UI. |
| Long-running work UX | 2 | 4 | 5 | Learning Factory admits that practice may take hours but still needs durable checkpoints, reliable time estimates, and restart recovery. Hermes supports background work and schedules. OpenClaw has a live task ledger, cancellation, sessions, cron history, and failure states. |
| Safety/control UX | 3 | 4 | 4 | Learning Factory has bounded evaluators and automatic rollback, but not a mature system-wide permission center. Hermes has approval modes, command scanning, secret filtering, and URL protections. OpenClaw has device pairing and editable execution allowlists/approval policies, though safe defaults still require an informed operator. |
| Mobile and channel reach | 1 | 5 | 5 | Hermes and OpenClaw support major messaging channels. Learning Factory currently offers a responsive local web page only. |

The arithmetic average is useful only as a warning against a single universal
winner: Learning Factory 3.5, Hermes Agent 3.6, OpenClaw 4.0. The dimensions do
not have equal importance for every user.

## Verdict by job

### Best general personal-assistant usability: OpenClaw

OpenClaw is the strongest overall product surface. Its guided onboarding,
Control UI, sessions, channels, tasks, skills, schedules, device pairing, and
approval controls form the most complete daily operating system. It is the best
choice if “usable” means the owner can talk to an agent from anywhere and let it
do many kinds of work.

Its weakness for this project's thesis is that persistence can look like
learning without demonstrating internalized capability. `MEMORY.md`, daily
notes, search, dreaming, and skills can make future responses much better, but
the ordinary user is not shown a clean ablation answering: “Could the core now
do this without retrieving the lesson?”

### Best self-improving-agent feeling: Hermes Agent

Hermes communicates the closest competitor narrative: it grows with the user,
curates memory, searches past conversations, builds a user model, creates skills
after complex work, and improves skills when they are used. This gives it a
stronger organic apprentice feeling than a settings-heavy automation platform.

Its weakness is epistemic UX. A saved or updated skill is treated as useful
procedural memory, but the owner does not receive Learning Factory's explicit
receipt separating “saved,” “works on the example,” “transfers to new cases,”
and “changed the model.” Its dashboard also exposes more than 150 configuration
fields and embeds a terminal UI for chat, which makes it a power-user product
before it is a final-consumer product.

### Best teach-and-prove-learning UX concept: Learning Factory

For the narrow question “Can a nontechnical owner teach this system and see
honest evidence of what improved?”, Learning Factory now has the best information
architecture. Teach, Correct, Practice, and Progress match the owner's mental
model. Learning receipts and the capability ledger make accumulation visible,
and a failed practice round visibly keeps the previous version.

This is not the same as being the best product today. It loses badly on setup,
utility breadth, channels, background-job resilience, and real-world maturity.
Most importantly, the repository's latest real public-repository experiment did
not show transferable coding improvement. The UX is currently more convincing
than the generality of the learning engine behind it.

## The nontechnical-user answer

For a final nontechnical user today:

1. Choose OpenClaw for a capable personal assistant that works across channels.
2. Choose Hermes for a power-user agent that visibly accumulates memory and
   reusable workflows.
3. Choose Learning Factory only to evaluate or develop the stronger proposition:
   an owner-taught small local core whose improvement is measured and reversible.

Learning Factory should not copy the competitors' breadth yet. It should copy
their onboarding and operational polish while protecting its own differentiator:
truthful attribution of what was merely saved, what was verified as a reusable
tool, and what was actually learned by the model.

## Highest-value follow-up

Build a first-run **Teach me your work** journey before adding more agent tools:

1. Replace clone/Python/Uvicorn setup with one signed desktop installer or a
   hosted local-runtime launcher.
2. Ask three owner questions: what work they do, one thing the assistant should
   know, and one example of a correct result.
3. Produce the first learning receipt in under five minutes.
4. Automatically create one withheld variation and ask the owner to approve it
   as a challenge before any practice.
5. Put a compact **What I learned** drawer inside chat, with edit, forget, test,
   and undo controls.
6. Make long practice resumable and show stage, elapsed time, realistic range,
   and safe-to-close state.
7. Add a phone/channel surface only after the same teaching receipt and evidence
   semantics can be preserved there.

The target experience is: OpenClaw's first-run competence, Hermes's accumulating
apprentice feeling, and Learning Factory's evidence discipline.
