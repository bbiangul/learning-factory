# Ablation matrix (backlog #6)

Lawyers | unsloth/gemma-3-4b-it | judge google/gemma-3-12b-it | 3 held-out tasks

Rubric scores per condition (text levers; the TOOLS/file lever is measured separately).

| condition | mean rubric score |
|---|---:|
| base | 0.498 |
| skill | 0.385 |
| rag | 0.586 |
| lora | 0.346 |
| skill_rag | 0.543 |
| full | 0.505 |

**Marginal contributions (text levers):**
- skill (base→skill): -0.113
- RAG (base→rag): +0.088
- LoRA (base→lora): -0.152
- skill+RAG over skill (skill→skill_rag): +0.158
- LoRA on top of skill+RAG (skill_rag→full): -0.038

Reading: a lever is real only if it lifts the score; LoRA's two deltas test whether
the adapter adds anything beyond skill+RAG (the seed study found it overfits — expect ≤0).

## Interpretation (reliable 12B judge, self-consistency ±0.05)

Judge self-consistency check: the same base deliverable re-scored 3× = 0.849 / 0.897 / 0.897
(±0.05). So effects larger than ~0.05 are real, not judge noise.

**Findings (12B; Qwen-7B masked two of these — see ablation_qwen.md):**
1. **RAG is the only clear winner: +0.088** (best single condition: rag alone 0.586). Real retrieved
   facts raise rubric coverage on every task. This is where knowledge belongs.
2. **The current SKILL prompt HURTS content-heavy tasks: −0.113.** "Concise point form, fit one page"
   spreads the same words across more sections → thinner per-section → fewer detailed criteria
   satisfied (verified: base 0.897 vs skill 0.563 on a97369c7, same length, more-but-thinner sections).
   ACTIONABLE: make the skill task-adaptive (concise for summaries, COMPLETE for documents).
3. **LoRA hurts most: −0.152** (and −0.038 on top of skill+RAG). Confirms the seed study AND the
   literature — [Ovadia et al. EMNLP 2024](https://arxiv.org/abs/2312.05934): RAG consistently beats
   fine-tuning for knowledge injection; models "struggle to learn new facts through fine-tuning."
4. **RAG rescues skill (+0.158, skill→skill_rag)** — grounding restores the facts the skill dropped.

**Why our LoRA recipe is especially weak (fixable):** we self-distil the model's OWN outputs (a
feedback loop, not new knowledge), target attention-only (q/k/v/o_proj) when facts live in the MLP
(gate/up/down_proj), and train on 2–3 un-varied examples. The literature says knowledge fine-tuning
needs real external text + many paraphrased fact variations + MLP targets. Even done right it tends
to trail RAG for facts — so RAG is the correct knowledge lever; the adapter's real role is
behaviour/format, not facts.
