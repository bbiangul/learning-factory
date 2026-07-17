"""Production answer path: contract-check -> repair -> select.

The v245 owner session measured a 0.727 (raw chat) vs 1.00 (trial production
route) gap on identical tasks: the factory's advantage lives in the
validate/repair/select layers, which the product chat path bypassed. This
module generalizes those lanes to ad-hoc product requests, where no
pre-authored task spec exists, by deriving the deliverable contract from the
request text and the retrieved sources themselves:

- a request that shows a JSON shape must be answered with parseable fenced
  JSON carrying the requested keys;
- when a retrieved guide enumerates required sections, a memo/review answer
  must carry them;
- when retrieved sources carry citation tags like [Contract Playbook], a
  grounded answer must cite at least one;
- refusal/meta/placeholder language is always forbidden.

A failing draft gets ONE constrained repair pass (failed checks become
explicit instructions); the better candidate by contract-pass count is
selected. Deterministic, cheap, and auditable — the same shape as the trial
lanes `full -> full_repaired -> selected`.
"""
from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Callable

META_MARKERS = ("as an ai", "i cannot", "i can't", "i am unable", "placeholder", "lorem ipsum")

_JSON_KEY = re.compile(r'"([a-z_][a-z0-9_]{2,})"\s*:')
_FENCED_JSON = re.compile(r"```(?:json)?\s*\n(.*?)```", re.S)
_SECTION_LIST = re.compile(
    r"sections[:\s]+((?:[A-Z][A-Za-z]*(?:\s+[A-Z][A-Za-z]*)*)(?:\s*,\s*(?:and\s+)?[A-Z][A-Za-z]*(?:\s+[A-Z][A-Za-z]*)*)+)")
_CITE_TAG = re.compile(r"\[[A-Z][A-Za-z ]{2,40}\]")


def _parse_fenced_json(text: str) -> Any | None:
    blocks = _FENCED_JSON.findall(text)
    for block in reversed(blocks):
        try:
            return json.loads(block)
        except json.JSONDecodeError:
            continue
    return None


def _carries_inline_data(request: str) -> bool:
    """F27 (v274 office_ca): requests that PASTE their own data (CSV rows, tables)
    are self-specified — the gap-guard interviewed a user 7/7 times whose message
    already contained every number needed ('I need a few details...' after a full
    CSV paste). Heuristic: several delimiter-separated numeric fields."""
    lines = [ln for ln in request.splitlines() if ln.count(",") >= 2 or ln.count("|") >= 2]
    numeric_lines = [ln for ln in lines if sum(ch.isdigit() for ch in ln) >= 3]
    return len(numeric_lines) >= 2


def request_is_self_specified(request: str) -> bool:
    """A request that shows an explicit machine-readable deliverable shape (a JSON
    schema sketch) fully specifies its own contract; guides and learned interview
    context must not override it (v245 rematch finding). Extended (F27): a request
    carrying its own inline data table is equally self-specified."""
    if "json" in request.lower() and bool(_JSON_KEY.search(request)):
        return True
    return _carries_inline_data(request)


def derive_contract(request: str, chunks: list[dict]) -> list[dict]:
    """Derive deliverable checks from the request and the retrieved sources."""
    checks: list[dict] = []
    req_l = request.lower()
    chunk_text = "\n".join(c.get("text", "") for c in chunks)
    json_requested = "json" in req_l

    if json_requested:
        keys = sorted(set(_JSON_KEY.findall(request)))

        def json_ok(text: str) -> bool:
            return _parse_fenced_json(text) is not None

        checks.append({"name": "fenced_json_parses", "fn": json_ok,
                       "instruction": "End with exactly one fenced ```json block that parses."})
        if keys:
            def keys_ok(text: str, _keys=tuple(keys)) -> bool:
                payload = _parse_fenced_json(text)
                return isinstance(payload, dict) and all(k in payload for k in _keys)

            checks.append({"name": "json_has_requested_keys", "fn": keys_ok,
                           "instruction": f"The json object must contain the keys: {', '.join(keys)}."})

    # Source-derived section conventions apply to prose deliverables only: an explicit
    # JSON shape in the request trumps a retrieved memo guide (contract collision
    # otherwise pushes the repair pass AWAY from the requested format).
    if not json_requested and any(w in req_l for w in ("memo", "report")):
        m = _SECTION_LIST.search(chunk_text) or _SECTION_LIST.search(request)
        if m:
            sections = [s.strip() for s in re.split(r",\s*(?:and\s+)?", m.group(1)) if s.strip()]
            for section in sections[:8]:
                def section_ok(text: str, _s=section.lower()) -> bool:
                    return _s in text.lower()

                checks.append({"name": f"section_{section.lower().replace(' ', '_')}",
                               "fn": section_ok,
                               "instruction": f"Include a '{section}' section."})

    tags = sorted(set(_CITE_TAG.findall(chunk_text)))
    if chunks and tags:
        def cite_ok(text: str, _tags=tuple(t.lower() for t in tags)) -> bool:
            low = text.lower()
            return any(t in low for t in _tags)

        checks.append({"name": "cites_sources", "fn": cite_ok,
                       "instruction": f"Cite the sources inline using their tags, e.g. {tags[0]}."})

    def no_meta(text: str) -> bool:
        low = text.lower()
        return not any(m in low for m in META_MARKERS)

    checks.append({"name": "no_meta_or_refusal", "fn": no_meta,
                   "instruction": "Write the finished deliverable directly; no refusals, "
                                  "meta commentary, or placeholder text."})
    return checks


