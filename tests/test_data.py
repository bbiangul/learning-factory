"""Live-data tool — real market quotes + FX (PRD §17b). Network-tolerant skips."""
import pytest

from learning_core.learning.data import (extract_symbols, gather_market_data, market_quote)


def test_extract_symbols_resolves_indexes_and_tickers():
    assert extract_symbols("Analyze S&P 500 P/E multiples") == ["^GSPC"]
    assert extract_symbols("Compare $AAPL and $MSFT valuations") == ["AAPL", "MSFT"]
    assert extract_symbols("Write a one-page absence policy") == []   # non-financial → none


def test_gather_market_data_routes_by_task():
    # non-financial task → no data pulled (no network needed)
    assert gather_market_data("Draft an HR absence policy.")["quotes"] == []


def test_market_quote_returns_real_price():
    try:
        q = market_quote(["^GSPC"])
    except Exception as e:
        pytest.skip(f"market data unavailable: {e}")
    if not q:
        pytest.skip("no quote returned (rate-limited)")
    assert q[0]["symbol"] == "^GSPC" and q[0]["price"] and q[0]["price"] > 0


def test_fx_rate_live():
    from learning_core.learning.data import fx_rate
    try:
        r = fx_rate("USD", "EUR")
    except Exception as e:
        pytest.skip(f"fx unavailable: {e}")
    assert r["base"] == "USD" and "EUR" in r["rates"] and r["rates"]["EUR"] > 0


def test_market_data_tool(tmp_path):
    from learning_core.learning.tools import ToolExecutor
    ex = ToolExecutor(tmp_path / "sb")
    try:
        out = ex.execute("market_data", {"symbols": ["^GSPC"]})
    except Exception as e:
        pytest.skip(f"network unavailable: {e}")
    assert "quotes" in out
