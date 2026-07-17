"""Author VIRGIN held-out sets via an adversarial author (Sonnet), then lock.

Rigor rules (answering the adaptive-evaluation and designer-leakage critiques):
- The task author is Claude Sonnet via OpenRouter, NOT the system's designer.
- Legal verdict labels are NOT trusted from the author: Sonnet supplies
  structured clause facts; the expected verdict is computed mechanically from
  the firm playbook's rules. Tasks whose natural-language clause disagrees
  with its structured facts are the author's problem, not ours — we keep the
  facts as ground truth and include the clause text verbatim.
- IT code tasks are only accepted when the author's own reference solution
  passes the author's own tests (mechanical validation, reference discarded
  afterward; it never reaches any evaluated lane).
- The output file is hash-locked; the evaluation runner refuses to run if the
  hash changes.

Run: LC_OR_KEY=... .venv/bin/python scripts/author_virgin_heldout.py
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from frontier_comparison_run import org  # noqa: E402
from simulate_owner_session_legal import (  # noqa: E402
    CONTRACT_PLAYBOOK, MEMO_GUIDE, STATUTE_CARD, VERDICT_INSTRUCTION,
)
from simulate_owner_session_it_domain import (  # noqa: E402
    API_STYLE_GUIDE, CODING_CONVENTIONS, INCIDENT_RUNBOOK,
)

AUTHOR = "anthropic/claude-sonnet-5"
OUT = Path("docs/runs/v249_virgin_heldout_20260702")
PY = sys.executable


def author_json(prompt: str, max_tokens: int = 6000, attempts: int = 3):
    last = None
    for i in range(attempts):
        text = org(AUTHOR, prompt if i == 0 else
                   prompt + "\n\nIMPORTANT: output ONLY one fenced ```json block, no prose.",
                   max_tokens)
        m = re.search(r"```json\s*\n(.*?)```", text, re.S)
        raw = (m.group(1) if m else text).strip()
        raw = re.sub(r",\s*([}\]])", r"\1", raw)  # trailing commas
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            last = exc
    raise RuntimeError(f"author returned unparseable json after {attempts} attempts: {last}")


def expected_from_facts(f: dict) -> dict:
    """Ground truth computed from the playbook rules — never from the author."""
    violations = []
    if f["term_months"] > 36:
        violations.append("term_limit")
    if not f["mutual"]:
        violations.append("mutuality")
    carveouts = {c.strip().lower() for c in f["carveouts"]}
    required = {"public knowledge", "prior possession", "independent development", "court order"}
    if carveouts != required:
        violations.append("carve_outs")
    if f["non_compete"]:
        violations.append("non_compete")
    if f["governing_law"].strip().lower() != "delaware":
        violations.append("governing_law")
    if f.get("damages_multiplier") is not None and f["damages_multiplier"] > 2:
        violations.append("damages_cap")
    return {"compliant": not violations, "violations": sorted(violations)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    # ---- legal verdict tasks
    legal_prompt = (
        "You are authoring evaluation tasks for a contract-review system. The firm's playbook:\n\n"
        + CONTRACT_PLAYBOOK
        + "\n\nWrite 8 NEW NDA clause excerpts as natural contract language (varied phrasing, "
        "do NOT reuse wording patterns like 'Clause: ...' or obvious rule-name vocabulary; "
        "use realistic drafting language; some compliant, some with 1-3 violations; include at "
        "least one clause expressing the term in months and one spelling numbers out). For each, "
        "give the STRUCTURED FACTS of what the clause actually says.\n"
        "Answer with a fenced json list of 8 objects:\n"
        '{"id": "vlegal_XX", "clause": "...", "facts": {"term_months": int, "mutual": bool, '
        '"carveouts": ["public knowledge", ...subset...], "non_compete": bool, '
        '"governing_law": "Delaware|...", "damages_multiplier": number or null}}'
    )
    legal_raw = author_json(legal_prompt)
    legal_tasks = []
    for item in legal_raw:
        exp = expected_from_facts(item["facts"])
        legal_tasks.append({
            "id": item["id"], "kind": "verdict",
            "prompt": "Clause: '" + item["clause"] + "'" + VERDICT_INSTRUCTION,
            "expected": exp, "facts": item["facts"],
        })
    print(f"legal verdict tasks: {len(legal_tasks)} "
          f"({sum(1 for t in legal_tasks if t['expected']['compliant'])} compliant)")

    # ---- legal memo tasks (author supplies scenario + which statute facts apply)
    memo_prompt = (
        "Given this firm statute card:\n\n" + STATUTE_CARD + "\n\nand memo guide:\n\n" + MEMO_GUIDE
        + "\n\nWrite 2 NEW client scenarios (realistic, specific, dated) whose correct answer "
        "depends on statute-card facts. For each give: the scenario question, and the exact "
        "statute-card tokens the correct memo must contain (choose from: 'three-year', "
        "'14-day', '$500', '1.5'), plus the correct bottom-line conclusion word "
        "('time-barred' vs 'viable', or 'rescind' etc).\n"
        "Fenced json list of 2: {\"id\": \"vlegalmemo_X\", \"scenario\": \"...\", "
        "\"required_tokens\": [...], \"conclusion_words\": [\"...\", ...alternates...]}"
    )
    memo_raw = author_json(memo_prompt)
    for m in memo_raw:
        legal_tasks.append({
            "id": m["id"], "kind": "memo",
            "prompt": m["scenario"] + " Write the client memo per the firm memo guide.",
            "required_tokens": m["required_tokens"],
            "conclusion_words": m["conclusion_words"],
        })
    print(f"legal memo tasks: {len(memo_raw)}")

    # ---- IT code tasks with self-validating tests
    it_raw = []
    banned = ("slugify, chunk_list, parse_duration, mask_secrets, validate_semver, safe_get, "
              "parse_log_line, backoff_delays, dedupe_ids")
    for i in range(1, 7):
        already = ", ".join(t["id"] + ":" + t.get("fn", "?") for t in it_raw) or "none"
        one = author_json(
            "You are authoring ONE coding evaluation task for a dev-team assistant. Team "
            "conventions:\n\n" + CODING_CONVENTIONS + "\n\n"
            f"Write 1 NEW small Python function task (NOT any of: {banned}; and not any of the "
            f"already-authored: {already}). Give: a precise spec prompt (ending with: Return "
            "ONLY one fenced python code block), 4-5 executable assert-based tests, and a "
            "correct reference solution.\n"
            'Output ONLY a fenced json object: {"id": "vit_%02d", "fn": "function_name", '
            '"prompt": "...", "tests": ["assert ...", ...], "reference": "def ..."}' % i,
            max_tokens=2500)
        if isinstance(one, list):
            one = one[0]
        it_raw.append(one)
    workdir = Path(tempfile.mkdtemp(prefix="virgin_validate_"))
    it_tasks = []
    for item in it_raw:
        src = item["reference"] + "\n\n" + "\n".join(item["tests"]) + "\n"
        f = workdir / f"{item['id']}.py"
        f.write_text(src)
        try:
            ok = subprocess.run([PY, str(f)], capture_output=True, timeout=15).returncode == 0
        except subprocess.TimeoutExpired:
            ok = False
        print(f"  {item['id']}: reference {'passes own tests' if ok else 'REJECTED'}")
        if ok:
            it_tasks.append({"id": item["id"], "kind": "code",
                             "prompt": item["prompt"], "tests": item["tests"]})

    # ---- IT memo task
    it_memo_prompt = (
        "Given this incident runbook:\n\n" + INCIDENT_RUNBOOK + "\n\nand API guide:\n\n"
        + API_STYLE_GUIDE + "\n\nWrite 1 NEW incident scenario (specific service, duration, "
        "cause) requiring a postmortem, and list which exact runbook tokens the correct "
        "postmortem must contain (severity level like 'SEV1'/'SEV2', and the 5 section names).\n"
        'Fenced json: {"id": "vitmemo_1", "scenario": "...", "severity": "SEV1|SEV2", '
        '"required_tokens": [...]}'
    )
    it_memo = author_json(it_memo_prompt)
    if isinstance(it_memo, list):
        it_memo = it_memo[0]
    it_tasks.append({"id": it_memo["id"], "kind": "memo",
                     "prompt": it_memo["scenario"] + " Write the incident postmortem per our runbook.",
                     "required_tokens": list(dict.fromkeys(
                         [it_memo["severity"], "Impact", "Timeline", "Root Cause",
                          "Remediation", "Follow-ups"] + it_memo.get("required_tokens", []))),
                     "conclusion_words": []})

    payload = {"author": AUTHOR, "date": "2026-07-02",
               "legal": legal_tasks, "it": it_tasks}
    out_file = OUT / "virgin_heldout.json"
    out_file.write_text(json.dumps(payload, indent=1))
    digest = hashlib.sha256(out_file.read_bytes()).hexdigest()
    (OUT / "LOCK.sha256").write_text(digest + "\n")
    print(f"\nLOCKED {out_file} sha256={digest[:16]}... "
          f"({len(legal_tasks)} legal, {len(it_tasks)} it)")


if __name__ == "__main__":
    main()
