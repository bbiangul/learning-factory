import pytest
import json
import numpy as np
import subprocess
import yaml
from safetensors.numpy import save_file

from learning_core.config import AdapterConfig, ModelConfig, Settings
from learning_core.learning.trainer import (MLXTrainer, completion_only_token_ids,
                                            get_trainer,
                                            prepare_mlx_chat_record,
                                            validate_adapter_weights_finite)


class CharacterTokenizer:
    def __call__(self, text, *, add_special_tokens=True):
        values = [1] if add_special_tokens else []
        values.extend(ord(char) for char in text)
        return {"input_ids": values}


class TemplateLengthTokenizer:
    def apply_chat_template(self, messages, *, tools=None,
                            add_generation_prompt=False, return_dict=False):
        assert return_dict is False
        rendered = json.dumps(
            {"tools": tools, "messages": messages},
            ensure_ascii=False, sort_keys=True,
        )
        if add_generation_prompt:
            rendered += "<assistant>"
        return list(rendered)


def test_completion_only_tokens_preserve_correction_and_prompt_tail():
    inputs, labels = completion_only_token_ids(
        CharacterTokenizer(), "abcdefgh", "XYZ", max_length=8,
    )
    assert inputs == [1, ord("e"), ord("f"), ord("g"), ord("h"),
                      ord("X"), ord("Y"), ord("Z")]
    assert labels == [-100] * 5 + [ord("X"), ord("Y"), ord("Z")]


def test_completion_only_tokens_fail_when_correction_cannot_fit():
    with pytest.raises(ValueError, match="correction needs 4 tokens"):
        completion_only_token_ids(CharacterTokenizer(), "prompt", "WXYZ", max_length=4)


def test_mlx_preprocess_preserves_completion_and_compacts_long_context():
    final = {"role": "assistant", "tool_calls": [{
        "type": "function",
        "function": {"name": "search", "arguments": '{"query":"deadline"}'},
    }]}
    record = {
        "tools": [{"type": "function", "function": {
            "name": "search",
            "description": "verbose " * 80,
            "parameters": {
                "type": "object",
                "properties": {"query": {
                    "type": "string", "description": "detail " * 80,
                }},
                "required": ["query"],
            },
        }}, {"type": "function", "function": {
            "name": "unused_export",
            "description": "unused " * 80,
            "parameters": {
                "type": "object",
                "properties": {"format": {
                    "type": "string", "enum": ["pdf", "xlsx"],
                }},
                "required": ["format"],
            },
        }}],
        "messages": [
            {"role": "system", "content": "system context " * 100},
            {"role": "user", "content": "user context " * 100},
            final,
        ],
    }

    prepared, audit = prepare_mlx_chat_record(
        record, TemplateLengthTokenizer(), max_length=600,
    )

    full = TemplateLengthTokenizer().apply_chat_template(
        prepared["messages"], tools=prepared["tools"], return_dict=False,
    )
    prefix = TemplateLengthTokenizer().apply_chat_template(
        prepared["messages"][:-1], tools=prepared["tools"],
        add_generation_prompt=True, return_dict=False,
    )
    assert len(full) <= 600
    assert len(prefix) < 600
    assert prepared["messages"][-1]["tool_calls"][0]["function"] == {
        "name": "search", "arguments": {"query": "deadline"},
    }
    assert "description" not in prepared["tools"][0]["function"]
    assert [tool["function"]["name"] for tool in prepared["tools"]] == ["search"]
    assert audit["unused_tool_schemas_compacted"] == 1
    assert audit["unused_tools_dropped"] == 1
    assert audit["changed"] is True
    assert audit["completion_tokens"] > 0


def test_mlx_trainer_normalizes_native_tool_arguments_for_templates(tmp_path, monkeypatch):
    tools = [{"type": "function", "function": {"name": "search"}}]
    messages = [
        {"role": "user", "content": "Find it."},
        {"role": "assistant", "tool_calls": [{
            "type": "function", "function": {"name": "search", "arguments": "{}"},
        }]},
    ]

    def fake_run(args, check, env):
        assert check is True
        assert isinstance(env, dict)
        save_file(
            {"weight": np.array([0.0], dtype=np.float32)},
            tmp_path / "adapter" / "adapters.safetensors",
        )
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    out = tmp_path / "adapter"
    MLXTrainer(epochs=1).train(
        [{"messages": messages, "tools": tools}], out, "fake/model",
        mask_prompt=True,
    )
    row = json.loads((out / "data" / "train.jsonl").read_text())
    assert row == {"messages": [
        {"role": "user", "content": "Find it."},
        {"role": "assistant", "tool_calls": [{
            "type": "function", "function": {
                "name": "search", "arguments": {},
            },
        }]},
    ], "tools": tools}


