"""Adapter training (PRD §13 Adapter Track). Stub trainer writes an adapter artifact the
StubLLM can load; the real PeftTrainer (LoRA SFT) sits behind the same interface.

Adapters are day-0 and gated by the locked GDPval North-Star — this module only *produces*
an artifact; the controller (controller.py) decides whether to deploy it (PRD §6.5, §12)."""
from __future__ import annotations

import json
import math
import os
import re
from copy import deepcopy
from collections import Counter
from pathlib import Path
from typing import Optional, Protocol, Sequence

from ..config import Settings
from ..llm.gateway import normalize_chat_template_messages


_SCHEMA_KEYS = {
    "type", "properties", "required", "items", "enum", "const",
    "oneOf", "anyOf", "allOf", "additionalProperties", "nullable",
}


def _compact_json_schema(value):
    """Keep structural JSON-schema information and drop prose-only metadata."""
    if isinstance(value, list):
        return [_compact_json_schema(item) for item in value]
    if not isinstance(value, dict):
        return value
    return {
        key: _compact_json_schema(item)
        for key, item in value.items()
        if key in _SCHEMA_KEYS or key not in {
            "description", "title", "examples", "example", "default",
            "$comment", "deprecated", "readOnly", "writeOnly",
        }
    }


def _compact_tools_for_training(
    tools: list[dict], referenced_names: set[str] | None = None,
) -> list[dict]:
    """Retain tool choices while prioritizing schemas used by this trajectory."""
    compacted = []
    for tool in tools:
        if not isinstance(tool, dict):
            compacted.append(tool)
            continue
        function = tool.get("function")
        if not isinstance(function, dict):
            compacted.append(deepcopy(tool))
            continue
        name = function.get("name", "")
        compact_function = {"name": name}
        if referenced_names is not None and name not in referenced_names:
            # The choice remains visible to the model, but a large argument
            # schema for a tool never called anywhere in this trajectory adds
            # no supervision. Keep a valid minimal function schema.
            compact_function["parameters"] = {
                "type": "object", "properties": {},
            }
        elif "parameters" in function:
            compact_function["parameters"] = _compact_json_schema(
                function["parameters"],
            )
        if "strict" in function:
            compact_function["strict"] = function["strict"]
        compacted.append({
            "type": tool.get("type", "function"),
            "function": compact_function,
        })
    return compacted


