"""Hardware detection for the open-source bootstrap.

Deliberately import-light: `torch` may be ABSENT before the `[ml]` extra is
installed, so this module must never hard-import it at load time. Every probe
degrades gracefully — if a tool or library is missing we fall back to a
platform-level inference and report `None` for anything we truly cannot know.

`detect_platform()` returns a plain dict (JSON-serialisable) so it can be
printed, logged, or fed to the model registry without any project imports.
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
from typing import Optional

# OS names we support end-to-end. Anything else gets a friendly error upstream.
SUPPORTED_OS = ("linux", "macos")


def _normalise_os() -> str:
    system = platform.system().lower()
    if system == "darwin":
        return "macos"
    if system == "linux":
        return "linux"
    if system == "windows":
        return "windows"
    return system or "unknown"


def _normalise_arch() -> str:
    machine = (platform.machine() or "").lower()
    if machine in ("x86_64", "amd64"):
        return "x86_64"
    if machine in ("arm64", "aarch64"):
        return "arm64"
    return machine or "unknown"


def _torch():
    """Return the torch module if importable, else None. Never raises."""
    try:
        import torch  # noqa: PLC0415  (intentionally lazy)

        return torch
    except Exception:
        return None


def _cuda_available(torch) -> bool:
    # Two independent signals: the CUDA runtime (via torch) and the driver
    # (via nvidia-smi). Either is enough — a box may have the driver but a
    # CPU-only torch build, or a CUDA torch with `nvidia-smi` off $PATH.
    if torch is not None:
        try:
            if torch.cuda.is_available():
                return True
        except Exception:
            pass
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.run(
                ["nvidia-smi", "-L"],
                capture_output=True, text=True, timeout=8,
            )
            if out.returncode == 0 and "GPU" in out.stdout:
                return True
        except Exception:
            pass
    return False


def _mps_available(torch, os_name: str, arch: str) -> bool:
    if torch is not None:
        try:
            backend = getattr(torch.backends, "mps", None)
            if backend is not None and backend.is_available():
                return True
        except Exception:
            pass
        # torch is present but MPS reported unavailable → trust it.
        return False
    # torch absent: infer from the platform. Apple silicon Macs ship MPS, so a
    # macOS/arm64 box will almost certainly have it once `[ml]` is installed.
    return os_name == "macos" and arch == "arm64"


def _detect_accelerator(torch, os_name: str, arch: str) -> str:
    if _cuda_available(torch):
        return "cuda"
    if _mps_available(torch, os_name, arch):
        return "mps"
    return "cpu"


def _vram_gb() -> Optional[float]:
    """Total VRAM of the first CUDA GPU, in GB, via nvidia-smi. None if unknown."""
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=8,
        )
        if out.returncode != 0:
            return None
        first = out.stdout.strip().splitlines()[0].strip()
        return round(float(first) / 1024.0, 1)  # nvidia-smi reports MiB
    except Exception:
        return None


def _ram_gb() -> Optional[float]:
    """Total system RAM in GB. Tries sysconf, then platform-specific fallbacks."""
    # POSIX sysconf works on both Linux and macOS.
    try:
        pages = os.sysconf("SC_PHYS_PAGES")
        page_size = os.sysconf("SC_PAGE_SIZE")
        if pages > 0 and page_size > 0:
            return round(pages * page_size / (1024 ** 3), 1)
    except (ValueError, OSError, AttributeError):
        pass
    # macOS fallback via sysctl.
    if shutil.which("sysctl"):
        try:
            out = subprocess.run(
                ["sysctl", "-n", "hw.memsize"],
                capture_output=True, text=True, timeout=5,
            )
            if out.returncode == 0:
                return round(int(out.stdout.strip()) / (1024 ** 3), 1)
        except Exception:
            pass
    return None


def detect_platform() -> dict:
    """Probe the host and return a hardware summary.

    Keys: os, arch, accelerator, ram_gb, vram_gb, cpu_count, python_version,
          torch_available, supported (bool), os_message (str|None).
    All probes are defensive; missing information is reported as None rather
    than raising.
    """
    os_name = _normalise_os()
    arch = _normalise_arch()
    torch = _torch()
    accelerator = _detect_accelerator(torch, os_name, arch)

    supported = os_name in SUPPORTED_OS
    os_message = None
    if not supported:
        os_message = (
            f"Detected OS '{os_name}', which is not supported. Learning Factory "
            "targets Linux (x86_64/arm64) and macOS (Apple silicon). "
            "On Windows, please use WSL2 (Ubuntu) and re-run this from inside it."
        )

    return {
        "os": os_name,
        "arch": arch,
        "accelerator": accelerator,
        "ram_gb": _ram_gb(),
        "vram_gb": _vram_gb() if accelerator == "cuda" else None,
        "cpu_count": os.cpu_count(),
        "python_version": platform.python_version(),
        "torch_available": torch is not None,
        "supported": supported,
        "os_message": os_message,
    }


def format_report(info: dict) -> str:
    """A friendly, human-readable one-block summary of detect_platform()."""
    def g(v, unit=""):
        return "unknown" if v is None else f"{v}{unit}"

    accel = info["accelerator"]
    accel_detail = accel.upper()
    if accel == "cuda" and info.get("vram_gb"):
        accel_detail += f" ({g(info['vram_gb'], ' GB VRAM')})"
    elif accel == "mps":
        accel_detail += " (Apple GPU)"
    elif accel == "cpu":
        accel_detail += " (no GPU acceleration)"

    lines = [
        "Detected hardware",
        "-----------------",
        f"  OS / arch     : {info['os']} / {info['arch']}",
        f"  Accelerator   : {accel_detail}",
        f"  System RAM    : {g(info['ram_gb'], ' GB')}",
        f"  CPU cores     : {g(info['cpu_count'])}",
        f"  Python        : {info['python_version']}",
        f"  torch present : {'yes' if info['torch_available'] else 'no (install the [ml] extra)'}",
    ]
    return "\n".join(lines)
