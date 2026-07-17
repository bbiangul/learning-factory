import threading
from types import SimpleNamespace

import torch

from learning_core.config import ModelConfig
from learning_core.llm.gateway import (
    MLXLLM,
    TransformersLLM,
    _CompleteJSONObjectCriteria,
    generate_tool_policy_chat,
    normalize_chat_template_messages,
    _parse_bare_offered_tool_call,
    _parse_native_chat_response,
)


class _Batch(dict):
    def to(self, _device):
        return self


class _Tokenizer:
    chat_template = None

    def __call__(self, _text, return_tensors=None):
        assert return_tensors == "pt"
        return _Batch(
            input_ids=torch.tensor([[1, 2]]),
            attention_mask=torch.tensor([[1, 1]]),
        )

    def decode(self, ids, skip_special_tokens=False):
        assert skip_special_tokens is True
        return "learned completion" if ids.tolist() == [3, 4] else "unexpected"


class _Model:
    def __init__(self):
        self.generation_calls = []

    def generate(self, **kwargs):
        self.generation_calls.append({
            key: value for key, value in kwargs.items()
            if key not in {"input_ids", "attention_mask", "stopping_criteria"}
        })
        return torch.tensor([[1, 2, 3, 4]])

    def __call__(self, **kwargs):
        # Teacher-forced confidence pass over prompt + completion. Tokens 3 and 4
        # are probable at the positions that predict them.
        logits = torch.zeros((1, kwargs["input_ids"].shape[1], 8))
        logits[0, 1, 3] = 5.0
        logits[0, 2, 4] = 5.0
        return SimpleNamespace(logits=logits)


def _fake_transformers_llm():
    llm = object.__new__(TransformersLLM)
    llm.exclusive = threading.RLock()
    llm.cfg = ModelConfig(temperature=0.0, max_new_tokens=17)
    llm.device = "cpu"
    llm.tok = _Tokenizer()
    llm.model = _Model()
    llm._torch = torch
    return llm


def test_scored_and_unscored_generation_use_identical_deterministic_decode():
    llm = _fake_transformers_llm()

    plain = llm.generate("QUESTION: private task")
    scored, mean_logprob = llm.generate_scored("QUESTION: private task")

    assert scored == plain == "learned completion"
    assert mean_logprob is not None
    assert llm.model.generation_calls == [
        {"max_new_tokens": 17, "do_sample": False},
        {"max_new_tokens": 17, "do_sample": False},
    ]
    assert all("output_scores" not in call for call in llm.model.generation_calls)
    assert all("return_dict_in_generate" not in call for call in llm.model.generation_calls)


def test_rebinding_same_transformers_adapter_is_a_noop():
    llm = object.__new__(TransformersLLM)
    llm._adapter_path = "/tmp/already-active"
    sentinel = object()
    llm.model = sentinel

    # The early return occurs without importing PEFT or touching model state.
    llm._set_adapter_locked("/tmp/already-active")

    assert llm.model is sentinel
    assert llm.active_adapter == "/tmp/already-active"


def test_mlx_chat_template_disables_optional_thinking_generically():
    calls = []

    class Tokenizer:
        def apply_chat_template(self, messages, **kwargs):
            calls.append((messages, kwargs))
            return "rendered compact chat"

    llm = object.__new__(MLXLLM)
    llm.tok = Tokenizer()

    rendered = llm._render_chat("Answer this task.")

    assert rendered == "rendered compact chat"
    assert calls[0][1] == {
        "tokenize": False,
        "add_generation_prompt": True,
        "enable_thinking": False,
    }


def test_mlx_chat_template_falls_back_when_switch_is_unsupported():
    calls = []

    class Tokenizer:
        def apply_chat_template(self, messages, **kwargs):
            calls.append(kwargs)
            if "enable_thinking" in kwargs:
                raise TypeError("unsupported template variable")
            return "legacy chat"

    llm = object.__new__(MLXLLM)
    llm.tok = Tokenizer()

    assert llm._render_chat("Answer this task.") == "legacy chat"
    assert calls == [
        {"tokenize": False, "add_generation_prompt": True,
         "enable_thinking": False},
        {"tokenize": False, "add_generation_prompt": True},
    ]


