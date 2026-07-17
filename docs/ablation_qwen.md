# Ablation matrix (backlog #6)

Lawyers | unsloth/gemma-3-4b-it | judge Qwen/Qwen2.5-7B-Instruct | 3 held-out tasks

Rubric scores per condition (text levers; the TOOLS/file lever is measured separately).

| condition | mean rubric score |
|---|---:|
| base | 0.401 |
| skill | 0.433 |
| rag | 0.412 |
| lora | 0.320 |
| skill_rag | 0.459 |
| full | 0.410 |

**Marginal contributions (text levers):**
- skill (base→skill): +0.032
- RAG (base→rag): +0.011
- LoRA (base→lora): -0.081
- skill+RAG over skill (skill→skill_rag): +0.026
- LoRA on top of skill+RAG (skill_rag→full): -0.049

Reading: a lever is real only if it lifts the score; LoRA's two deltas test whether
the adapter adds anything beyond skill+RAG (the seed study found it overfits — expect ≤0).
