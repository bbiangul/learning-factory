"""LLM gateway (PRD §7.2). One interface; base weights frozen + an active LoRA adapter
that is hot-swapped. Stub backend makes the whole self-improvement loop testable without
downloading Gemma; the Transformers+PEFT backend is wired behind the same interface."""
from __future__ import annotations

import json
import os
import re
import uuid
from pathlib import Path
from typing import Optional, Protocol

from ..config import ModelConfig


def valid_offered_tool_policy_result(result: dict,
                                     tools: Optional[list[dict]]) -> bool:
    """Return true only for one structurally valid caller-offered tool call.

    A learned policy may select an action, but it may not silently multiply a
    caller's side effects. Parallel multi-call outputs fall back to the clean
    base just like malformed or unoffered calls.
    """
    offered = {
        str((tool.get("function") or {}).get("name") or "")
        for tool in (tools or []) if isinstance(tool, dict)
    }
    calls = (result or {}).get("tool_calls") or []
    return len(calls) == 1 and bool(offered) and all(
        str((call.get("function") or {}).get("name") or "") in offered
        for call in calls if isinstance(call, dict)
    ) and all(isinstance(call, dict) for call in calls)


_TOOL_BUDGET_RECOVERY_MESSAGE = (
    "The configured tool-use budget has been reached. Tool execution is now "
    "unavailable for this response. Return the best final answer supported by "
    "the tool evidence already present. Follow the original requested output "
    "format exactly, mark information not established by the evidence as not "
    "found, and do not request or call another tool."
)


def _prior_assistant_tool_call_count(messages: list[dict]) -> int:
    return sum(
        len(message.get("tool_calls") or [])
        for message in messages
        if isinstance(message, dict) and message.get("role") == "assistant"
        and isinstance(message.get("tool_calls"), list)
    )


_NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "um": 1, "uma": 1, "dois": 2, "duas": 2,
    "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7,
    "oito": 8, "nove": 9, "dez": 10,
}


def _plain_text(value: str) -> str:
    import unicodedata
    return "".join(
        char for char in unicodedata.normalize("NFKD", str(value or "").casefold())
        if not unicodedata.combining(char)
    )


def _complete_json_value(content: str):
    """Return a complete fenced/plain JSON value, or a private sentinel."""
    text = str(content or "").strip()
    fence = re.match(r"^```(?:json)?[ \t]*\r?\n", text, flags=re.IGNORECASE)
    if fence:
        text = text[fence.end():].strip()
        if text.endswith("```"):
            text = text[:-3].strip()
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return _INVALID_JSON


_INVALID_JSON = object()


def _embedded_json_values(content: str):
    """Yield complete JSON objects/arrays embedded in ordinary tool prose."""
    text = str(content or "")
    decoder = json.JSONDecoder()
    for match in re.finditer(r"[\[{]", text):
        try:
            value, _ = decoder.raw_decode(text[match.start():])
        except (TypeError, ValueError):
            continue
        if isinstance(value, (dict, list)):
            yield value


def _json_final_has_tool_support(value, messages: list[dict]) -> bool:
    return any(
        candidate == value
        for message in messages
        if isinstance(message, dict) and message.get("role") == "tool"
        for candidate in _embedded_json_values(message.get("content") or "")
    )


def _top_level_key_contract(messages: list[dict]) -> Optional[tuple[str, int]]:
    """Read a generic numeric top-level JSON field contract from instructions."""
    system = _plain_text("\n".join(
        str(message.get("content") or "") for message in messages
        if isinstance(message, dict) and message.get("role") == "system"
    ))
    number = r"(?:\d+|zero|one|two|three|four|five|six|seven|eight|nine|ten|um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez)"
    field = r"(?:top[- ]level\s+)?(?:fields|keys)|(?:campos|chaves)(?:\s+de\s+topo)?"
    patterns = (
        ("exact", rf"(?:exactly|exatamente)\s+(?:as\s+)?(?P<n>{number})\s+(?:{field})"),
        ("max", rf"(?:at\s+most|maximum\s+of|no\s+maximo|maximo\s+de)\s+(?P<n>{number})\s+(?:{field})"),
    )
    for mode, pattern in patterns:
        match = re.search(pattern, system)
        if not match:
            continue
        raw = match.group("n")
        return mode, int(raw) if raw.isdigit() else _NUMBER_WORDS[raw]
    return None


