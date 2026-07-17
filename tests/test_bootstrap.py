"""Tests for the open-source bootstrap: hardware detection + model registry.

These are pure-Python and torch-free — they exercise the filtering/selection
logic against synthetic platform dicts, so they run on any box (CI included).
"""
from learning_core.bootstrap import (compatible_models, detect_platform,
                                      format_model_table, format_report,
                                      get_model, recommended_model)


def _platform(os="macos", arch="arm64", accel="mps", ram=32.0, vram=None):
    return {"os": os, "arch": arch, "accelerator": accel, "ram_gb": ram,
            "vram_gb": vram, "cpu_count": 8, "python_version": "3.12.0",
            "torch_available": True, "supported": os in ("linux", "macos"),
            "os_message": None}


# ---- detect_platform (on the real box, defensively) -------------------------

def test_detect_platform_shape():
    info = detect_platform()
    for key in ("os", "arch", "accelerator", "ram_gb", "vram_gb", "cpu_count",
                "python_version", "torch_available", "supported"):
        assert key in info
    assert info["accelerator"] in ("cuda", "mps", "cpu")
    assert info["arch"] in ("x86_64", "arm64", "unknown")
    # format_report never raises on real output
    assert "Detected hardware" in format_report(info)


# ---- registry: MPS box ------------------------------------------------------

def test_mps_excludes_cuda_only_model():
    compat = compatible_models(_platform(os="macos", accel="mps"))
    ids = {m["id"] for m in compat}
    # gemma-4-E4B-it is the recommended default and MPS-friendly
    assert "google/gemma-4-E4B-it" in ids
    # the 12B is CUDA-only (bitsandbytes) — must NOT appear on MPS
    assert "google/gemma-3-12b-it" not in ids
    # recommended sorts first
    assert compat[0]["recommended"] is True
    assert compat[0]["id"] == "google/gemma-4-E4B-it"


def test_recommended_model_on_mps_is_the_default():
    rec = recommended_model(_platform(os="macos", accel="mps", ram=16.0))
    assert rec is not None and rec["id"] == "google/gemma-4-E4B-it"
    assert rec["fits"] is True


# ---- registry: CUDA box gets the 12B ---------------------------------------

def test_cuda_box_includes_12b_and_vram_gate():
    # 40GB A100-class card: the 12B fits
    big = compatible_models(_platform(os="linux", accel="cuda", ram=64.0, vram=40.0))
    assert any(m["id"] == "google/gemma-3-12b-it" and m["fits"] for m in big)
    # 8GB card: the 12B is listed but marked as NOT fitting (needs ~16GB VRAM)
    small = compatible_models(_platform(os="linux", accel="cuda", ram=64.0, vram=8.0))
    twelve = [m for m in small if m["id"] == "google/gemma-3-12b-it"]
    assert twelve and twelve[0]["fits"] is False
    assert "VRAM" in (twelve[0]["fit_reason"] or "")


# ---- registry: low RAM marks fit vs need-more-RAM ---------------------------

def test_low_ram_marks_need_more_ram():
    compat = compatible_models(_platform(os="macos", accel="mps", ram=8.0))
    # every curated MPS model needs >=12GB, so none should fit on an 8GB box
    assert compat, "models should still be listed, just flagged"
    assert all(m["fits"] is False for m in compat)
    for m in compat:
        assert m["fit_reason"] and "RAM" in m["fit_reason"]
    # the table renders the need-more-RAM status
    assert "needs more RAM" in format_model_table(compat)


# ---- registry: CPU-only box -------------------------------------------------

def test_cpu_only_box_lists_cpu_backends():
    compat = compatible_models(_platform(os="linux", accel="cpu", ram=32.0))
    ids = {m["id"] for m in compat}
    assert "google/gemma-4-E4B-it" in ids     # runs on CPU (slow, but runs)
    assert "google/gemma-3-12b-it" not in ids  # CUDA-only


# ---- manual override validation --------------------------------------------

def test_get_model_lookup():
    assert get_model("google/gemma-4-E4B-it")["family"] == "gemma"
    assert get_model("Qwen/Qwen2.5-3B-Instruct")["family"] == "qwen"
    assert get_model("does/not-exist") is None


def test_override_uncurated_is_not_in_registry():
    # An uncurated id isn't in the registry; the CLI treats this as a warn-and-proceed.
    assert get_model("meta-llama/Llama-3.1-8B-Instruct") is None
