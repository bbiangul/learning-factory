"""Live-data tool (PRD §9, §17b): real market quotes + FX with no API key. This is the last
frontier the GDPval sweep identified — the residual sub-0.4 tasks (financial analyses, P/E
multiples, prices) failed because the deliverable needed *live data* the system fabricated.

Market data via yfinance (Yahoo); FX via the no-key Frankfurter API. Both degrade gracefully."""
from __future__ import annotations

import re

# common index/name → ticker so prose ("S&P 500") resolves to a real symbol
_INDEX = {
    "s&p 500": "^GSPC", "s&p500": "^GSPC", "sp500": "^GSPC", "spx": "^GSPC",
    "nasdaq": "^IXIC", "dow": "^DJI", "dow jones": "^DJI", "russell 2000": "^RUT",
    "vix": "^VIX", "ftse": "^FTSE", "nikkei": "^N225", "gold": "GC=F", "oil": "CL=F",
    "bitcoin": "BTC-USD", "ethereum": "ETH-USD",
}


def extract_symbols(text: str, limit: int = 6) -> list[str]:
    """Resolve index names + explicit tickers ($AAPL / 'ticker AAPL') from prose."""
    syms, seen = [], set()
    low = text.lower()
    for name, sym in _INDEX.items():
        if name in low and sym not in seen:
            seen.add(sym); syms.append(sym)
    for m in re.findall(r"\$([A-Z]{1,5})\b|\bticker[:\s]+([A-Z]{1,5})\b", text):
        s = (m[0] or m[1]).upper()
        if s and s not in seen:
            seen.add(s); syms.append(s)
    return syms[:limit]


def market_quote(symbols) -> list[dict]:
    """Real quotes: last price, currency, market cap, 52-wk range, and P/E when available."""
    import yfinance as yf

    out = []
    for s in symbols:
        try:
            t = yf.Ticker(s)
            fi = t.fast_info
            q = {"symbol": s.upper(),
                 "price": round(float(fi.last_price), 2) if fi.last_price else None,
                 "currency": getattr(fi, "currency", None),
                 "market_cap": getattr(fi, "market_cap", None),
                 "year_high": getattr(fi, "year_high", None),
                 "year_low": getattr(fi, "year_low", None)}
            try:
                info = t.info
                q["name"] = info.get("shortName")
                q["pe"] = info.get("trailingPE")
                q["forward_pe"] = info.get("forwardPE")
            except Exception:
                pass
            out.append(q)
        except Exception:
            continue
    return out


def fx_rate(base: str = "USD", targets="EUR,GBP,JPY") -> dict:
    """Live FX via the no-key Frankfurter API (ECB data) — very reliable."""
    import httpx
    r = httpx.get(f"https://api.frankfurter.dev/v1/latest?base={base}&symbols={targets}",
                  timeout=15, follow_redirects=True)
    r.raise_for_status()
    return r.json()


def format_market(quotes: list[dict]) -> str:
    lines = []
    for q in quotes:
        bits = [f"{q.get('name') or q['symbol']} ({q['symbol']})",
                f"price={q.get('price')} {q.get('currency') or ''}".strip()]
        if q.get("pe"):
            bits.append(f"P/E={round(q['pe'],1)}")
        if q.get("market_cap"):
            bits.append(f"mktcap={q['market_cap']:,}")
        if q.get("year_high") and q.get("year_low"):
            bits.append(f"52wk={round(q['year_low'],2)}-{round(q['year_high'],2)}")
        lines.append("  - " + ", ".join(bits))
    return "LIVE MARKET DATA (use these real numbers, do not estimate):\n" + "\n".join(lines)


def gather_market_data(prompt: str) -> dict:
    """Detect financial-data tasks, resolve symbols, fetch live quotes. Empty if none."""
    if not re.search(r"\b(stock|equit|p/e|pe ratio|market cap|share price|s&p|nasdaq|dow|"
                     r"index|ticker|valuation|multiple)\b", prompt, re.I):
        return {"text": "", "quotes": []}
    syms = extract_symbols(prompt)
    if not syms:
        return {"text": "", "quotes": []}
    try:
        q = market_quote(syms)
    except Exception as e:
        return {"text": "", "quotes": [], "error": str(e)[:120]}
    return {"text": format_market(q) if q else "", "quotes": q}