def _has_excessive_repetition(content: str) -> bool:
    """Detect only severe consecutive loops, not ordinary repeated vocabulary."""
    tokens = re.findall(r"\w+", _plain_text(content), flags=re.UNICODE)
    for width in range(1, min(9, len(tokens) // 4 + 1)):
        for start in range(0, len(tokens) - width * 4 + 1):
            phrase = tokens[start:start + width]
            repeats = 1
            while (start + width * (repeats + 1) <= len(tokens)
                   and tokens[start + width * repeats:start + width * (repeats + 1)] == phrase):
                repeats += 1
            if repeats >= 4 and width * repeats >= 16:
                return True
    return False


def _learned_stop_final_rejection_reason(result: dict, messages: list[dict], *,
                                         require_tool_support: bool) -> Optional[str]:
    content = str((result or {}).get("content") or "").strip()
    if not content:
        return "empty"
    if _has_excessive_repetition(content):
        return "repetition"

    plain = content.lstrip()
    json_expected = any(
        "json" in _plain_text(message.get("content") or "")
        for message in messages
        if isinstance(message, dict) and message.get("role") == "system"
    )
    looks_json = plain.startswith(("{", "[", "```"))
    value = _complete_json_value(content) if (json_expected or looks_json) else None
    if value is _INVALID_JSON:
        return "invalid_json"

    contract = _top_level_key_contract(messages)
    if contract and isinstance(value, dict):
        mode, expected = contract
        if ((mode == "exact" and len(value) != expected)
                or (mode == "max" and len(value) > expected)):
            return "top_level_key_contract"
    if require_tool_support:
        if not isinstance(value, (dict, list)):
            return "unsupported_non_json"
        if not _json_final_has_tool_support(value, messages):
            return "unsupported_json"
    return None


def _clean_base_tool_recovery(llm, generate_chat, messages: list[dict],
                              max_new_tokens: Optional[int], reason: str) -> dict:
    llm.set_adapter(None)
    recovery_messages = list(messages) + [{
        "role": "user", "content": _TOOL_BUDGET_RECOVERY_MESSAGE,
    }]
    recovery = generate_chat(
        recovery_messages, tools=None, max_new_tokens=max_new_tokens,
    )
    recovery["recovery_reason"] = reason
    return recovery


def generate_tool_policy_chat(llm, messages: list[dict], tools: list[dict],
                              adapter_path: str,
                              max_new_tokens: Optional[int] = None, *,
                              restore_adapter: bool = True,
                              max_tool_calls_before_recovery: int = 0,
                              learned_tool_stop_signal: bool = False,
                              learned_tool_stop_return_adapter_final: bool = False,
                              learned_tool_stop_validate_adapter_final: bool = False,
                              learned_tool_stop_require_tool_support: bool = False,
                              learned_tool_stop_min_prior_calls: int = 1) -> dict:
    """Compose a learned tool policy with the clean base answer model.

    The adapter gets authority only to emit a valid call to a function offered
    in this request. By default its prose and malformed/unoffered calls are
    unreachable: the same request is regenerated by the frozen base. An
    explicit opt-in may also let a learned normal stop become the final answer
    after the structural evidence threshold. Neither path inspects prompt
    content, domains, or tool names.
    """
    generate_chat = getattr(llm, "generate_chat", None)
    if generate_chat is None:
        raise ValueError("configured runtime cannot generate native tool chat")
    previous = llm.active_adapter
    policy_result = None
    rejected_stop_reason = None
    try:
        if (max_tool_calls_before_recovery > 0
                and _prior_assistant_tool_call_count(messages)
                >= max_tool_calls_before_recovery):
            return _clean_base_tool_recovery(
                llm, generate_chat, messages, max_new_tokens,
                "tool_call_budget",
            )

        llm.set_adapter(adapter_path)
        policy_result = generate_chat(
            messages, tools=tools, max_new_tokens=max_new_tokens,
        )
        if valid_offered_tool_policy_result(policy_result, tools):
            return policy_result
        if (learned_tool_stop_signal
                and _prior_assistant_tool_call_count(messages)
                >= learned_tool_stop_min_prior_calls
                and not (policy_result.get("tool_calls") or [])
                and policy_result.get("finish_reason") == "stop"
                and str(policy_result.get("content") or "").strip()):
            if learned_tool_stop_validate_adapter_final:
                rejected_stop_reason = _learned_stop_final_rejection_reason(
                    policy_result, messages,
                    require_tool_support=learned_tool_stop_require_tool_support,
                )
            if rejected_stop_reason is None:
                if learned_tool_stop_return_adapter_final:
                    policy_result["recovery_reason"] = "learned_tool_stop_adapter_final"
                    return policy_result
                recovery = _clean_base_tool_recovery(
                    llm, generate_chat, messages, max_new_tokens,
                    "learned_tool_stop",
                )
                # The discarded policy pass still consumed local compute.
                recovery["prompt_tokens"] = int(
                    recovery.get("prompt_tokens") or 0
                ) + int(policy_result.get("prompt_tokens") or 0)
                recovery["completion_tokens"] = int(
                    recovery.get("completion_tokens") or 0
                ) + int(policy_result.get("completion_tokens") or 0)
                return recovery

        llm.set_adapter(None)
        base_result = generate_chat(
            messages, tools=tools, max_new_tokens=max_new_tokens,
        )
        # Honest local-compute accounting when the policy attempt is discarded.
        base_result["prompt_tokens"] = int(base_result.get("prompt_tokens") or 0) + int(
            policy_result.get("prompt_tokens") or 0
        )
        base_result["completion_tokens"] = int(
            base_result.get("completion_tokens") or 0
        ) + int(policy_result.get("completion_tokens") or 0)
        if rejected_stop_reason is not None:
            base_result["recovery_reason"] = (
                "learned_tool_stop_rejected_" + rejected_stop_reason
            )
        return base_result
    finally:
        if restore_adapter:
            llm.set_adapter(previous)


class _CompleteJSONObjectCriteria:
    """Stop native chat generation after one complete top-level JSON object.

    Local instruction models do not always emit EOS after satisfying a caller's
    JSON contract.  Letting them run to a large OpenAI ``max_tokens`` ceiling
    wastes minutes and often appends corrupt trailing text.  This criterion is
    deliberately task-neutral: it activates only when the assistant response
    itself starts with a JSON object (optionally in a markdown JSON fence), and
    it understands strings/escapes so braces inside values do not stop early.
    Native tool calls start with a tool-protocol token, so their JSON arguments
    are not mistaken for a final response.
    """

    def __init__(self, tokenizer, prompt_length: int):
        self.tokenizer = tokenizer
        self.prompt_length = prompt_length

    @staticmethod
    def complete(text: str) -> bool:
        candidate = text.lstrip()
        first_brace = candidate.find("{")
        if first_brace < 0:
            return False
        prefix = candidate[:first_brace]
        # Native function protocols place a tool boundary before their JSON
        # arguments. Those arguments are not an assistant JSON answer and must
        # reach the tokenizer's own closing boundary.
        if "tool_call" in prefix.casefold():
            return False
        candidate = candidate[first_brace:]

        depth = 0
        in_string = False
        escaped = False
        for char in candidate:
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    return True
                if depth < 0:
                    return False
        return False

    def __call__(self, input_ids, _scores, **_kwargs):
        generated = input_ids[0][self.prompt_length:]
        text = self.tokenizer.decode(generated, skip_special_tokens=False)
        return self.complete(text)


def _parse_native_chat_response(tokenizer, raw: str, plain_text: str) -> dict:
    """Parse a tokenizer-native assistant response with a portable fallback.

    Some Transformers tokenizers inherit ``parse_response`` but do not define
    the ``response_schema`` required by that method (Qwen3 is one example).
    Their chat template still specifies the common ``<tool_call>`` JSON
    envelope. Parse that documented envelope generically instead of coupling
    the gateway to a model family or application tool names.
    """
    if getattr(tokenizer, "response_schema", None) is not None:
        try:
            native = tokenizer.parse_response(raw) or {}
            # Some tokenizer versions accept the response but return a literal
            # tool envelope as ordinary content.  That is not a successful
            # parse: allow the portable envelope parser below to recover it.
            has_envelope = bool(re.search(
                r"<tool_call>|<\|tool_call>", raw, flags=re.IGNORECASE,
            ))
            if native.get("tool_calls") or not has_envelope:
                return native
        except (ValueError, TypeError, json.JSONDecodeError):
            # Fall through to the model-neutral envelope parser. Small models
            # occasionally produce a repairable argument object while the
            # tokenizer's strict recursive parser rejects the entire turn.
            pass

    calls = []
    for payload in re.findall(r"<tool_call>\s*(.*?)\s*</tool_call>", raw, re.DOTALL):
        try:
            item = json.loads(payload)
        except json.JSONDecodeError:
            item = None
        if isinstance(item, dict) and item.get("name"):
            calls.append({
                "type": "function",
                "function": {
                    "name": str(item["name"]),
                    "arguments": item.get("arguments", {}),
                },
            })
            continue

        # Some tokenizer templates use a structured XML-like envelope instead
        # of a JSON object. Parse the grammar exposed by the template itself;
        # function and parameter names remain unconstrained by the application.
        function_match = re.fullmatch(
            r"\s*<function=([^>\r\n]+)>\s*(.*?)\s*</function>\s*",
            payload, re.DOTALL,
        )
        if function_match is None:
            continue
        arguments = {}
        parameter_blob = function_match.group(2)
        for name, value in re.findall(
            r"<parameter=([^>\r\n]+)>\s*(.*?)\s*</parameter>",
            parameter_blob, re.DOTALL,
        ):
            value = value.strip()
            try:
                decoded = json.loads(value)
            except json.JSONDecodeError:
                decoded = value
            arguments[name.strip()] = decoded
        calls.append({
            "type": "function",
            "function": {
                "name": function_match.group(1).strip(),
                "arguments": arguments,
            },
        })
    for payload in re.findall(r"<\|tool_call>(.*?)<tool_call\|>", raw, re.DOTALL):
        match = re.fullmatch(r"call:(?P<name>\w+)(?P<arguments>\{.*\})", payload.strip(), re.DOTALL)
        if match is None:
            continue
        argument_text = match.group("arguments")
        if argument_text.startswith("{{") and argument_text.endswith("}}"):
            argument_text = argument_text[1:-1]
        try:
            arguments = json.loads(argument_text)
        except json.JSONDecodeError:
            continue
        calls.append({
            "type": "function",
            "function": {"name": match.group("name"), "arguments": arguments},
        })
    content = re.sub(
        r"<tool_call>\s*.*?\s*</tool_call>", "", plain_text,
        flags=re.DOTALL,
    ).strip()
    content = re.sub(
        r"<\|tool_call>.*?<tool_call\|>", "", content,
        flags=re.DOTALL,
    ).strip()
    return {"role": "assistant", "content": content, "tool_calls": calls}


def _parse_bare_offered_tool_call(raw: str, tools: Optional[list[dict]]) -> dict | None:
    """Recover a model's bare ``{name, arguments}`` tool intent safely.

    Small local models sometimes learn the semantic function-call object but
    omit their tokenizer's envelope tokens.  OpenAI callers then receive that
    object as final prose and never execute the tool.  Treat it as a call only
    when its name exactly matches a function explicitly offered in this request;
    ordinary schema JSON (including objects that happen to have a ``name``)
    remains content.
    """
    if not tools:
        return None
    offered = {
        str((tool.get("function") or {}).get("name") or "")
        for tool in tools if isinstance(tool, dict)
    }
    offered.discard("")
    candidate = str(raw or "").strip()
    if candidate.startswith("```json"):
        candidate = candidate[len("```json"):].strip()
        if candidate.endswith("```"):
            candidate = candidate[:-3].strip()
    try:
        item = json.loads(candidate)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(item, dict) or str(item.get("name") or "") not in offered:
        return None
    arguments = item.get("arguments", {})
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            return None
    if not isinstance(arguments, dict):
        return None
    return {
        "type": "function",
        "function": {"name": str(item["name"]), "arguments": arguments},
    }


def normalize_chat_template_messages(messages: list[dict]) -> list[dict]:
    """Adapt OpenAI tool-call arguments to tokenizer template inputs.

    The OpenAI wire schema serializes ``function.arguments`` as JSON text.
    Several native chat templates iterate those arguments as a mapping instead.
    Decode only valid JSON objects, copy the affected containers, and leave
    ordinary messages plus invalid/non-object payloads untouched.  This is a
    transport normalization, not a model- or tool-specific repair.
    """
    normalized = []
    for message in messages:
        updated_message = dict(message)
        tool_calls = message.get("tool_calls")
        if isinstance(tool_calls, list):
            updated_calls = []
            for tool_call in tool_calls:
                if not isinstance(tool_call, dict):
                    updated_calls.append(tool_call)
                    continue
                updated_call = dict(tool_call)
                function = tool_call.get("function")
                if isinstance(function, dict):
                    updated_function = dict(function)
                    arguments = function.get("arguments")
                    if isinstance(arguments, str):
                        try:
                            decoded = json.loads(arguments)
                        except json.JSONDecodeError:
                            decoded = None
                        if isinstance(decoded, dict):
                            updated_function["arguments"] = decoded
                    updated_call["function"] = updated_function
                updated_calls.append(updated_call)
            updated_message["tool_calls"] = updated_calls
        normalized.append(updated_message)
    return normalized


class LLM(Protocol):
    def generate(self, prompt: str, **kw) -> str: ...
    def set_adapter(self, path: Optional[str]) -> None: ...
    @property
    def active_adapter(self) -> Optional[str]: ...


class StubLLM:
    """Deterministic backend simulating internalization HONESTLY (PRD §6.5, §12).

    The *base* model knows nothing domain-specific → "I don't know". An adapter carries a
    `knowledge` bag of domain vocabulary distilled from the studied curriculum (NOT from the
    locked GDPval tasks). When the adapter is active, answers weave in that learned
    vocabulary — so benchmark answers improve via *shared domain knowledge*, never by having
    seen the test. This exercises the train → hot-swap → score-rises → rollback loop, and
    reproduces the whole-system-vs-weights-only gap (retrieval scaffolding vs internalization)."""

    def __init__(self):
        self._adapter_path: Optional[str] = None
        self._pairs: dict[str, str] = {}
        self._knowledge: list[str] = []

    @property
    def active_adapter(self) -> Optional[str]:
        return self._adapter_path

    def set_adapter(self, path: Optional[str]) -> None:
        self._adapter_path = path
        self._pairs, self._knowledge = {}, []
        if path:
            data = json.loads(Path(path).read_text())
            self._pairs = {self._norm(k): v for k, v in data.get("pairs", {}).items()}
            self._knowledge = list(data.get("knowledge", []))

    @staticmethod
    def _norm(s: str) -> str:
        return " ".join(s.lower().split())

    def generate(self, prompt: str, **kw) -> str:
        np = self._norm(prompt)
        for question, answer in self._pairs.items():     # exact studied Q&A
            if question and question in np:
                return answer
        body = ""
        if "CONTEXT:" in prompt:                          # retrieval scaffolding (whole-system)
            body = prompt.split("CONTEXT:", 1)[1].strip()[:400]
        if self._knowledge:                               # internalized domain vocabulary
            tail = f" {body}" if body else ""
            return "Drawing on what I studied: " + ", ".join(self._knowledge) + "." + tail
        if body:                                          # only if context is non-empty
            return "Based on the provided context: " + body
        return "I don't know — I haven't studied this yet."


class TransformersLLM:
    """Real backend (PRD §7.2). Lazy import; device auto cuda→mps→cpu; PEFT adapter hot-swap."""

    def __init__(self, cfg: ModelConfig):
        import threading
        import torch  # lazy
        from transformers import AutoModelForCausalLM, AutoTokenizer

        # F15 (v267): one shared model, concurrent tenants + background training all swap the
        # active adapter. This reentrant lock lets a caller hold the model exclusively across
        # swap->generate->restore so a swap can never land mid-generation (which returned wrong
        # answers under concurrency). generate() and set_adapter() also take it.
        self.exclusive = threading.RLock()
        self.cfg = cfg
        self.device = self._resolve_device(cfg.device)
        self.tok = AutoTokenizer.from_pretrained(cfg.name)
        if cfg.quantization == "4bit":
            # QLoRA path — fits a 12B on a 16-24GB CUDA GPU (Colab T4/L4). CUDA-only: bitsandbytes
            # has no MPS backend, which is why this is impossible on the Mac (docs/gpu_run.md).
            from transformers import BitsAndBytesConfig
            if self.device != "cuda":
                raise RuntimeError("quantization=4bit needs CUDA (bitsandbytes has no MPS/CPU backend)")
            bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                     bnb_4bit_compute_dtype=torch.bfloat16,
                                     bnb_4bit_use_double_quant=True)
            self._base = AutoModelForCausalLM.from_pretrained(
                cfg.name, quantization_config=bnb, device_map={"": 0})
        else:
            self._base = AutoModelForCausalLM.from_pretrained(
                cfg.name,
                dtype=torch.bfloat16 if self.device != "cpu" else torch.float32,
            ).to(self.device)
        self.model = self._base          # active model = base until an adapter is applied
        self._adapter_path: Optional[str] = None
        self._torch = torch

    @staticmethod
    def _resolve_device(pref: str) -> str:
        import torch
        if pref != "auto":
            return pref
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    @property
    def active_adapter(self) -> Optional[str]:
        return self._adapter_path

    @property
    def tokenizer(self):
        return self.tok

    def clean_base(self):
        """Return the frozen base with any adapter removed — lets the trainer REUSE this one
        loaded copy instead of loading a second (so 12B fits in 48 GB). Memory-sharing path."""
        from peft import PeftModel
        if isinstance(self.model, PeftModel):
            self._base = self.model.unload()
            self.model = self._base
            self._adapter_path = None
        return self._base

    def set_adapter(self, path: Optional[str]) -> None:
        from peft import PeftModel
        with self.exclusive:  # never swap while another thread is generating (F15)
            self._set_adapter_locked(path)

    def _set_adapter_locked(self, path: Optional[str]) -> None:
        # Binding is performed at every tenant-scoped request. Re-loading an
        # already-active LoRA is unnecessary and, on the real MPS path, repeated
        # unload/reinject cycles made later greedy completions drift from the
        # promotion-gate batch. The requested state is already satisfied.
        if path == self._adapter_path:
            return
        from peft import PeftModel
        # PeftModel.from_pretrained injects LoRA layers INTO the base in place, so we must
        # unload() to truly restore the frozen base before applying a new adapter or rolling
        # back — otherwise rollback silently keeps the adapter active.
        if isinstance(self.model, PeftModel):
            self._base = self.model.unload()   # remove LoRA layers → clean base
            self.model = self._base
        if path is None:                       # rollback → frozen base (now clean)
            self._adapter_path = None
            return
        self.model = PeftModel.from_pretrained(self._base, path)
        self._adapter_path = path

    _TEMPLATE_MARKERS = ("<start_of_turn>", "<|im_start|>", "[INST]", "<|user|>")

    def _render_chat(self, prompt: str) -> str:
        """Instruct models need their chat template; raw completion prompting degrades them
        badly (found by the v239 owner-session simulation). Callers that already rendered a
        template pass through untouched."""
        if not getattr(self.tok, "chat_template", None):
            return prompt
        if any(m in prompt for m in self._TEMPLATE_MARKERS):
            return prompt
        messages = [{"role": "user", "content": prompt}]
        try:
            return self.tok.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        except TypeError:
            return self.tok.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True)

    def generate(self, prompt: str, max_new_tokens: Optional[int] = None, **kw) -> str:
        with self.exclusive:  # hold the model for the whole forward pass (F15)
            return self._generate_locked(prompt, max_new_tokens, **kw)

    def generate_chat(self, messages: list[dict], tools: Optional[list[dict]] = None,
                      max_new_tokens: Optional[int] = None) -> dict:
        """Run the model's native multi-turn/tool protocol.

        This is the transport-neutral seam used by the OpenAI-compatible API.  It
        deliberately delegates both rendering and parsing to the checkpoint's
        tokenizer instead of teaching the gateway any particular tool names or
        application workflow.  Gemma 4 exposes ``tools`` in its chat template and
        a ``response_schema``/``parse_response`` pair; another checkpoint can use
        the same method when it exposes those standard tokenizer capabilities.
        """
        with self.exclusive:
            if not getattr(self.tok, "chat_template", None):
                raise RuntimeError("configured tokenizer has no chat template")
            if tools and not hasattr(self.tok, "parse_response"):
                raise RuntimeError("configured tokenizer cannot parse native tool calls")

            template_messages = normalize_chat_template_messages(messages)
            render_kw = {
                "tokenize": False,
                "add_generation_prompt": True,
            }
            if tools:
                render_kw["tools"] = tools
            try:
                prompt = self.tok.apply_chat_template(
                    template_messages, enable_thinking=False, **render_kw,
                )
            except TypeError:
                prompt = self.tok.apply_chat_template(template_messages, **render_kw)

            inputs = self.tok(prompt, return_tensors="pt").to(self.device)
            requested_tokens = max_new_tokens or self.cfg.max_new_tokens
            gen_kw = {"max_new_tokens": min(requested_tokens, self.cfg.max_new_tokens)}
            if self.cfg.temperature > 0:
                gen_kw.update(do_sample=True, temperature=self.cfg.temperature)
            else:
                gen_kw.update(do_sample=False)
            expects_json = any(
                "json" in str(message.get("content") or "").casefold()
                for message in messages
            )
            if expects_json:
                from transformers import StoppingCriteriaList
                gen_kw["stopping_criteria"] = StoppingCriteriaList([
                    _CompleteJSONObjectCriteria(
                        self.tok, inputs["input_ids"].shape[1],
                    ),
                ])
            with self._torch.no_grad():
                out = self.model.generate(**inputs, **gen_kw)
            seq = out[0][inputs["input_ids"].shape[1]:]

            # Native response parsers need the special tool boundary tokens.  The
            # ordinary text path intentionally strips them, so keep this decode
            # local to the chat method.
            raw = self.tok.decode(seq, skip_special_tokens=False)
            plain_text = self.tok.decode(seq, skip_special_tokens=True)
            parsed = _parse_native_chat_response(self.tok, raw, plain_text)
            parsed = parsed or {}
            calls = []
            for item in parsed.get("tool_calls") or []:
                function = item.get("function") or {}
                arguments = function.get("arguments", {})
                if not isinstance(arguments, str):
                    arguments = json.dumps(arguments, ensure_ascii=False, separators=(",", ":"))
                calls.append({
                    "id": item.get("id") or f"call_{uuid.uuid4().hex}",
                    "type": "function",
                    "function": {
                        "name": function.get("name", ""),
                        "arguments": arguments,
                    },
                })
            content = parsed.get("content") or ""
            # Some tokenizer response schemas leave a terminal EOS marker in
            # the parsed text even though tool boundaries were parsed correctly.
            # Remove declared special tokens generically; never checkpoint-name
            # or tool-name literals.
            for token in getattr(self.tok, "all_special_tokens", []):
                content = content.replace(token, "")
            return {
                "content": content.strip(),
                "tool_calls": calls,
                "finish_reason": "tool_calls" if calls else "stop",
                "prompt_tokens": int(inputs["input_ids"].shape[1]),
                "completion_tokens": int(seq.shape[0]),
                "raw": raw,
            }

    def _generate_locked(self, prompt: str, max_new_tokens: Optional[int] = None, **kw) -> str:
        text, _, _ = self._generate_completion_locked(prompt, max_new_tokens)
        return text

    def _generate_completion_locked(
            self, prompt: str, max_new_tokens: Optional[int] = None):
        """Run the one canonical decoding path and retain its exact token IDs.

        Confidence collection must not change decoding. In particular, requesting
        ``output_scores`` from ``transformers.generate`` changed two greedy Gemma
        completions in the v327 MPS audit. Both the ordinary gate and the scored UI
        path therefore call this exact operation; scored generation estimates token
        likelihood in a separate teacher-forced forward pass afterwards.
        """
        inputs = self.tok(self._render_chat(prompt), return_tensors="pt").to(self.device)
        gen_kw = {"max_new_tokens": max_new_tokens or self.cfg.max_new_tokens}
        if self.cfg.temperature > 0:
            gen_kw.update(do_sample=True, temperature=self.cfg.temperature)
        else:
            # force greedy explicitly: some models (Gemma 4) ship a sampling
            # generation_config, so omitting do_sample silently samples — found by the
            # v245 owner session (nondeterministic evals + a NaN/multinomial crash)
            gen_kw.update(do_sample=False)
        with self._torch.no_grad():
            out = self.model.generate(**inputs, **gen_kw)
        seq = out[0][inputs["input_ids"].shape[1]:]
        text = self.tok.decode(seq, skip_special_tokens=True)
        return text, inputs, seq

    def _score_completion_locked(self, inputs, seq) -> Optional[float]:
        """Mean conditional log probability of already-generated completion IDs.

        This deliberately performs no second decode and never feeds scoring options
        into ``generate``. The score is optional provenance; failure cannot change or
        suppress the answer that was already generated.
        """
        try:
            if int(seq.shape[0]) == 0:
                return None
            prompt_ids = inputs["input_ids"]
            completion_ids = seq.unsqueeze(0)
            full_ids = self._torch.cat((prompt_ids, completion_ids), dim=1)
            model_inputs = {"input_ids": full_ids}
            if "attention_mask" in inputs:
                suffix_mask = self._torch.ones(
                    (inputs["attention_mask"].shape[0], completion_ids.shape[1]),
                    dtype=inputs["attention_mask"].dtype,
                    device=inputs["attention_mask"].device,
                )
                model_inputs["attention_mask"] = self._torch.cat(
                    (inputs["attention_mask"], suffix_mask), dim=1,
                )
            with self._torch.no_grad():
                out = self.model(**model_inputs)
            start = prompt_ids.shape[1] - 1
            logits = out.logits[:, start:start + completion_ids.shape[1], :]
            log_probs = self._torch.log_softmax(logits, dim=-1)
            token_log_probs = log_probs.gather(
                2, completion_ids.unsqueeze(-1),
            ).squeeze(-1)
            return float(token_log_probs.mean())
        except Exception:  # noqa: BLE001 -- confidence is optional, answers are not
            return None

    def score_text(self, text: str) -> Optional[float]:
        """v302: mean token logprob of `text` under the model (teacher-forced, no
        generation — one forward pass). Low = the text contains sequences the
        model has rarely/never seen; used to flag made-up entities in QUESTIONS
        ('the quibsen rate') before any answer can hallucinate them."""
        with self.exclusive:
            try:
                ids = self.tok(text, return_tensors="pt").to(self.device)
                with self._torch.no_grad():
                    out = self.model(**ids)
                logits = out.logits[0, :-1]
                targets = ids["input_ids"][0, 1:]
                lp = self._torch.log_softmax(logits, dim=-1)
                tok_lp = lp.gather(1, targets.unsqueeze(1)).squeeze(1)
                return float(tok_lp.mean())
            except Exception:  # noqa: BLE001
                return None

    def score_text_detail(self, text: str) -> Optional[dict]:
        """v302b: per-token statistics of `text` under the model. The MIN token
        logprob is the entity-surprise signal — language-robust where the mean
        is not (a PT sentence has a low mean under an EN-leaning prior, but
        'França' is individually probable while 'zorvex' is improbable in ANY
        language)."""
        with self.exclusive:
            try:
                ids = self.tok(text, return_tensors="pt").to(self.device)
                with self._torch.no_grad():
                    out = self.model(**ids)
                logits = out.logits[0, :-1]
                targets = ids["input_ids"][0, 1:]
                lp = self._torch.log_softmax(logits, dim=-1)
                tok_lp = lp.gather(1, targets.unsqueeze(1)).squeeze(1)
                vals = sorted(float(x) for x in tok_lp)
                return {"mean": sum(vals) / len(vals), "min": vals[0],
                        "bottom2": sum(vals[:2]) / min(2, len(vals))}
            except Exception:  # noqa: BLE001
                return None

    def generate_scored(self, prompt: str,
                        max_new_tokens: Optional[int] = None) -> tuple[str, Optional[float]]:
        """v302 calibrated confidence: generate AND return the mean token logprob
        of the answer — how 'sure' the model was of its own words. The raw number
        is meaningless to users; engine bins it against thresholds CALIBRATED on a
        held-out battery (accuracy measured per bin) before anything is shown."""
        with self.exclusive:
            text, inputs, seq = self._generate_completion_locked(prompt, max_new_tokens)
            return text, self._score_completion_locked(inputs, seq)


