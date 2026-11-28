"""Stdlib parsing for cnnturk.com server-rendered news pages.

Verified live 2026-11-28 against real pages (fixtures in tests/):
- Homepage (233KB): article links across all sections. Titles
  live in <h3 class="card-title">, <div class="title"><span>,
  img alt attributes, or plain anchor text. Each article appears
  in several anchors; snippets are collected per URL first.
- Breaking feed /son-dakika-haberleri/ (265KB): 81 unique
  articles. The first 8 are hero cards with
  <time datetime="YYYY-MM-DD HH:MM"> + <h3 class="card-title">;
  the rest are timeline rows with
  <span class="hour">HH.</span><span class="minute">MM</span>
  and the title in <h3 class="card-title">. The page carries no
  date for timeline rows — the date is taken from the first
  <time datetime> on the page (the feed is today's).
  Category sub-feeds /son-dakika-haberleri/<cat>/ work the same
  (turkiye, dunya, ekonomi, spor, magazin, otomobil).
- Section pages (/ekonomi-haberleri/ 235KB, /turkiye/ 233KB):
  ~51 unique articles each; swiper headline cards
  (.editor-headline .title span) + card lists (h3.card-title).
  No pagination ("Daha Fazla" is client-side).
- Article pages (~103KB): full NewsArticle JSON-LD (headline,
  author as a Person dict, datePublished/dateModified,
  description, articleBody). The site's wordCount field is
  close to the real word count (73 vs 72, 430 vs 410, 143 vs
  141 on three samples) but not exact — the word_count
  returned here is computed from the body. Video (/video/...)
  and gallery (/<section>/galeri/...) article pages carry the
  same full JSON-LD body, so they are included in listings.
- There is NO Google News sitemap (all sitemap paths 404) and
  the site's own /arama/ search returns a shell with no
  results — keyword search scans the breaking feed + the main
  section listings instead.
"""
from __future__ import annotations

import html
import json
import re

# Sections verified live 2026-11-28 (HTTP 200). /turkiye-haberleri/
# and /saglik-haberleri/ / /egitim-haberleri/ are 404 — those sections
# are hubs at /<section>/ instead. /ekonomi/, /spor/, /dunya/ 301 to
# their -haberleri/ listings.
SECTIONS = (
    "turkiye", "dunya", "ekonomi", "spor", "teknoloji",
    "magazin", "kultur-sanat", "otomobil", "seyahat",
    "yasam", "saglik", "astroloji", "yesildoga",
)

SECTION_NAMES = {
    "turkiye": "Türkiye",
    "dunya": "Dünya",
    "ekonomi": "Ekonomi",
    "spor": "Spor",
    "teknoloji": "Teknoloji",
    "magazin": "Magazin",
    "kultur-sanat": "Kültür Sanat",
    "otomobil": "Otomobil",
    "seyahat": "Seyahat",
    "yasam": "Yaşam",
    "saglik": "Sağlık",
    "astroloji": "Astroloji",
    "yesildoga": "Yeşil Doğa",
}

# Main sections scanned by search_news (breaking feed + these).
SEARCH_SECTIONS = ("turkiye", "ekonomi", "dunya", "spor", "teknoloji")

_TR_UPPER_TO_LOWER = str.maketrans({
    "İ": "i", "I": "ı", "Ş": "ş", "Ğ": "ğ",
    "Ü": "ü", "Ö": "ö", "Ç": "ç",
})


def tr_lower(s: str) -> str:
    """Turkish-aware lowercase (str.lower() mangles İ -> i + dot)."""
    return s.translate(_TR_UPPER_TO_LOWER).lower()


def _clean(text: str | None) -> str:
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


# A leading time fragment as it appears in stripped anchor text,
# e.g. "11. 52 Adalet Bakanı..." or "12. 16 TCMB, ...".
_LEADING_TIME_RE = re.compile(r"^\d{1,2}\.\s*\d{2}\s*")


def _strip_leading_time(text: str) -> str:
    return _LEADING_TIME_RE.sub("", text).strip()


def _section_from_url(url: str) -> str:
    parts = [p for p in url.split("/")[3:] if p]
    if not parts:
        return ""
    if parts[0] == "video" and len(parts) > 1:
        return parts[1]
    return parts[0]


# ---------------------------------------------------------------- listings

# Article hrefs: /<section>/<slug>-<6-7-digit-id>, /<section>/<sub>/<slug>-<id>,
# /video/<section>/<slug>-<id>, /<section>/galeri/<slug>-<id>.
# The host is pinned to www.cnnturk.com (finans.cnnturk.com links excluded).
_ARTICLE_RE = re.compile(
    r'<a\b[^>]*href="(https://www\.cnnturk\.com/[^"]+?-\d{6,7})"[^>]*>(.*?)</a>',
    re.S,
)

