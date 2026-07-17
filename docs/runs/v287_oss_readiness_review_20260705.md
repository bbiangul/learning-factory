# v287 — Final open-source readiness review

Date: 2026-07-05
Scope: last gate before publishing. Two parts:
- **PART A** — re-review the v286 fixes (C1/H1/M1/M2) landed correctly + no
  regressions + broader OSS-hygiene scan + full test suite.
- **PART B** — first-run quickstart / bootstrap validation on this box
  (macOS arm64 / MPS, 48GB) + README/INSTALL newcomer read-through.

Prior review: `docs/runs/v286_code_review_20260705.md`.

---

## PART A — code re-review

### C1 (CRITICAL, was RCE) — VERIFIED FIXED, RCE hole genuinely closed
The compute lane no longer runs raw model codegen with app privileges. Two
layers now stand in front of every execution, and **both engine sites route
through them**:
- `engine.chat_as` → `compute_via_code(..., run_sandboxed_compute)` (`engine.py:223-230`)
- `engine.answer_production` → same (`engine.py:463-472`)

`compute_via_code` calls `is_safe_compute_code` before `run_python`
(`production.py:430`), and `run_sandboxed_compute` calls it **again** before exec
(`production.py:319`) — double-gated.

**AST allowlist (`is_safe_compute_code`, `production.py:262-302`)** — confirmed tight:
- imports restricted to `{math, json, decimal, statistics}`; `Import` and
  `ImportFrom` both checked; relative `from . import x` → module `""` → rejected.
- ANY dunder attribute access (`node.attr` starts+ends `__`) → reject. This is
  the key defense: `().__class__`, `__globals__`, `__subclasses__`,
  `__builtins__`, `__import__` are all unreachable.
- name denylist blocks `os/sys/subprocess/socket/shutil/pathlib/requests/urllib/
  importlib/ctypes/builtins` AND `open/exec/eval/compile/__import__/getattr/
  setattr/globals/locals/delattr/vars/input`.
- `with`/`async with` (any file I/O context) → reject.

**Hardened subprocess (`run_sandboxed_compute`, `production.py:305-353`)** — confirmed:
- throwaway `mkdtemp` CWD, always `shutil.rmtree` in `finally` (this is also M1);
- minimal env `{"PATH": "/usr/bin:/bin"}` — no inherited secrets/tokens;
- `python -I` isolated mode (ignores env, user site, `$PYTHON*`);
- wall-clock `timeout`;
- POSIX `RLIMIT_CPU / RLIMIT_AS(512MB) / RLIMIT_FSIZE(1MB)` via `preexec_fn`,
  guarded for platforms without `resource` (present on macOS → limits apply here).

**Break-it-on-paper — attempted bypasses and outcomes:**
| Attack | Result |
|---|---|
| `import os` / `from subprocess import ...` | blocked (import allowlist) |
| `().__class__.__bases__[0].__subclasses__()` globals walk | blocked (dunder attr) |
| `open/eval/exec/compile/getattr/__import__` by name | blocked (name denylist) |
| f-string `f"{x.__class__}"` | blocked — AST exposes `x.__class__` as an `Attribute` node |
| `json`/`decimal`/`statistics`/`math` reaching a dangerous primitive | none without dunder access |
| resource exhaustion / fork bomb | bounded by RLIMIT_CPU/AS + timeout |

**Residual risks (ranked, all NON-RCE, blast radius bounded by the subprocess layer):**
- **R1 (LOW-MED) — `str.format` attribute traversal.** `"{0.__class__.__init__.__globals__}".format(x)`
  hides the dunders inside a *string constant*, so the AST dunder check does not
  see them. BUT `.format` can only *read/getattr/index*, never *call* — so this
  is at most info-disclosure, not code execution. And there is little to disclose:
  env is stripped to PATH and the CWD is a throwaway. Recommend (optional) also
  rejecting string literals containing `__` for completeness.
- **R2 (LOW) — `breakpoint()` not in the name denylist.** It invokes `pdb`;
  driving it requires interactive stdin, which a served subprocess does not get,
  and CPU/timeout bound it. One-line hardening: add `breakpoint` (and optionally
  `help`, `exit`, `quit`) to `_COMPUTE_NAME_DENYLIST`.

Verdict: **the RCE is closed.** R1/R2 are defense-in-depth gaps, not exploitable
RCE — even a successful AST bypass lands inside `-I` + stripped-env + throwaway-CWD
+ rlimits + timeout. Ship-acceptable; R2 is a cheap follow-up.

### H1 (HIGH) — VERIFIED FIXED
`engine.chat` now holds `llm.exclusive` + `self.gate` across
`_whole_system_answer` (`engine.py:135-137`), matching `chat_as`/`ask`. Separately,
the one read-path write (retrieval-heat counter) is now **best-effort**: the
`UPDATE` and the `commit` are each wrapped in `try/except sqlite3.Error: pass`
(`database.py:235-254`), so a failed heat bump can never corrupt the transaction
or crash retrieval — worst case it under-counts and delays a training trigger.
Both belt and suspenders present.