def run_contract(checks: list[dict], text: str) -> dict:
    results = [{"name": c["name"], "passed": bool(c["fn"](text))} for c in checks]
    failed = [c for c, r in zip(checks, results) if not r["passed"]]
    return {"passed": not failed, "pass_count": sum(r["passed"] for r in results),
            "total": len(results), "results": results, "failed": failed}


def repair_prompt(request: str, draft: str, failed: list[dict], context: str) -> str:
    fixes = "\n".join(f"- {c['instruction']}" for c in failed)
    return (
        f"Your draft answer below fails the deliverable contract. Rewrite it completely, "
        f"keeping everything that is correct, and fix ALL of the following:\n{fixes}\n\n"
        f"REQUEST:\n{request}\n\n"
        + (f"CONTEXT:\n{context}\n\n" if context else "")
        + f"DRAFT:\n{draft}\n\nRewritten deliverable:"
    )


def prioritize_chunks(chunks: list[dict], k: int = 4) -> list[dict]:
    """Provenance-aware reranking: authoritative reference/skill chunks outrank
    mined lesson/episode chunks. Long sessions ingest many lesson chunks whose
    wording lexically crowds out the owner's actual documents in keyword
    retrieval — grounding must prefer the sources (v245 diagnostic, finding F10)."""
    def rank(c: dict) -> int:
        title = (c.get("section_title") or "").lower()
        if title.startswith("correction"):
            return 0  # owner corrections are authoritative and outrank prior docs (F16)
        if title.startswith("reference"):
            return 1
        if title.startswith("skill"):
            return 2
        if title.startswith("knowledge_gap_context"):
            return 3
        return 4

    return sorted(chunks, key=rank)[:k]


def produce_answer(request: str, chunks: list[dict], generate: Callable[[str], str]) -> dict:
    """Generate -> contract-check -> one repair pass -> select the better candidate."""
    context = "\n".join(f"- {c['text']}" for c in chunks)
    base_prompt = (f"QUESTION: {request}\nCONTEXT:\n{context}"
                   if context else f"QUESTION: {request}")
    contract = derive_contract(request, chunks)
    draft = generate(base_prompt)
    first = run_contract(contract, draft)
    candidates = [{"route": "draft", "text": draft, "contract": first}]
    if not first["passed"]:
        repaired = generate(repair_prompt(request, draft, first["failed"], context))
        second = run_contract(contract, repaired)
        candidates.append({"route": "repaired", "text": repaired, "contract": second})
    best = max(candidates, key=lambda c: c["contract"]["pass_count"])
    return {"answer": best["text"], "route": best["route"],
            "contract": best["contract"],
            "contract_checks": [r for r in best["contract"]["results"]],
            "candidates": len(candidates)}