def test_native_chat_generation_caps_caller_budget_at_model_limit():
    llm = _fake_transformers_llm()
    llm.tok.chat_template = "available"
    llm.tok.response_schema = {"type": "object"}
    llm.tok.apply_chat_template = lambda messages, **kwargs: "rendered chat"
    llm.tok.parse_response = lambda raw: {"role": "assistant", "content": "ok"}
    llm.tok.decode = lambda ids, skip_special_tokens=False: "native response"

    response = llm.generate_chat(
        [{"role": "user", "content": "hello"}], max_new_tokens=16_384,
    )

    assert response["content"] == "ok"
    assert llm.model.generation_calls == [
        {"max_new_tokens": 17, "do_sample": False},
    ]


def test_complete_json_stopping_criterion_is_structural_and_tool_safe():
    assert _CompleteJSONObjectCriteria.complete('{"answer":{"x":"} inside"}}')
    assert _CompleteJSONObjectCriteria.complete('```json\n{"answer":true}')
    assert not _CompleteJSONObjectCriteria.complete('{"answer":{"x":1}')
    assert not _CompleteJSONObjectCriteria.complete(
        '<|tool_call|>{"name":"search","arguments":{}}',
    )
    assert _CompleteJSONObjectCriteria.complete('Here is the requested JSON: {"x":1}')
    assert not _CompleteJSONObjectCriteria.complete('ordinary prose without an object')


def test_native_chat_parser_falls_back_to_template_tool_envelope():
    tokenizer = SimpleNamespace(response_schema=None)
    parsed = _parse_native_chat_response(
        tokenizer,
        '<tool_call>\n{"name":"search","arguments":{"query":"prazo"}}\n</tool_call>',
        '<tool_call>\n{"name":"search","arguments":{"query":"prazo"}}\n</tool_call>',
    )

    assert parsed["content"] == ""
    assert parsed["tool_calls"] == [{
        "type": "function",
        "function": {"name": "search", "arguments": {"query": "prazo"}},
    }]

    gemma = _parse_native_chat_response(
        tokenizer,
        '<|tool_call>call:search{{"keywords":"prazo"}}<tool_call|>',
        '<|tool_call>call:search{{"keywords":"prazo"}}<tool_call|>',
    )
    assert gemma["tool_calls"][0]["function"] == {
        "name": "search", "arguments": {"keywords": "prazo"},
    }

    xml = _parse_native_chat_response(
        tokenizer,
        "<tool_call>\n<function=search>\n"
        "<parameter=query>\nprazo edital\n</parameter>\n"
        "<parameter=limit>\n3\n</parameter>\n"
        "<parameter=filters>\n{\"kind\":\"annex\"}\n</parameter>\n"
        "</function>\n</tool_call>",
        "",
    )
    assert xml["tool_calls"][0]["function"] == {
        "name": "search",
        "arguments": {
            "query": "prazo edital",
            "limit": 3,
            "filters": {"kind": "annex"},
        },
    }


def test_native_parser_literal_envelope_falls_through_to_generic_parser():
    raw = '<tool_call>{"name":"search","arguments":{}}</tool_call>'
    tokenizer = SimpleNamespace(
        response_schema={"type": "object"},
        parse_response=lambda _raw: {"role": "assistant", "content": raw},
    )
    parsed = _parse_native_chat_response(tokenizer, raw, raw)
    assert parsed["content"] == ""
    assert parsed["tool_calls"] == [{
        "type": "function",
        "function": {"name": "search", "arguments": {}},
    }]


def test_bare_tool_object_is_recovered_only_for_an_offered_function():
    tools = [{"type": "function", "function": {
        "name": "get_bundle_index", "parameters": {"type": "object"},
    }}]
    recovered = _parse_bare_offered_tool_call(
        '{"name":"get_bundle_index","arguments":{}}', tools,
    )
    assert recovered == {
        "type": "function",
        "function": {"name": "get_bundle_index", "arguments": {}},
    }

    assert _parse_bare_offered_tool_call(
        '{"name":"not_offered","arguments":{}}', tools,
    ) is None
    assert _parse_bare_offered_tool_call(
        '{"name":"report title","arguments":{}}', None,
    ) is None


def test_bare_tool_parser_accepts_json_fence_and_rejects_nonobject_arguments():
    tools = [{"type": "function", "function": {"name": "search"}}]
    assert _parse_bare_offered_tool_call(
        '```json\n{"name":"search","arguments":{"query":"prazo"}}\n```', tools,
    )["function"]["arguments"] == {"query": "prazo"}
    assert _parse_bare_offered_tool_call(
        '{"name":"search","arguments":["prazo"]}', tools,
    ) is None