class MLXLLM:
    """Apple-Silicon inference for quantized models with QLoRA adapters.

    MLX keeps the 4-bit Gemma deployment lane within a few gigabytes and uses a
    bounded, quantized KV cache for long agent prompts. Adapter changes reload
    the memory-mapped base with the requested MLX adapter; the external API
    keeps the selected adapter resident until a different pack is requested.
    """

    restore_adapter_after_request = False

    def __init__(self, cfg: ModelConfig):
        from concurrent.futures import ThreadPoolExecutor
        import threading
        from mlx_lm import load

        self.exclusive = threading.RLock()
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mlx-inference")
        self.cfg = cfg
        self._load = load
        self._adapter_path: Optional[str] = None
        self.model, self.tok = self._executor.submit(load, cfg.name).result()

    @property
    def active_adapter(self) -> Optional[str]:
        return self._adapter_path

    @property
    def tokenizer(self):
        return self.tok

    def set_adapter(self, path: Optional[str]) -> None:
        with self.exclusive:
            self._executor.submit(self._set_adapter_worker, path).result()

    def _set_adapter_worker(self, path: Optional[str]) -> None:
        if path == self._adapter_path:
            return
        import gc
        import mlx.core as mx

        old_model = self.model
        self.model, self.tok = self._load(self.cfg.name, adapter_path=path)
        self._adapter_path = path
        del old_model
        gc.collect()
        mx.clear_cache()

    def _render_chat(self, prompt: str) -> str:
        if any(marker in prompt for marker in self._TEMPLATE_MARKERS):
            return prompt
        return self._apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False, add_generation_prompt=True,
        )

    def _apply_chat_template(self, messages: list[dict], **kwargs) -> str:
        """Render compact inference prompts when the tokenizer supports it.

        Some current instruct checkpoints expose an ``enable_thinking`` template
        switch.  The training targets and evaluation rubrics score the answer,
        not a hidden reasoning transcript, so request the compact form without
        coupling the gateway to a checkpoint name.  Older templates either
        ignore the extra variable or reject it; the latter get the standard
        capability fallback.
        """
        try:
            return self.tok.apply_chat_template(
                messages, enable_thinking=False, **kwargs,
            )
        except TypeError:
            return self.tok.apply_chat_template(messages, **kwargs)

    _TEMPLATE_MARKERS = ("<start_of_turn>", "<|im_start|>", "[INST]", "<|user|>")

    def _generate_prompt(self, prompt: str, max_new_tokens: Optional[int],
                         *, expects_json: bool = False) -> tuple[str, int, int]:
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler

        cap = min(max_new_tokens or self.cfg.max_new_tokens, self.cfg.max_new_tokens)
        sampler = make_sampler(temp=self.cfg.temperature)
        pieces: list[str] = []
        completion_tokens = 0
        generator = stream_generate(
            self.model, self.tok, prompt, max_tokens=cap, sampler=sampler,
            max_kv_size=self.cfg.context_window,
            kv_bits=self.cfg.kv_cache_bits,
            quantized_kv_start=self.cfg.kv_cache_quantization_start,
        )
        try:
            for response in generator:
                pieces.append(response.text)
                completion_tokens = response.generation_tokens
                if expects_json and _CompleteJSONObjectCriteria.complete("".join(pieces)):
                    break
        finally:
            generator.close()
        prompt_tokens = len(self.tok.encode(prompt))
        return "".join(pieces), prompt_tokens, completion_tokens

    def generate(self, prompt: str, max_new_tokens: Optional[int] = None, **_kw) -> str:
        with self.exclusive:
            return self._executor.submit(
                self._generate_worker, prompt, max_new_tokens,
            ).result()

    def _generate_worker(self, prompt: str, max_new_tokens: Optional[int]) -> str:
        rendered = self._render_chat(prompt)
        text, _, _ = self._generate_prompt(rendered, max_new_tokens)
        return text.strip()

    def generate_chat(self, messages: list[dict], tools: Optional[list[dict]] = None,
                      max_new_tokens: Optional[int] = None) -> dict:
        with self.exclusive:
            return self._executor.submit(
                self._generate_chat_worker, messages, tools, max_new_tokens,
            ).result()

    def _generate_chat_worker(self, messages: list[dict], tools: Optional[list[dict]],
                              max_new_tokens: Optional[int]) -> dict:
        render_kw = {"tokenize": False, "add_generation_prompt": True}
        if tools:
            render_kw["tools"] = tools
        prompt = self._apply_chat_template(
            normalize_chat_template_messages(messages), **render_kw,
        )
        expects_json = any(
            "json" in str(message.get("content") or "").casefold()
            for message in messages
        )
        raw, prompt_tokens, completion_tokens = self._generate_prompt(
            prompt, max_new_tokens, expects_json=expects_json,
        )
        parsed = _parse_native_chat_response(self.tok, raw, raw) or {}
        if not parsed.get("tool_calls"):
            bare_call = _parse_bare_offered_tool_call(raw, tools)
            if bare_call is not None:
                parsed = {"role": "assistant", "content": "", "tool_calls": [bare_call]}
        calls = []
        for item in parsed.get("tool_calls") or []:
            function = item.get("function") or {}
            arguments = function.get("arguments", {})
            if not isinstance(arguments, str):
                arguments = json.dumps(arguments, ensure_ascii=False, separators=(",", ":"))
            calls.append({
                "id": item.get("id") or f"call_{uuid.uuid4().hex}",
                "type": "function",
                "function": {"name": function.get("name", ""),
                             "arguments": arguments},
            })
        content = (parsed.get("content") or "").strip()
        return {
            "content": content,
            "tool_calls": calls,
            "finish_reason": "tool_calls" if calls else "stop",
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
        }

    def generate_scored(self, prompt: str,
                        max_new_tokens: Optional[int] = None) -> tuple[str, Optional[float]]:
        return self.generate(prompt, max_new_tokens), None