def _abbreviate_training_text(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    if limit <= 0:
        return ""
    marker = "\n…[context shortened for training]…\n"
    if limit <= len(marker) + 2:
        return text[:limit]
    remainder = limit - len(marker)
    head = remainder // 2
    return text[:head] + marker + text[-(remainder - head):]


def prepare_mlx_chat_record(record: dict, tokenizer, max_length: int) -> tuple[dict, dict]:
    """Fit one chat row while preserving every supervised completion token.

    ``mlx-lm`` calculates a prompt offset and then right-truncates the complete
    token sequence. If the prompt alone crosses ``max_seq_length``, its loss
    mask contains zero tokens and the resulting divide-by-zero can serialize an
    all-NaN adapter. Compact verbose tool schemas and shorten only pre-target
    text until the tokenizer's own template fits; the final assistant message
    and its structured action are never edited.
    """
    prepared = deepcopy(record)
    prepared["messages"] = normalize_chat_template_messages(prepared["messages"])
    messages = prepared["messages"]
    if not messages or messages[-1].get("role") != "assistant":
        raise ValueError("MLX completion-only training requires a final assistant message")
    original_prompt_content_chars = sum(
        len(message.get("content") or "")
        for message in messages[:-1]
        if isinstance(message.get("content"), str)
    )

    def lengths() -> tuple[int, int]:
        tools = prepared.get("tools")
        full = tokenizer.apply_chat_template(
            messages, tools=tools, return_dict=False,
        )
        prefix = tokenizer.apply_chat_template(
            messages[:-1], tools=tools, add_generation_prompt=True,
            return_dict=False,
        )
        return len(full), len(prefix)

    original_full, original_prefix = lengths()
    if original_full <= max_length and original_prefix < max_length:
        return prepared, {
            "changed": False,
            "original_tokens": original_full,
            "prepared_tokens": original_full,
            "prompt_tokens": original_prefix,
            "completion_tokens": original_full - original_prefix,
            "prompt_content_chars": original_prompt_content_chars,
            "tools_compacted": False,
            "trimmed_message_indices": [],
        }

    tools_compacted = False
    referenced_tool_names = {
        str((call.get("function") or {}).get("name"))
        for message in messages
        for call in (message.get("tool_calls") or [])
        if (call.get("function") or {}).get("name")
    }
    unused_tool_schemas_compacted = 0
    unused_tools_dropped = 0
    if isinstance(prepared.get("tools"), list):
        unused_tool_schemas_compacted = sum(
            isinstance(tool, dict)
            and isinstance(tool.get("function"), dict)
            and tool["function"].get("name") not in referenced_tool_names
            for tool in prepared["tools"]
        )
        prepared["tools"] = _compact_tools_for_training(
            prepared["tools"], referenced_tool_names,
        )
        tools_compacted = True

    trimmed: set[int] = set()
    dropped: list[int] = []
    original_indices = list(range(len(messages)))
    full_tokens, prompt_tokens = lengths()

    def shorten_text(floor: int) -> None:
        nonlocal full_tokens, prompt_tokens
        for _ in range(256):
            if full_tokens <= max_length and prompt_tokens < max_length:
                return
            candidates = [
                (len(message.get("content") or ""), index)
                for index, message in enumerate(messages[:-1])
                if isinstance(message.get("content"), str)
                and len(message.get("content") or "") > floor
            ]
            if not candidates:
                return
            current_chars, index = max(candidates)
            excess_tokens = max(
                full_tokens - max_length,
                prompt_tokens - max_length + 1,
            )
            remove_chars = max(64, excess_tokens * 4)
            next_chars = max(floor, current_chars - remove_chars)
            messages[index]["content"] = _abbreviate_training_text(
                messages[index]["content"], next_chars,
            )
            trimmed.add(original_indices[index])
            full_tokens, prompt_tokens = lengths()

    # First retain a small readable head/tail from every earlier message.
    shorten_text(128)

    # Long agent traces can repeat many complete assistant-call/tool-result
    # pairs. If schemas and text compaction are insufficient, remove the oldest
    # pairs while retaining the two most recent observations and the complete
    # final assistant target. Never leave an orphaned tool result.
    for _ in range(256):
        if full_tokens <= max_length and prompt_tokens < max_length:
            break
        pairs = [
            index for index in range(len(messages) - 2)
            if messages[index].get("role") == "assistant"
            and messages[index].get("tool_calls")
            and messages[index + 1].get("role") == "tool"
        ]
        if len(pairs) <= 2:
            break
        index = pairs[0]
        dropped.extend(original_indices[index:index + 2])
        del messages[index:index + 2]
        del original_indices[index:index + 2]
        full_tokens, prompt_tokens = lengths()

    # Tool templates can spend hundreds of tokens merely listing choices. Before
    # erasing the remaining evidence text, retain the tools exercised by the
    # surviving trajectory and drop only unused choices. Doing this after old
    # trajectory pairs are removed is important: a tool used only in a discarded
    # pair is no longer useful context for the target. This is still generic and
    # structural; no tool names, domains, or message text influence the choice.
    if (full_tokens > max_length or prompt_tokens >= max_length) and isinstance(
        prepared.get("tools"), list,
    ):
        surviving_tool_names = {
            str((call.get("function") or {}).get("name"))
            for message in messages
            for call in (message.get("tool_calls") or [])
            if (call.get("function") or {}).get("name")
        }
        kept_tools = [
            tool for tool in prepared["tools"]
            if str((tool.get("function") or {}).get("name"))
            in surviving_tool_names
        ]
        unused_tools_dropped = len(prepared["tools"]) - len(kept_tools)
        if unused_tools_dropped:
            prepared["tools"] = kept_tools
            full_tokens, prompt_tokens = lengths()

    # Non-repetitive long prompts still need a last-resort text trim. The final
    # assistant completion is outside this loop and remains byte-for-byte.
    shorten_text(0)

    completion_tokens = full_tokens - prompt_tokens
    if completion_tokens <= 0:
        raise ValueError("MLX chat template produced no supervised completion tokens")
    if full_tokens > max_length or prompt_tokens >= max_length:
        raise ValueError(
            "MLX training row cannot preserve its completion within "
            f"{max_length} tokens (full={full_tokens}, prompt={prompt_tokens})"
        )
    prompt_content_chars = sum(
        len(message.get("content") or "")
        for message in messages[:-1]
        if isinstance(message.get("content"), str)
    )
    minimum_context_chars = min(128, original_prompt_content_chars)
    if prompt_content_chars < minimum_context_chars:
        raise ValueError(
            "MLX training row would erase its grounding context to preserve the "
            f"completion (kept {prompt_content_chars}/{original_prompt_content_chars} "
            f"prompt characters; require at least {minimum_context_chars}). "
            "Raise max_train_length or use a shorter verified completion."
        )
    return prepared, {
        "changed": True,
        "original_tokens": original_full,
        "prepared_tokens": full_tokens,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "prompt_content_chars": prompt_content_chars,
        "tools_compacted": tools_compacted,
        "unused_tool_schemas_compacted": unused_tool_schemas_compacted,
        "unused_tools_dropped": unused_tools_dropped,
        "trimmed_message_indices": sorted(trimmed),
        "dropped_message_indices": sorted(dropped),
    }


class Trainer(Protocol):
    def train(self, examples: Sequence[dict], out_dir: Path, base_model: str,
              prev_adapter_paths: Optional[Sequence[str]] = None,
              reuse_base=None, reuse_tok=None, mask_prompt: bool = False) -> str: ...


def lora_orthogonality_penalty(a_curr, a_prevs):
    """O-LoRA penalty: Σ ‖A_prev · A_currᵀ‖²_F over previous adapters (PRD §17b).

    A is the LoRA down-projection [r, in]; its rows span the task subspace. Driving the
    cross inner-products to zero makes the new task's subspace orthogonal to prior ones →
    the new adapter writes into 'unused' directions, mitigating catastrophic forgetting.
    Pure function so the math is unit-tested without training."""
    pen = a_curr.new_zeros(()) if hasattr(a_curr, "new_zeros") else 0.0
    for a_prev in a_prevs:
        pen = pen + (a_prev @ a_curr.t()).pow(2).sum()
    return pen


def completion_only_token_ids(tokenizer, prompt: str, completion: str,
                              max_length: int) -> tuple[list[int], list[int]]:
    """Keep the complete correction and truncate only prompt context.

    Causal-LM tokenizers normally right-truncate ``prompt + completion``. On a
    long repository example that can silently remove every supervised token.
    This helper fails closed when the completion itself cannot fit and otherwise
    preserves the prompt's first special token plus its most relevant tail.
    """
    def ids(text: str, *, special: bool) -> list[int]:
        values = tokenizer(text, add_special_tokens=special)["input_ids"]
        if hasattr(values, "tolist"):
            values = values.tolist()
        if values and isinstance(values[0], list):
            values = values[0]
        return [int(value) for value in values]

    prompt_ids = ids(prompt, special=True)
    completion_ids = ids(completion, special=False)
    if not completion_ids:
        raise ValueError("completion-only training requires non-empty correction tokens")
    if len(completion_ids) >= max_length:
        raise ValueError(
            f"correction needs {len(completion_ids)} tokens but max_length is {max_length}"
        )
    prompt_budget = max_length - len(completion_ids)
    if len(prompt_ids) > prompt_budget:
        if prompt_budget == 1:
            prompt_ids = prompt_ids[:1]
        else:
            prompt_ids = prompt_ids[:1] + prompt_ids[-(prompt_budget - 1):]
    input_ids = prompt_ids + completion_ids
    labels = [-100] * len(prompt_ids) + completion_ids
    return input_ids, labels


def validate_adapter_weights_finite(path: str | Path) -> dict:
    """Fail closed when a trainer emits NaN/Inf adapter tensors.

    A subprocess exit code only proves that the training program terminated.
    Quantized backbones can complete with ``loss=nan`` and serialize an adapter
    in which every value is unusable. Such an artifact must never be registered,
    evaluated, or considered for promotion.
    """
    import numpy as np
    from safetensors import safe_open

    tensor_count = 0
    value_count = 0
    nonfinite_values = 0
    nonfinite_tensors = []
    with safe_open(str(path), framework="numpy") as weights:
        for name in weights.keys():
            tensor = weights.get_tensor(name)
            tensor_count += 1
            value_count += int(tensor.size)
            bad = int(np.count_nonzero(~np.isfinite(tensor)))
            if bad:
                nonfinite_values += bad
                nonfinite_tensors.append({"name": name, "nonfinite_values": bad})
    if tensor_count == 0:
        raise RuntimeError("MLX trainer emitted an adapter with no tensors")
    if nonfinite_values:
        examples = ", ".join(row["name"] for row in nonfinite_tensors[:3])
        raise RuntimeError(
            "MLX trainer emitted non-finite adapter weights: "
            f"{nonfinite_values}/{value_count} values across "
            f"{len(nonfinite_tensors)}/{tensor_count} tensors; examples: {examples}"
        )
    return {"tensors": tensor_count, "values": value_count}


class StubTrainer:
    """Writes {pairs: {input: ideal_output}} the StubLLM loads as 'learned' answers.
    A faithful stand-in for LoRA so the train→deploy→gate→rollback loop is fully testable."""

    def train(self, examples: Sequence[dict], out_dir: Path, base_model: str,
              prev_adapter_paths: Optional[Sequence[str]] = None,
              reuse_base=None, reuse_tok=None, mask_prompt: bool = False) -> str:
        import re
        out_dir.mkdir(parents=True, exist_ok=True)
        pairs = {ex["input"]: ex["ideal_output"] for ex in examples}
        # Distil a domain-vocabulary "knowledge bag" from the studied material (inputs +
        # ideal outputs). This is what gets internalized — shared domain terms, NOT the
        # GDPval prompts. The bag is what raises the benchmark via generalization.
        bag: list[str] = []
        seen = set()
        for ex in examples:
            for w in re.findall(r"[A-Za-z0-9_]{4,}", f"{ex['input']} {ex['ideal_output']}"):
                wl = w.lower()
                if wl not in seen:
                    seen.add(wl)
                    bag.append(wl)
        artifact = out_dir / "adapter.json"
        artifact.write_text(json.dumps(
            {"base_model": base_model, "pairs": pairs, "knowledge": bag}, indent=2))
        return str(artifact)


class PeftTrainer:
    """Real LoRA SFT (PRD §7.2). Lazy import; cross-platform (cuda/mps/cpu). Manual training
    loop — version-robust (no HF Trainer/TrainingArguments churn) and correct for causal-LM
    SFT (labels = input_ids)."""

    def __init__(self, *, epochs: int = 3, lr: float = 1e-3, r: int = 8,
                 target_modules=None, ortho_lambda: float = 0.0, seed: Optional[int] = None,
                 max_length: int = 1024):
        self.epochs, self.lr, self.r = epochs, lr, r
        self.target_modules = target_modules   # None → PEFT auto-infers per architecture
        self.ortho_lambda = ortho_lambda       # O-LoRA penalty weight (0 = off)
        self.seed = seed                       # set → reproducible LoRA init + dropout (seed studies)
        self.max_length = max_length           # cap seq len — full-vocab float logits OOM 12B on MPS

    @staticmethod
    def _device():
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    def train(self, examples: Sequence[dict], out_dir: Path, base_model: str,
              prev_adapter_paths: Optional[Sequence[str]] = None,
              reuse_base=None, reuse_tok=None, mask_prompt: bool = False) -> str:
        import torch
        from peft import LoraConfig, get_peft_model
        from peft.tuners.lora import LoraLayer
        from transformers import AutoModelForCausalLM, AutoTokenizer

        if self.seed is not None:   # reproducible LoRA init/dropout/order for seed-variance studies
            import random as _random
            _random.seed(self.seed)
            torch.manual_seed(self.seed)
            if torch.cuda.is_available():
                torch.cuda.manual_seed_all(self.seed)

        # REUSE the gateway's already-loaded base (memory sharing) so a second copy isn't
        # loaded — this is what lets 12B train within 48 GB (PRD §6.6 memory budget).
        owns_base = reuse_base is None
        if owns_base:
            device = self._device()
            tok = AutoTokenizer.from_pretrained(base_model)
            dtype = torch.float32 if device == "cpu" else torch.bfloat16
            base = AutoModelForCausalLM.from_pretrained(base_model, dtype=dtype).to(device)
        else:
            base, tok = reuse_base, reuse_tok or AutoTokenizer.from_pretrained(base_model)
            device = next(base.parameters()).device   # follow the shared base's device
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        # QLoRA: if the base is 4-bit quantized (gateway loaded it that way for a 16-24GB GPU),
        # prepare it for k-bit training (freeze base, cast norms to fp32, grad checkpointing).
        if getattr(base, "is_loaded_in_4bit", False) or getattr(base, "is_loaded_in_8bit", False):
            from peft import prepare_model_for_kbit_training
            base = prepare_model_for_kbit_training(base, use_gradient_checkpointing=True)
        # Explicit attention targets match by suffix across Gemma/Qwen/Llama/Mistral — and
        # crucially work for MULTIMODAL Gemma 3 (4B/12B), where PEFT auto-inference fails.
        targets = self.target_modules or ["q_proj", "k_proj", "v_proj", "o_proj"]
        # Gemma 4 wraps some projections in non-Linear containers PEFT cannot wrap; when a
        # suffix target would hit one, resolve to the true Linear paths (the wrapper's inner
        # `.linear` child), preferring the text decoder tower.
        if targets and all("." not in t for t in targets):
            matched = [m for n, m in base.named_modules() if any(n.endswith(s) for s in targets)]
            if any(type(m).__name__ != "Linear" for m in matched):
                resolved = [n for n, m in base.named_modules()
                            if type(m).__name__ == "Linear"
                            and any(n.endswith(s) or n.endswith(f"{s}.linear") for s in targets)]
                lang = [n for n in resolved if ".language_model." in n]
                targets = lang or resolved or targets
        model = get_peft_model(base, LoraConfig(
            r=self.r, lora_alpha=2 * self.r, lora_dropout=0.05, task_type="CAUSAL_LM",
            target_modules=targets))

        # O-LoRA: load previous champions as frozen named adapters; the new 'default' adapter
        # is penalized to stay orthogonal to them (PRD §17b).
        prev_names: list[str] = []
        use_ortho = self.ortho_lambda > 0 and prev_adapter_paths
        if use_ortho:
            for i, p in enumerate(prev_adapter_paths):
                name = f"prev{i}"
                try:
                    model.load_adapter(p, adapter_name=name)
                    prev_names.append(name)
                except Exception:
                    pass  # incompatible prior adapter → skip it, don't fail the run
            model.set_adapter("default")                      # only 'default' is active/forward
            for n, param in model.named_parameters():         # freeze the prior adapters
                if any(pn in n for pn in prev_names):
                    param.requires_grad_(False)
        lora_layers = [m for m in model.modules() if isinstance(m, LoraLayer)] if prev_names else []

        model.train()
        # long-running sessions accumulate MPS allocator cache from generation; flush it so
        # the training spike starts from a clean pool instead of tipping Metal into a kill
        if str(device).startswith("mps") and hasattr(torch, "mps"):
            torch.mps.empty_cache()
        opt = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=self.lr)
        def render(ex: dict) -> str:
            # F11 (v256): inference wraps every prompt in the tokenizer chat template, so
            # adapters trained on raw concatenated text never activate at inference. Render
            # training pairs through the same template (skip if the caller already did).
            tpl = getattr(tok, "chat_template", None)
            marked = any(mk in ex["input"] for mk in ("<start_of_turn>", "<|im_start|>", "[INST]"))
            if tpl and not marked:
                try:
                    prompt = tok.apply_chat_template(
                        [{"role": "user", "content": ex["input"]}],
                        tokenize=False, add_generation_prompt=True)
                    return f"{prompt}{ex['ideal_output']}{tok.eos_token}"
                except Exception:
                    pass
            return f"{ex['input']}\n{ex['ideal_output']}{tok.eos_token}"

        # F12 (v261b): sequential multi-domain corpora cause order-dependent forgetting —
        # the last-seen domain overwrites earlier ones (math 1.0 -> 0.33 unshuffled vs 0.73
        # shuffled). Shuffle deterministically per epoch.
        import random as _random
        order = list(examples)
        _shuffle_base = self.seed if self.seed is not None else 0
        step = 0
        for epoch in range(self.epochs):
            _random.Random(_shuffle_base + epoch).shuffle(order)
            for ex in order:
                text = render(ex)
                if mask_prompt:
                    # v306: completion-only loss. Unmasked full-sequence loss on
                    # long-prompt corpora (HumanEval: instruction+docstring dominate)
                    # spends most of the gradient modeling the PROMPT — mask it so
                    # the signal is the completion.
                    prompt_only = text[: len(text) - len(ex["ideal_output"]) - len(tok.eos_token or "")]
                    completion = text[len(prompt_only):]
                    token_ids, label_ids = completion_only_token_ids(
                        tok, prompt_only, completion, self.max_length,
                    )
                    input_ids = torch.tensor([token_ids], dtype=torch.long, device=device)
                    attention_mask = torch.ones_like(input_ids)
                    labels = torch.tensor([label_ids], dtype=torch.long, device=device)
                else:
                    enc = tok(text, return_tensors="pt", truncation=True,
                              max_length=self.max_length).to(device)
                    input_ids = enc["input_ids"]
                    attention_mask = enc["attention_mask"]
                    labels = input_ids.clone()
                out = model(input_ids=input_ids,
                            attention_mask=attention_mask,
                            labels=labels)
                loss = out.loss
                if prev_names:                                # add orthogonality penalty
                    ortho = loss.new_zeros(())
                    for m in lora_layers:
                        if "default" not in m.lora_A:
                            continue
                        a_curr = m.lora_A["default"].weight
                        a_prevs = [m.lora_A[pn].weight.detach() for pn in prev_names
                                   if pn in m.lora_A]
                        if a_prevs:
                            ortho = ortho + lora_orthogonality_penalty(a_curr, a_prevs)
                    loss = loss + self.ortho_lambda * ortho
                loss.backward()
                opt.step()
                opt.zero_grad()
                step += 1
                # The MPS allocator keeps every freed block cached per size-class; with
                # variable-length sequences the cache never converges and the process
                # footprint balloons past unified memory into swap. A 20-example,
                # ~939-token repository run reached 58 GB and 175 minutes when flushing
                # every 16 steps. Release after every batch: batch size is one and cache
                # reuse across differently sized sequences was not buying useful work.
                if str(device).startswith("mps"):
                    torch.mps.empty_cache()
            print(f"[trainer] epoch {epoch + 1}/{self.epochs} done "
                  f"({step} steps)", flush=True)

        out_dir.mkdir(parents=True, exist_ok=True)
        model.save_pretrained(str(out_dir), selected_adapters=["default"]
                              if prev_names else None)   # save only the new adapter

        import gc
        if owns_base:
            # we loaded the base → free the whole training copy
            del model, base, opt
        else:
            # shared base → strip the trainable + prior adapters to restore it CLEAN for reuse
            for pn in prev_names:
                try:
                    model.delete_adapter(pn)
                except Exception:
                    pass
            model.unload()          # removes 'default' LoRA layers in place → base restored
            del model, opt
        gc.collect()
        # str() — in the reuse_base path `device` is a torch.device ("mps:0"),
        # which never equals the bare string, silently skipping this flush in
        # exactly the shared-base path it matters for (code-review finding)
        if str(device).startswith("cuda"):
            torch.cuda.empty_cache()
        elif str(device).startswith("mps"):
            torch.mps.empty_cache()
        return str(out_dir)