def test_chat_template_normalization_decodes_only_argument_objects():
    messages = [{"role": "assistant", "tool_calls": [
        {"type": "function", "function": {
            "name": "search", "arguments": '{"query":"prazo"}',
        }},
        {"type": "function", "function": {
            "name": "invalid", "arguments": "not json",
        }},
        {"type": "function", "function": {
            "name": "array", "arguments": '["not", "an", "object"]',
        }},
    ]}]

    normalized = normalize_chat_template_messages(messages)

    assert normalized[0]["tool_calls"][0]["function"]["arguments"] == {
        "query": "prazo",
    }
    assert normalized[0]["tool_calls"][1]["function"]["arguments"] == "not json"
    assert normalized[0]["tool_calls"][2]["function"]["arguments"] == (
        '["not", "an", "object"]'
    )
    assert messages[0]["tool_calls"][0]["function"]["arguments"] == (
        '{"query":"prazo"}'
    )


class _PolicyLLM:
    def __init__(self, policy_result, base_result):
        self.active_adapter = None
        self.policy_result = policy_result
        self.base_result = base_result
        self.calls = []

    def set_adapter(self, path):
        self.active_adapter = path

    def generate_chat(self, messages, tools=None, max_new_tokens=None):
        self.calls.append((self.active_adapter, messages, tools, max_new_tokens))
        result = self.policy_result if self.active_adapter else self.base_result
        return dict(result)


def test_tool_policy_exposes_only_a_valid_offered_call():
    tools = [{"type": "function", "function": {"name": "inspect_source"}}]
    policy = {"content": "", "tool_calls": [{
        "type": "function", "function": {
            "name": "inspect_source", "arguments": "{}",
        },
    }], "prompt_tokens": 4, "completion_tokens": 2}
    llm = _PolicyLLM(policy, {"content": "base", "tool_calls": []})

    result = generate_tool_policy_chat(
        llm, [{"role": "user", "content": "Check it"}], tools,
        "/adapter", max_new_tokens=64,
    )

    assert result == policy
    assert [call[0] for call in llm.calls] == ["/adapter"]
    assert llm.active_adapter is None


def test_tool_policy_discards_prose_and_unoffered_calls_for_clean_base():
    tools = [{"type": "function", "function": {"name": "inspect_source"}}]
    base = {
        "content": "source-grounded base answer", "tool_calls": [],
        "prompt_tokens": 5, "completion_tokens": 3,
    }
    for policy in (
        {"content": "unsafe adapter prose", "tool_calls": [],
         "prompt_tokens": 4, "completion_tokens": 2},
        {"content": "", "tool_calls": [{"type": "function", "function": {
            "name": "delete_everything", "arguments": "{}",
        }}], "prompt_tokens": 4, "completion_tokens": 2},
    ):
        llm = _PolicyLLM(policy, base)
        result = generate_tool_policy_chat(
            llm, [{"role": "user", "content": "Check it"}], tools, "/adapter",
        )
        assert result["content"] == "source-grounded base answer"
        assert result["prompt_tokens"] == 9
        assert result["completion_tokens"] == 5
        assert [call[0] for call in llm.calls] == ["/adapter", None]
        assert llm.active_adapter is None


def test_tool_policy_discards_parallel_calls_for_clean_base():
    tools = [{"type": "function", "function": {"name": "inspect_source"}}]
    policy = {
        "content": "", "prompt_tokens": 4, "completion_tokens": 2,
        "tool_calls": [
            {"type": "function", "function": {
                "name": "inspect_source", "arguments": '{"part":1}',
            }},
            {"type": "function", "function": {
                "name": "inspect_source", "arguments": '{"part":2}',
            }},
        ],
    }
    base = {
        "content": "", "tool_calls": [{"type": "function", "function": {
            "name": "inspect_source", "arguments": '{"part":1}',
        }}], "prompt_tokens": 5, "completion_tokens": 3,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, [{"role": "user", "content": "Check it"}], tools, "/adapter",
    )

    assert len(result["tool_calls"]) == 1
    assert result["prompt_tokens"] == 9
    assert [call[0] for call in llm.calls] == ["/adapter", None]


