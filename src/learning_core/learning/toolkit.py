"""Teachable tools (F46): the user teaches ACTIONS, not just facts.

In plain language — "To check stock, call http://localhost:9000/inventory?sku={sku}
and read the quantity field" or "My invoices live in ~/Documents/invoices" — the
learn router files a `learned_tool`; a separately verified formula compiler can
also install a bounded JSON expression. At answer time the tool router matches a
question to a tool, fills its parameters, EXECUTES it, and answers with the live
result under an explicit route label (F35: never an unlabeled number).

Safety model (non-negotiable):
- HTTP tools call ONLY the host taught (pinned at teach time, re-checked at call
  time), GET only, no off-host redirects, 6 s timeout, 64 KB response cap.
- File tools are READ-ONLY inside the taught directory; every resolved path must
  stay under the directory's realpath (symlink escapes rejected).
- Secrets are refused at teach time: chat text containing an apparent API key /
  token never becomes a stored tool (keys belong in server config, not chat).
- Failures are LOUD (tool_failed with the reason) — never a silent wrong answer.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

_HTTP_TIMEOUT_S = 6
_HTTP_MAX_BYTES = 65536
_FILE_MAX_BYTES = 20000
_FILE_MAX_LIST = 50

# teach-time detection ---------------------------------------------------------

_URL = re.compile(r"https?://[^\s\"'<>]+", re.I)
_CALL_VERB = re.compile(r"\b(call|get|fetch|query|request|hit|use)\b.{0,40}\b(api|endpoint|url|service)\b"
                        r"|\b(api|endpoint)\b.{0,40}\b(call|get|fetch|query)\b"
                        r"|\bcall\b|\bGET\b", re.I)
# an apparent credential in the teaching text — refuse, never store
_SECRET = re.compile(r"\b(api[_ -]?key|token|secret|password|bearer|authorization)\b"
                     r"[^\n]{0,20}[:=]\s*\S{8,}", re.I)
# "...read the quantity field" / "field 'total'" / "the `count` value"
_ANSWER_PATH = re.compile(r"(?:read|use|take|return)s?\s+(?:the\s+)?[\"'`]?([A-Za-z_][\w.]*)[\"'`]?\s+"
                          r"(?:field|value|key|property)"
                          r"|(?:field|key|property)\s+[\"'`]([A-Za-z_][\w.]*)[\"'`]", re.I)
# "when I ask about stock/inventory ..." → trigger words
_TRIGGER_CLAUSE = re.compile(r"when\s+(?:i|we|someone|a user)\s+asks?\s+(?:me\s+)?(?:about|for)?\s*([^,.\n]{3,80})", re.I)
# folder grants: LANGUAGE-FREE (v297 audit: the old English verb list meant
# "as minhas faturas estão em /tmp" was not teachable). The signal is the PATH
# TOKEN itself: any absolute/home path in a teaching turn that resolves to a
# real directory is a folder grant — teaching is already an explicit user
# action (the Learn-it click), and the tool is read-only and sandboxed.
_PATH_TOKEN = re.compile(r"(?<![\w./])(~?/[^\s\"',;?!]+|[A-Za-z]:\\[^\s\"',;?!]+)")
_STOP = {"the", "a", "an", "my", "our", "your", "for", "of", "to", "and", "or", "in",
         "on", "is", "are", "it", "this", "that", "when", "i", "we", "me", "about",
         # tool-mechanics words — NEVER triggers: "check"/"call"/"read" in a taught
         # sentence would otherwise route every "check if..." question to the tool
         "call", "calls", "get", "read", "reads", "use", "uses", "fetch", "query",
         "api", "endpoint", "url", "http", "https", "localhost", "field", "value",
         "key", "check", "ask", "asks", "live", "lives", "stored", "kept", "folder",
         "file", "files", "how", "what", "much", "many"}
_FORMULA_NAME_GENERIC = {"index", "formula", "calculation", "calculator", "result",
                         "total", "amount", "value", "tool"}


def _keywords(text: str, limit: int = 8) -> list[str]:
    words = [w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]{3,}", text)]
    seen, out = set(), []
    for w in words:
        if w not in _STOP and w not in seen:
            seen.add(w)
            out.append(w)
        if len(out) >= limit:
            break
    return out


def parse_tool_teaching(text: str) -> dict | None:
    """Detect and extract a tool spec from a plain-language teaching turn.

    Returns None (not a tool), {"refused": <reason>} (a tool WITH a secret —
    never stored), or {"kind", "name", "spec", "triggers"} ready to persist."""
    t = (text or "").strip()
    if not t:
        return None

    url_m = _URL.search(t)
    if url_m and _CALL_VERB.search(t):
        if _SECRET.search(t):
            return {"refused": "The instructions include what looks like an API key or "
                               "secret. I did not store anything — put credentials in the "
                               "server configuration, never in chat, then teach me the "
                               "call again without the key."}
        raw_url = url_m.group(0).rstrip(".,;:)")
        parsed = urllib.parse.urlparse(raw_url)
        if not parsed.hostname:
            return None
        ans = _ANSWER_PATH.search(t)
        answer_path = (ans.group(1) or ans.group(2)) if ans else ""
        trig_m = _TRIGGER_CLAUSE.search(t)
        triggers = _keywords(trig_m.group(1)) if trig_m else []
        # fall back to words from the sentence around the url (minus the url itself)
        if not triggers:
            triggers = _keywords(t.replace(raw_url, " "))
        name = f"{parsed.hostname} API" if not parsed.path.strip("/") else \
            f"{parsed.path.strip('/').split('/')[-1].split('?')[0]} API"
        return {"kind": "http_get", "name": name,
                "spec": {"url_template": raw_url,
                         "host": parsed.hostname, "port": parsed.port,
                         "answer_path": answer_path},
                "triggers": " ".join(triggers)}

    for m in _PATH_TOKEN.finditer(t):
        raw_dir = m.group(1).rstrip(".,;:")
        expanded = os.path.expanduser(raw_dir)
        if not os.path.isdir(expanded):
            continue                     # not a real directory — not a folder grant
        triggers = _keywords(t.replace(raw_dir, " "))
        name = os.path.basename(expanded.rstrip("/")) or "files"
        return {"kind": "file_read", "name": f"{name} folder",
                "spec": {"allowed_dir": os.path.realpath(expanded)},
                "triggers": " ".join(triggers)}
    # a path-looking token that is NOT a real directory → tell the user, don't drop it
    m = _PATH_TOKEN.search(t)
    if m and not _URL.search(t):
        return {"refused": f"I could not find the folder {m.group(1)} on this machine, so "
                           f"I did not store the tool. Check the path and teach me again."}
    return None


# answer-time routing ----------------------------------------------------------

def _overlap(a: str, b: str) -> bool:
    """Loose stem match: 'invoice' hits 'invoices', 'estoque' hits 'estoques'."""
    if len(a) < 4 or len(b) < 4:
        return a == b
    return a.startswith(b) or b.startswith(a)


def match_tool(question: str, tools: list[dict]) -> dict | None:
    """Pick the taught tool whose triggers best overlap the question (≥1 hit)."""
    q_words = _keywords(question, limit=24)
    best, best_score = None, 0
    for tool in tools:
        trig = (tool.get("triggers") or "").split()
        score = sum(1 for q in q_words if any(_overlap(q, t) for t in trig))
        if tool.get("kind") == "formula_expr":
            name_words = [word for word in _keywords(tool.get("name") or "", limit=16)
                          if word not in _FORMULA_NAME_GENERIC]
            # A field trigger such as "temperature" must not make a Calyx tool
            # execute an undefined Sable Index. Require the learned tool's
            # distinctive name, or (for a generic name) two independent triggers.
            name_hit = any(any(_overlap(q, name) for name in name_words) for q in q_words)
            if (name_words and not name_hit) or (not name_words and score < 2):
                continue
        if score > best_score:
            best, best_score = tool, score
    return best if best_score >= 1 else None


def _extract_params(question: str, placeholders: list[str], generate_fn=None) -> dict | None:
    """Fill {placeholders} from the question: quoted token → tail-of-preposition
    token → LLM (validated). Returns None if any placeholder stays unfilled."""
    params: dict[str, str] = {}
    for ph in placeholders:
        val = None
        quoted = re.findall(r"[\"'`]([^\"'`]{1,40})[\"'`]", question)
        if quoted:
            val = quoted[0]
        if not val:
            m = re.search(rf"\b(?:of|for|do|da|de)\s+([A-Za-z0-9_.-]{{1,40}})\s*\??$", question.strip())
            if m:
                val = m.group(1)
        if not val and generate_fn is not None:
            try:
                out = (generate_fn(
                    f"Extract the value of the parameter '{ph}' from the question. "
                    f"Answer with ONLY the value, nothing else.\n"
                    f"QUESTION: {question}\nVALUE:") or "").strip().splitlines()[0].strip()
            except Exception:  # noqa: BLE001
                out = ""
            if out and len(out) <= 60 and len(out.split()) <= 4:
                val = out
        if not val:
            return None
        params[ph] = val
    return params


def execute_http_tool(spec: dict, params: dict) -> dict:
    """GET the templated URL with the taught-host pin re-checked after filling."""
    url = spec["url_template"]
    for k, v in params.items():
        url = url.replace("{%s}" % k, urllib.parse.quote(str(v), safe=""))
    parsed = urllib.parse.urlparse(url)
    if parsed.hostname != spec.get("host") or parsed.port != spec.get("port"):
        return {"ok": False, "error": "call blocked: URL host differs from the taught host"}

    class _NoOffHostRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: N803
            if urllib.parse.urlparse(newurl).hostname != spec.get("host"):
                raise urllib.error.HTTPError(newurl, code, "off-host redirect blocked", headers, fp)
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    opener = urllib.request.build_opener(_NoOffHostRedirect)
    try:
        with opener.open(url, timeout=_HTTP_TIMEOUT_S) as r:
            body = r.read(_HTTP_MAX_BYTES).decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001 — loud, structured failure
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}", "url": url}

    value = body.strip()
    try:
        data = json.loads(body)
        path = (spec.get("answer_path") or "").strip()
        if path:
            cur = data
            for part in path.split("."):
                cur = cur[int(part)] if isinstance(cur, list) else cur[part]
            value = cur
        else:
            value = data
    except Exception:  # noqa: BLE001 — non-JSON or missing path: return raw text
        pass
    return {"ok": True, "value": value, "url": url}


def execute_file_tool(spec: dict, question: str) -> dict:
    """READ-ONLY: find files matching the question's words, or read one named file.
    Every path is realpath-checked against the taught directory (no escapes)."""
    root = os.path.realpath(spec["allowed_dir"])
    if not os.path.isdir(root):
        return {"ok": False, "error": f"folder no longer exists: {root}"}
    q_words = [w for w in _keywords(question, limit=12)]

    # F54 (v297 Frank): score files by how many query words hit — "read the pine
    # road lease" must pick lease_8_pine over lease_12_oak, not list both.
    scored: list[tuple[int, str]] = []
    for dirpath, _dirs, files in os.walk(root):
        if os.path.realpath(dirpath) != root and not os.path.realpath(dirpath).startswith(root + os.sep):
            continue                                   # symlinked escape — skip
        for fn in files:
            if fn.startswith("."):
                continue
            low = fn.lower()
            score = sum(1 for w in q_words if w in low)
            if score >= 1:
                full = os.path.realpath(os.path.join(dirpath, fn))
                if full.startswith(root + os.sep):
                    scored.append((score, full))
            if len(scored) >= _FILE_MAX_LIST:
                break
        if len(scored) >= _FILE_MAX_LIST:
            break
    top = max((s for s, _ in scored), default=0)
    matches = [p for s, p in scored if s == top]

    read_verb = re.search(r"\b(read|open|show|contents?|what does|what's in|whats in|"
                          r"ler|abrir|mostrar|conteúdo|lees?|zeige?|lire)\b", question, re.I)
    if read_verb and len(matches) == 1:
        try:
            with open(matches[0], "rb") as f:
                raw = f.read(_FILE_MAX_BYTES)
            text = raw.decode("utf-8", "replace")
            return {"ok": True, "action": "read", "file": os.path.relpath(matches[0], root),
                    "value": text}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": f"could not read file: {exc}"}
    if matches:
        rels = [os.path.relpath(m, root) for m in matches]
        return {"ok": True, "action": "find", "value": rels}
    return {"ok": False, "error": "no files in the taught folder match that"}


def run_tool(tool: dict, question: str, generate_fn=None) -> dict:
    """Execute a matched learned_tool row against a question. Loud on failure."""
    spec = json.loads(tool["spec_json"]) if isinstance(tool.get("spec_json"), str) else tool["spec"]
    if tool["kind"] == "http_get":
        placeholders = re.findall(r"\{(\w+)\}", spec["url_template"])
        params = _extract_params(question, placeholders, generate_fn) if placeholders else {}
        if params is None:
            return {"ok": False, "error": f"could not work out the "
                                          f"{'/'.join(placeholders)} value from the question"}
        return execute_http_tool(spec, params)
    if tool["kind"] == "file_read":
        return execute_file_tool(spec, question)
    if tool["kind"] == "formula_expr":
        from .formula_skill import execute_formula_spec
        result = execute_formula_spec(spec, question, generate_fn)
        if not result.get("ok"):
            return result
        raw = result["value"]
        if isinstance(raw, bool):
            value = "true" if raw else "false"
        elif isinstance(raw, (int, float)):
            value = int(raw) if float(raw).is_integer() else raw
        else:
            value = str(raw)
        unit = f" {result['unit']}" if result.get("unit") else ""
        result["raw_value"] = raw
        result["value"] = f"ANSWER: {result['output_label']} = {value}{unit}"
        return result
    return {"ok": False, "error": f"unknown tool kind {tool['kind']!r}"}