class MLXTrainer:
    """Memory-safe Apple-Silicon QLoRA through Apple's ``mlx-lm`` trainer."""

    def __init__(self, *, epochs: int = 3, lr: float = 2e-4, r: int = 16,
                 max_length: int = 2048, num_layers: int = 16,
                 memory_limit_gb: float = 0.0, max_updates: int = 0,
                 lora_scale: float = 0.0, weight_decay: float = 0.01,
                 trainable_tail_layers: int = 0):
        self.epochs, self.lr, self.r, self.max_length = epochs, lr, r, max_length
        self.num_layers = num_layers
        self.memory_limit_gb = memory_limit_gb
        self.max_updates = max(0, int(max_updates))
        self.lora_scale = float(lora_scale) if lora_scale > 0 else float(2 * r)
        self.weight_decay = float(weight_decay)
        self.trainable_tail_layers = max(0, int(trainable_tail_layers))

    def train(self, examples: Sequence[dict], out_dir: Path, base_model: str,
              prev_adapter_paths: Optional[Sequence[str]] = None,
              reuse_base=None, reuse_tok=None, mask_prompt: bool = False) -> str:
        import subprocess
        import sys
        import yaml

        requested_updates = max(1, len(examples) * self.epochs)
        train_updates = (
            min(requested_updates, self.max_updates)
            if self.max_updates > 0 else requested_updates
        )
        # mlx-lm's configured ``iters`` counts single-row batch presentations
        # with the batch size used below. Stopping before ``len(examples)``
        # therefore leaves part of the advertised curriculum unseen, while the
        # controller would still register every selected row in the adapter's
        # lineage. Fail closed until partial-epoch row provenance is tracked.
        if train_updates < len(examples):
            raise ValueError(
                "MLX update ceiling would stop before one complete dataset pass: "
                f"{train_updates} single-row updates for {len(examples)} training rows. "
                "Reduce the selected rows or raise mlx_max_train_updates."
            )

        resume_adapter_file = None
        if prev_adapter_paths:
            if len(prev_adapter_paths) != 1:
                raise NotImplementedError(
                    "MLX QLoRA can resume one champion; multi-adapter composition "
                    "is not enabled"
                )
            resume_path = Path(prev_adapter_paths[0])
            resume_adapter_file = (
                resume_path if resume_path.is_file()
                else resume_path / "adapters.safetensors"
            )
            if not resume_adapter_file.exists():
                raise FileNotFoundError(
                    f"MLX champion weights not found: {resume_adapter_file}"
                )
        out_dir.mkdir(parents=True, exist_ok=True)
        data_dir = out_dir / "data"
        data_dir.mkdir(exist_ok=True)
        rows = []
        preprocess_rows = []
        for row_number, ex in enumerate(examples, 1):
            if ex.get("messages"):
                record = {
                    "messages": normalize_chat_template_messages(ex["messages"]),
                }
                if ex.get("tools"):
                    record["tools"] = ex["tools"]
            else:
                record = {"messages": [
                    {"role": "user", "content": ex["input"]},
                    {"role": "assistant", "content": ex["ideal_output"]},
                ]}
            if mask_prompt and reuse_tok is not None:
                record, audit = prepare_mlx_chat_record(
                    record, reuse_tok, self.max_length,
                )
                audit["row"] = row_number
                preprocess_rows.append(audit)
            rows.append(json.dumps(record, ensure_ascii=False))
        (data_dir / "train.jsonl").write_text("\n".join(rows) + "\n")
        if preprocess_rows:
            changed = [row for row in preprocess_rows if row["changed"]]
            (out_dir / "training_preprocess.json").write_text(json.dumps({
                "schema": "learning-factory-mlx-completion-preserving-preprocess/v1",
                "max_length": self.max_length,
                "rows": len(preprocess_rows),
                "changed_rows": len(changed),
                "max_original_tokens": max(
                    row["original_tokens"] for row in preprocess_rows
                ),
                "max_prepared_tokens": max(
                    row["prepared_tokens"] for row in preprocess_rows
                ),
                "details": changed,
            }, ensure_ascii=False, indent=2) + "\n")
        config = {
            "model": base_model,
            "train": True,
            "fine_tune_type": "lora",
            "optimizer": "adamw",
            "optimizer_config": {"adamw": {
                "weight_decay": self.weight_decay,
            }},
            "data": str(data_dir),
            "seed": 0,
            "num_layers": self.num_layers,
            "batch_size": 1,
            "iters": train_updates,
            "val_batches": 0,
            "learning_rate": self.lr,
            # A bounded cadence makes long local runs observable and leaves
            # diagnostic checkpoints if the user intentionally stops one.
            "steps_per_report": max(1, min(8, len(examples))),
            "steps_per_eval": 10_000_000,
            "adapter_path": str(out_dir),
            "save_every": max(1, min(16, train_updates)),
            "max_seq_length": self.max_length,
            "grad_checkpoint": True,
            "clear_cache_threshold": 0,
            "mask_prompt": bool(mask_prompt),
            "lora_parameters": {"rank": self.r, "dropout": 0.05,
                                "scale": self.lora_scale},
        }
        if resume_adapter_file is not None:
            # mlx-lm loads these LoRA weights before constructing the optimizer,
            # producing one self-contained updated adapter in ``out_dir``.
            config["resume_adapter_file"] = str(resume_adapter_file)
            if self.trainable_tail_layers > 0:
                if self.trainable_tail_layers > self.num_layers:
                    raise ValueError(
                        "mlx_trainable_tail_layers cannot exceed mlx_lora_layers"
                    )
                config["trainable_tail_layers"] = self.trainable_tail_layers
        config_path = out_dir / "mlx_train.yaml"
        config_path.write_text(yaml.safe_dump(config, sort_keys=False))
        child_env = os.environ.copy()
        if self.memory_limit_gb > 0:
            child_env["LEARNING_CORE_MLX_MEMORY_LIMIT_BYTES"] = str(
                int(self.memory_limit_gb * (1024 ** 3)),
            )
        subprocess.run(
            [sys.executable, "-m", "learning_core.learning.mlx_lora_runner",
             "--config", str(config_path)],
            check=True,
            env=child_env,
        )
        weights_path = out_dir / "adapters.safetensors"
        if not weights_path.exists():
            raise RuntimeError("MLX trainer completed without adapters.safetensors")
        validate_adapter_weights_finite(weights_path)
        return str(out_dir)


