"""HTTP layer for cnnturk_mcp.

cnnturk.com serves its homepage, the breaking-news feed
(/son-dakika-haberleri/ + /son-dakika-haberleri/<category>/),
section listings (/<section>-haberleri/ for dunya, ekonomi,
spor, teknoloji, magazin, kultur-sanat, otomobil, seyahat,
yasam; /<section>/ hubs for turkiye, saglik, astroloji,
yesildoga) and article pages (/<section>/<slug>-<7-digit-id>,
including /video/<section>/... and /<section>/galeri/...)
fully server-rendered — no login, no API key, no session
cookies needed. Plain HTTP 200 with a browser UA (verified
live 2026-11-28). The transport still uses curl-cffi Chrome
impersonation, the same proven pattern as the other
Turkey-factory servers. Requests are kept gentle (one at a
time, ~0.8s apart) and read-only.

Caveats found while probing (2026-11-28): there is NO Google
News sitemap (sitemap.xml, sitemap-news.xml, sitemap_news.xml,
google-news.xml all 404) and no sitemap is listed in
robots.txt — latest news comes from the /son-dakika-haberleri/
feed instead. The site's own search (/arama/) is disallowed
in robots.txt and returns a shell with no results — keyword
search here scans the breaking feed + the main section
listings. Section pages have no pagination ("Daha Fazla" is
client-side). /turkiye-haberleri/ is 404 — the Türkiye
section lives at /turkiye/; /ekonomi/, /spor/, /dunya/ 301 to
their -haberleri/ listings. A bare 7-digit article id
(https://www.cnnturk.com/<id>) 301-redirects to the full
article URL, so get_article accepts it. Unknown article slugs
do NOT 404 — the site 301-redirects them to an unrelated
fallback page — so fetch_article_html treats a redirect whose
final URL lacks the requested article id as "not found" instead
of returning wrong content. The earthquake page
(/son-dakika-depremler/) is only an iframe to a third-party
widget (earthquake.subservis.com) — no server-side quake data,
so there is no earthquake tool in v1. Video and gallery
article pages DO carry a full NewsArticle JSON-LD body, so
they are included in listings (unlike Habertürk, whose video
pages have no text).
"""
from __future__ import annotations

import time
from urllib.parse import quote

from curl_cffi import requests as _r

BASE = "https://www.cnnturk.com"
TIMEOUT = 30.0
MIN_INTERVAL = 0.8  # seconds between requests — be polite

_HEADERS = {
    "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
}

_last_fetch = 0.0


class CnnturkError(RuntimeError):
    pass


_PROFILES = ("chrome120", "chrome131", "safari17_0")
_MAX_ATTEMPTS = 2  # one retry with the next profile
_RETRY_BACKOFF = 1.0  # seconds between attempts
_profile_idx = 0  # sticky: profile that last succeeded


def _request(url: str, headers: dict, timeout: float = TIMEOUT):
    """GET with fingerprint rotation.

    Starts at the sticky profile (chrome120 on a fresh process), retries
    once with the next profile on HTTP 403/429 or a transport error, then
    returns the last response (so the caller raises the specific 403/429
    error) or raises a network error if every attempt failed at the
    transport.
    """
    global _profile_idx
    last_exc: Exception | None = None
    for k in range(_MAX_ATTEMPTS):
        profile = _PROFILES[(_profile_idx + k) % len(_PROFILES)]
        try:
            resp = _r.get(url, impersonate=profile, headers=headers, timeout=timeout)
        except Exception as e:
            last_exc = e
            if k + 1 < _MAX_ATTEMPTS:
                time.sleep(_RETRY_BACKOFF)
                continue
            raise CnnturkError(f"network error fetching {url}: {e}") from e
        if resp.status_code in (403, 429):
            if k + 1 < _MAX_ATTEMPTS:
                time.sleep(_RETRY_BACKOFF)
                continue
            return resp
        _profile_idx = (_profile_idx + k) % len(_PROFILES)
        return resp
    raise CnnturkError(f"network error fetching {url}: {last_exc}") from last_exc