class OpenRouterLLM:
    """Cloud backend (OpenRouter) behind the same LLM interface. Lets the WHOLE system run on a
    hosted model (e.g. the base 12B) with no local GPU — useful for measuring system-level
    reasoning strategies while the local GPU is busy training. Adapters are local-only, so
    set_adapter is a no-op here (cloud base has no LoRA). Key from env LC_OR_KEY (never logged)."""

    def __init__(self, cfg: ModelConfig):
        self.cfg = cfg
        self._key = os.environ.get("LC_OR_KEY") or os.environ.get("OPENROUTER_API_KEY")
        if not self._key:
            raise RuntimeError("OpenRouterLLM needs LC_OR_KEY (or OPENROUTER_API_KEY) in the env")

    @property
    def active_adapter(self) -> Optional[str]:
        return None

    def set_adapter(self, path: Optional[str]) -> None:
        if path:                                   # cloud base can't load a local LoRA — be honest
            raise NotImplementedError("OpenRouterLLM serves a fixed hosted model; no local adapter")

    def generate(self, prompt: str, max_new_tokens: Optional[int] = None,
                 temperature: Optional[float] = None, **kw) -> str:
        import time
        import urllib.request
        body = json.dumps({
            "model": self.cfg.name,
            "temperature": self.cfg.temperature if temperature is None else temperature,
            "max_tokens": max_new_tokens or self.cfg.max_new_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }).encode()
        for attempt in range(4):
            try:
                req = urllib.request.Request(
                    "https://openrouter.ai/api/v1/chat/completions", data=body,
                    headers={"Authorization": f"Bearer {self._key}", "Content-Type": "application/json"})
                r = json.loads(urllib.request.urlopen(req, timeout=180).read())
                return r["choices"][0]["message"]["content"] or ""
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(2 * (attempt + 1))