# F43 (v292 domain C shipping-tiers): the compute lane was firing on RULE LOOKUPS
# that merely CONTAINED a number. The cause was two *format/instruction* tokens —
# "answer:" and "resposta:" — living in the compute-verb list. Every formatted eval
# prompt ends "End with a line exactly: ANSWER: <number>", so ANY single-fact lookup
# that also mentioned a threshold digit ("base fee for Zone 4?", "which bracket is a
# 6 kg shipment?", "fuel surcharge for Zone 5?") matched a "compute word" + a digit
# and misrouted to the compute lane → compute_failed. Those are LOOKUPS (retrieve one
# stored value), not computations. The compute lane is for genuine arithmetic-over-
# data, signalled by a real compute VERB or a pasted multi-row table — NEVER by a lone
# digit sitting next to the answer-format token. So the format tokens are removed, and
# the trigger is split into STRONG verbs (arithmetic even over a single inline operand,
# the rest of the data coming from context, e.g. "Calculate the total per-diem for a
# 5-day trip") and WEAK quantitative hints that only route to compute alongside real
# multi-operand data (they always ride with a pasted table in practice).
_STRONG_COMPUTE_VERBS = ("compute", "calculate", "solve", "how many", "what value",
                         "find the number",
                         # multilingual compute verbs (v269: Portuguese tax domain)
                         "calcule", "calcular", "aliquota efetiva", "quanto",
                         # office/business math phrasings (F27)
                         "what's the total", "whats the total", "grand total",
                         "total cost", "per person total")
_WEAK_COMPUTE_HINTS = ("pre-tax total", "margin in dollars", "what's our margin",
                       "cheapest")
# retained as the historical union (some callers/tests introspect the vocabulary)
_COMPUTE_WORDS = _STRONG_COMPUTE_VERBS + _WEAK_COMPUTE_HINTS

_OPERAND = re.compile(r"\d[\d,.]*")


def _operand_count(request: str) -> int:
    """Distinct numeric operand tokens in the request text. Two or more signals
    arithmetic to perform; a lone number is a threshold/index in a LOOKUP (F43)."""
    return len(_OPERAND.findall(request))


def computational_request(request: str) -> bool:
    """Route to the compute lane ONLY for genuine arithmetic-over-data (F43 precision).

    A request is computational when it either (a) pastes its own multi-row data table
    plus a quantitative ask (F27/Dana), (b) uses a strong compute VERB with at least one
    operand, or (c) uses a weaker quantitative hint alongside multiple operands. A
    single-fact rule lookup that merely contains a threshold number ("which shipping
    tier is a 7 kg package?", "what is the base fee for Zone 4?") is NOT computational —
    it takes the retrieval/chat path.
    """
    low = request.lower()
    if "answer: yes" in low or "yes or" in low:
        return False  # property/boolean questions take the direct reasoning path
    if _carries_inline_data(request) and any(
            w in low for w in ("total", "margin", "cost", "cheap", "compare", "which venue",
                               "fee", "sum", "price")):
        return True  # F27: pasted data + a quantitative ask IS a computation
    if not any(ch.isdigit() for ch in request):
        return False
    if any(w in low for w in _STRONG_COMPUTE_VERBS):
        return True  # a real compute verb + an operand: arithmetic (data may be in context)
    # F62 (v297 Chidi: "if customer buy 3 tecno spark 20, how much be that?"):
    # a quantity-purchase shape (buy/purchase + count) with a how-much/total ask
    # is a multiplication — precise because the digit is required
    if re.search(r"\b(buy|buys|bought|purchase[sd]?|compra\w*|kauf\w*)\s+\d+", low) \
            and any(w in low for w in ("how much", "total", "quanto", "cuánto", "wie viel")):
        return True
    if any(w in low for w in _WEAK_COMPUTE_HINTS) and _operand_count(request) >= 2:
        return True  # weak quantitative hint routes to compute only with data to combine
    return False


def _parse_inline_table(request: str):
    """F34 (v276 Dana r3): the 4B corrupts numbers when TRANSCRIBING them into code
    (124->122, 4100->4800) — so we parse the pasted table deterministically and hand
    the code a ready-made DATA literal; the model writes only the formula."""
    rows, headers = [], None
    # v280 fix: the old ">=2 commas" rule silently skipped TWO-column tables
    # (rep,deal_lakhs) — accept >=1 comma but require consistent column counts
    # across consecutive lines (prose commas produce inconsistent widths).
    counts = {}
    for ln in request.splitlines():
        ln2 = ln.strip().strip("|").strip()
        if ln2.count(",") >= 1 and " ," not in ln2:
            width = len(ln2.split(","))
            counts[width] = counts.get(width, 0) + 1
    table_width = max((w for w, n in counts.items() if n >= 2 and w >= 2), default=None)
    for ln in request.splitlines():
        ln = ln.strip().strip("|").strip()
        if table_width and ln.count(",") == table_width - 1:
            cells = [c.strip() for c in ln.split(",")]
            if any(not c or len(c) > 40 for c in cells):
                continue
            conv = []
            for c in cells:
                cc = c.replace("$", "").replace(" ", "")
                try:
                    conv.append(float(cc) if "." in cc else int(cc))
                except ValueError:
                    conv.append(c)
            if headers is None and all(isinstance(v, str) for v in conv):
                headers = conv
            else:
                rows.append(conv)
    return (headers, rows) if rows else (None, None)


