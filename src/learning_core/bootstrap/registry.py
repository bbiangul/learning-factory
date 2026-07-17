"""Curated model registry for the bootstrap.

A small, opinionated list of models known to work with this project's
Transformers + PEFT backend (`llm/gateway.py`). Each entry declares which
`(os, accelerator)` combinations it runs on and roughly how much RAM it needs,
so `compatible_models()` can filter to what the *detected* box can actually run.

The loop is model-agnostic — any HF causal-LM works via `model.name` — this
list just curates sensible, tested defaults for newcomers. The project default
and recommendation is **google/gemma-4-E4B-it** (4B, MPS-friendly).
"""
from __future__ import annotations

from typing import Optional

# (os, accelerator) pairs. macOS never has CUDA; MPS is macOS-only.
_ALL_MACOS = [("macos", "mps"), ("macos", "cpu")]
_ALL_LINUX = [("linux", "cuda"), ("linux", "cpu")]
_EVERYWHERE = _ALL_MACOS + _ALL_LINUX

MODELS: list[dict] = [
    {
        "id": "google/gemma-4-E4B-it",
        "family": "gemma",
        "params_b": 4,
        "min_ram_gb": 16,
        "min_vram_gb": 10,
        "backends": _EVERYWHERE,
        "recommended": True,
        "quantization": "bf16 on MPS/CUDA/CPU; optional 4bit (QLoRA) on CUDA only",
        "notes": ("Project default. 4B, comfortably runs on a 16GB Apple-silicon "
                  "Mac via MPS in bf16. LoRA train->hot-swap->rollback all fit."),
    },
    {
        "id": "google/gemma-4-E4B-it-qat-q4_0-gguf",
        "family": "gemma",
        "params_b": 4,
        "min_ram_gb": 12,
        "min_vram_gb": 0,
        "backends": ["llamacpp"],
        "recommended": False,
        "quantization": "official QAT 4-bit GGUF (quantization-aware trained)",
        "notes": ("The UNIVERSAL CPU deployment of the default model (v300): "
                  "runtime: llamacpp, device: cpu — full product lifecycle at "
                  "~33 tok/s decode, 1.4-3.5s per chat turn, ~11 GB peak RAM, "
                  "no GPU and no PyTorch inference stack. x86/ARM, "
                  "Win/Linux/macOS. INFERENCE-ONLY: the weights lane (LoRA "
                  "train+gate) needs the transformers runtime; train there, "
                  "deploy here."),
    },
    {
        "id": "Qwen/Qwen2.5-3B-Instruct",
        "family": "qwen",
        "params_b": 3,
        "min_ram_gb": 12,
        "min_vram_gb": 8,
        "backends": _EVERYWHERE,
        "quantization": "bf16 on MPS/CUDA/CPU; optional 4bit (QLoRA) on CUDA only",
        "recommended": False,
        "notes": ("Smallest strong general model here — a good pick for 12-16GB "
                  "boxes. PEFT auto-targets the Qwen2 architecture."),
    },
    {
        "id": "microsoft/Phi-3.5-mini-instruct",
        "family": "phi",
        "params_b": 3.8,
        "min_ram_gb": 12,
        "min_vram_gb": 8,
        "backends": _EVERYWHERE,
        "quantization": "bf16 on MPS/CUDA/CPU; optional 4bit (QLoRA) on CUDA only",
        "recommended": False,
        "notes": ("Compact Microsoft Phi model; strong reasoning for its size. "
                  "Runs on MPS/CPU as well as CUDA."),
    },
    {
        "id": "google/gemma-3-12b-it",
        "family": "gemma",
        "params_b": 12,
        "min_ram_gb": 16,          # 4bit weights are small; host RAM to load them
        "min_vram_gb": 16,
        "backends": [("linux", "cuda")],
        "quantization": "4bit (QLoRA) — CUDA ONLY. bitsandbytes has no MPS/CPU backend.",
        "recommended": False,
        "notes": ("The paper's 12B. Fits a 16-24GB CUDA GPU only via 4bit QLoRA "
                  "(T4/L4/A100). Impossible on Apple MPS: bitsandbytes is CUDA-only."),
    },
]


def get_model(model_id: str) -> Optional[dict]:
    """Return the registry entry for `model_id`, or None if not curated."""
    for m in MODELS:
        if m["id"] == model_id:
            return m
    return None


def _fits_ram(model: dict, platform: dict) -> tuple[bool, Optional[str]]:
    """Does this model fit in the detected RAM/VRAM? (fits, reason-if-not)."""
    accel = platform.get("accelerator")
    # On CUDA, VRAM is the binding constraint if we know it.
    if accel == "cuda" and platform.get("vram_gb") is not None:
        need = model.get("min_vram_gb")
        if need and platform["vram_gb"] < need:
            return False, (f"needs ~{need} GB VRAM, box has "
                           f"{platform['vram_gb']} GB")
    ram = platform.get("ram_gb")
    need_ram = model.get("min_ram_gb")
    if ram is not None and need_ram and ram < need_ram:
        return False, f"needs ~{need_ram} GB RAM, box has {ram} GB"
    return True, None


def compatible_models(platform: dict) -> list[dict]:
    """Filter MODELS to those runnable on `platform` (a detect_platform() dict).

    Returns a NEW list of shallow-copied entries, each annotated with:
      - `fits`   : bool  — does it fit the detected RAM/VRAM?
      - `fit_reason` : str|None — why it does NOT fit, if applicable.
    Sorted: recommended first, then fitting before non-fitting, then smaller
    params first. Models whose (os, accelerator) combo is unsupported by the
    box are excluded entirely.
    """
    os_name = platform.get("os")
    accel = platform.get("accelerator")
    out: list[dict] = []
    for m in MODELS:
        if (os_name, accel) not in m["backends"]:
            continue
        fits, reason = _fits_ram(m, platform)
        entry = dict(m)
        entry["fits"] = fits
        entry["fit_reason"] = reason
        out.append(entry)
    out.sort(key=lambda e: (not e.get("recommended", False),
                            not e["fits"],
                            e["params_b"]))
    return out


def recommended_model(platform: dict) -> Optional[dict]:
    """The best default for this box: the first fitting, recommended-or-smallest."""
    compat = compatible_models(platform)
    for m in compat:
        if m["fits"]:
            return m
    return compat[0] if compat else None


def format_model_table(models: list[dict]) -> str:
    """Render compatible_models() output as an aligned text table."""
    if not models:
        return "  (no curated models match this hardware)"
    rows = []
    header = f"  {'':1} {'MODEL':38} {'PARAMS':7} {'MIN RAM':8} {'STATUS'}"
    rows.append(header)
    rows.append("  " + "-" * (len(header) - 2))
    for m in models:
        star = "*" if m.get("recommended") else " "
        if m["fits"]:
            status = "fits"
        else:
            status = f"needs more RAM ({m['fit_reason']})" if m.get("fit_reason") \
                else "needs more RAM"
        rows.append(
            f"  {star} {m['id']:38} {str(m['params_b']) + 'B':7} "
            f"{str(m['min_ram_gb']) + ' GB':8} {status}"
        )
    rows.append("  (* = recommended default)")
    return "\n".join(rows)