class LlamaCppLLM:
    """Universal CPU runtime (the cognitive-core deployment path): 4-bit GGUF via
    llama.cpp. Runs on any x86/ARM CPU in ~5 GB RAM — no GPU, no PyTorch — which is
    what makes 'intelligence at the level you need, on the device you own' a real
    claim rather than a Mac-only demo.

    HONEST BOUNDARY: inference-only. The weights lane (LoRA training + gated
    promotion) needs the transformers runtime; a taught adapter can be merged and
    re-quantized offline for deployment here. set_adapter() is therefore a no-op
    that records the request — engine answer paths bind champions on every ask and
    must not crash, but this runtime never pretends an adapter is active.

    cfg.name: a local .gguf path, or an HF repo id (e.g.
    'google/gemma-4-E4B-it-qat-q4_0-gguf'); downloads on first use.
    cfg.device: 'cpu' forces zero GPU offload (the universality benchmark);
    anything else lets llama.cpp offload to Metal/CUDA when compiled in."""

    def __init__(self, cfg: ModelConfig):
        import threading

        from llama_cpp import Llama

        self.cfg = cfg
        self.exclusive = threading.RLock()
        self._adapter_path: Optional[str] = None
        n_gpu_layers = 0 if cfg.device == "cpu" else -1
        common = dict(n_ctx=8192, n_gpu_layers=n_gpu_layers, verbose=False)
        if os.path.exists(cfg.name):
            self.llm = Llama(model_path=cfg.name, **common)
        else:
            # pick the language-model GGUF: repos often also ship an mmproj
            # (vision projector) .gguf — '*.gguf' would be ambiguous
            from huggingface_hub import list_repo_files
            ggufs = [f for f in list_repo_files(cfg.name)
                     if f.endswith(".gguf") and "mmproj" not in f.lower()]
            if not ggufs:
                raise RuntimeError(f"no model .gguf found in {cfg.name}")
            self.llm = Llama.from_pretrained(
                repo_id=cfg.name, filename=sorted(ggufs)[0], **common)

    @property
    def active_adapter(self) -> Optional[str]:
        return None                     # never claims an adapter is active

    def set_adapter(self, path: Optional[str]) -> None:
        # honest no-op: recorded for observability, never silently applied
        if path and path != self._adapter_path:
            print(f"[llamacpp] adapter requested but unsupported on this runtime "
                  f"(inference-only): {path}", flush=True)
        self._adapter_path = path

    def generate(self, prompt: str, max_new_tokens: Optional[int] = None, **kw) -> str:
        with self.exclusive:
            out = self.llm.create_chat_completion(
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_new_tokens or self.cfg.max_new_tokens,
                temperature=self.cfg.temperature)
        return (out["choices"][0]["message"]["content"] or "").strip()

    def generate_scored(self, prompt: str,
                        max_new_tokens: Optional[int] = None) -> tuple[str, Optional[float]]:
        """v302: text + mean token logprob (see TransformersLLM.generate_scored)."""
        with self.exclusive:
            try:
                out = self.llm.create_chat_completion(
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_new_tokens or self.cfg.max_new_tokens,
                    temperature=self.cfg.temperature, logprobs=True)
                text = (out["choices"][0]["message"]["content"] or "").strip()
                lp = out["choices"][0].get("logprobs") or {}
                toks = lp.get("content") or lp.get("token_logprobs") or []
                vals = [t["logprob"] if isinstance(t, dict) else t
                        for t in toks if t is not None]
                mean_lp = sum(vals) / len(vals) if vals else None
                return text, mean_lp
            except TypeError:               # older llama-cpp without chat logprobs
                return self.generate(prompt, max_new_tokens), None


def get_llm(cfg: ModelConfig) -> LLM:
    if cfg.runtime == "transformers":
        return TransformersLLM(cfg)
    if cfg.runtime == "mlx":
        return MLXLLM(cfg)
    if cfg.runtime == "openrouter":
        return OpenRouterLLM(cfg)
    if cfg.runtime == "llamacpp":
        return LlamaCppLLM(cfg)
    return StubLLM()
