"""Grounded web retrieval — real Crossref academic search (PRD §17b). Network-tolerant: skips
if offline so the core suite stays hermetic."""
import pytest

from learning_core.learning.web import academic_search, format_sources


def _search_or_skip(**kw):
    try:
        return academic_search(**kw)
    except Exception as e:
        pytest.skip(f"network/Crossref unavailable: {e}")


def test_academic_search_returns_real_papers():
    src = _search_or_skip(query="artificial intelligence public administration", n=3, since_year=2020)
    assert 1 <= len(src) <= 3
    s = src[0]
    assert s["title"] and s["year"] and s["year"] >= 2020      # real, post-2020
    assert s["doi"]                                            # verifiable identifier


def test_format_sources_renders_citable_context():
    src = _search_or_skip(query="robotic process automation government", n=2)
    text = format_sources(src)
    assert "Title:" in text and "DOI:" in text and "Year:" in text


def test_route_query_classifies_by_task_type():
    from learning_core.learning.web import route_query
    assert route_query("Review five academic articles on AI in government.")[0] == "academic"
    assert route_query("Source a mobile IEM rig; list products, prices, and retailer links.")[0] == "web"
    assert route_query("Recommend local restaurants with business hours and directions.")[0] == "web"
    # regulatory/legal/standards → ground in real authority (was wrongly None, starving the
    # knowledge-gap lever: see the Compliance close-gap experiment in docs/experiments.md)
    assert route_query("Apply the Uniform Guidance (2 CFR Part 200) to assess pre-award risk.")[0] == "web"
    assert route_query("Summarize the statutory compliance requirements and governing regulation.")[0] == "web"
    # internal procedure doc → no external grounding
    assert route_query("Write a one-page absence-reporting policy with purpose and scope.")[0] is None
    # bare "sources"/"study"/"article" must NOT false-trigger academic (backlog #10): a task about
    # "water sources" / "data sources" is not a literature review
    assert route_query("Investigate potential water sources and include wells in the report.")[0] is None
    assert route_query("Summarize the case study of our internal onboarding process.")[0] is None
    # clear scholarly intent still routes academic
    assert route_query("Conduct a literature review of peer-reviewed studies.")[0] == "academic"


def test_relevance_gate_filters_offtopic_sources():
    from learning_core.learning.web import _relevance
    q = "car rental agreement clerk airport reservation procedure"
    assert _relevance(q, "Neutron star mergers and gravitational-wave astrophysics") < 0.12  # dropped
    assert _relevance(q, "Airport car rental reservation and agreement clerk procedures") >= 0.12  # kept


def test_verify_claims_entailment(monkeypatch):
    """Claim-level check (#13): a real-but-UNSUPPORTING source must fail even though the citation
    exists. Monkeypatches the source lookup + uses a mock entailment judge — fully offline."""
    import learning_core.learning.web as web
    # the cited title resolves to a real paper whose abstract is about something ELSE
    monkeypatch.setattr(web, "academic_search",
                        lambda q, **k: [{"title": q, "abstract": "This study examines coral reef bleaching."}])
    deliv = ('Remote work raises productivity by 40%. Title: "Remote Work and Productivity Outcomes"\n')
    # the source is REAL (citation exists) but its abstract (coral reefs) does NOT support the claim
    assert web.verify_claims(deliv, lambda p: "NO")["fraction_supported"] == 0.0
    # a supporting source -> 1.0 (plumbing both directions)
    assert web.verify_claims(deliv, lambda p: "YES, the abstract supports it")["fraction_supported"] == 1.0


def test_general_web_search_returns_results():
    from learning_core.learning.web import web_search
    try:
        src = web_search("Yamaha MG10XU analog mixer price", n=3)
    except Exception as e:
        pytest.skip(f"web unavailable: {e}")
    assert src and src[0]["url"]


def test_verify_citations_distinguishes_real_from_fabricated():
    from learning_core.learning.web import verify_citations
    # a fabricated title (does not exist) should NOT verify; a real-ish one should
    fake = 'Title: "The Quantum Llama Theorem of Administrative Telepathy in Atlantis (2021)"'
    try:
        vf = verify_citations(fake)
    except Exception as e:
        pytest.skip(f"network unavailable: {e}")
    assert vf["checked"] == 1 and vf["fraction_real"] == 0.0   # fabricated → not found


def test_product_candidate_extraction_is_brand_gated():
    from learning_core.learning.web import _product_candidates
    txt = ("Mixing Board: Soundcraft Notepad-8FX ($399). Wireless IEM: AKG EW-DMR40. "
           "Generic Widget 200 should be ignored (unknown brand).")
    cands = _product_candidates(txt, 8)
    assert "Soundcraft Notepad-8FX" in cands and "AKG EW-DMR40" in cands
    assert not any("Widget" in c for c in cands)   # only known brands extracted


def test_verify_products_flags_fabricated_sku():
    from learning_core.learning.web import verify_products
    # real SKU should verify; a brand-conflated fabrication ('AKG EW-DMR40' — EW is Sennheiser's
    # line, not AKG) should be flagged. Closes the gap the Audio close-gap experiment exposed.
    txt = "Mixer: Soundcraft Notepad-8FX. Wireless IEM: AKG EW-DMR40."
    try:
        r = verify_products(txt)
    except Exception as e:
        pytest.skip(f"network unavailable: {e}")
    assert r["checked"] == 2
    by = {x["product"]: x["verified"] for x in r["results"]}
    assert by["Soundcraft Notepad-8FX"] is True       # real product surfaces in web results
    assert by["AKG EW-DMR40"] is False                # fabricated SKU does not


def test_web_search_tool(tmp_path):
    from learning_core.learning.tools import ToolExecutor
    ex = ToolExecutor(tmp_path / "sb")
    try:
        out = ex.execute("web_search", {"query": "AI automation administrative jobs", "n": 2})
    except Exception as e:
        pytest.skip(f"network unavailable: {e}")
    assert "sources" in out and len(out["sources"]) >= 1
    assert out["sources"][0]["title"]