def test_mlx_preprocess_drops_only_complete_old_tool_pairs():
    tools = [{"type": "function", "function": {
        "name": "search", "parameters": {"type": "object", "properties": {}},
    }}]
    messages = [{"role": "user", "content": "find the final fact " * 30}]
    for index in range(5):
        call_id = f"call-{index}"
        messages.extend([
            {"role": "assistant", "content": "", "tool_calls": [{
                "id": call_id, "type": "function",
                "function": {"name": "search", "arguments": {"q": index}},
            }]},
            {"role": "tool", "name": "search", "tool_call_id": call_id,
             "content": ("observation " + str(index) + " ") * 30},
        ])
    target = {"role": "assistant", "content": "final answer"}
    messages.append(target)

    prepared, audit = prepare_mlx_chat_record(
        {"messages": messages, "tools": tools},
        TemplateLengthTokenizer(), max_length=1500,
    )

    assert prepared["messages"][-1] == target
    assert len(audit["dropped_message_indices"]) % 2 == 0
    assert audit["dropped_message_indices"]
    for index, message in enumerate(prepared["messages"]):
        if message.get("role") == "tool":
            assert index > 0 and prepared["messages"][index - 1].get("tool_calls")


def test_mlx_preprocess_drops_unused_tool_choices_only_as_last_resort():
    tools = [{"type": "function", "function": {
        "name": name,
        "parameters": {"type": "object", "properties": {}},
    }} for name in ("search", "export", "archive", "notify")]
    record = {"tools": tools, "messages": [
        {"role": "user", "content": "find the checked result " * 20},
        {"role": "assistant", "tool_calls": [{
            "id": "call-1", "type": "function",
            "function": {"name": "search", "arguments": {"q": "result"}},
        }]},
        {"role": "tool", "name": "search", "tool_call_id": "call-1",
         "content": "checked observation " * 20},
        {"role": "assistant", "content": "terminal answer " * 20},
    ]}

    prepared, audit = prepare_mlx_chat_record(
        record, TemplateLengthTokenizer(), max_length=930,
    )

    assert [tool["function"]["name"] for tool in prepared["tools"]] == ["search"]
    assert audit["unused_tools_dropped"] == 3
    assert prepared["messages"][-1] == record["messages"][-1]


def test_mlx_preprocess_refuses_context_free_completion_memorization():
    record = {"messages": [
        {"role": "user", "content": "grounded observation " * 20},
        {"role": "assistant", "content": "large checked answer " * 20},
    ]}

    with pytest.raises(ValueError, match="erase its grounding context"):
        prepare_mlx_chat_record(
            record, TemplateLengthTokenizer(), max_length=560,
        )


def test_mlx_incremental_tail_layer_setting_reaches_runner_config(tmp_path, monkeypatch):
    out = tmp_path / "adapter"
    parent = tmp_path / "parent"
    parent.mkdir()
    save_file({"parent": np.array([1.0], dtype=np.float32)},
              parent / "adapters.safetensors")

    def fake_run(args, check, env):
        config = yaml.safe_load((out / "mlx_train.yaml").read_text())
        assert config["num_layers"] == 4
        assert config["trainable_tail_layers"] == 1
        save_file({"child": np.array([2.0], dtype=np.float32)},
                  out / "adapters.safetensors")
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    MLXTrainer(epochs=1, num_layers=4, trainable_tail_layers=1).train(
        [{"input": "question", "ideal_output": "answer"}], out, "fake/model",
        prev_adapter_paths=[str(parent)],
    )


def test_mlx_trainer_uses_configured_production_context_length():
    settings = Settings(
        model=ModelConfig(runtime="mlx"),
        adapter=AdapterConfig(max_train_length=16384),
    )
    assert get_trainer(settings).max_length == 16384


def test_mlx_trainer_uses_configured_trainable_layers():
    settings = Settings(
        model=ModelConfig(runtime="mlx"),
        adapter=AdapterConfig(mlx_lora_layers=4),
    )
    assert get_trainer(settings).num_layers == 4


