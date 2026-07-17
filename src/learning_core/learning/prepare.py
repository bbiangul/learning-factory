"""Data preparation for the automatic learning pipeline (docs/automation_design.md, Phase B).

After the router (`router.py`) assigns content to a lane, this module turns it into the right form:
  rag/agentic_rag → chunks for the retrieval store
  skill           → a markdown skill
  weights         → LoRA TRAINING EXAMPLES, built with the VALIDATED recipe (the knobs are pending
                    the weights-lane study, docs/weights_lane_study.md; defaults = best-known-so-far).

The weights path is the important one: it encodes everything we learned about *ideal data
preparation* — format (completion, NOT Q&A → Q&A teaches fact-dumping), quantity (augment few
exemplars up to a target), and which content is an exemplar vs. needs distillation.
"""
from dataclasses import dataclass, field


@dataclass
class WeightsRecipe:
    """The validated data+technique recipe for the weights lane (finalised by the weights-lane study).
    Defaults are best-known-so-far; the study (Phase 2) sets the optimal values."""
    target_modules: tuple = ("q_proj", "k_proj", "v_proj", "o_proj",
                             "gate_proj", "up_proj", "down_proj")   # +MLP for knowledge content
    rank: int = 16
    epochs: int = 3
    lr: float = 1e-4
    target_examples: int = 120          # augment up to this many diverse representations
    fmt: str = "completion"             # 'completion' (input="") not 'qa' — Q&A overfits to fact-dumping
    augment: bool = True                # paraphrase / entity-connection augmentation for quantity
    paraphrases_per_item: int = 3


def _is_exemplar_deliverable(text: str) -> bool:
    """A full deliverable (memo/note/agreement/report) directly teaches the domain's way-of-working;
    short guidance text needs distillation into exemplars."""
    import re
    return len(text.split()) > 120 or bool(re.search(
        r"\b(memorandum|agreement|soap note|executive summary|dear |sincerely|whereas|re:)\b", text, re.I))


def _chat(llm, prompt):
    # use the model's chat template when present; fall back to the raw prompt for backends
    # without a tokenizer (e.g. StubLLM, cloud OpenRouterLLM) so preparation never crashes.
    tok = getattr(llm, "tok", None) or getattr(llm, "tokenizer", None)
    if tok is None or not hasattr(tok, "apply_chat_template"):
        return prompt
    return tok.apply_chat_template([{"role": "user", "content": prompt}],
                                   tokenize=False, add_generation_prompt=True)


def prepare_weights_examples(content_items, llm, recipe: WeightsRecipe = None) -> list:
    """Turn weights-lane content into training examples via the recipe.
    `content_items`: list of {"text": ..., "prompt": optional task prompt}.
    Returns [{"input", "ideal_output"}] in the recipe's format, augmented to `target_examples`."""
    recipe = recipe or WeightsRecipe()
    examples = []
    seeds = []   # (input, output) seeds before augmentation

    for item in content_items:
        text = item.get("text", "").strip()
        if not text:
            continue
        if _is_exemplar_deliverable(text):
            # the deliverable IS the way-of-working — train to reproduce it (completion) or as
            # (task → deliverable) when a prompt is provided
            seeds.append((item.get("prompt", ""), text))
        else:
            # guidance/style text → self-distil an exemplar that FOLLOWS it (gen needs the model)
            if llm is not None:
                out = llm.generate(_chat(llm, f"Following this domain guidance, write one short "
                                   f"exemplary deliverable that demonstrates the structure, reasoning, "
                                   f"and register described:\n{text[:1200]}"), max_new_tokens=500)
                seeds.append(("", out))
            else:
                seeds.append(("", text))

    # base seeds → examples in the chosen format
    for inp, out in seeds:
        examples.append({"input": inp if recipe.fmt == "qa" else "", "ideal_output": out})

    # AUGMENT to the target quantity (paraphrase each seed — many diverse representations, the
    # EntiGraph lesson) — only with a model available
    if recipe.augment and llm is not None and examples:
        i = 0
        while len(examples) < recipe.target_examples and i < len(seeds) * recipe.paraphrases_per_item:
            _, out = seeds[i % len(seeds)]
            para = llm.generate(_chat(llm, f"Rewrite the following in a different style while "
                                f"preserving all substance and structure:\n{out[:1000]}"),
                                max_new_tokens=500)
            examples.append({"input": "", "ideal_output": para})
            i += 1
    return examples[:recipe.target_examples]


def prepare(lane: str, content_items, llm=None, recipe: WeightsRecipe = None) -> dict:
    """Dispatch routed content to the right preparation. Returns a descriptor of what was prepared
    (the Engine then ingests/trains accordingly)."""
    if lane in ("rag", "agentic_rag"):
        texts = [c.get("text", "") for c in content_items if c.get("text")]
        return {"lane": lane, "action": "ingest", "chunks": texts}
    if lane == "skill":
        md = "\n\n".join(c.get("text", "") for c in content_items if c.get("text"))
        return {"lane": "skill", "action": "write_skill", "markdown": md}
    if lane == "weights":
        ex = prepare_weights_examples(content_items, llm, recipe)
        return {"lane": "weights", "action": "train_lora", "examples": ex,
                "recipe": (recipe or WeightsRecipe()).__dict__}
    return {"lane": "rag", "action": "ingest", "chunks": [c.get("text", "") for c in content_items]}