### M1 (MEDIUM) — VERIFIED FIXED
Temp cleanup lives in `run_sandboxed_compute`'s `finally:
shutil.rmtree(workdir, ignore_errors=True)` (`production.py:352-353`). The old
`NamedTemporaryFile(delete=False)` / uncleaned `mkdtemp` in `engine.py` are gone
(grep of `engine.py` shows no `subprocess`/`mkdtemp`/`NamedTemporaryFile`).

### M2 (MEDIUM) — VERIFIED FIXED
`should_internalize` (`controller.py:146-181`) no longer contains the dead
`or True`. Decision is now `hot >= min_hits and stable and feasible`, where
`feasible = source_chunks > 0` — a real gate (no source chunks ⇒ the generated
curriculum is empty ⇒ training provably does nothing). Note: `min_examples`
is now informational only at this layer; the doc-comment correctly explains the
true volume floor is enforced downstream in the actual build (`len(facts) >= 10`,
`min_train_examples`). Acceptable and documented.

### Broader OSS-hygiene scan
- **Secrets:** none hardcoded in `src/`, `scripts/setup.py`, or `config.example.yaml`
  (grep for `sk-…`, `api_key=…`, `password=…`, `token=…` clean; OpenRouter key
  read from env only).
- **Absolute local paths:** none (`/Users`, `/home`) anywhere in `src/`.
- **Debug prints in library code:** none. (The single `print(` grep hit is a
  literal inside a prompt string in `production.py:394`, not a debug statement.)
- **Bare `except:`:** none in `src/learning_core/`.
- **.gitignore:** covers `.venv/`, `*.db`/`*.db-wal`/`*.db-shm`, `adapters/`,
  `__pycache__/`, `data/`, `configs/local.yaml`, `*.egg-info/`, `.DS_Store`. Good.
- **LICENSE:** present, MIT.
- **Repo-hygiene FINDING (P2, not fixed — reported):** two scratch artifacts are
  **tracked** at the repo root — `final_calc.py` and `solution.py` (a model
  reasoning to itself about an invented `drosk(n)`), committed back at v259. They
  are not product code and read as junk in the repo root a newcomer opens first.
  Recommend `git rm final_calc.py solution.py` before publishing. (An empty
  `tmp/pdfs/` dir also sits at root, untracked/harmless.)

### Test suite
`.venv/bin/python -m pytest tests/ -q` → **684 passed, 1 warning** (a benign
Starlette/httpx deprecation warning). No regressions.

---

## PART B — quickstart / bootstrap first-run

All commands run on this box (macOS arm64 / MPS / 48GB / Python 3.12).

- `python scripts/setup.py --help` — clean, friendly usage + examples. Good.
- `python scripts/setup.py --list` — detects hardware correctly (macOS/arm64,
  MPS, 48GB, torch present) and lists **only fitting** models
  (`gemma-4-E4B-it` ★, `Qwen2.5-3B`, `Phi-3.5-mini`); the CUDA-only 12B is
  **correctly hidden** on this MPS box. Recommendation (★) is correct.
- `python scripts/setup.py --runtime stub --no-download --yes --config-out /tmp/qs_test.yaml`
  — detects, picks `gemma-4-E4B-it` bf16/mps/stub, writes the config, runs a
  friendly smoke test (`Stub generate OK: "I don't know — I haven't studied this
  yet."`). Config did NOT download anything. Written config loads:
  `load_settings('/tmp/qs_test.yaml').model` → `name='google/gemma-4-E4B-it'
  device='mps' quantization='bf16' runtime='stub'`. Correct.

**BUG FOUND + FIXED (trivial, committed):** with `--config-out` pointing
*outside* the repo (e.g. `/tmp/qs_test.yaml`), the final "Done — how to run"
step crashed with a raw `ValueError` traceback from
`out.relative_to(REPO_ROOT)` — *after* the config was already written and the
smoke test passed, so the ugliest possible ending to an otherwise-successful run.
The golden path (default `configs/local.yaml`, inside the repo) was unaffected,
which is why it survived to here. Fixed by guarding `relative_to` with
`try/except ValueError` and falling back to the absolute path
(`scripts/setup.py:394-399`); re-ran and the traceback is gone.

**README + INSTALL.md newcomer read-through:**
- The 3 quickstart commands are correct and runnable. `python scripts/setup.py`
  offers to create `.venv` (with consent) and installs into it, so command 3's
  `.venv/bin/uvicorn` resolves for a fresh clone. Coherent.
- Supported-hardware table matches reality: MPS = bf16 only, **no 4-bit**
  (bitsandbytes CUDA-only); 12B flagged **CUDA-only**. Matches the registry and
  the `--list` behavior observed above.
- All README/INSTALL links resolve (PAPER.md, PAPER_SUBMISSION.md, PRD.md,
  REPRODUCE.md, gpu_run.md, INSTALL.md, CONTRIBUTING.md, LICENSE, logo.svg,
  config.example.yaml). No placeholder/broken links.
- `git checkout paper-v2.1-freeze` pointer is correct — the tag exists.
- LICENSE present (MIT).

---

## VERDICT

**PART A: PASS.** All four v286 fixes (C1/H1/M1/M2) landed correctly. The RCE is
genuinely closed; residual sandbox risks are non-RCE, bounded, and cheap to
harden. 684/684 tests pass. Hygiene clean apart from two tracked scratch files.

**PART B: PASS (after 1 trivial fix).** Bootstrap detects hardware, hides
too-big models, writes a valid loadable config, and never downloads under
`--no-download`. One first-run traceback (external `--config-out`) found and
fixed. Docs are accurate, links resolve, LICENSE + freeze tag present.

### Overall: **GO** (with 2 optional pre-publish nits)

Prioritized fix list:
1. **P2 (optional, recommended before publish):** `git rm final_calc.py
   solution.py` — remove tracked scratch artifacts from the repo root.
2. **P3 (optional hardening):** add `breakpoint` (and `help`/`exit`/`quit`) to
   `_COMPUTE_NAME_DENYLIST`, and optionally reject string literals containing
   `__`, to close residuals R1/R2. Not exploitable as RCE today.

Fixed in this pass: the `--config-out` traceback (`scripts/setup.py`).
