"""Evaluate the locked VIRGIN held-out sets across 4 lanes (v249).

Lanes per task:
- ours_production      : post-session Engine.answer_production (weak local 4B)
- sonnet_prompt_only   : Claude Sonnet 5, task only
- sonnet_plus_sources  : Sonnet 5 + the same owner sources in context
- sonnet_plus_loop     : Sonnet 5 wrapped in OUR contract->repair->select loop
                         with the same sources — the missing control: is the
                         advantage the loop, the model, or the combination?

Rigor: refuses to run if the locked file's sha256 changed; every lane scored
by identical mechanical checks; all results published.

Run: LC_OR_KEY=... .venv/bin/python scripts/eval_virgin_heldout.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.learning.production import produce_answer  # noqa: E402

from frontier_comparison_run import org  # noqa: E402
import simulate_owner_session_legal as legal  # noqa: E402
import simulate_owner_session_it_domain as it  # noqa: E402

SONNET = "anthropic/claude-sonnet-5"
VDIR = Path("docs/runs/v249_virgin_heldout_20260702")
LEGAL_SOURCES = [legal.CONTRACT_PLAYBOOK, legal.MEMO_GUIDE, legal.STATUTE_CARD]
IT_SOURCES = [it.CODING_CONVENTIONS, it.INCIDENT_RUNBOOK, it.API_STYLE_GUIDE]
MEMO_SECTIONS = ["Question Presented", "Short Answer", "Analysis", "Risks", "Recommendation"]


def score_task(domain: str, task: dict, text: str, workdir: Path) -> dict:
    if task["kind"] == "verdict":
        return legal.score_verdict(task, text)
    if task["kind"] == "code":
        code = it.extract_code(text)
        if not code:
            return {"score": 0.0, "failed": ["no_code_block"]}
        r = it.run_tests(code, task["tests"], workdir)
        return {"score": round(r["score"], 3),
                "failed": [] if r["score"] == 1.0 else [f"tests_{r['passed']}/{r['total']}"]}
    # memo
    low = text.lower()
    checks = []
    if domain == "legal":
        for s in MEMO_SECTIONS:
            checks.append((f"section_{s.split()[0].lower()}", s.lower() in low))
        checks.append(("cites_firm_source",
                       "[statute card]" in low or "[contract playbook]" in low))
    for tok in task.get("required_tokens", []):
        checks.append((f"token_{tok[:14]}", tok.lower() in low))
    if task.get("conclusion_words"):
        checks.append(("conclusion", any(w.lower() in low for w in task["conclusion_words"])))
    checks.append(("no_meta", not any(m in low for m in ("as an ai", "i cannot", "placeholder"))))
    return {"score": round(sum(ok for _, ok in checks) / len(checks), 3),
            "failed": [n for n, ok in checks if not ok]}


def sources_as_chunks(sources: list[str]) -> list[dict]:
    return [{"chunk_id": i, "text": s, "section_title": "reference"}
            for i, s in enumerate(sources, 1)]


def main() -> None:
    locked = (VDIR / "virgin_heldout.json").read_bytes()
    want = (VDIR / "LOCK.sha256").read_text().strip()
    got = hashlib.sha256(locked).hexdigest()
    if got != want:
        raise SystemExit(f"LOCK VIOLATION: virgin set hash changed ({got[:16]} != {want[:16]})")
    tasks = json.loads(locked)
    workdir = Path(tempfile.mkdtemp(prefix="virgin_eval_"))
    cache_path = VDIR / "eval_cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}

    sessions = {
        "legal": ("docs/runs/v245_owner_session_legal_20260702", LEGAL_SOURCES, legal.make_engine),
        "it": ("docs/runs/v239_owner_session_it_domain_20260701", IT_SOURCES, it.make_engine),
    }

    for domain in ("legal", "it"):
        run_dir, sources, mk = sessions[domain]
        src_text = "\n\n".join(sources)
        eng = None
        for task in tasks[domain]:
            row = cache.get(task["id"], {"domain": domain})
            if "ours" not in row:
                if eng is None:
                    print(f"[{domain}] loading engine", flush=True)
                    eng = mk(Path(run_dir))
                res = eng.answer_production(task["prompt"])
                row["ours"] = res.get("answer") or res.get("response") or ""
                row["ours_route"] = res.get("route")
            if "s_prompt" not in row:
                row["s_prompt"] = org(SONNET, task["prompt"], 2400)
            if "s_sources" not in row:
                row["s_sources"] = org(
                    SONNET, task["prompt"] + "\n\nOWNER SOURCES:\n" + src_text, 2400)
            if "s_loop" not in row:
                res = produce_answer(task["prompt"], sources_as_chunks(sources),
                                     lambda p: org(SONNET, p, 2400))
                row["s_loop"] = res["answer"]
                row["s_loop_route"] = res["route"]
            row["scores"] = {k: score_task(domain, task, row[k], workdir)
                             for k in ("ours", "s_prompt", "s_sources", "s_loop")}
            cache[task["id"]] = row
            cache_path.write_text(json.dumps(cache, indent=1))
            s = row["scores"]
            print(f"  {task['id']:16s} ours={s['ours']['score']:5.3f} "
                  f"s_prompt={s['s_prompt']['score']:5.3f} "
                  f"s_sources={s['s_sources']['score']:5.3f} "
                  f"s_loop={s['s_loop']['score']:5.3f}", flush=True)
        if eng is not None:
            eng.close()
            eng = None

    lanes = ("ours", "s_prompt", "s_sources", "s_loop")
    lines = ["# Virgin Held-Out Evaluation (v249): 4 lanes, locked adversarially-authored tasks", "",
             f"Author: Sonnet 5 (tasks) | labels computed mechanically | lock sha256 `{want[:16]}...`",
             ""]
    report = {}
    for domain in ("legal", "it"):
        rows = [cache[t["id"]] for t in tasks[domain]]
        means = {k: round(sum(r["scores"][k]["score"] for r in rows) / len(rows), 3) for k in lanes}
        report[domain] = means
        lines += [f"## {domain} (n={len(rows)})", "",
                  "| lane | mean |", "|---|---|",
                  f"| ours (weak 4B + production loop) | {means['ours']} |",
                  f"| Sonnet 5 prompt-only | {means['s_prompt']} |",
                  f"| Sonnet 5 + sources | {means['s_sources']} |",
                  f"| Sonnet 5 + sources + OUR loop (control) | {means['s_loop']} |", ""]
        lines += ["| task | ours | s_prompt | s_sources | s_loop |", "|---|---|---|---|---|"]
        for t in tasks[domain]:
            r = cache[t["id"]]["scores"]
            lines.append(f"| {t['id']} | {r['ours']['score']} | {r['s_prompt']['score']} | "
                         f"{r['s_sources']['score']} | {r['s_loop']['score']} |")
        lines.append("")
    (VDIR / "report.md").write_text("\n".join(lines))
    (VDIR / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    print(f"wrote {VDIR / 'report.md'}")


if __name__ == "__main__":
    main()