def test_tool_policy_budget_recovers_with_clean_base_and_no_offered_tools():
    tools = [{"type": "function", "function": {"name": "inspect_source"}}]
    messages = [
        {"role": "user", "content": "Return JSON after checking evidence."},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "inspect_source", "arguments": "{}",
            }},
        ]},
        {"role": "tool", "name": "inspect_source", "content": "verified"},
    ]
    base = {
        "content": '{"status":"verified"}', "tool_calls": [],
        "prompt_tokens": 12, "completion_tokens": 5,
    }
    llm = _PolicyLLM({"content": "", "tool_calls": []}, base)

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter",
        max_tool_calls_before_recovery=1,
    )

    assert result["content"] == '{"status":"verified"}'
    assert result["recovery_reason"] == "tool_call_budget"
    assert len(llm.calls) == 1
    active_adapter, recovery_messages, recovery_tools, _ = llm.calls[0]
    assert active_adapter is None
    assert recovery_tools is None
    assert recovery_messages[:-1] == messages
    assert "tool-use budget has been reached" in recovery_messages[-1]["content"]


def test_learned_stop_signal_discards_adapter_prose_and_uses_clean_base():
    tools = [{"type": "function", "function": {"name": "inspect_source"}}]
    messages = [
        {"role": "user", "content": "Return exact JSON after evidence."},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "inspect_source", "arguments": "{}",
            }},
        ]},
        {"role": "tool", "name": "inspect_source", "content": "verified"},
    ]
    policy = {
        "content": "untrusted adapter final", "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 7, "completion_tokens": 4,
    }
    base = {
        "content": '{"status":"verified"}', "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 12, "completion_tokens": 5,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter", learned_tool_stop_signal=True,
    )

    assert result["content"] == '{"status":"verified"}'
    assert "untrusted adapter final" not in result["content"]
    assert result["recovery_reason"] == "learned_tool_stop"
    assert result["prompt_tokens"] == 19
    assert result["completion_tokens"] == 9
    assert [call[0] for call in llm.calls] == ["/adapter", None]
    assert llm.calls[1][2] is None


def test_learned_stop_can_opt_in_to_gated_adapter_final():
    tools = [{"type": "function", "function": {"name": "inspect_source"}}]
    messages = [
        {"role": "user", "content": "Return exact JSON after evidence."},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "inspect_source", "arguments": "{}",
            }},
        ]},
        {"role": "tool", "name": "inspect_source", "content": "verified"},
    ]
    policy = {
        "content": '{"status":"verified"}', "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 7, "completion_tokens": 5,
    }
    base = {
        "content": "base should not run", "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 12, "completion_tokens": 4,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter", learned_tool_stop_signal=True,
        learned_tool_stop_return_adapter_final=True,
    )

    assert result["content"] == '{"status":"verified"}'
    assert result["recovery_reason"] == "learned_tool_stop_adapter_final"
    assert [call[0] for call in llm.calls] == ["/adapter"]


def test_validity_guard_accepts_a_supported_complete_json_final():
    tools = [{"type": "function", "function": {"name": "read_record"}}]
    expected = '{"status":"verified","source":"r1"}'
    messages = [
        {"role": "system", "content": (
            "Use the tools, then return JSON with exactly two top-level keys."
        )},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "read_record", "arguments": '{"id":"r1"}',
            }},
        ]},
        {"role": "tool", "name": "read_record", "content": (
            "VERIFIED_RECORD " + expected
        )},
    ]
    policy = {
        "content": expected, "tool_calls": [], "finish_reason": "stop",
        "prompt_tokens": 7, "completion_tokens": 5,
    }
    llm = _PolicyLLM(policy, {"content": "base should not run", "tool_calls": []})

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter", learned_tool_stop_signal=True,
        learned_tool_stop_return_adapter_final=True,
        learned_tool_stop_validate_adapter_final=True,
        learned_tool_stop_require_tool_support=True,
    )

    assert result["content"] == expected
    assert result["recovery_reason"] == "learned_tool_stop_adapter_final"
    assert [call[0] for call in llm.calls] == ["/adapter"]


def test_validity_guard_rejects_unsupported_json_and_restores_caller_tools():
    tools = [{"type": "function", "function": {"name": "read_record"}}]
    messages = [
        {"role": "system", "content": "Return JSON after using evidence."},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "read_record", "arguments": '{"id":"r1"}',
            }},
        ]},
        {"role": "tool", "name": "read_record", "content": "record r1 is pending"},
    ]
    policy = {
        "content": '{"status":"verified"}', "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 7, "completion_tokens": 5,
    }
    base = {
        "content": "", "tool_calls": [{"type": "function", "function": {
            "name": "read_record", "arguments": '{"id":"r2"}',
        }}], "finish_reason": "tool_calls", "prompt_tokens": 11,
        "completion_tokens": 4,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter", learned_tool_stop_signal=True,
        learned_tool_stop_return_adapter_final=True,
        learned_tool_stop_validate_adapter_final=True,
        learned_tool_stop_require_tool_support=True,
    )

    assert result["tool_calls"] == base["tool_calls"]
    assert result["recovery_reason"] == "learned_tool_stop_rejected_unsupported_json"
    assert [call[0] for call in llm.calls] == ["/adapter", None]
    assert llm.calls[1][2] == tools