_TIME_DATETIME_RE = re.compile(r'<time[^>]*datetime="(\d{4}-\d{2}-\d{2} \d{2}:\d{2})"')
_TIME_SPANS_RE = re.compile(
    r'<span class="hour">(\d{1,2})\.</span>\s*<span class="minute">(\d{2})</span>'
)
_CARD_TITLE_RE = re.compile(
    r'<h3[^>]*class="card-title"[^>]*>(.*?)</h3>', re.S
)
_DIV_TITLE_RE = re.compile(
    r'<div class="title"><span>(.*?)</span></div>', re.S
)


def _title_from_inner(inner: str) -> str:
    """Best title for one anchor's inner HTML."""
    m = _CARD_TITLE_RE.search(inner)
    if m and _clean(m.group(1)):
        return _clean(m.group(1))
    m = _DIV_TITLE_RE.search(inner)
    if m and _clean(m.group(1)):
        return _clean(m.group(1))
    alt = re.search(r'<img\b[^>]*alt="([^"]*)"', inner)
    if alt and _clean(alt.group(1)):
        return _clean(alt.group(1))
    raw = html.unescape(re.sub(r"<[^>]+>", "\n", inner))
    lines = [_clean(ln) for ln in raw.split("\n")]
    lines = [_strip_leading_time(ln) for ln in lines if ln]
    lines = [ln for ln in lines if ln]
    return lines[0] if lines else ""


def parse_son_dakika(html_text: str, page_date: str | None = None) -> list[dict]:
    """Breaking feed -> [{url, title, published_at, section}] in
    page order (newest first). published_at is "YYYY-MM-DD HH:MM"
    (Turkey time); timeline rows carry only HH:MM, so the date is
    taken from the first <time datetime> on the page, or from
    page_date, or (live) from today's date in Turkey — the feed is
    always today's."""
    page_dates = _TIME_DATETIME_RE.findall(html_text)
    if page_dates:
        page_date = page_dates[0][:10]
    elif page_date is None:
        from datetime import datetime, timezone, timedelta

        page_date = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%d")
    rows: list[dict] = []
    seen: set[str] = set()
    for href, inner in _ARTICLE_RE.findall(html_text):
        if href in seen:
            continue
        seen.add(href)
        title = _title_from_inner(inner)
        if not title:
            continue
        published_at = ""
        m = _TIME_DATETIME_RE.search(inner)
        if m:
            published_at = m.group(1)
        else:
            m = _TIME_SPANS_RE.search(inner)
            if m and page_date:
                published_at = f"{page_date} {m.group(1).zfill(2)}:{m.group(2)}"
            elif m:
                published_at = f"{m.group(1).zfill(2)}:{m.group(2)}"
        row: dict = {"url": href, "title": title}
        if published_at:
            row["published_at"] = published_at
        section = _section_from_url(href)
        if section:
            row["section"] = section
        rows.append(row)
    return rows


def parse_listing(html_text: str) -> list[dict]:
    """Article links on a listing page (homepage or /<section>/) ->
    [{url, title, summary?, section}].

    Each article appears in several anchors: an image anchor (img
    alt = display title), a title anchor (h3.card-title or
    .title span) and sometimes a summary anchor. All snippets are
    collected per URL first, then the title is derived: the snippet
    that repeats (alt + title anchor) wins; otherwise the longest
    title-like snippet wins and a much longer snippet becomes the
    summary.
    """
    snippets: dict[str, list[str]] = {}
    order: list[str] = []
    for href, inner in _ARTICLE_RE.findall(html_text):
        texts: list[str] = []
        title = _title_from_inner(inner)
        if title:
            texts.append(title)
        raw = html.unescape(re.sub(r"<[^>]+>", "\n", inner))
        for ln in raw.split("\n"):
            ln = _strip_leading_time(_clean(ln))
            if ln and ln != title:
                texts.append(ln)
        if not texts:
            continue
        if href not in snippets:
            snippets[href] = []
            order.append(href)
        snippets[href].extend(texts)

    rows: list[dict] = []
    for href in order:
        texts = snippets[href]
        counts: dict[str, int] = {}
        uniq: list[str] = []
        for t in texts:
            if t not in counts:
                counts[t] = 1
                uniq.append(t)
            else:
                counts[t] += 1
        repeated = [t for t in uniq if counts[t] >= 2]
        if repeated:
            title = max(repeated, key=len)
            others = [
                t for t in uniq
                if t != title and len(t) >= 80 and len(t) > 1.5 * len(title)
            ]
            row: dict = {"url": href, "title": title}
            if others:
                row["summary"] = max(others, key=len)[:400]
        elif len(uniq) >= 2 and len(uniq[-1]) >= 100 and len(uniq[-1]) > 2 * len(uniq[0]):
            title, summary = uniq[0], max(uniq, key=len)
            row = {"url": href, "title": title}
            if summary != title:
                row["summary"] = summary[:400]
        else:
            row = {"url": href, "title": " ".join(uniq)}
        section = _section_from_url(href)
        if section:
            row["section"] = section
        rows.append(row)
    return rows


