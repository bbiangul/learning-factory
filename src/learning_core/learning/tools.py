"""P3 — bounded, allowlisted tool executor (PRD §9) + episode logging (PRD §5, §6).

The agent never gets raw OS control. Every tool has a risk level; outward/irreversible and
local-write actions require human approval. File tools are sandbox-contained. Browser tools
are stubbed here; the real Playwright / BrowserMCP backends sit behind the same names (PRD §9)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

# escalation order (PRD §9): readonly → write_local → outward
READONLY, WRITE_LOCAL, OUTWARD = "readonly", "write_local", "outward"
NEEDS_APPROVAL = {WRITE_LOCAL, OUTWARD}


class ToolError(Exception):
    """Tool not allowed, or failed."""


class ApprovalRequired(Exception):
    """A gated action was attempted without approval (PRD §9 guardrail)."""


@dataclass
class Tool:
    name: str
    fn: Callable[..., dict]
    risk: str


class ToolExecutor:
    def __init__(self, sandbox_dir: str | Path,
                 approver: Optional[Callable[[str, dict], bool]] = None,
                 search_fn: Optional[Callable[[str], list]] = None):
        self.sandbox = Path(sandbox_dir)
        self.sandbox.mkdir(parents=True, exist_ok=True)
        self.approver = approver           # called for gated tools; None → deny
        self.search_fn = search_fn
        self.tools: dict[str, Tool] = {}
        self._register_defaults()

    def register(self, tool: Tool) -> None:
        self.tools[tool.name] = tool

    # ── sandbox containment ──────────────────────────────────────────────────
    def _resolve(self, rel: str) -> Path:
        p = (self.sandbox / rel).resolve()
        if not str(p).startswith(str(self.sandbox.resolve())):
            raise ToolError(f"path escapes sandbox: {rel}")
        return p

    def _register_defaults(self) -> None:
        def read_file(path: str) -> dict:
            return {"text": self._resolve(path).read_text(errors="ignore")}

        def write_report(path: str, content: str) -> dict:
            p = self._resolve(path)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
            return {"written": str(p.relative_to(self.sandbox)), "bytes": len(content)}

        def write_docx(path: str, content: str) -> dict:
            from .documents import markdown_to_docx
            out = markdown_to_docx(content, self._resolve(path))
            return {"written": str(Path(out).relative_to(self.sandbox)), "format": "docx"}

        def write_xlsx(path: str, content: str) -> dict:
            from .documents import markdown_table_to_xlsx
            out = markdown_table_to_xlsx(content, self._resolve(path))
            return {"written": str(Path(out).relative_to(self.sandbox)), "format": "xlsx"}

        def write_pdf(path: str, content: str) -> dict:
            from .documents import markdown_to_pdf
            out = markdown_to_pdf(content, self._resolve(path))
            return {"written": str(Path(out).relative_to(self.sandbox)), "format": "pdf"}

        def write_table_image(path: str, content: str) -> dict:
            from .documents import table_image_png
            out = table_image_png(content, self._resolve(path))
            return {"written": str(Path(out).relative_to(self.sandbox)), "format": "png"}

        def write_flowchart(path: str, steps: list) -> dict:
            from .documents import flowchart_png
            out = flowchart_png(steps, self._resolve(path))
            return {"written": str(Path(out).relative_to(self.sandbox)), "format": "png"}

        def write_pptx(path: str, content: str) -> dict:
            from .documents import markdown_to_pptx
            out = markdown_to_pptx(content, self._resolve(path))
            return {"written": str(Path(out).relative_to(self.sandbox)), "format": "pptx"}

        def write_process_diagram(path: str, content: str) -> dict:
            from .documents import extract_steps, flowchart_png
            steps = extract_steps(content) or ["Start", "Process", "End"]
            out = flowchart_png(steps, self._resolve(path))
            return {"written": str(Path(out).relative_to(self.sandbox)), "format": "png",
                    "steps": len(steps)}

        def search_documents(query: str) -> dict:
            if self.search_fn is None:
                raise ToolError("search_documents not wired")
            return {"chunks": self.search_fn(query)}

        def web_search(query: str, n: int = 5, since_year: int = 2020) -> dict:
            from .web import academic_search   # real Crossref grounding (PRD §17b)
            return {"sources": academic_search(query, n=n, since_year=since_year)}

        def grounded_search(task: str, n: int = 5) -> dict:
            from .web import gather_grounding   # routed: academic vs general web by task type
            return gather_grounding(task, n=n)

        def market_data(symbols: list) -> dict:
            from .data import market_quote      # real live quotes (no API key)
            return {"quotes": market_quote(symbols)}

        # browser (stub; real Playwright/BrowserMCP behind these names — PRD §9)
        def open_url(url: str) -> dict:
            return {"opened": url, "backend": "stub"}

        def download_file(url: str, dest: str) -> dict:
            p = self._resolve(dest)
            p.write_text(f"[stub-download of {url}]")
            return {"downloaded": str(p.relative_to(self.sandbox))}

        for t in [
            Tool("read_file", read_file, READONLY),
            Tool("search_documents", search_documents, READONLY),
            Tool("web_search", web_search, READONLY),
            Tool("grounded_search", grounded_search, READONLY),
            Tool("market_data", market_data, READONLY),
            Tool("write_report", write_report, WRITE_LOCAL),
            Tool("write_docx", write_docx, WRITE_LOCAL),
            Tool("write_xlsx", write_xlsx, WRITE_LOCAL),
            Tool("write_pdf", write_pdf, WRITE_LOCAL),
            Tool("write_table_image", write_table_image, WRITE_LOCAL),
            Tool("write_flowchart", write_flowchart, WRITE_LOCAL),
            Tool("write_pptx", write_pptx, WRITE_LOCAL),
            Tool("write_process_diagram", write_process_diagram, WRITE_LOCAL),
            Tool("open_url", open_url, OUTWARD),
            Tool("download_file", download_file, OUTWARD),
        ]:
            self.register(t)

    # ── execute one bounded tool call ────────────────────────────────────────
    def execute(self, name: str, args: dict) -> dict:
        tool = self.tools.get(name)
        if tool is None:
            raise ToolError(f"tool not allowlisted: {name}")
        if tool.risk in NEEDS_APPROVAL:
            approved = bool(self.approver and self.approver(name, args))
            if not approved:
                raise ApprovalRequired(f"{name} requires approval ({tool.risk})")
        return tool.fn(**args)


# ── episode logging (PRD §5, §6) ────────────────────────────────────────────
def log_episode(db, *, task: str, user_request: str = "", actions: Optional[list] = None,
                result: str = "", success_score: Optional[float] = None,
                user_feedback: Optional[str] = None) -> int:
    cur = db.conn.execute(
        "INSERT INTO episode(task, user_request, actions_json, result, success_score, "
        "user_feedback) VALUES (?,?,?,?,?,?)",
        (task, user_request, json.dumps(actions or []), result, success_score, user_feedback))
    db.conn.commit()
    return int(cur.lastrowid)
