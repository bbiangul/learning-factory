#!/usr/bin/env python3
"""Hardware-aware bootstrap for Learning Factory.

  python scripts/setup.py                 # AUTO: detect -> pick -> install -> download -> config
  python scripts/setup.py --list          # just show models this box can run, then exit
  python scripts/setup.py --model <hf_id> --device mps        # manual override
  python scripts/setup.py --runtime stub --no-download --yes  # config-only, no weights

It never prints a raw traceback for an expected condition (no torch, no GPU, a
model too big for RAM, an unknown model id). It is idempotent and re-runnable;
`--fresh` wipes the generated config so you can start from scratch.

See README.md (Quickstart) and docs/INSTALL.md (per-platform + troubleshooting).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

DEFAULT_CONFIG_OUT = REPO_ROOT / "configs" / "local.yaml"
DEFAULT_DB = REPO_ROOT / "data" / "learning_core.db"


# ---- friendly output helpers ------------------------------------------------

def say(msg: str = "") -> None:
    print(msg)


def step(msg: str) -> None:
    print(f"\n==> {msg}")


def warn(msg: str) -> None:
    print(f"  !  {msg}")


def die(msg: str, hint: str | None = None) -> "NoReturn":  # type: ignore[name-defined]
    print(f"\nERROR: {msg}", file=sys.stderr)
    if hint:
        print(f"       {hint}", file=sys.stderr)
    sys.exit(1)


def confirm(prompt: str, assume_yes: bool) -> bool:
    if assume_yes:
        say(f"{prompt} [auto-yes]")
        return True
    try:
        return input(f"{prompt} [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


# ---- steps ------------------------------------------------------------------

def choose_model(platform: dict, args, registry) -> dict:
    """Return the registry entry (or a synthesised one for an uncurated id)."""
    from learning_core.bootstrap import compatible_models, get_model, recommended_model

    if args.model:
        entry = get_model(args.model)
        if entry is None:
            warn(f"'{args.model}' is not in the curated registry — proceeding anyway "
                 "(the loop is model-agnostic, but hardware fit is unverified).")
            return {"id": args.model, "family": "custom", "params_b": 0,
                    "min_ram_gb": 0, "min_vram_gb": 0, "backends": [], "fits": True,
                    "fit_reason": None, "recommended": False, "custom": True,
                    "quantization": "", "notes": "uncurated / user-supplied"}
        # Validate the curated model against the detected box.
        compat_ids = {m["id"] for m in compatible_models(platform)}
        if entry["id"] not in compat_ids:
            warn(f"'{entry['id']}' is not listed as compatible with this "
                 f"{platform['os']}/{platform['accelerator']} box "
                 f"({entry.get('quantization', '')}).")
            warn("Continuing because you asked for it explicitly — expect it may "
                 "not load. Use --list to see models that fit.")
        else:
            for m in compatible_models(platform):
                if m["id"] == entry["id"] and not m["fits"]:
                    warn(f"'{entry['id']}' likely does NOT fit: {m['fit_reason']}.")
        return dict(entry, fits=True, fit_reason=None)

    rec = recommended_model(platform)
    if rec is None:
        die("No curated model matches this hardware.",
            "Pass one explicitly, e.g. --model google/gemma-4-E4B-it")
    if not rec["fits"]:
        warn(f"The best-fit model still may be tight: {rec['fit_reason']}.")
    return rec


def resolve_device(pref: str | None, platform: dict) -> str:
    if pref:
        return pref
    return platform["accelerator"]  # cuda | mps | cpu


def resolve_quantization(device: str, model: dict) -> str:
    # 4bit (bitsandbytes) is CUDA-only. Reserve it for large models where it matters.
    if device == "cuda" and model.get("params_b", 0) >= 8:
        return "4bit"
    if device in ("cuda", "mps"):
        return "bf16"
    return "none"


def target_python() -> str:
    """The interpreter to install into: the repo .venv if present, else current."""
    venv_py = REPO_ROOT / ".venv" / "bin" / "python"
    if venv_py.exists():
        return str(venv_py)
    return sys.executable


def ensure_venv(args) -> str:
    venv_py = REPO_ROOT / ".venv" / "bin" / "python"
    if venv_py.exists():
        say(f"  Using existing virtualenv: {venv_py}")
        return str(venv_py)
    if args.no_download:  # config-only mode shouldn't build environments
        say("  No .venv found; using the current interpreter (config-only mode).")
        return sys.executable
    if not confirm(f"  Create a virtualenv at {REPO_ROOT/'.venv'}?", args.yes):
        say("  Skipping venv creation; using the current interpreter.")
        return sys.executable
    try:
        subprocess.run([sys.executable, "-m", "venv", str(REPO_ROOT / ".venv")],
                       check=True)
    except (subprocess.CalledProcessError, OSError) as e:
        die(f"Could not create the virtualenv: {e}",
            "Create it manually: python -m venv .venv")
    say(f"  Created {venv_py}")
    return str(venv_py)


def _importable(py: str, modules: list[str]) -> bool:
    code = "import " + ", ".join(modules)
    return subprocess.run([py, "-c", code], capture_output=True).returncode == 0


def install_deps(py: str, need_ml: bool, args) -> None:
    base_ok = _importable(py, ["pydantic", "yaml", "fastapi", "sqlite_vec"])
    ml_ok = _importable(py, ["torch", "transformers", "peft"]) if need_ml else True

    if base_ok and ml_ok:
        say("  Dependencies already satisfied — nothing to install.")
        return

    extra = ".[dev]"
    if need_ml:
        extra = ".[dev,ml]"
    cmd = [py, "-m", "pip", "install", "-e", extra]
    say(f"  Will install: {' '.join(cmd)}")
    if need_ml and not ml_ok:
        say("  (the [ml] extra pulls torch/transformers/peft — this can be a few GB)")
    if not confirm("  Proceed with install?", args.yes):
        warn("Skipped dependency install. The stub path still works; the real "
             "backend will not until you install the [ml] extra.")
        return
    try:
        subprocess.run(cmd, check=True, cwd=str(REPO_ROOT))
    except (subprocess.CalledProcessError, OSError) as e:
        die(f"Dependency install failed: {e}",
            "Try manually: .venv/bin/pip install -e '.[dev,ml]'")


def download_model(py: str, model: dict, args) -> bool:
    """snapshot_download the chosen model. Returns True if downloaded."""
    if args.no_download:
        say("  --no-download set: skipping weight download (config-only).")
        return False
    est = ""
    if model.get("params_b"):
        est = f"  Estimated size: ~{model['params_b'] * 2:.0f} GB (bf16)."
    say(f"  Model: {model['id']}")
    if est:
        say(est)
    if not confirm("  Download weights now from Hugging Face?", args.yes):
        warn("Skipped download. Re-run without --no-download, or the first real "
             "generate will download on demand.")
        return False
    try:
        from huggingface_hub import snapshot_download
    except Exception:
        warn("huggingface_hub not importable in this interpreter — installing it "
             "into the target venv.")
        subprocess.run([py, "-m", "pip", "install", "huggingface_hub"], check=False)
    # Run the download in the TARGET interpreter so it lands in that env's cache.
    code = (
        "from huggingface_hub import snapshot_download;"
        f"p=snapshot_download(repo_id={model['id']!r});"
        "print('downloaded to', p)"
    )
    try:
        subprocess.run([py, "-c", code], check=True)
    except subprocess.CalledProcessError:
        die(f"Download of {model['id']} failed.",
            "If the repo is gated, run `huggingface-cli login` first, or pick an "
            "ungated model with --model. See docs/INSTALL.md.")
    return True


def write_config(path: Path, model: dict, device: str, quant: str,
                 runtime: str) -> None:
    import yaml

    path.parent.mkdir(parents=True, exist_ok=True)
    embed_runtime = "sentence-transformers" if runtime == "transformers" else "stub"
    grader_runtime = "transformers" if runtime == "transformers" else "stub"
    cfg = {
        "db_path": "data/learning_core.db",
        "model": {
            "runtime": runtime,
            "name": model["id"],
            "device": device,
            "quantization": quant,
            "context_window": 32768,
            "temperature": 0.2,
            "lora_target_modules": None,
        },
        "embedding": {"runtime": embed_runtime,
                      "name": "nomic-ai/nomic-embed-text-v1.5", "dim": 768,
                      "query_prefix": "search_query: ",
                      "document_prefix": "search_document: "},
        "grader": {"runtime": grader_runtime, "judge_model": model["id"]},
        "inference_preempts_training": True,
        "adapter_train_threshold_n": 20,
    }
    header = ("# Generated by scripts/setup.py — hardware-aware local config.\n"
              "# Re-run `python scripts/setup.py` to regenerate, or `--fresh` to reset.\n"
              "# Point the app at it via  LEARNING_CORE_CONFIG=configs/local.yaml\n")
    path.write_text(header + yaml.safe_dump(cfg, sort_keys=False))
    say(f"  Wrote {path}")


def smoke_test(config_path: Path, downloaded: bool) -> None:
    from learning_core.config import load_settings

    try:
        settings = load_settings(str(config_path))
    except Exception as e:
        die(f"Generated config failed to load: {e}")
    say(f"  Config loads: runtime={settings.model.runtime} "
        f"model={settings.model.name} device={settings.model.device} "
        f"quant={settings.model.quantization}")

    if settings.model.runtime == "stub":
        from learning_core.llm.gateway import get_llm
        llm = get_llm(settings.model)
        out = llm.generate("Smoke test: are you there?")
        if not out:
            die("Stub backend returned an empty response.")
        say(f"  Stub generate OK: {out[:60]!r}")
        return

    # transformers runtime
    if not downloaded:
        say("  Real backend selected but weights not downloaded — skipping the "
            "generate smoke test (re-run without --no-download to fully verify).")
        return
    try:
        from learning_core.llm.gateway import get_llm
        llm = get_llm(settings.model)
        out = llm.generate("Reply with the single word: ready.", max_new_tokens=8)
        say(f"  Real generate OK: {out[:60]!r}")
    except Exception as e:
        warn(f"Real generate smoke test failed ({type(e).__name__}: {e}).")
        warn("Config is still valid; investigate with docs/INSTALL.md troubleshooting.")


def do_fresh(args) -> None:
    out = Path(args.config_out) if args.config_out else DEFAULT_CONFIG_OUT
    removed = []
    if out.exists():
        out.unlink()
        removed.append(str(out))
    if args.wipe_db:
        for p in (DEFAULT_DB, Path(str(DEFAULT_DB) + "-wal"),
                  Path(str(DEFAULT_DB) + "-shm")):
            if p.exists():
                p.unlink()
                removed.append(str(p))
    if removed:
        say("Removed:\n  " + "\n  ".join(removed))
    else:
        say("Nothing to remove — already clean.")


# ---- main -------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="setup.py",
        description="Hardware-aware bootstrap: detect -> pick a model -> "
                    "install -> download -> write config -> smoke test.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python scripts/setup.py                 # auto everything\n"
            "  python scripts/setup.py --list          # show fitting models, exit\n"
            "  python scripts/setup.py --model Qwen/Qwen2.5-3B-Instruct --device mps\n"
            "  python scripts/setup.py --runtime stub --no-download --yes\n"
            "  python scripts/setup.py --fresh --wipe-db   # start from scratch\n"
        ),
    )
    p.add_argument("--model", help="HF repo id to use (overrides the auto pick).")
    p.add_argument("--device", choices=["cuda", "mps", "cpu"],
                   help="Force the compute device (default: detected).")
    p.add_argument("--runtime", choices=["stub", "transformers"], default="transformers",
                   help="Backend: 'transformers' (real, default) or 'stub' (no model).")
    p.add_argument("--no-download", action="store_true",
                   help="Write config + smoke test only; do not download weights.")
    p.add_argument("--with-ml", action="store_true",
                   help="Force-install the [ml] extra even on a CPU-only box.")
    p.add_argument("--list", action="store_true",
                   help="List models compatible with this box, then exit.")
    p.add_argument("--config-out", help=f"Config path (default: {DEFAULT_CONFIG_OUT}).")
    p.add_argument("--fresh", action="store_true",
                   help="Wipe the generated config (and, with --wipe-db, the local DB) and exit.")
    p.add_argument("--wipe-db", action="store_true",
                   help="With --fresh: also delete data/learning_core.db.")
    p.add_argument("--yes", "-y", action="store_true",
                   help="Assume yes to all prompts (non-interactive).")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.fresh:
        do_fresh(args)
        return 0

    from learning_core.bootstrap import (compatible_models, detect_platform,
                                          format_model_table, format_report)

    step("Detecting hardware")
    platform = detect_platform()
    if not platform["supported"]:
        die(platform["os_message"] or f"Unsupported OS: {platform['os']}")
    say(format_report(platform))

    step("Models compatible with this hardware")
    compat = compatible_models(platform)
    say(format_model_table(compat))

    if args.list:
        return 0

    step("Choosing a model")
    model = choose_model(platform, args, None)
    device = resolve_device(args.device, platform)
    quant = resolve_quantization(device, model)
    if quant == "4bit" and device != "cuda":
        die("quantization 4bit requires CUDA (bitsandbytes has no MPS/CPU backend).")
    say(f"  -> {model['id']}  device={device}  quantization={quant}  "
        f"runtime={args.runtime}")

    need_ml = (args.runtime == "transformers"
               and (args.with_ml or platform["accelerator"] in ("cuda", "mps")
                    or not args.no_download))
    if args.runtime == "stub":
        need_ml = args.with_ml

    py = sys.executable
    if args.runtime == "transformers" or args.with_ml:
        step("Preparing the Python environment")
        py = ensure_venv(args)
        install_deps(py, need_ml, args)
    else:
        say("\n  (stub runtime — no ML dependencies required)")

    downloaded = False
    if args.runtime == "transformers":
        step("Model weights")
        downloaded = download_model(py, model, args)

    step("Writing config")
    out = Path(args.config_out) if args.config_out else DEFAULT_CONFIG_OUT
    write_config(out, model, device, quant, args.runtime)

    step("Smoke test")
    smoke_test(out, downloaded)

    step("Done — how to run")
    try:  # a config path outside the repo can't be shown repo-relative
        shown = out.relative_to(REPO_ROOT)
    except ValueError:
        shown = out
    say(f"  export LEARNING_CORE_CONFIG={shown}")
    say("  .venv/bin/uvicorn learning_core.api.app:create_app --factory "
        "--app-dir src   # web UI + API at http://127.0.0.1:8000")
    say("  # or a quick loop demo:")
    say("  PYTHONPATH=src .venv/bin/python scripts/demo_self_improvement.py")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        sys.exit(130)
