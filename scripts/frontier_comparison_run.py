"""Pre-registered frontier comparison (Phase C of docs/proof_to_paper_plan_20260701.md).

Protocol is frozen in docs/runs/v236_frontier_comparison_prereg_20260701.json
BEFORE any frontier output was generated. Lanes:

- L1 frontier prompt-only: the "ask a general model" baseline.
- L2 frontier + the same pack sources in context: the fair control.
- L3 factory-selected local output: pinned existing records, no regeneration.

Scoring:
- Deterministic: the same validate_domain_output as the official matrix, in two
  pre-registered readings: (a) full-system including artifact checks, and
  (b) content-only, dropping checks that require produced files (names matching
  artifact/spreadsheet/xlsx/docx/pdf/file), so model-only lanes are not
  trivially failed on file tooling.
- Pairwise: dual-order, position-consistent wins, neutral judge family.

Run: LC_OR_KEY=sk-... .venv/bin/python scripts/frontier_comparison_run.py
Resumable: frontier generations and judge verdicts are cached in the out dir.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import domain_learning_trial as trial  # noqa: E402

MANIFEST = "docs/runs/v236_frontier_comparison_prereg_20260701.json"
OUT_DIR = "docs/runs/v236_frontier_comparison_20260701"
JUDGE_TRUNCATE = 6000
ARTIFACT_CHECK_MARKERS = ("artifact", "spreadsheet", "xlsx", "docx", "pdf", "file")


def or_key() -> str:
    key = os.environ.get("LC_OR_KEY")
    if not key:
        raise SystemExit(
            "LC_OR_KEY is not set. Export the OpenRouter key, then rerun:\n"
            "  LC_OR_KEY=sk-... .venv/bin/python scripts/frontier_comparison_run.py"
        )
    return key


def org(model: str, prompt: str, max_tokens: int) -> str:
    body = json.dumps({
        "model": model,
        "temperature": 0,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    last: Exception | None = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=body,
                headers={"Authorization": f"Bearer {or_key()}", "Content-Type": "application/json"},
            )
            resp = json.loads(urllib.request.urlopen(req, timeout=300).read())
            if "choices" not in resp:
                raise RuntimeError(f"openrouter error: {json.dumps(resp)[:400]}")
            return resp["choices"][0]["message"]["content"] or ""
        except Exception as exc:  # noqa: BLE001 - retry then surface
            last = exc
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"openrouter call failed after retries: {last}")


def gen_with_fallback(primary: str, fallback: str, prompt: str, max_tokens: int) -> tuple[str, str]:
    try:
        return primary, org(primary, prompt, max_tokens)
    except RuntimeError as exc:
        print(f"    primary model failed ({exc}); using fallback {fallback}", flush=True)
        return fallback, org(fallback, prompt, max_tokens)


def content_only_score(validation: dict[str, Any]) -> float | None:
    checks = [
        c for c in validation.get("checks", [])
        if not any(m in c.get("name", "").lower() for m in ARTIFACT_CHECK_MARKERS)
    ]
    if not checks:
        return None
    return round(sum(1 for c in checks if c.get("passed")) / len(checks), 3)


def judge_once(judge_model: str, task_prompt: str, a: str, b: str) -> str:
    prompt = (
        "You are a strict senior professional grading two deliverables for the SAME task. "
        "Judge which better fulfills the task: correct and complete substance, sound professional "
        "reasoning, real (non-fabricated) authority, appropriate structure, and actionable output. "
        "Ignore which is longer. Answer with EXACTLY one token: 'A', 'B', or 'TIE'.\n\n"
        f"TASK:\n{task_prompt[:1500]}\n\nDELIVERABLE A:\n{a[:JUDGE_TRUNCATE]}\n\n"
        f"DELIVERABLE B:\n{b[:JUDGE_TRUNCATE]}\n\nVERDICT:"
    )
    out = org(judge_model, prompt, 200).strip().upper()
    if out.startswith("A"):
        return "A"
    if out.startswith("B"):
        return "B"
    return "tie"


def compare(judge_model: str, task_prompt: str, x: str, y: str) -> str:
    """Return 'x', 'y', or 'tie'; a win must survive the order swap."""
    v1 = judge_once(judge_model, task_prompt, x, y)
    v2 = judge_once(judge_model, task_prompt, y, x)
    if v1 == "A" and v2 == "B":
        return "x"
    if v1 == "B" and v2 == "A":
        return "y"
    return "tie"


def main() -> None:
    manifest = json.loads(Path(MANIFEST).read_text())
    out_dir = Path(OUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_path = out_dir / "cases.jsonl"
    cache: dict[str, dict[str, Any]] = {}
    if cache_path.exists():
        for line in cache_path.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                cache[row["task_id"]] = row

    lanes = manifest["lanes"]
    judge_primary = manifest["judging"]["pairwise"]["judge_model"]
    judge_fallback = manifest["judging"]["pairwise"]["fallback_judge"]
    packs: dict[str, dict[str, Any]] = {}
    records_by_run: dict[str, dict[str, dict[str, Any]]] = {}

    for case in manifest["cases"]:
        rd = case["run_dir"]
        if rd not in records_by_run:
            data = Path(rd, "records.jsonl").read_text()
            digest = hashlib.sha256(data.encode()).hexdigest()
            if digest != case["records_sha256"]:
                raise SystemExit(f"records hash mismatch for {rd}; pinned evidence changed")
            records_by_run[rd] = {
                json.loads(l)["task_id"]: json.loads(l) for l in data.splitlines() if l.strip()
            }
        if case["domain"] not in packs:
            packs[case["domain"]] = trial.load_pack(Path("docs/domain_packs") / case["domain"])

    judge_model = judge_primary
    try:
        org(judge_primary, "Answer with exactly: OK", 10)
    except RuntimeError:
        print(f"judge {judge_primary} unavailable; using {judge_fallback}", flush=True)
        judge_model = judge_fallback

    for idx, case in enumerate(manifest["cases"], 1):
        tid = case["task_id"]
        pack = packs[case["domain"]]
        task = next(t for t in pack["tasks"] if t["id"] == tid)
        rec = records_by_run[case["run_dir"]][tid]
        factory = rec["lanes"][case["factory_lane"]]
        row = cache.get(tid, {"task_id": tid, "domain": case["domain"], "title": case["title"]})

        print(f"[{idx}/{len(manifest['cases'])}] {case['domain']} {tid}", flush=True)
        if "L1_text" not in row:
            model, text = gen_with_fallback(
                lanes["L1_frontier_prompt_only"]["model"],
                lanes["L1_frontier_prompt_only"]["fallback_model"],
                task["prompt"],
                lanes["L1_frontier_prompt_only"]["max_tokens"],
            )
            row["L1_model"], row["L1_text"] = model, text
        if "L2_text" not in row:
            prompt = task["prompt"] + "\n\nDOMAIN SOURCES:\n" + trial.source_text(pack)
            model, text = gen_with_fallback(
                lanes["L2_frontier_plus_sources"]["model"],
                lanes["L2_frontier_plus_sources"]["fallback_model"],
                prompt,
                lanes["L2_frontier_plus_sources"]["max_tokens"],
            )
            row["L2_model"], row["L2_text"] = model, text

        if "validation" not in row:
            v1 = trial.validate_domain_output(task, row["L1_text"], {})
            v2 = trial.validate_domain_output(task, row["L2_text"], {})
            v3 = factory["domain_validation"]
            row["validation"] = {
                "L1": {"full": v1["score"], "content_only": content_only_score(v1), "passed": v1["passed"]},
                "L2": {"full": v2["score"], "content_only": content_only_score(v2), "passed": v2["passed"]},
                "L3": {"full": v3["score"], "content_only": content_only_score(v3), "passed": v3["passed"]},
            }
        if "pairwise" not in row:
            l3 = factory["deliverable"]
            r1 = compare(judge_model, task["prompt"], l3, row["L1_text"])
            r2 = compare(judge_model, task["prompt"], l3, row["L2_text"])
            row["pairwise"] = {
                "judge": judge_model,
                "L3_vs_L1": {"x": "L3", "y": "L1", "winner": {"x": "L3", "y": "L1", "tie": "tie"}[r1]},
                "L3_vs_L2": {"x": "L3", "y": "L2", "winner": {"x": "L3", "y": "L2", "tie": "tie"}[r2]},
            }
        cache[tid] = row
        cache_path.write_text("\n".join(json.dumps(cache[c["task_id"]]) for c in manifest["cases"] if c["task_id"] in cache) + "\n")

    rows = [cache[c["task_id"]] for c in manifest["cases"]]
    report: dict[str, Any] = {"judge": judge_model, "n": len(rows), "comparisons": {}}
    for comp in ("L3_vs_L1", "L3_vs_L2"):
        tally = {"L3": 0, "other": 0, "tie": 0}
        per_domain: dict[str, dict[str, int]] = {}
        for row in rows:
            winner = row["pairwise"][comp]["winner"]
            key = "L3" if winner == "L3" else ("tie" if winner == "tie" else "other")
            tally[key] += 1
            d = per_domain.setdefault(row["domain"], {"L3": 0, "other": 0, "tie": 0})
            d[key] += 1
        report["comparisons"][comp] = {"tally": tally, "per_domain": per_domain}
    for lane in ("L1", "L2", "L3"):
        report[f"{lane}_validator"] = {
            "full_mean": round(sum(r["validation"][lane]["full"] for r in rows) / len(rows), 3),
            "content_only_mean": round(
                sum(r["validation"][lane]["content_only"] or 0.0 for r in rows) / len(rows), 3
            ),
            "strict_pass": sum(1 for r in rows if r["validation"][lane]["passed"]),
        }
    (out_dir / "report.json").write_text(json.dumps(report, indent=1))
    lines = [
        "# Frontier Comparison Result (pre-registered v236)",
        "",
        f"Judge: `{judge_model}` | n={len(rows)} held-out cases, 6 domains",
        "",
        "| comparison | L3 (factory) wins | frontier wins | tie |",
        "|---|---|---|---|",
    ]
    for comp, data in report["comparisons"].items():
        t = data["tally"]
        lines.append(f"| {comp} | {t['L3']} | {t['other']} | {t['tie']} |")
    lines += ["", "| lane | validator full mean | content-only mean | strict pass |", "|---|---|---|---|"]
    for lane in ("L1", "L2", "L3"):
        v = report[f"{lane}_validator"]
        lines.append(f"| {lane} | {v['full_mean']} | {v['content_only_mean']} | {v['strict_pass']}/{len(rows)} |")
    (out_dir / "report.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(report["comparisons"], indent=1))
    print(f"wrote {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
