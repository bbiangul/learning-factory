"""P3 — bounded tool executor (allowlist, approval, sandbox) + episodes (PRD §9, §5)."""
import pytest

from learning_core.db import Database
from learning_core.learning.tools import (ApprovalRequired, ToolError, ToolExecutor,
                                          log_episode)

DIM = 8


def test_disallowed_tool_is_blocked(tmp_path):
    ex = ToolExecutor(tmp_path / "sb")
    with pytest.raises(ToolError):
        ex.execute("rm_rf", {"path": "/"})


def test_readonly_tool_runs_without_approval(tmp_path):
    ex = ToolExecutor(tmp_path / "sb")
    (tmp_path / "sb" / "a.txt").write_text("hello")
    assert ex.execute("read_file", {"path": "a.txt"})["text"] == "hello"


def test_outward_tool_requires_approval(tmp_path):
    ex = ToolExecutor(tmp_path / "sb", approver=None)  # None → deny
    with pytest.raises(ApprovalRequired):
        ex.execute("open_url", {"url": "http://example.com"})


def test_outward_tool_runs_when_approved(tmp_path):
    ex = ToolExecutor(tmp_path / "sb", approver=lambda name, args: True)
    assert ex.execute("open_url", {"url": "http://example.com"})["opened"] == "http://example.com"


def test_write_local_is_gated(tmp_path):
    deny = ToolExecutor(tmp_path / "sb", approver=lambda n, a: False)
    with pytest.raises(ApprovalRequired):
        deny.execute("write_report", {"path": "out.txt", "content": "x"})
    allow = ToolExecutor(tmp_path / "sb", approver=lambda n, a: True)
    assert allow.execute("write_report", {"path": "out.txt", "content": "x"})["bytes"] == 1


def test_sandbox_containment(tmp_path):
    ex = ToolExecutor(tmp_path / "sb", approver=lambda n, a: True)
    with pytest.raises(ToolError):
        ex.execute("read_file", {"path": "../../etc/passwd"})


def test_episode_logging(tmp_path):
    db = Database(tmp_path / "t.db", embed_dim=DIM)
    eid = log_episode(db, task="ask", user_request="q?", result="a",
                      actions=[{"tool": "search_documents"}], success_score=1.0)
    row = db.conn.execute("SELECT task, success_score, actions_json FROM episode WHERE id=?",
                          (eid,)).fetchone()
    assert row["task"] == "ask" and row["success_score"] == 1.0
    assert "search_documents" in row["actions_json"]
    db.close()