def test_validity_guard_rejects_severe_repetition_before_returning_final():
    tools = [{"type": "function", "function": {"name": "read_record"}}]
    messages = [
        {"role": "system", "content": "Return valid JSON after evidence."},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "read_record", "arguments": "{}",
            }},
        ]},
        {"role": "tool", "name": "read_record", "content": "partial evidence"},
    ]
    policy = {
        "content": '{"item":"item 14 item 14 item 14 item 14 item 14 item 14 item 14 item 14"',
        "tool_calls": [], "finish_reason": "stop", "prompt_tokens": 7,
        "completion_tokens": 20,
    }
    base = {
        "content": "", "tool_calls": [{"type": "function", "function": {
            "name": "read_record", "arguments": "{}",
        }}], "finish_reason": "tool_calls", "prompt_tokens": 11,
        "completion_tokens": 4,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter", learned_tool_stop_signal=True,
        learned_tool_stop_return_adapter_final=True,
        learned_tool_stop_validate_adapter_final=True,
    )

    assert result["recovery_reason"] == "learned_tool_stop_rejected_repetition"
    assert result["tool_calls"] == base["tool_calls"]


def test_validity_guard_enforces_generic_top_level_key_contract():
    tools = [{"type": "function", "function": {"name": "read_record"}}]
    messages = [
        {"role": "system", "content": (
            "Depois das ferramentas, retorne JSON valido com no maximo 2 campos de topo."
        )},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "read_record", "arguments": "{}",
            }},
        ]},
        {"role": "tool", "name": "read_record", "content": "checked"},
    ]
    policy = {
        "content": '{"a":1,"b":2,"c":3}', "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 7, "completion_tokens": 8,
    }
    base = {
        "content": "", "tool_calls": [{"type": "function", "function": {
            "name": "read_record", "arguments": "{}",
        }}], "finish_reason": "tool_calls", "prompt_tokens": 11,
        "completion_tokens": 4,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter", learned_tool_stop_signal=True,
        learned_tool_stop_return_adapter_final=True,
        learned_tool_stop_validate_adapter_final=True,
    )

    assert result["recovery_reason"] == (
        "learned_tool_stop_rejected_top_level_key_contract"
    )
    assert result["tool_calls"] == base["tool_calls"]


def test_learned_stop_signal_needs_prior_tool_evidence():
    tools = [{"type": "function", "function": {"name": "inspect_source"}}]
    policy = {
        "content": "premature prose", "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 4, "completion_tokens": 2,
    }
    base = {
        "content": "", "tool_calls": [{"type": "function", "function": {
            "name": "inspect_source", "arguments": "{}",
        }}], "finish_reason": "tool_calls", "prompt_tokens": 5,
        "completion_tokens": 3,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, [{"role": "user", "content": "Check it"}], tools, "/adapter",
        learned_tool_stop_signal=True,
    )

    assert result["tool_calls"] == base["tool_calls"]
    assert [call[0] for call in llm.calls] == ["/adapter", None]


def test_learned_stop_signal_respects_minimum_prior_call_count():
    tools = [{"type": "function", "function": {"name": "read_record"}}]
    messages = [
        {"role": "user", "content": "Read the record found by search."},
        {"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {
                "name": "read_record", "arguments": '{"id":"r1"}',
            }},
        ]},
        {"role": "tool", "name": "read_record", "content": "candidate r1"},
    ]
    policy = {
        "content": "premature adapter answer", "tool_calls": [],
        "finish_reason": "stop", "prompt_tokens": 4, "completion_tokens": 2,
    }
    base = {
        "content": "", "tool_calls": [{"type": "function", "function": {
            "name": "read_record", "arguments": '{"id":"r1"}',
        }}], "finish_reason": "tool_calls", "prompt_tokens": 5,
        "completion_tokens": 3,
    }
    llm = _PolicyLLM(policy, base)

    result = generate_tool_policy_chat(
        llm, messages, tools, "/adapter", learned_tool_stop_signal=True,
        learned_tool_stop_min_prior_calls=2,
    )

    assert result["tool_calls"] == base["tool_calls"]
    assert "recovery_reason" not in result
