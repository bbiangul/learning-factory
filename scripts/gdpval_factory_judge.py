"""Judge a GDPval factory proof artifact with a rubric LLM-judge.

Run:
  LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src \
    .venv/bin/python scripts/gdpval_factory_judge.py docs/runs/proof.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import judge_rubric  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402


JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")


def chat(llm: TransformersLLM, prompt: str) -> str:
    try:
        return llm.tok.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    except TypeError:
        return llm.tok.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False,
            add_generation_prompt=True,
        )


def append_report(md_path: Path, judge_path: Path, base: dict, factory: dict) -> None:
    if not md_path.exists():
        return
    text = md_path.read_text()
    marker = "## 12B Rubric Judge"
    block = "\n".join([
        "",
        marker,
        "",
        f"- Judge: `{JUDGE}`",
        f"- Base score: `{base['score']}`",
        f"- Factory score: `{factory['score']}`",
        f"- Delta: `{factory['score'] - base['score']:+.3f}`",
        f"- Transcript: `{judge_path}`",
        "",
    ])
    if marker in text:
        text = text.split(marker, 1)[0].rstrip() + block
    else:
        text = text.rstrip() + "\n" + block
    md_path.write_text(text)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("usage: gdpval_factory_judge.py <proof.json>")
    path = Path(sys.argv[1])
    proof = json.loads(path.read_text())

    print(f"loading judge {JUDGE}", flush=True)
    llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0, max_new_tokens=700))
    print(f"judge loaded on {llm.device}", flush=True)

    def gen(prompt: str) -> str:
        return llm.generate(chat(llm, prompt), max_new_tokens=700)

    docx = proof.get("docx_path", "")
    base_text = "FILE DELIVERY: No Word document was produced; this is plain text only.\n\n" + proof["base"]["deliverable"]
    factory_text = f"FILE DELIVERY: A real Word .docx file was produced at {docx}.\n\n" + proof["factory"]["deliverable"]

    print("judging base...", flush=True)
    base = judge_rubric(base_text, proof["rubric"], gen)
    print(f"base {base['score']} parsed {base['parsed']}/{base['n']}", flush=True)
    print("judging factory...", flush=True)
    factory = judge_rubric(factory_text, proof["rubric"], gen)
    print(f"factory {factory['score']} parsed {factory['parsed']}/{factory['n']}", flush=True)

    out = {
        "judge": JUDGE,
        "base_score": base["score"],
        "factory_score": factory["score"],
        "delta": round(factory["score"] - base["score"], 3),
        "base": base,
        "factory": factory,
    }
    out_path = path.with_name(path.stem + "_judge.json")
    out_path.write_text(json.dumps(out, indent=2))

    proof["rubric_judge"] = {
        "judge": JUDGE,
        "path": str(out_path),
        "base_score": base["score"],
        "factory_score": factory["score"],
        "delta": out["delta"],
    }
    path.write_text(json.dumps(proof, indent=2))
    append_report(path.with_suffix(".md"), out_path, base, factory)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
