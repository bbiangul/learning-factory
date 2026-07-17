"""Teachable tools (F46): teach an API or a folder in plain language; the tool
router executes it at answer time. Security invariants locked here: host pin,
read-only sandboxed file access, secrets refused at teach time, loud failures."""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from fastapi.testclient import TestClient

from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine
from learning_core.learning.toolkit import (execute_file_tool, execute_http_tool,
                                            match_tool, parse_tool_teaching)


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "tools.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    app = create_app(engine)
    yield TestClient(app), engine
    engine.close()


@pytest.fixture
def api_server():
    """A tiny local JSON API: /inventory?sku=X -> {"sku": X, "quantity": 37}."""
    class H(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            body = json.dumps({"sku": self.path.split("sku=")[-1], "quantity": 37}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):  # quiet
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


# ------------------------------------------------------------- teach-time parse
def test_parse_http_tool_with_trigger_clause():
    t = parse_tool_teaching(
        "When I ask about stock, call http://localhost:9000/inventory?sku={sku} "
        "and read the quantity field.")
    assert t and t["kind"] == "http_get"
    assert t["spec"]["host"] == "localhost" and t["spec"]["port"] == 9000
    assert t["spec"]["answer_path"] == "quantity"
    assert "stock" in t["triggers"]
    # tool-mechanics words never become triggers (they would misroute everything)
    assert "call" not in t["triggers"].split() and "read" not in t["triggers"].split()


def test_parse_folder_tool(tmp_path):
    d = tmp_path / "invoices"
    d.mkdir()
    t = parse_tool_teaching(f"My invoices live in {d}")
    assert t and t["kind"] == "file_read"
    assert t["spec"]["allowed_dir"] == os.path.realpath(str(d))
    assert "invoices" in t["triggers"]


def test_parse_refuses_secrets():
    t = parse_tool_teaching(
        "Call http://api.example.com/data?key={k} with api_key: sk_live_ABCDEF123456789")
    assert t and t.get("refused") and "secret" in t["refused"].lower() or "key" in t["refused"].lower()


def test_parse_refuses_missing_folder():
    t = parse_tool_teaching("My reports live in /nonexistent/path/xyz")
    assert t and t.get("refused")


def test_plain_facts_are_not_tools():
    assert parse_tool_teaching("Our return window is 45 days.") is None
    assert parse_tool_teaching("Check if we are open on holidays") is None
    assert parse_tool_teaching("The late fee is 1.5% per month.") is None


# ------------------------------------------------------------------ routing
def test_match_tool_stems_and_ignores_generic_verbs():
    tool = {"triggers": "stock inventory sku quantity", "kind": "http_get", "spec_json": "{}"}
    assert match_tool("how much stock do we have of 'X1'?", [tool]) is tool
    assert match_tool("what's the inventory for A2?", [tool]) is tool
    # generic verb alone must NOT route here
    assert match_tool("check if we are open on holidays", [tool]) is None
    assert match_tool("what is our return window?", [tool]) is None


# ------------------------------------------------------------------ execution
def test_http_host_pin_blocks_other_hosts():
    spec = {"url_template": "http://evil.example.com/x", "host": "localhost", "port": 9000}
    out = execute_http_tool(spec, {})
    assert not out["ok"] and "host" in out["error"]


def test_file_tool_is_sandboxed_against_symlink_escape(tmp_path):
    root = tmp_path / "docs"
    root.mkdir()
    (root / "march_invoice.txt").write_text("total: 100")
    secret = tmp_path / "outside_secret_invoice.txt"
    secret.write_text("SECRET")
    (root / "link_invoice.txt").symlink_to(secret)     # file symlink pointing OUT
    out = execute_file_tool({"allowed_dir": str(root)}, "find the invoice files")
    assert out["ok"]
    assert any("march_invoice" in f for f in out["value"])
    assert not any("link_invoice" in f for f in out["value"])   # escape excluded


def test_file_tool_read(tmp_path):
    root = tmp_path / "docs"
    root.mkdir()
    (root / "march_report.txt").write_text("Revenue was 5000.")
    out = execute_file_tool({"allowed_dir": str(root)}, "read the march report")
    assert out["ok"] and out["action"] == "read" and "5000" in out["value"]


# ------------------------------------------------------------- end-to-end HTTP
def _mk_pack(c):
    return c.post("/packs", json={"name": "tools-pack", "occupation": "retail"}).json()["id"]


def test_teach_api_then_ask_calls_it_live(client, api_server):
    c, _ = client
    pid = _mk_pack(c)
    teach = c.post(f"/packs/{pid}/ask", json={
        "question": f"When I ask about stock, call {api_server}/inventory?sku={{sku}} "
                    f"and read the quantity field.",
        "mode": "teach"}).json()
    assert teach["kind"] == "taught"
    assert any("tool" in lane for lane in teach["filed_under"]), teach["filed_under"]

    ask = c.post(f"/packs/{pid}/ask",
                 json={"question": "how much stock do we have of 'AB12'?", "mode": "auto"}).json()
    assert ask["route"] == "tool", ask
    assert ask["answer"] == "37"                     # the live API's value
    assert ask["tool_name"]


def test_teach_folder_then_ask_finds_files(client, tmp_path):
    c, _ = client
    pid = _mk_pack(c)
    d = tmp_path / "contracts"
    d.mkdir()
    (d / "acme_contract_2026.txt").write_text("x")
    teach = c.post(f"/packs/{pid}/ask",
                   json={"question": f"My contracts live in {d}", "mode": "teach"}).json()
    assert teach["kind"] == "taught"
    ask = c.post(f"/packs/{pid}/ask",
                 json={"question": "find the acme contract", "mode": "auto"}).json()
    assert ask["route"] == "tool" and "acme_contract_2026.txt" in ask["answer"]


def test_tool_failure_is_loud_not_silent(client):
    c, _ = client
    pid = _mk_pack(c)
    # teach an API on a port nothing listens on
    c.post(f"/packs/{pid}/ask", json={
        "question": "When I ask about weather, call http://127.0.0.1:59999/wx and "
                    "read the temp field.", "mode": "teach"})
    ask = c.post(f"/packs/{pid}/ask",
                 json={"question": "what's the weather right now?", "mode": "auto"}).json()
    assert ask["route"] == "tool_failed"
    assert "failed" in ask["answer"]                 # says so, never fakes a number


def test_secret_teaching_stores_nothing(client):
    c, engine = client
    pid = _mk_pack(c)
    teach = c.post(f"/packs/{pid}/ask", json={
        "question": "Call http://api.example.com/v1/data with api_key: sk_live_VERYSECRET12345",
        "mode": "teach"}).json()
    assert any("secret" in f.lower() or "not stored" in f.lower()
               for f in teach["filed_under"]), teach
    n = engine.db.conn.execute("SELECT COUNT(*) c FROM learned_tool").fetchone()["c"]
    assert n == 0