# ── compute-lane sandbox (C1: model-generated Python is untrusted) ───────────
# The compute lane asks the model to emit a python script and executes it. A
# crafted question can steer that codegen, so the emitted code is UNTRUSTED and
# must never run with the app's privileges. Two layers protect it: a static AST
# allowlist that rejects anything but arithmetic-over-injected-DATA + print
# BEFORE execution, and a hardened subprocess (minimal env, throwaway CWD,
# timeout, POSIX resource limits) for whatever passes.
_COMPUTE_IMPORT_ALLOWLIST = frozenset({"math", "json", "decimal", "statistics"})
# names that must never appear anywhere in compute code (modules + dangerous builtins)
_COMPUTE_NAME_DENYLIST = frozenset({
    "os", "sys", "subprocess", "socket", "shutil", "pathlib", "requests",
    "urllib", "importlib", "ctypes", "builtins",
    "open", "exec", "eval", "compile", "__import__",
    "getattr", "setattr", "globals", "locals", "delattr", "vars", "input",
    "breakpoint", "memoryview", "help",
})


def is_safe_compute_code(code: str) -> bool:
    """Static AST allowlist gate for the compute lane's model-generated Python (C1).

    The compute lane only needs arithmetic over the injected DATA/HEADERS literals
    plus ``print`` — so a tight allowlist safely closes the RCE hole. Returns True
    ONLY if the code parses and contains NONE of:
      * an import outside the allowlist (math, json, decimal, statistics);
      * attribute access to a dunder name (``__globals__``, ``__class__``, ...);
      * a call to / reference of open/exec/eval/compile/__import__/getattr/
        setattr/globals/locals (and delattr/vars/input);
      * a ``with`` block or any file I/O;
      * any denylisted module name (os, sys, subprocess, socket, shutil, pathlib,
        requests, urllib, importlib, ctypes, builtins).
    A False result means REJECT — the caller must return None and fall through to a
    non-tool answer, never execute.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    for node in ast.walk(tree):
        # no context managers / file I/O
        if isinstance(node, (ast.With, ast.AsyncWith)):
            return False
        # imports must be in the allowlist
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] not in _COMPUTE_IMPORT_ALLOWLIST:
                    return False
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] not in _COMPUTE_IMPORT_ALLOWLIST:
                return False
        # no dunder attribute access (blocks __globals__, __builtins__, __class__, ...)
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("__") and node.attr.endswith("__"):
                return False
        # no denylisted names anywhere (load, store, or call position)
        elif isinstance(node, ast.Name):
            if node.id in _COMPUTE_NAME_DENYLIST:
                return False
    return True


def run_sandboxed_compute(code: str, timeout: int = 10) -> str | None:
    """Execute compute-lane code in a hardened subprocess (C1 defense in depth, M1 cleanup).

    This is NOT a full sandbox (no namespaces/seccomp), but it layers real
    protections so a hostile or buggy script cannot harm the host:
      * AST allowlist (is_safe_compute_code) rejects dangerous code before exec;
      * a fresh throwaway temp CWD, always removed in ``finally`` (M1);
      * a minimal env — only PATH, so no inherited secrets/tokens leak in;
      * python ``-I`` isolated mode (ignores env, user site, and $PYTHON* vars);
      * a hard wall-clock timeout;
      * POSIX RLIMIT_CPU / RLIMIT_AS (512MB) / RLIMIT_FSIZE (1MB) where the
        ``resource`` module exists (guarded for platforms without it).
    Returns stdout on a clean exit, else None (rejected / timeout / non-zero).
    """
    if not is_safe_compute_code(code):
        return None
    workdir = tempfile.mkdtemp(prefix="compute_")
    script = os.path.join(workdir, "c.py")
    try:
        with open(script, "w") as f:
            f.write(code)
        preexec = None
        try:
            import resource

            def preexec():  # pragma: no cover - platform/limit dependent
                for res, limit in (
                    (resource.RLIMIT_CPU, (timeout, timeout + 1)),
                    (resource.RLIMIT_AS, (512 * 1024 * 1024,) * 2),
                    (resource.RLIMIT_FSIZE, (1024 * 1024,) * 2),
                ):
                    try:
                        resource.setrlimit(res, limit)
                    except (ValueError, OSError):
                        pass
        except ImportError:  # resource unavailable (e.g. Windows)
            preexec = None
        try:
            proc = subprocess.run(
                [sys.executable, "-I", script],
                capture_output=True, text=True, timeout=timeout,
                cwd=workdir, env={"PATH": "/usr/bin:/bin"},
                preexec_fn=preexec,
            )
        except subprocess.TimeoutExpired:
            return None
        return proc.stdout if proc.returncode == 0 else None
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


# F40 (v288 finance, fired 0/6): the old prompt asked the model to emit
# print('ANSWER:', '<label> =', value) and the 4B reliably miscompiled it into
# print('ANSWER:', 'label' = value) — a SyntaxError — so ast.parse rejected the
# code and the lane fell through to confident WRONG prose arithmetic, silently.
# F34 philosophy applied to OUTPUT formatting: WE own the printing (deterministic
# scaffold below, prepended as trusted code); the model only calls
# emit(label, value) — no quotes-around-'=', no f-strings, nothing to mangle.
# The scaffold must itself pass is_safe_compute_code (asserted in tests): it is
# plain def+print, so the combined scaffold+model code still walks the same AST
# allowlist and the C1 sandbox is unchanged.
_EMIT_SCAFFOLD = "def emit(label, value):\n    print('ANSWER:', label, '=', value)\n"

# route name for the LOUD failure signal (F40): a computational request whose
# tool lane could not produce a verified number must never silently degrade to
# unverified chat arithmetic.
COMPUTE_FAILED_ROUTE = "compute_failed"


def compute_failed_answer(request: str) -> str:  # noqa: ARG001 (kept for future context)
    """F40: honest, deterministic answer for a computational request the compute
    lane could not verify (codegen unparseable, rejected by the safety gate, or
    executed without a numeric result). v288 finance showed the silent fallback
    returns confident wrong numbers (0/6) — a loud 'cannot compute' beats that."""
    return (
        "I could not compute this reliably. My verified calculation tool failed on "
        "this request after several attempts, so I will not guess a number with "
        "unverified mental arithmetic. Please re-ask — ideally pasting the input "
        "data as a small comma-separated table — or verify any figure independently."
    )


def compute_via_code(request: str, context: str, generate, run_python,
                     retries: int = 2) -> dict | None:
    """F35 (v276 Dana r4): tool fall-through is stochastic (fence emission, code
    errors) — one bad generation sent the user silent prose arithmetic. Structural
    failures now retry (bounded); v270 measured that retry-under-verification
    converts most first-attempt failures."""
    for _attempt in range(retries + 1):
        # temp-0 lesson (v276 r5): an UNCHANGED prompt reproduces the unchanged failure —
        # retries must vary the instruction to change the generation.
        nudge = ("" if _attempt == 0 else
                 f"\n\nATTEMPT {_attempt + 1}: your previous code block was incomplete or "
                 "invalid, or RETYPED numbers from the question. Return ONE short, complete, "
                 "runnable script that calls emit(label, value) for each result and ITERATES "
                 "the provided DATA variable if one exists — write NO "
                 "numeric literal that appears in the question (rule constants are fine).")
        result = _compute_via_code_once(request, context, generate, run_python, nudge)
        if result is not None:
            return result
    return None


def _compute_via_code_once(request: str, context: str, generate, run_python,
                           nudge: str = "") -> dict | None:
    """Rule-execution tool lane: the model translates the (learned, in-context)
    rule into a python script; a sandbox executes the arithmetic. The model must
    still supply the rule — a calculator cannot know an invented operation — so
    this delegates execution, not understanding (v255 finding: the 4B identifies
    rules but fumbles multi-step arithmetic)."""
    headers, rows = _parse_inline_table(request)
    prelude = ""
    data_note = ""
    if rows:
        prelude = f"HEADERS = {headers!r}\nDATA = {rows!r}\n"
        data_note = ("\nThe question's table is ALREADY PARSED for you as the variables "
                     "HEADERS and DATA (a list of rows). Use DATA — do NOT retype any "
                     "numbers from the question.\n")
    # F40: the model never writes print/format/label-'='-value itself — the 4B
    # miscompiles that (v288: 0/6 SyntaxError). It only computes and calls the
    # emit(label, value) helper WE define deterministically (_EMIT_SCAFFOLD).
    prompt = (
        "Using ONLY the definitions and rules in the CONTEXT below, write a complete "
        "python3 script that computes the answer to the QUESTION. A helper function "
        "emit(label, value) is ALREADY DEFINED for you. For EACH requested quantity: "
        "compute it into a variable, then call emit with a short label string and "
        "that variable. Correct example:\n"
        "total = days * rate\n"
        "emit('total', total)\n"
        "Do NOT define emit yourself, do NOT use print, do NOT use f-strings or any "
        "string formatting, and NEVER put an = sign inside a quoted string."
        + data_note + "\n"
        f"CONTEXT:\n{context}\n\nQUESTION:\n{request}\n\n"
        "Return ONLY one fenced python code block. No comments, no docstrings — "
        "compact code only." + nudge
    )
    # code generation needs its own token budget: server chat caps (500) truncated
    # scripts mid-body -> structural misses (v276 r5). Fall back if generate() does
    # not accept the kwarg.
    try:
        text = generate(prompt, max_new_tokens=900)
    except TypeError:
        text = generate(prompt)
    m = re.findall(r"```(?:python)?\s*\n(.*?)```", text, re.S)
    if not m:
        # F33b (v276 Dana rematch): long multi-venue scripts hit the token cap BEFORE
        # the closing fence; the opening fence + code are present and often complete
        # enough to run. Accept an unterminated trailing fence rather than dropping
        # correct tool output on the floor.
        tail = re.findall(r"```(?:python)?\s*\n(.*)$", text, re.S)
        if not tail:
            return None
        m = [tail[-1]]
    code = m[-1].strip()
    if prelude:
        # F34b: injecting DATA is not enough — the 4B RETYPES data literals anyway
        # (124 -> 128 again, through the API). Enforce mechanically: any question-data
        # value appearing in the model's code = structural failure -> varied retry.
        data_tokens = {str(v) for row in rows for v in row if isinstance(v, (int, float))}
        if any(re.search(rf"(?<![\d.]){re.escape(t)}(?![\d.])", code) for t in data_tokens):
            return None
        # deterministic data injection: transcription-proof (F34)
        code = prelude + "\n" + code
    # F40: prepend the trusted deterministic emit scaffold — output formatting is
    # ours, the model only calls emit(...). The combined code still goes through
    # is_safe_compute_code below, so the scaffold cannot launder anything.
    code = _EMIT_SCAFFOLD + "\n" + code
    # C1: the model-generated code is UNTRUSTED — an AST allowlist rejects anything
    # but arithmetic-over-DATA + print BEFORE it ever reaches the interpreter.
    if not is_safe_compute_code(code):
        return None
    out = run_python(code)
    if out is None:
        return None
    if "ANSWER:" not in out:
        # F33c (v276): the 4B often computes CORRECTLY but prints its own format
        # ("Dockside Terrace: 19320.0") instead of the ANSWER protocol. Executed
        # numeric output is still trustworthy tool output — accept short stdout
        # whose lines are label:number pairs OR bare numbers (F40: plain
        # print(value) is now an acceptable simple format); reject prose.
        lines = [ln.strip() for ln in out.strip().splitlines() if ln.strip()]
        labeled = [ln for ln in lines
                   if re.search(r"[:=]\s*\$?-?[\d][\d.,]*\s*$", ln)
                   or re.fullmatch(r"\$?-?[\d][\d.,]*\s*%?", ln)]
        if lines and len(labeled) >= max(1, len(lines) // 2) and len(lines) <= 25:
            return {"answer": "\n".join(lines), "code": code,
                    "route": "compute_tool"}
        return None
    # F33 (v276 Dana rematch): real spreadsheet asks are MULTI-valued (three venues'
    # totals; deposit+HST+total). The old single-numeric acceptance rejected correct
    # multi-line tool output and silently fell back to prose arithmetic (0/7 twice).
    # Accept every ANSWER line whose value is numeric; reject only if none are.
    answer_lines = [ln.strip() for ln in out.strip().splitlines() if "ANSWER:" in ln]
    numeric = [ln for ln in answer_lines
               if re.search(r"ANSWER:.*?-?[\d][\d.,]*\s*$", ln)]
    if not numeric:
        return None  # only trust the tool for numeric answers; else fall through
    return {"answer": "\n".join(numeric), "code": code, "route": "compute_tool"}
