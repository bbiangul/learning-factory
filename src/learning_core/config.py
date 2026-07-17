"""Config layer (PRD §7.3) — the single source of truth.

The only swap-by-config surface is the model + embedder. Everything else is fixed for v1.
Loads defaults, optionally overlaid by a YAML file pointed to by $LEARNING_CORE_CONFIG.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Literal, Optional

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class ModelConfig(BaseModel):
    runtime: Literal["stub", "transformers", "mlx", "llamacpp", "openrouter"] = "stub"
    # Model-AGNOSTIC: any HF causal-LM works (Gemma, Qwen, Llama, Mistral, …) — swap-only,
    # never hard-coded elsewhere. Gemma 12B is the DEFAULT (as decided); e.g. swap to
    # "Qwen/Qwen3-8B-Instruct" or "meta-llama/Llama-3.1-8B-Instruct" via this field alone.
    name: str = "google/gemma-3-12b-it"
    device: Literal["auto", "cuda", "mps", "cpu"] = "auto"
    quantization: Literal["auto", "4bit", "bf16", "none"] = "auto"
    context_window: int = 32768
    # Optional MLX KV-cache quantization. Long native agent conversations can
    # otherwise spend more memory on evidence history than on the 4-bit model.
    # None preserves the runtime default; 4/8 are supported by mlx-lm.
    kv_cache_bits: Optional[Literal[4, 8]] = None
    # Delay cache quantization until this many tokens have been cached. Keeping
    # short prompts unquantized preserves their established deterministic
    # outputs while still compressing genuinely long agent histories.
    kv_cache_quantization_start: int = Field(default=0, ge=0)
    temperature: float = 0.2                 # low for grounded extraction
    max_new_tokens: int = 256                # cap generation length (latency control)
    # LoRA target modules: None → PEFT auto-infers per architecture (works for Gemma/Qwen/
    # Llama/Mistral). Override only for an architecture PEFT can't auto-target.
    lora_target_modules: Optional[list[str]] = None


class AdapterConfig(BaseModel):
    enabled: bool = True                     # day-0
    active: Optional[str] = None             # currently hot-swapped adapter name, or None
    registry_dir: str = "adapters"
    # LoRA training hyperparameters — aligned to the internalization recipe the v256/v261
    # format x volume factorial validated (lr 2e-4, rank 16; chat-templated rendering and
    # per-epoch shuffling are PeftTrainer defaults)
    train_epochs: int = 3
    train_lr: float = 2e-4
    lora_r: int = 16
    # MLX trains only the final N transformer layers. Keeping this configurable
    # avoids forcing the upstream mlx-lm default on every backbone; smaller
    # local cores can use fewer layers to bound backpropagation memory without
    # changing the curriculum or evaluation contract.
    mlx_lora_layers: int = 16
    # During incremental MLX training, keep the complete resumed adapter active
    # but update only this many tail layers. Zero means update every LoRA layer.
    # The runner reassembles frozen parent tensors into the child artifact.
    mlx_trainable_tail_layers: int = 0
    # Optional early-stop ceiling for MLX optimizer updates. Zero keeps the
    # historical epochs × examples behavior. Campaigns may freeze a positive
    # value before training when a development curve shows later updates trade
    # away already-working abilities.
    mlx_max_train_updates: int = 0
    # MLX LoRA multiplier. Zero preserves the historical 2 × rank value; a
    # positive value lets a preregistered campaign reduce or increase update
    # leverage without editing trainer code or scaling an adapter post hoc.
    mlx_lora_scale: float = Field(default=0.0, ge=0.0)
    # Explicit AdamW regularization for MLX. The default matches mlx-lm's
    # current optimizer default, while making stability experiments auditable.
    mlx_weight_decay: float = Field(default=0.01, ge=0.0)
    # Treat the adapter as a learned native-tool policy rather than a prose
    # generator. When enabled, only valid calls to tools offered by the caller
    # may escape the adapter; ordinary answers come from the clean base model.
    # The rule is structural and contains no domain/tool-name knowledge.
    tool_policy_only: bool = False
    # Generic bounded-agent recovery for tool-policy composition. After this
    # many prior assistant tool calls, tools are withheld for one clean-base
    # finalization pass over the evidence already present. Zero disables it.
    # This is an inference safety boundary, not a learned score contribution.
    max_tool_calls_before_recovery: int = Field(default=0, ge=0)
    # Let the adapter learn the other half of a native tool policy: after tool
    # evidence exists, a normal stop response can request clean-base
    # finalization with tools withheld. Adapter prose is never exposed.
    learned_tool_stop_signal: bool = False
    # Opt-in full learned finalization. When the learned stop boundary is met,
    # return the adapter's ordinary final response instead of discarding it and
    # asking the frozen base to synthesize again. This is disabled by default:
    # deployments must explicitly choose and gate learned answer semantics.
    learned_tool_stop_return_adapter_final: bool = False
    # Validate an adapter-authored final before it crosses the tool-policy
    # boundary. Kept opt-in so existing deployments retain byte-for-byte policy
    # semantics unless they explicitly adopt the generic validity guard.
    learned_tool_stop_validate_adapter_final: bool = False
    # Optional evidence boundary for learned adapter finals. When enabled, a
    # JSON final may escape the tool-policy adapter only when the same decoded
    # JSON value is present in a prior tool result. This is domain- and
    # tool-name-blind; unsupported synthesis falls back to the clean base with
    # the caller's tools still available.
    learned_tool_stop_require_tool_support: bool = False
    # A single result often identifies the next record to read rather than a
    # complete answer. Require a structural amount of prior tool evidence before
    # an adapter stop may trigger finalization.
    learned_tool_stop_min_prior_calls: int = Field(default=1, ge=1)
    # Per-process safety ceiling for local MLX training. Zero selects an
    # automatic ceiling of half of physical RAM. This is enforced by both MLX
    # and an RSS watchdog so one lesson cannot make the desktop unusable.
    mlx_memory_limit_gb: float = 0.0
    # Maximum rendered training sequence. Native production trajectories can
    # include long system instructions and schemas; MLX truncates from the right,
    # which otherwise removes the supervised final action entirely.
    max_train_length: int = 2048
    # skip training below this many unique staged examples (0 = off); the factorial showed
    # ~10^2 verified examples are needed before weights move at all
    min_train_examples: int = 0
    # Bound the first adapter trained for a model with no champion. The seed is
    # sampled deterministically across plain, initial-tool, continuation-tool,
    # and final-answer states; remaining approved rows stay pending. Zero keeps
    # historical fresh cumulative training.
    fresh_max_examples: int = 0
    # forgetting mitigation (PRD §15): replay N general anchor examples alongside the domain
    # set so the adapter preserves general ability instead of overfitting. 0 = off.
    replay_anchors: int = 0
    # Continual MLX learning: resume the accepted pack champion instead of
    # rebuilding a new adapter from the base on every round. Only examples not
    # present in the champion lineage plus a deterministic approved replay set
    # are optimized. Disabled by default so existing experiments are unchanged.
    incremental_from_champion: bool = False
    # Number of accepted-lineage examples rehearsed in each incremental round.
    # Zero disables replay; a negative value replays the complete accepted
    # lineage. The latter is a domain-agnostic stability mode for small cores
    # when bounded new lessons repeatedly interfere with retained behavior.
    incremental_replay_examples: int = 0
    # Native trajectories with tools offered contain a structural policy choice:
    # call another tool or return the final answer. Opt-in deterministic minority
    # oversampling keeps either action from dominating continual SFT. It inspects
    # only message/tool structure, never prompt text, domains, filenames, or answers.
    balance_tool_trajectory_actions: bool = False
    # Bound how many not-yet-accepted examples one incremental round absorbs.
    # Rejected examples remain preserved and eligible for later rounds instead
    # of growing one retry into an arbitrarily large, interfering batch. Zero
    # keeps the historical "all unseen" behavior.
    incremental_max_new_examples: int = 0
    # O-LoRA orthogonal continual learning (PRD §17b): penalty weight that pushes a new
    # adapter's LoRA subspace orthogonal to previous champions' → less cross-domain
    # interference / forgetting. 0 = off (default).
    ortho_lambda: float = 0.0
    # Long worked examples must retain the correction tokens when the sequence
    # is truncated. When enabled, training masks prompt loss and reserves the
    # sequence tail for the complete correction instead of right-truncating it.
    completion_only_loss: bool = False


class EmbeddingConfig(BaseModel):
    runtime: Literal["stub", "sentence-transformers"] = "stub"
    name: str = "nomic-ai/nomic-embed-text-v1.5"
    dim: int = 768
    query_prefix: str = "search_query: "     # nomic task prefixes (PRD §7.4)
    document_prefix: str = "search_document: "


class GraderConfig(BaseModel):
    """GDPval grader — the locked North-Star oracle (PRD §12)."""
    runtime: Literal["stub", "transformers"] = "stub"
    judge_model: str = "google/gemma-3-12b-it"   # ideally a stronger/different model


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LEARNING_CORE_", extra="ignore")

    db_path: str = "data/learning_core.db"
    model: ModelConfig = Field(default_factory=ModelConfig)
    adapter: AdapterConfig = Field(default_factory=AdapterConfig)
    embedding: EmbeddingConfig = Field(default_factory=EmbeddingConfig)
    grader: GraderConfig = Field(default_factory=GraderConfig)

    # Background scheduler: inference always preempts training (PRD §6.6).
    inference_preempts_training: bool = True
    adapter_train_threshold_n: int = 20      # ≥N approved examples trigger a run (PRD §16)

    def abs_db_path(self) -> Path:
        p = Path(self.db_path)
        return p if p.is_absolute() else REPO_ROOT / p

    def abs_registry_dir(self) -> Path:
        p = Path(self.adapter.registry_dir)
        return p if p.is_absolute() else REPO_ROOT / p


def load_settings(config_path: Optional[str] = None) -> Settings:
    """Load Settings, overlaying an optional YAML file."""
    config_path = config_path or os.environ.get("LEARNING_CORE_CONFIG")
    data: dict = {}
    if config_path and Path(config_path).exists():
        data = yaml.safe_load(Path(config_path).read_text()) or {}
    return Settings(**data)
