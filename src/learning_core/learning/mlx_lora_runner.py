"""Resource-safe entry point for MLX LoRA training.

``mlx-lm`` compiles its training step for concrete input shapes. A batch-size
one corpus with many sequence lengths can therefore retain one large compiled
graph per padded length. On a unified-memory Mac this can consume RAM and swap
far beyond the model's steady-state requirement. Run the upstream trainer with
compilation disabled and explicit allocator limits until upstream provides a
shape-polymorphic training loop.

This module deliberately contains no domain, prompt, or model-name logic.
"""
from __future__ import annotations

import os
import argparse
import ctypes
import platform
import threading
from pathlib import Path


def _read_runner_config() -> dict:
    """Read our optional resource controls without replacing mlx-lm's parser."""
    import yaml

    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--config")
    args, _ = parser.parse_known_args()
    if not args.config:
        return {}
    value = yaml.safe_load(Path(args.config).read_text())
    return value if isinstance(value, dict) else {}


def _install_partial_layer_update(config: dict):
    """Keep a resumed adapter active while updating only its tail layers."""
    total_layers = int(config.get("num_layers", 0) or 0)
    trainable_layers = int(config.get("trainable_tail_layers", 0) or 0)
    resumed = config.get("resume_adapter_file")
    if not resumed or trainable_layers <= 0 or trainable_layers >= total_layers:
        return None

    import mlx_lm.lora as lora

    original = lora.linear_to_lora_layers

    def convert_and_freeze(model, num_layers, layer_config, use_dora=False):
        result = original(model, num_layers, layer_config, use_dora=use_dora)
        active = list(model.layers[-num_layers:])
        for layer in active[:-trainable_layers]:
            layer.freeze()
        return result

    lora.linear_to_lora_layers = convert_and_freeze
    return original


def _restore_parent_adapter_tensors(config: dict) -> dict | None:
    """Make a partial update self-contained by copying unchanged parent tensors."""
    total_layers = int(config.get("num_layers", 0) or 0)
    trainable_layers = int(config.get("trainable_tail_layers", 0) or 0)
    parent = config.get("resume_adapter_file")
    if not parent or trainable_layers <= 0 or trainable_layers >= total_layers:
        return None

    from safetensors import safe_open
    from safetensors.numpy import save_file

    candidate = Path(config["adapter_path"]) / "adapters.safetensors"
    tensors = {}
    with safe_open(str(parent), framework="numpy") as weights:
        for name in weights.keys():
            tensors[name] = weights.get_tensor(name)
    parent_count = len(tensors)
    candidate_count = 0
    with safe_open(str(candidate), framework="numpy") as weights:
        for name in weights.keys():
            tensors[name] = weights.get_tensor(name)
            candidate_count += 1
    save_file(tensors, str(candidate))
    return {
        "parent_tensors": parent_count,
        "updated_tensors": candidate_count,
        "combined_tensors": len(tensors),
    }


GIB = 1024 ** 3


def configure_mlx_memory() -> dict[str, int | bool]:
    """Apply conservative per-process limits and return the chosen values."""
    import mlx.core as mx

    # Repeated concrete-shape compilation is the source of the unbounded
    # retention. The eager graph remains lazy/evaluated by MLX, just without a
    # growing cache of shape-specialized compiled training functions.
    disable_compile = os.environ.get(
        "LEARNING_CORE_MLX_DISABLE_COMPILE", "1",
    ).lower() not in {"0", "false", "no"}
    if disable_compile:
        mx.disable_compile()

    physical = int(os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE"))
    default_memory = min(24 * GIB, int(physical * 0.50))
    memory_limit = int(os.environ.get(
        "LEARNING_CORE_MLX_MEMORY_LIMIT_BYTES", default_memory,
    ))
    cache_limit = int(os.environ.get(
        "LEARNING_CORE_MLX_CACHE_LIMIT_BYTES", 512 * 1024 ** 2,
    ))
    mx.set_memory_limit(memory_limit)
    mx.set_cache_limit(cache_limit)
    return {
        "memory_limit": memory_limit,
        "cache_limit": cache_limit,
        "compile_disabled": disable_compile,
    }


def _physical_footprint_bytes() -> int:
    """Return memory charged to this process, including Metal allocations."""
    if platform.system() == "Darwin":
        # RSS substantially undercounts unified GPU allocations. libproc's
        # physical footprint is the same memory-pressure measure surfaced by
        # ``/usr/bin/time -l`` on macOS.
        class RUsageInfoV0(ctypes.Structure):
            _fields_ = [
                ("ri_uuid", ctypes.c_uint8 * 16),
                *[(name, ctypes.c_uint64) for name in (
                    "ri_user_time", "ri_system_time", "ri_pkg_idle_wkups",
                    "ri_interrupt_wkups", "ri_pageins", "ri_wired_size",
                    "ri_resident_size", "ri_phys_footprint",
                    "ri_proc_start_abstime", "ri_proc_exit_abstime",
                )],
            ]

        libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        libproc.proc_pid_rusage.argtypes = [
            ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
        ]
        libproc.proc_pid_rusage.restype = ctypes.c_int
        info = RUsageInfoV0()
        if libproc.proc_pid_rusage(
            os.getpid(), 0, ctypes.byref(info),
        ) == 0:
            return int(info.ri_phys_footprint)

    import psutil

    return int(psutil.Process().memory_info().rss)


def start_memory_watchdog(memory_limit: int) -> threading.Event:
    """Terminate this worker before it can consume the user's whole machine."""

    stopped = threading.Event()
    def watch() -> None:
        while not stopped.wait(0.25):
            footprint = _physical_footprint_bytes()
            if footprint <= memory_limit:
                continue
            print(
                "Learning Factory MLX guard stopped training: "
                f"physical footprint {footprint / GIB:.1f} GiB exceeded "
                f"{memory_limit / GIB:.1f} GiB",
                flush=True,
            )
            # The adapter controller treats every non-zero worker exit as a
            # failed candidate; no partial checkpoint can be promoted.
            os._exit(70)

    threading.Thread(
        target=watch, name="mlx-training-memory-watchdog", daemon=True,
    ).start()
    return stopped


def main() -> None:
    runner_config = _read_runner_config()
    limits = configure_mlx_memory()
    watchdog = start_memory_watchdog(int(limits["memory_limit"]))
    print(
        "Learning Factory MLX guard: "
        f"compile={'disabled' if limits['compile_disabled'] else 'enabled'}, "
        f"memory_limit={limits['memory_limit'] / GIB:.1f} GiB, "
        f"cache_limit={limits['cache_limit'] / GIB:.1f} GiB",
        flush=True,
    )
    import mlx_lm.lora as lora

    original_converter = _install_partial_layer_update(runner_config)

    try:
        lora.main()
        merge = _restore_parent_adapter_tensors(runner_config)
        if merge:
            print(
                "Learning Factory MLX incremental adapter: "
                f"updated {merge['updated_tensors']} tensors and preserved "
                f"{merge['parent_tensors']} parent tensors",
                flush=True,
            )
    finally:
        if original_converter is not None:
            lora.linear_to_lora_layers = original_converter
        watchdog.set()


if __name__ == "__main__":
    main()
