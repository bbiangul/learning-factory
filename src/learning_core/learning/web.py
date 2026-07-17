"""Grounded web retrieval (PRD §9, §17b): real academic search so research deliverables cite
REAL papers instead of hallucinating. Uses the free, no-key Crossref API. This is the fix the
GDPval eval identified for the fabricated-citation failures.

Returns structured, verifiable sources (title, authors, year, DOI/URL, abstract) the model
summarizes — turning 'invent plausible citations' into 'ground in real ones'."""
from __future__ import annotations

import re

CROSSREF = "https://api.crossref.org/works"
_UA = "learning-core/0.1 (https://github.com/local; mailto:research@example.com)"


def _clean(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def academic_search(query: str, n: int = 5, since_year: int = 2020,
                    open_access_only: bool = False) -> list[dict]:
    """Real academic search via Crossref. Returns up to n verifiable post-`since_year` papers."""
    import httpx

    filters = [f"from-pub-date:{since_year}-01-01", "type:journal-article"]
    params = {"query": query, "filter": ",".join(filters), "rows": n * 2,
              "select": "title,author,published,DOI,URL,abstract,container-title"}
    r = httpx.get(CROSSREF, params=params, headers={"User-Agent": _UA}, timeout=30)
    r.raise_for_status()
    out = []
    for w in r.json()["message"]["items"]:
        if not w.get("title"):
            continue
        authors = [f"{a.get('family','')}, {a.get('given','')[:1]}." for a in w.get("author", [])
                   if a.get("family")]
        year = (w.get("published", {}).get("date-parts", [[None]])[0] or [None])[0]
        out.append({
            "title": w["title"][0],
            "authors": authors[:4],
            "year": year,
            "venue": (w.get("container-title") or [""])[0],
            "doi": w.get("DOI"),
            "url": w.get("URL"),
            "abstract": _clean(w.get("abstract", ""))[:600],
        })
        if len(out) >= n:
            break
    return out


def format_sources(sources: list[dict]) -> str:
    """Render real sources as grounding context the model must summarize (and cite)."""
    lines = []
    for i, s in enumerate(sources, 1):
        au = ", ".join(s["authors"]) or "n/a"
        lines.append(f"[{i}] Title: {s['title']}\n    Authors: {au}\n    Year: {s['year']}"
                     f"\n    Venue: {s['venue']}\n    DOI: {s['doi']}"
                     + (f"\n    Abstract: {s['abstract']}" if s["abstract"] else ""))
    return "\n".join(lines)


# ── general web search (DuckDuckGo, no key) ─────────────────────────────────
def web_search(query: str, n: int = 5) -> list[dict]:
    """Real general web search — for product/business/local facts (prices, retailers, hours)."""
    from ddgs import DDGS
    # DDG intermittently throws "No results found" on long queries; retry once with the first
    # ~8 keywords before giving up, so a transient miss doesn't silently starve grounding.
    attempts = [query]
    short = " ".join(query.split()[:8])
    if short != query:
        attempts.append(short)
    for attempt in attempts:
        try:
            out = [{"title": r.get("title", ""), "url": r.get("href", ""),
                    "snippet": r.get("body", "")[:400]}
                   for r in DDGS().text(attempt, max_results=n)]
            if out:
                return out
        except Exception:
            continue
    return []


def format_web(sources: list[dict]) -> str:
    return "\n".join(f"[{i}] {s['title']}\n    URL: {s['url']}\n    {s['snippet']}"
                     for i, s in enumerate(sources, 1))


# ── routing: pick the retrieval source by task type ─────────────────────────
_ACADEMIC = ("academic article", "peer-reviewed", "scan of research", "literature review",
             "research articles", "studies on", "journal article", "scholarly")
_COMMERCE = ("product", "price", "retailer", "shopping list", "bill of materials", "bom",
             "purchase", "buy ", "brand and model", "cost breakdown", "web link", "online retailer",
             "budget", "vendor", "supplier")
_LOCAL = ("restaurant", "hotel", "venue", "business hours", "directions", "near ", "local ",
          "neighborhood", "address")
# knowledge-bound queries the model should GROUND in real external authority (vs internal procedure):
# regulation/law/standards/certification. DDG serves these well — under-grounding here starves the
# knowledge-gap lever (the router used to default such queries to None → no grounding at all).
_REGULATORY = ("regulation", "regulatory", "statute", "c.f.r", "cfr", "u.s.c", "usc ",
               "federal register", "uniform guidance", "code of federal", "governing authority",
               "legal requirement", "law requires", "standard of practice", "standards of practice",
               "industry standard", "best practice", "certification", "accreditation",
               "guideline", "guidelines", "ordinance", "statutory", "regulatory requirement")


def route_query(prompt: str) -> tuple:
    """Classify a task → (kind, query). kind ∈ {'academic','web',None}. None = no external
    grounding needed (internal policy/procedure docs)."""
    p = prompt.lower()
    # strip role preamble for a cleaner query
    core = re.sub(r"^.*?(you are|you've been|you have been)[^.]*\.\s*", "", prompt, flags=re.I | re.S)
    query = " ".join(core.split())[:180] or prompt[:180]
    if any(k in p for k in _ACADEMIC) or ("research" in p and "summary" in p):
        return "academic", query
    if any(k in p for k in _COMMERCE) or any(k in p for k in _LOCAL):
        return "web", query
    if any(k in p for k in _REGULATORY):   # legal/regulatory/standards → ground in real authority
        return "web", query
    # academic fallback ONLY on clearly-scholarly intent. NOT bare "sources"/"article"/"study" —
    # those false-trigger on "water sources", "news article", "case study", "data sources" (the
    # green-hydrogen well task mis-routed to Crossref via "water sources"; see docs/backlog.md #10).
    if "literature" in p or "peer-review" in p or "peer review" in p or "academic" in p:
        return "academic", query
    return None, query


def _similar(a: str, b: str) -> bool:
    """STRICT title match (Jaccard) — a fabricated-but-plausible title shares topic words with
    real papers, so loose matching false-positives. Require near-identical title word sets."""
    wa = {w for w in re.findall(r"[a-z]{4,}", a.lower())}
    wb = {w for w in re.findall(r"[a-z]{4,}", b.lower())}
    if len(wa) < 3 or not wb:
        return False
    # 0.5 chosen by measured P/R sweep (docs/verifier_eval.md): 0.5 keeps precision 1.0 (no
    # fabricated title certified) while recovering recall the old 0.6 lost (0.40 → 0.60).
    return len(wa & wb) / len(wa | wb) >= 0.5


def verify_citations(deliverable: str, max_check: int = 6) -> dict:
    """Fact-check cited article titles against Crossref — closes the LLM-judge's blind spot
    (it can't tell a fabricated citation from a real one). Returns the fraction that are real.

    On a grounded deliverable this is ~1.0; on a fabricated one it collapses → so verification
    criteria ('reviews five REAL/peer-reviewed/publicly-available articles') can be scored."""
    titles = re.findall(r'Title:\s*"?([^"\n|]{15,140})', deliverable)
    if not titles:
        titles = [t for t in re.findall(r'[""]([^""]{20,140})[""]', deliverable)]
    titles = [t.strip() for t in titles][:max_check]
    if not titles:
        return {"checked": 0, "fraction_real": None, "results": []}
    results = []
    for t in titles:
        try:
            hits = academic_search(t[:90], n=3, since_year=1990)
        except Exception:
            hits = []
        found = any(_similar(t, h["title"]) for h in hits)
        results.append({"title": t[:70], "verified": found})
    real = sum(r["verified"] for r in results)
    return {"checked": len(results), "fraction_real": round(real / len(results), 2),
            "results": results}


def verify_claims(deliverable: str, generate_fn, max_check: int = 5) -> dict:
    """Claim-level fact-check (docs/review.md #13): for each cited source, retrieve its abstract and
    ask the judge whether the abstract SUPPORTS the claim the deliverable makes about it — not just
    whether the citation exists. Closes the gap 'citation real ≠ claim supported'.

    `generate_fn(prompt)->str` is an entailment judge (e.g. the OpenRouter 12B). Returns the fraction
    of cited claims whose source abstract supports them."""
    # extract (claim-context, cited-title) pairs: the ~220 chars before each Title: marker is the claim
    results = []
    for m in re.finditer(r'Title:\s*"?([^"\n|]{15,140})', deliverable):
        title = m.group(1).strip()
        context = deliverable[max(0, m.start() - 220):m.start()].strip()[-220:]
        try:
            hits = academic_search(title[:90], n=3, since_year=1990)
        except Exception:
            hits = []
        match = next((h for h in hits if _similar(title, h["title"])), None)
        abstract = (match or {}).get("abstract", "") if match else ""
        if not abstract:
            results.append({"title": title[:60], "supported": None, "reason": "no real source/abstract"})
        else:
            prompt = ("A professional deliverable cites a source to support a claim. Decide whether the "
                      "SOURCE ABSTRACT actually supports the CLAIM. Answer one word: YES or NO.\n\n"
                      f"CLAIM (deliverable context):\n{context}\n\nCITED SOURCE: {title}\n"
                      f"SOURCE ABSTRACT:\n{abstract}\n\nDoes the abstract support the claim? (YES/NO):")
            out = (generate_fn(prompt) or "").strip().upper()
            supported = bool(re.search(r"\bYES\b", out)) and not re.search(r"\bNO\b", out[:6])
            results.append({"title": title[:60], "supported": supported})
        if len(results) >= max_check:
            break
    checked = [r for r in results if r["supported"] is not None]
    frac = round(sum(r["supported"] for r in checked) / len(checked), 2) if checked else None
    return {"checked": len(checked), "fraction_supported": frac, "results": results}


# known consumer/pro brands whose model numbers are checkable on the web (extend freely)
_BRANDS = ("shure", "sennheiser", "akg", "audio-technica", "audio technica", "behringer", "soundcraft",
           "yamaha", "allen & heath", "allen and heath", "midas", "presonus", "mackie", "rode", "rØde",
           "galaxy audio", "xvive", "ld systems", "qsc", "bose", "jbl", "electro-voice", "dell", "hp",
           "lenovo", "logitech", "cisco", "ubiquiti", "netgear", "fortinet", "epson", "canon", "brother")


def _product_candidates(text: str, max_check: int) -> list[str]:
    """Extract 'Brand Model' mentions (a brand name followed by an alphanumeric model token).
    A fabricated SKU (e.g. brand-conflated 'AKG EW-DMR40') won't appear in real web results."""
    cands, seen = [], set()
    for m in re.finditer(r"\b([A-Za-z][A-Za-z&\-\. ]{1,18}?)\s+"
                         r"([A-Z0-9][A-Za-z0-9][A-Za-z0-9\-/]{1,16})\b", text):
        brand, model = m.group(1).strip(), m.group(2).strip()
        if brand.lower() not in _BRANDS:
            continue
        if not re.search(r"\d", model):          # a real model number has a digit
            continue
        key = f"{brand} {model}".lower()
        if key in seen:
            continue
        seen.add(key)
        cands.append(f"{brand} {model}")
        if len(cands) >= max_check:
            break
    return cands


def verify_products(deliverable: str, max_check: int = 8) -> dict:
    """Fact-check named product SKUs against the live web — the commerce analogue of
    verify_citations. A grounded build cites real models (~1.0 real); a model that conflates
    brands into a non-existent SKU ('AKG EW-DMR40') gets flagged. Closes the judge's blind spot
    for product/spec deliverables (gear lists, BOMs, cost breakdowns)."""
    cands = _product_candidates(deliverable, max_check)
    if not cands:
        return {"checked": 0, "fraction_real": None, "results": []}
    results = []
    for c in cands:
        try:
            hits = web_search(c, n=4)
        except Exception:
            hits = []
        blob = " ".join((h["title"] + " " + h["snippet"]) for h in hits).lower()
        # key on the DIGIT-BEARING model code (the real SKU), not the last word — a fabricated
        # "Shure XQ-99 Quantum" used to pass because "quantum" appears everywhere; the actual code
        # "XQ-99" does not (measured: cuts product false-positives, docs/verifier_eval.md).
        code = next((t for t in reversed(c.split()) if re.search(r"\d", t)), c.split()[-1]).lower()
        found = code in blob or re.search(re.escape(code).replace(r"\-", r"[\- ]?"), blob) is not None
        results.append({"product": c, "verified": bool(found)})
    real = sum(r["verified"] for r in results)
    return {"checked": len(results), "fraction_real": round(real / len(results), 2),
            "results": results}


_STOP = {"the", "and", "for", "with", "from", "this", "that", "your", "you", "are", "will", "have",
         "please", "create", "provide", "include", "following", "based", "using", "into", "their",
         "review", "reviewing", "pulling", "potential", "data", "report", "document", "investigate"}


def _content_words(text: str) -> set:
    return {w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in _STOP}


def _relevance(query: str, source_text: str) -> float:
    """Fraction of the query's content words that appear in the source — overlap coefficient
    relative to the query (robust to the source being much longer). Low ⇒ off-topic retrieval."""
    qw = _content_words(query)
    if not qw:
        return 1.0
    sw = _content_words(source_text)
    return len(qw & sw) / len(qw)


def gather_grounding(prompt: str, n: int = 5, min_relevance: float = 0.12) -> dict:
    """Route + retrieve + RELEVANCE-GATE. Returns {kind, text, sources}. Sources whose overlap with
    the query falls below `min_relevance` are dropped — off-topic grounding actively HARMS the
    deliverable (the green-hydrogen well task got injected with hydrogen *research papers* when it
    needed EPA well data; see docs/backlog.md #10). If nothing clears the bar, return NO grounding
    rather than misleading grounding."""
    kind, query = route_query(prompt)

    def gate(sources, text_of):
        kept = [s for s in sources if _relevance(query, text_of(s)) >= min_relevance]
        return kept

    try:
        if kind == "academic":
            src = gate(academic_search(query, n=n, since_year=2020),
                       lambda s: f"{s.get('title','')} {s.get('abstract','')}")
            return {"kind": "academic", "text": format_sources(src), "sources": src}
        if kind == "web":
            src = gate(web_search(query, n=n),
                       lambda s: f"{s.get('title','')} {s.get('snippet','')}")
            return {"kind": "web", "text": format_web(src), "sources": src}
    except Exception as e:  # network/throttle → degrade gracefully, don't crash the campaign
        return {"kind": kind, "text": "", "sources": [], "error": str(e)[:120]}
    return {"kind": None, "text": "", "sources": []}