def _get(url: str, return_final_url: bool = False):
    global _last_fetch
    wait = MIN_INTERVAL - (time.monotonic() - _last_fetch)
    if wait > 0:
        time.sleep(wait)
    try:
        resp = _request(url, _HEADERS)
    except CnnturkError:
        raise
    except Exception as e:
        raise CnnturkError(f"network error fetching {url}: {e}") from e
    finally:
        _last_fetch = time.monotonic()
    if resp.status_code == 403:
        raise CnnturkError(
            "cnnturk.com refused the request (HTTP 403, bot wall) — try again later"
        )
    if resp.status_code == 429:
        raise CnnturkError(
            "cnnturk.com rate-limited the request (HTTP 429) — try again later"
        )
    if resp.status_code in (404, 410):
        raise CnnturkError(
            f"page not found (HTTP {resp.status_code}): {url} — check the "
            "section / article URL"
        )
    if resp.status_code != 200:
        raise CnnturkError(f"unexpected HTTP {resp.status_code} fetching {url}")
    if return_final_url:
        return resp.text, str(resp.url)
    return resp.text


# Section slug -> listing path (verified live 2026-11-28).
SECTION_PATHS = {
    "turkiye": "turkiye/",
    "dunya": "dunya-haberleri/",
    "ekonomi": "ekonomi-haberleri/",
    "spor": "spor-haberleri/",
    "teknoloji": "teknoloji-haberleri/",
    "magazin": "magazin-haberleri/",
    "kultur-sanat": "kultur-sanat-haberleri/",
    "otomobil": "otomobil-haberleri/",
    "seyahat": "seyahat-haberleri/",
    "yasam": "yasam-haberleri/",
    "saglik": "saglik/",
    "astroloji": "astroloji/",
    "yesildoga": "yesildoga/",
}

# Breaking-feed category sub-pages (verified live 2026-11-28).
SON_DAKIKA_CATEGORIES = ("turkiye", "dunya", "ekonomi", "spor", "magazin", "otomobil")


def fetch_home_html() -> str:
    return _get(f"{BASE}/")


def fetch_son_dakika_html(category: str | None = None) -> str:
    """Breaking-news feed: /son-dakika-haberleri/ or
    /son-dakika-haberleri/<category>/."""
    if category:
        return _get(f"{BASE}/son-dakika-haberleri/{quote(category)}/")
    return _get(f"{BASE}/son-dakika-haberleri/")


def fetch_section_html(section: str) -> str:
    """Section listing: /<section>-haberleri/ or /<section>/ hub."""
    path = SECTION_PATHS[section]
    return _get(f"{BASE}/{path}")


def fetch_article_html(article_url: str) -> str:
    """Article page (full URL, path, or bare 7-digit id — the id
    301-redirects to the full URL, followed automatically).

    The site answers unknown article slugs with a 301 to an
    unrelated fallback page instead of a 404, so a redirect whose
    final URL does not carry the requested article id is treated
    as "article not found" rather than returning wrong content.
    """
    import re as _re

    url = article_url.strip()
    if url.startswith("http"):
        pass
    elif url.startswith("/"):
        url = f"{BASE}{url}"
    else:
        url = f"{BASE}/{url.lstrip('/')}"
    if "cnnturk.com" not in url:
        raise CnnturkError(f"not a cnnturk.com URL: {article_url}")
    text, final_url = _get(url, return_final_url=True)
    req_id = _re.search(r"-(\d{6,7})(?:/|$)", url)
    if req_id and req_id.group(1) not in final_url:
        raise CnnturkError(
            f"article not found: {article_url} — the site redirected "
            f"to an unrelated page ({final_url})"
        )
    return text


def health_check() -> dict:
    """One polite probe of the source site.

    Returns {"status": "ok"|"blocked"|"error", "http_status": int|None,
    "url": ..., "detail": ...}. Used by the `cnnturk_health` tool
    and the daily smoke CI.
    """
    url = "https://www.cnnturk.com/"
    try:
        fetch_home_html()
    except CnnturkError as e:
        msg = str(e)
        if "403" in msg:
            return {"status": "blocked", "http_status": 403, "url": url, "detail": msg}
        if "429" in msg:
            return {"status": "blocked", "http_status": 429, "url": url, "detail": msg}
        return {"status": "error", "http_status": None, "url": url, "detail": msg}
    return {"status": "ok", "http_status": 200, "url": url}