def get_trainer(settings: Settings) -> Trainer:
    if settings.model.runtime == "transformers":
        a = settings.adapter
        return PeftTrainer(epochs=a.train_epochs, lr=a.train_lr, r=a.lora_r,
                           target_modules=settings.model.lora_target_modules,
                           ortho_lambda=a.ortho_lambda)
    if settings.model.runtime == "mlx":
        a = settings.adapter
        return MLXTrainer(
            epochs=a.train_epochs, lr=a.train_lr, r=a.lora_r,
            max_length=a.max_train_length,
            num_layers=a.mlx_lora_layers,
            memory_limit_gb=a.mlx_memory_limit_gb,
            max_updates=a.mlx_max_train_updates,
            lora_scale=a.mlx_lora_scale,
            weight_decay=a.mlx_weight_decay,
            trainable_tail_layers=a.mlx_trainable_tail_layers,
        )
    return StubTrainer()


# ── adapter merging / composition (PRD §17b) ────────────────────────────────
def _is_stub_adapter(path: str) -> bool:
    return (Path(path) / "adapter.json").exists() or str(path).endswith("adapter.json")


def merge_stub_adapters(adapter_paths: Sequence[str], out_dir: Path) -> str:
    """Compose stub adapters: union their learned pairs + knowledge bags (PRD §17b)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    pairs: dict = {}
    knowledge: list = []
    base_model = ""
    seen = set()
    for p in adapter_paths:
        f = Path(p) if str(p).endswith(".json") else Path(p) / "adapter.json"
        data = json.loads(Path(f).read_text())
        base_model = data.get("base_model", base_model)
        pairs.update(data.get("pairs", {}))
        for w in data.get("knowledge", []):
            if w not in seen:
                seen.add(w)
                knowledge.append(w)
    artifact = out_dir / "adapter.json"
    artifact.write_text(json.dumps(
        {"base_model": base_model, "pairs": pairs, "knowledge": knowledge,
         "merged_from": list(adapter_paths)}, indent=2))
    return str(artifact)


def merge_peft_adapters(base_model: str, adapter_paths: Sequence[str], out_dir: Path,
                        combination_type: str = "ties", weights=None, density: float = 0.5) -> str:
    """Compose real LoRA adapters with PEFT add_weighted_adapter (PRD §17b).

    'cat' stacks subspaces but SUMS the deltas → interferes on disjoint knowledge.
    'ties'/'dare_ties' trim + elect-sign + disjoint-merge → far less interference (default).
    The merged adapter holds ALL domains at once."""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM

    base = AutoModelForCausalLM.from_pretrained(base_model, dtype=torch.float32)
    names = []
    model = None
    for i, p in enumerate(adapter_paths):
        name = f"a{i}"
        if model is None:
            model = PeftModel.from_pretrained(base, p, adapter_name=name)
        else:
            model.load_adapter(p, adapter_name=name)
        names.append(name)
    weights = weights or [1.0] * len(names)
    kw = {"combination_type": combination_type}
    if combination_type in ("ties", "dare_ties", "dare_linear", "magnitude_prune"):
        kw["density"] = density
    model.add_weighted_adapter(names, weights=weights, adapter_name="merged", **kw)
    model.set_adapter("merged")
    out_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(out_dir), selected_adapters=["merged"])
    merged_dir = out_dir / "merged"
    return str(merged_dir if merged_dir.exists() else out_dir)


def merge_adapters(settings: Settings, adapter_paths: Sequence[str], out_dir: Path,
                   combination_type: str = "ties", weights=None) -> str:
    """Dispatch to the stub or real merge based on the adapter artifacts. Default 'ties'
    minimizes cross-domain interference vs naive 'cat' summing (PRD §17b)."""
    if not adapter_paths:
        raise ValueError("no adapters to merge")
    if _is_stub_adapter(adapter_paths[0]):
        return merge_stub_adapters(adapter_paths, out_dir)
    return merge_peft_adapters(settings.model.name, adapter_paths, out_dir,
                               combination_type=combination_type, weights=weights)


# ── adapter registry helpers (PRD §5, §12.4) ────────────────────────────────
_SCOPE_GENERIC = frozenset({
    "answer", "apply", "bias", "boost", "bounded", "builtins", "chain", "code", "complete",
    "context", "function",
    "implement", "implementation", "input", "integer", "integers", "integration",
    "learned", "modulus", "operator", "operators", "output", "parameter", "pipeline",
    "pivot", "private", "python",
    "issue", "question", "relevant", "repository", "request", "return", "review",
    "sequence", "signed", "source", "standalone", "transform",
    "using", "values", "width", "workflow", "write",
})


def derive_adapter_scope_terms(db, train_example_ids: list[int]) -> list[str]:
    """Induce distinctive adapter-routing terms from verified training inputs.

    Invented/private SDK tokens are often uppercase; stable proper names also
    appear mid-sentence in most examples. Ordinary lowercase instruction words
    are ineligible by construction. No production domain names or benchmark
    labels are encoded here.
    """
    if not train_example_ids:
        return []
    rows = db.conn.execute(
        "SELECT input FROM adapter_training_example WHERE id IN (%s)" %
        ",".join("?" for _ in train_example_ids), train_example_ids,
    ).fetchall()
    if not rows:
        return []
    upper: Counter[str] = Counter()
    proper: Counter[str] = Counter()
    repository: Counter[str] = Counter()
    for row in rows:
        text = row["input"] or ""
        upper.update({token.casefold() for token in
                      re.findall(r"(?<![A-Za-z0-9_])[A-Z][A-Z0-9_]{4,}(?![A-Za-z0-9_])", text)})
        # Repeated Titlecase names are useful when a domain has no ALL_CAPS
        # identifier. Keep only the FIRST word of a mid-sentence proper-name
        # sequence: it must follow a lowercase word. This excludes line/docstring
        # starters ("Named", "Public") and trailing generic title words while
        # retaining a distinctive name in phrases such as "for PrivateName Suite".
        names = set()
        for match in re.finditer(r"\b[A-Z][a-z][A-Za-z0-9_]{3,}\b", text):
            before = text[:match.start()].rstrip()
            previous = re.search(r"([A-Za-z][A-Za-z0-9_]*)\s*$", before)
            if previous and previous.group(1)[0].islower():
                names.add(match.group(0).casefold())
        proper.update(names)
        # Repository work has a high-precision explicit identifier in phrases
        # such as "repository `owner/project-name`". Keep only the basename;
        # owners are not capabilities, while the project identifier is exactly
        # what a later issue prompt or UI request naturally repeats.
        for match in re.finditer(r"\brepository\s+`([^`\r\n]{3,160})`", text, re.I):
            basename = match.group(1).rstrip("/").rsplit("/", 1)[-1].casefold()
            if re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,80}", basename):
                repository[basename] += 1
    upper_floor = max(2, math.ceil(len(rows) * 0.05))
    stable_floor = max(3, math.ceil(len(rows) * 0.80))
    terms = {token for token, count in upper.items()
             if count >= upper_floor and token not in _SCOPE_GENERIC}
    terms.update(token for token, count in proper.items()
                 if count >= stable_floor and token not in _SCOPE_GENERIC)
    terms.update(token for token in repository if token not in _SCOPE_GENERIC)
    return sorted(terms, key=lambda token: (
        -max(upper[token], proper[token], repository[token]), token,
    ))[:32]


def register_adapter(db, *, domain_pack_id: int, name: str, path: str, base_model: str,
                     train_example_ids: list[int]) -> int:
    scope_terms = derive_adapter_scope_terms(db, train_example_ids)
    cur = db.conn.execute(
        "INSERT INTO adapter(domain_pack_id, name, path, base_model, train_example_ids_json, "
        "scope_terms_json, status) VALUES (?,?,?,?,?,?, 'candidate')",
        (domain_pack_id, name, path, base_model, json.dumps(train_example_ids),
         json.dumps(scope_terms)),
    )
    db.conn.commit()
    return int(cur.lastrowid)


def record_scores(db, adapter_id: int, wholesystem: float, weightsonly: float) -> None:
    db.conn.execute(
        "UPDATE adapter SET score_wholesystem=?, score_weightsonly=? WHERE id=?",
        (wholesystem, weightsonly, adapter_id))
    db.conn.commit()


def promote_champion(db, adapter_id: int) -> None:
    """Make this adapter the champion; demote any prior champion in the same pack."""
    pack = db.conn.execute("SELECT domain_pack_id FROM adapter WHERE id=?",
                           (adapter_id,)).fetchone()["domain_pack_id"]
    db.conn.execute("UPDATE adapter SET status='rolled_back' "
                    "WHERE domain_pack_id=? AND status='champion'", (pack,))
    db.conn.execute("UPDATE adapter SET status='champion' WHERE id=?", (adapter_id,))
    db.conn.commit()


def rollback_adapter(db, adapter_id: int) -> None:
    db.conn.execute("UPDATE adapter SET status='rolled_back' WHERE id=?", (adapter_id,))
    db.conn.commit()