# ---------------------------------------------------------------- article

def parse_article(html_text: str) -> dict:
    """Article page -> title, author, dates, description, image,
    body (full text), word_count, section, url."""
    for m in re.finditer(
        r'<script type="application/ld\+json">(.*?)</script>',
        html_text, re.S,
    ):
        try:
            data = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and data.get("@type") == "NewsArticle":
            return _article_from_jsonld(data, html_text)
    # Fallback: h1 + the property="articleBody" div.
    return _article_from_html(html_text)


def _article_from_jsonld(data: dict, html_text: str) -> dict:
    out: dict = {}
    out["title"] = _clean(data.get("headline"))
    out["description"] = _clean(data.get("description"))
    author = data.get("author")
    names: list[str] = []
    if isinstance(author, list):
        for a in author:
            if isinstance(a, dict) and a.get("name"):
                names.append(_clean(a["name"]))
            elif isinstance(a, str):
                names.append(_clean(a))
    elif isinstance(author, dict) and author.get("name"):
        names.append(_clean(author["name"]))
    elif isinstance(author, str):
        names.append(_clean(author))
    if names:
        out["author"] = ", ".join(names)
    out["date_published"] = data.get("datePublished") or ""
    out["date_modified"] = data.get("dateModified") or ""
    img = re.search(
        r'<meta[^>]+property="og:image"[^>]+content="([^"]*)"', html_text
    )
    if img:
        out["image"] = html.unescape(img.group(1))
    out["section"] = _clean(data.get("articleSection"))
    page = data.get("mainEntityOfPage")
    if isinstance(page, dict) and page.get("@id"):
        out["url"] = page["@id"]
    elif isinstance(page, str):
        out["url"] = page
    body = data.get("articleBody")
    if not body or not str(body).strip():
        raise ValueError("article has no body text (articleBody empty)")
    out["body"] = re.sub(r"\s+", " ", str(body)).strip()
    # NOTE: the site's wordCount field is close to the real word count
    # but not exact (73 vs 72, 430 vs 410, 143 vs 141 on three
    # samples) — compute the real word count from the body instead.
    out["word_count"] = len(out["body"].split())
    return {k: v for k, v in out.items() if v not in (None, "", [])}


def _article_from_html(html_text: str) -> dict:
    out: dict = {}
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html_text, re.S)
    if m:
        out["title"] = _clean(m.group(1))
    if not out.get("title"):
        m = re.search(r"<title>(.*?)</title>", html_text, re.S)
        if m:
            out["title"] = re.sub(r" - [^-]+ Haberleri$", "", _clean(m.group(1)))

    def _meta(name: str) -> str | None:
        mm = re.search(
            rf'<meta[^>]+(?:property|name)="{re.escape(name)}"[^>]+content="([^"]*)"',
            html_text,
        )
        return html.unescape(mm.group(1)) if mm else None

    out["description"] = _meta("description") or _meta("og:description") or ""
    out["image"] = _meta("og:image") or ""
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html_text)
    if m:
        out["url"] = m.group(1)
    m = re.search(r"<time[^>]*>([^<]+)</time>", html_text)
    if m:
        out["date_modified"] = _clean(m.group(1))

    i = html_text.find('property="articleBody"')
    if i < 0:
        raise ValueError("no article body found on this page")
    region = html_text[i:i + 120000]
    paras = []
    for pm in re.finditer(r"<p[^>]*>(.*?)</p>", region, re.S):
        text = _clean(pm.group(1))
        if text:
            paras.append(text)
    if not paras:
        raise ValueError("no article body paragraphs found on this page")
    out["body"] = "\n\n".join(paras)
    out["word_count"] = len(out["body"].split())
    out["paragraph_count"] = len(paras)
    return {k: v for k, v in out.items() if v not in (None, "")}
