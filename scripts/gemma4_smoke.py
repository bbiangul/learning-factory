"""Smoke-test Gemma 4 E4B-it as the lead local capability/inference model.

This is intentionally separate from the main LLM gateway while we validate Gemma 4's
processor/chat-template behavior, memory footprint, and generation speed.

Examples:
  PYTHONPATH=src .venv/bin/python scripts/gemma4_smoke.py --metadata-only
  PYTHONPATH=src .venv/bin/python scripts/gemma4_smoke.py --max-new-tokens 64
"""
from __future__ import annotations

import argparse
import json
import time
import warnings
from pathlib import Path
from typing import Any

warnings.filterwarnings("ignore")


def resolve_device(pref: str) -> str:
    import torch

    if pref != "auto":
        return pref
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def resolve_dtype(name: str):
    import torch

    return {
        "auto": "auto",
        "bf16": torch.bfloat16,
        "fp16": torch.float16,
        "fp32": torch.float32,
    }[name]


def mps_mem_gb() -> float:
    try:
        import torch

        return round(torch.mps.driver_allocated_memory() / 1e9, 3)
    except Exception:
        return 0.0


def jsonable(value: Any) -> Any:
    try:
        json.dumps(value)
        return value
    except TypeError:
        if hasattr(value, "to_dict"):
            return jsonable(value.to_dict())
        if hasattr(value, "__dict__"):
            return {k: jsonable(v) for k, v in vars(value).items()}
        return str(value)


def model_metadata(model_id: str) -> dict[str, Any]:
    from huggingface_hub import HfApi
    from transformers import AutoConfig

    info = HfApi().model_info(model_id, files_metadata=True)
    cfg = AutoConfig.from_pretrained(model_id)
    files = [
        {"name": s.rfilename, "size": getattr(s, "size", None)}
        for s in info.siblings
        if s.rfilename in {
            "config.json",
            "processor_config.json",
            "tokenizer_config.json",
            "generation_config.json",
            "model.safetensors",
        }
        or s.rfilename.endswith(".gguf")
    ]
    return {
        "model": model_id,
        "sha": info.sha,
        "private": info.private,
        "gated": getattr(info, "gated", None),
        "config_model_type": getattr(cfg, "model_type", None),
        "architectures": getattr(cfg, "architectures", None),
        "text_config": jsonable(getattr(cfg, "text_config", None)),
        "files": files,
    }


def build_prompt(processor, system: str, prompt: str, thinking: bool) -> str:
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]
    return processor.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=thinking,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="google/gemma-4-E4B-it")
    ap.add_argument("--prompt", default="In one sentence, explain why verified experience matters for a learning factory.")
    ap.add_argument("--system", default="You are a concise technical assistant.")
    ap.add_argument("--max-new-tokens", type=int, default=64)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--device", choices=["auto", "cuda", "mps", "cpu"], default="auto")
    ap.add_argument("--dtype", choices=["auto", "bf16", "fp16", "fp32"], default="auto")
    ap.add_argument("--device-map-auto", action="store_true")
    ap.add_argument("--thinking", action="store_true")
    ap.add_argument("--metadata-only", action="store_true")
    ap.add_argument("--out", default="docs/runs/gemma4_smoke.json")
    args = ap.parse_args()

    rec: dict[str, Any] = {
        "model": args.model,
        "prompt": args.prompt,
        "max_new_tokens": args.max_new_tokens,
        "temperature": args.temperature,
        "thinking": args.thinking,
        "metadata": model_metadata(args.model),
    }
    if args.metadata_only:
        print(json.dumps(rec["metadata"], indent=2)[:6000])
        return

    import torch
    from transformers import AutoModelForCausalLM, AutoProcessor

    device = resolve_device(args.device)
    dtype = resolve_dtype(args.dtype)
    rec.update({"requested_device": args.device, "device": device, "dtype": args.dtype})

    t0 = time.time()
    processor = AutoProcessor.from_pretrained(args.model)
    rec["processor_class"] = type(processor).__name__
    rec["processor_load_s"] = round(time.time() - t0, 3)

    load_kwargs: dict[str, Any] = {"dtype": dtype}
    if args.device_map_auto:
        load_kwargs["device_map"] = "auto"

    mem_before = mps_mem_gb()
    t1 = time.time()
    model = AutoModelForCausalLM.from_pretrained(args.model, **load_kwargs)
    if not args.device_map_auto:
        model = model.to(device)
    model.eval()
    if hasattr(model, "config"):
        model.config.use_cache = True
    load_s = time.time() - t1

    model_device = str(next(model.parameters()).device)
    rec.update({
        "model_class": type(model).__name__,
        "model_device": model_device,
        "model_dtype": str(next(model.parameters()).dtype),
        "model_load_s": round(load_s, 3),
        "mps_mem_gb_before_load": mem_before,
        "mps_mem_gb_after_load": mps_mem_gb(),
    })

    text = build_prompt(processor, args.system, args.prompt, args.thinking)
    inputs = processor(text=text, return_tensors="pt").to(model_device)
    prompt_tokens = int(inputs["input_ids"].shape[-1])
    gen_kw: dict[str, Any] = {"max_new_tokens": args.max_new_tokens}
    if args.temperature > 0:
        gen_kw.update({"do_sample": True, "temperature": args.temperature})

    t2 = time.time()
    with torch.no_grad():
        outputs = model.generate(**inputs, **gen_kw)
    gen_s = time.time() - t2

    new_ids = outputs[0][prompt_tokens:]
    raw = processor.decode(new_ids, skip_special_tokens=False)
    clean = processor.decode(new_ids, skip_special_tokens=True)
    parsed = processor.parse_response(raw) if hasattr(processor, "parse_response") else clean
    generated_tokens = int(new_ids.shape[-1])

    rec.update({
        "prompt_tokens": prompt_tokens,
        "generated_tokens": generated_tokens,
        "generation_s": round(gen_s, 3),
        "tokens_per_s": round(generated_tokens / gen_s, 3) if gen_s else None,
        "mps_mem_gb_after_generate": mps_mem_gb(),
        "raw_response": raw,
        "clean_response": clean,
        "parsed_response": jsonable(parsed),
    })

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=2))

    print(f"model={args.model}")
    print(f"device={model_device} dtype={rec['model_dtype']} class={rec['model_class']}")
    print(f"load={rec['model_load_s']}s generate={rec['generation_s']}s tokens/s={rec['tokens_per_s']}")
    print(f"mps_mem_gb load={rec['mps_mem_gb_after_load']} gen={rec['mps_mem_gb_after_generate']}")
    print(f"response: {clean.strip()}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