def test_mlx_trainer_uses_auditable_scale_and_weight_decay(tmp_path, monkeypatch):
    out = tmp_path / "adapter"

    def fake_run(args, check, env):
        assert check is True
        config = yaml.safe_load((out / "mlx_train.yaml").read_text())
        assert config["lora_parameters"]["scale"] == 8.0
        assert config["optimizer_config"]["adamw"]["weight_decay"] == 0.1
        save_file(
            {"weight": np.array([0.0], dtype=np.float32)},
            out / "adapters.safetensors",
        )
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    trainer = get_trainer(Settings(
        model=ModelConfig(runtime="mlx"),
        adapter=AdapterConfig(
            train_epochs=1, lora_r=8, mlx_lora_scale=8,
            mlx_weight_decay=0.1,
        ),
    ))
    trainer.train(
        [{"input": "QUESTION: test", "ideal_output": "answer"}],
        out, "fake/model",
    )


def test_mlx_trainer_preserves_historical_scale_and_optimizer_defaults():
    trainer = get_trainer(Settings(
        model=ModelConfig(runtime="mlx"),
        adapter=AdapterConfig(lora_r=8),
    ))
    assert trainer.lora_scale == 16.0
    assert trainer.weight_decay == 0.01


def test_mlx_trainer_caps_updates_without_changing_default(tmp_path, monkeypatch):
    out = tmp_path / "adapter"

    def fake_run(args, check, env):
        assert check is True
        config = yaml.safe_load((out / "mlx_train.yaml").read_text())
        assert config["iters"] == 3
        assert config["save_every"] == 3
        save_file(
            {"weight": np.array([0.0], dtype=np.float32)},
            out / "adapters.safetensors",
        )
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    trainer = MLXTrainer(epochs=4, max_updates=3)
    trainer.train(
        [{"input": f"QUESTION: {index}", "ideal_output": "answer"}
         for index in range(2)],
        out, "fake/model",
    )
    assert MLXTrainer(epochs=4).max_updates == 0


def test_mlx_trainer_rejects_ceiling_before_complete_dataset_pass(tmp_path):
    with pytest.raises(ValueError, match=(
        "3 single-row updates for 4 training rows"
    )):
        MLXTrainer(epochs=2, max_updates=3).train(
            [{"input": f"QUESTION: {index}", "ideal_output": "answer"}
             for index in range(4)],
            tmp_path / "adapter", "fake/model",
        )
    assert not (tmp_path / "adapter").exists()


def test_mlx_trainer_uses_configured_update_ceiling():
    settings = Settings(
        model=ModelConfig(runtime="mlx"),
        adapter=AdapterConfig(mlx_max_train_updates=16),
    )
    assert get_trainer(settings).max_updates == 16


def test_mlx_trainer_resumes_one_champion_adapter(tmp_path, monkeypatch):
    champion = tmp_path / "champion"
    champion.mkdir()
    weights = champion / "adapters.safetensors"
    weights.touch()
    out = tmp_path / "candidate"

    def fake_run(args, check, env):
        assert check is True
        config = yaml.safe_load((out / "mlx_train.yaml").read_text())
        assert config["resume_adapter_file"] == str(weights)
        assert args[2] == "learning_core.learning.mlx_lora_runner"
        assert isinstance(env, dict)
        save_file(
            {"weight": np.array([0.0], dtype=np.float32)},
            out / "adapters.safetensors",
        )
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    MLXTrainer(epochs=1).train(
        [{"input": "QUESTION: new", "ideal_output": "learned"}],
        out, "fake/model", prev_adapter_paths=[str(champion)],
    )


def test_incremental_adapter_settings_are_opt_in():
    defaults = AdapterConfig()
    assert defaults.incremental_from_champion is False
    assert defaults.incremental_replay_examples == 0
    assert defaults.incremental_max_new_examples == 0


def test_mlx_adapter_validation_rejects_nonfinite_weights(tmp_path):
    path = tmp_path / "adapters.safetensors"
    save_file(
        {
            "finite": np.array([1.0, 2.0], dtype=np.float32),
            "broken": np.array([np.nan, np.inf], dtype=np.float32),
        },
        path,
    )
    with pytest.raises(RuntimeError, match="non-finite adapter weights: 2/4 values"):
        validate_adapter_weights_finite(path)
