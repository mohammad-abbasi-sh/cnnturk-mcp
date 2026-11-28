"""MCP server: unofficial read-only access to cnnturk.com news."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone

from mcp.server.fastmcp import FastMCP

from . import http as _http
from . import news as _N

mcp = FastMCP("cnnturk-mcp")

INSTRUCTIONS = """\
Unofficial read-only MCP server for cnnturk.com, CNN Türk — one of
Türkiye's biggest TV news portals (15.9M visits/month, TR #68,
SEMrush Oct 2026) — breaking news, homepage headlines, headlines
by section, full article text, keyword search, and the section
list. Data comes from the site's server-rendered pages — no login,
no API key. Latest news comes from the /son-dakika-haberleri/
breaking feed (81 items, newest first, with publication times;
category sub-feeds exist for turkiye, dunya, ekonomi, spor,
magazin, otomobil). Section listings are /<section>-haberleri/
(dunya, ekonomi, spor, teknoloji, magazin, kultur-sanat,
otomobil, seyahat, yasam) or /<section>/ hubs (turkiye, saglik,
astroloji, yesildoga), ~50 headlines each, no pagination. There
is NO Google News sitemap (all sitemap paths 404) and the site's
own /arama/ search is disallowed in robots.txt and returns no
results — keyword search scans the breaking feed + the 5 main
section listings instead. Article pages carry a full NewsArticle
JSON-LD block (title, author, publish/modify dates, description,
full body text); video and gallery articles carry the same full
body and are included. A bare 7-digit article id resolves to its
article (the site 301-redirects it). The earthquake page is only
an iframe to a third-party widget, so there is no earthquake tool.
Read-only; transport uses Chrome TLS impersonation; requests are
spaced ~0.8s apart.
Built by Mohammad Abbasi (mohammad-abbasi-sh) — https://almanibama.ir · https://mabbasi.ir — Turkey MCP factory.\
"""


_SOURCE = "cnnturk.com"
_DISCLAIMER = "Unofficial read-only data from cnnturk.com; verify on the site before acting on it."


def _envelope() -> dict:
    return {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "source": _SOURCE,
        "disclaimer": _DISCLAIMER,
    }


def _ok(payload: dict) -> str:
    return json.dumps({**_envelope(), **payload}, ensure_ascii=False)


def _err(e: Exception) -> str:
    return _ok({"error": str(e)})


def _validate_limit(limit: int, lo: int = 1, hi: int = 30) -> int:
    if not lo <= limit <= hi:
        raise ValueError(f"limit must be between {lo} and {hi}")
    return limit


@mcp.tool()
def cnnturk_latest_news(limit: int = 10, category: str | None = None) -> str:
    """Latest CNN Türk breaking news, newest first, from the site's
    /son-dakika-haberleri/ feed (81 items). limit 1..30. category:
    optional "turkiye", "dunya", "ekonomi", "spor", "magazin" or
    "otomobil" for that category's sub-feed. Returns items (title,
    article URL, publication time, section)."""
    try:
        _validate_limit(limit)
        if category is not None:
            category = category.strip().lower()
            if category not in _http.SON_DAKIKA_CATEGORIES:
                raise ValueError(
                    "category must be one of "
                    + ", ".join(_http.SON_DAKIKA_CATEGORIES)
                )
        rows = _N.parse_son_dakika(_http.fetch_son_dakika_html(category))
    except (ValueError, _http.CnnturkError) as e:
        return _err(e)
    return _ok({"count": min(limit, len(rows)), "articles": rows[:limit]})


@mcp.tool()
def cnnturk_headlines(limit: int = 10) -> str:
    """Top stories on the CNN Türk homepage right now. limit 1..30.
    Returns headlines (title, article URL, summary when the listing
    carries one, section)."""
    try:
        _validate_limit(limit)
        rows = _N.parse_listing(_http.fetch_home_html())
    except (ValueError, _http.CnnturkError) as e:
        return _err(e)
    return _ok({"count": min(limit, len(rows)), "headlines": rows[:limit]})


@mcp.tool()
def cnnturk_section_news(section: str = "turkiye", limit: int = 10) -> str:
    """Headlines in one CNN Türk section. section: "turkiye"
    (default), "dunya", "ekonomi", "spor", "teknoloji", "magazin",
    "kultur-sanat", "otomobil", "seyahat", "yasam", "saglik",
    "astroloji", "yesildoga". limit 1..30. Returns headlines
    (title, article URL, summary when the listing carries one)."""
    try:
        section = (section or "turkiye").strip().lower()
        if section not in _N.SECTIONS:
            raise ValueError(
                f"section must be one of {', '.join(_N.SECTIONS)}"
            )
        _validate_limit(limit)
        rows = _N.parse_listing(_http.fetch_section_html(section))
    except (ValueError, _http.CnnturkError) as e:
        return _err(e)
    return _ok({
            "section": section,
            "count": min(limit, len(rows)),
            "headlines": rows[:limit],
        })


@mcp.tool()
def cnnturk_get_article(article_url: str) -> str:
    """Full text of one CNN Türk article. article_url: the article's
    cnnturk.com URL (as returned by the latest / headlines / section
    / search tools, e.g.
    "https://www.cnnturk.com/ekonomi/tcmb-fintlixin-faaliyet-iznini-iptal-etti-3499097").
    A bare 7-digit article id (e.g. "3499097") is also accepted —
    the site redirects it to the full article URL. Returns title,
    author, publish/modify dates, description, image, word count
    and the full body text."""
    try:
        if not article_url or not article_url.strip():
            raise ValueError("article_url must not be empty")
        url = article_url.strip()
        if not (re.fullmatch(r"\d{6,7}", url) or "cnnturk.com" in url):
            raise ValueError(
                "pass a cnnturk.com article URL or a bare 6-7 digit article id"
            )
        html_text = _http.fetch_article_html(url)
        data = _N.parse_article(html_text)
    except (ValueError, _http.CnnturkError) as e:
        return _err(e)
    return _ok(data)


@mcp.tool()
def cnnturk_search_news(query: str, limit: int = 10) -> str:
    """Keyword search over today's CNN Türk news: scans the titles
    of the breaking feed (/son-dakika-haberleri/, 81 items) plus
    the 5 main section listings (turkiye, ekonomi, dunya, spor,
    teknoloji), matching the keyword in titles (Turkish-aware).
    query: e.g. "emekli", "deprem", "dolar". limit 1..30. Note: the
    site's own /arama/ search is disallowed in robots.txt and
    returns no results, so this scans listing titles instead of a
    search backend."""
    try:
        if not query or not query.strip():
            raise ValueError("query must not be empty")
        _validate_limit(limit)
        q = _N.tr_lower(query.strip())
        rows: list[dict] = []
        seen: set[str] = set()
        for html_text in [
            _http.fetch_son_dakika_html(),
            *(_http.fetch_section_html(s) for s in _N.SEARCH_SECTIONS),
        ]:
            for r in _N.parse_listing(html_text):
                if r["url"] not in seen and q in _N.tr_lower(r["title"]):
                    seen.add(r["url"])
                    rows.append(r)
    except (ValueError, _http.CnnturkError) as e:
        return _err(e)
    return _ok({"query": query.strip(),
         "count": min(limit, len(rows)), "articles": rows[:limit]})


@mcp.tool()
def cnnturk_list_sections() -> str:
    """CNN Türk news sections usable with cnnturk_section_news,
    with their Turkish display names. No arguments."""
    return _ok({
        "sections": [
            {"slug": slug, "name": _N.SECTION_NAMES[slug]}
            for slug in _N.SECTIONS
        ],
    })


@mcp.tool()
def cnnturk_health() -> str:
    """Check whether cnnturk.com is reachable right now.

    Returns status ok (HTTP 200), blocked (HTTP 403/429 — bot wall or
    rate limit) or error, plus the HTTP status and the probed URL.
    One polite request; it does not fetch any listings."""
    return _ok(_http.health_check())


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
