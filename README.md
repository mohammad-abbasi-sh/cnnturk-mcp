# cnnturk-mcp 🇹🇷

mcp-name: io.github.mohammad-abbasi-sh/cnnturk-mcp

Unofficial **read-only** MCP server for **CNN Türk** (www.cnnturk.com) — one of Türkiye's biggest TV news portals (15.9M visits/month, TR #68, SEMrush Oct 2026): **latest breaking news** (from `/son-dakika-haberleri/`), **homepage headlines**, **headlines by section**, **full article text**, **keyword search**, and the **section list**.

> Part of the "Turkey MCP factory". Not affiliated with CNN Türk. Data comes from CNN Türk's own server-rendered pages — no login, no API key, read-only.

## For AI agents

- **Latest news**: `cnnturk_latest_news` returns the newest items from `/son-dakika-haberleri/` (81 items, title, publication time, section, URL), newest first. Optional `category` — `"turkiye"`, `"dunya"`, `"ekonomi"`, `"spor"`, `"magazin"`, `"otomobil"` — narrows to that category's sub-feed.
- **Headlines**: `cnnturk_headlines` returns the top stories on the homepage right now (title, URL, summary when the listing carries one, section).
- **Section news**: `cnnturk_section_news` takes a section — `"turkiye"` (default), `"dunya"`, `"ekonomi"`, `"spor"`, `"teknoloji"`, `"magazin"`, `"kultur-sanat"`, `"otomobil"`, `"seyahat"`, `"yasam"`, `"saglik"`, `"astroloji"`, `"yesildoga"` — and returns ~50 headlines per section (title, URL, summary).
- **Article**: `cnnturk_get_article` takes a full cnnturk.com URL — or a bare 7-digit article id (e.g. `"3499097"`, the site redirects it to the full URL) — and returns title, author, publish/modify dates, description, image, word count and the full body text (from the page's NewsArticle JSON-LD).
- **Search**: `cnnturk_search_news` scans the titles of the breaking feed (81 items) plus the 5 main section listings (turkiye, ekonomi, dunya, spor, teknoloji) by keyword — `"emekli"`, `"deprem"`, `"dolar"` — Turkish-aware (dotted/dotless I handled, so `"İSTANBUL"` matches `"İstanbul"`).
- **Sections**: `cnnturk_list_sections` returns the sections usable with `cnnturk_section_news`, with Turkish display names.
- Every response carries `fetched_at` (UTC) and `source: cnnturk.com`.

## Install

```bash
uvx cnnturk-mcp
```

Or add to your MCP client config (e.g. Claude Desktop):

```json
{
  "mcpServers": {
    "cnnturk": {
      "command": "uvx",
      "args": ["cnnturk-mcp"]
    }
  }
}
```

## Tools

| Tool | What it does |
| --- | --- |
| `cnnturk_latest_news` | Latest breaking news from `/son-dakika-haberleri/`, newest first (optional category) |
| `cnnturk_headlines` | Top stories on the homepage right now |
| `cnnturk_section_news` | Headlines in one section |
| `cnnturk_get_article` | Full text of one article (full URL or bare 7-digit id) |
| `cnnturk_search_news` | Keyword search over today's breaking feed + 5 main sections |
| `cnnturk_list_sections` | News sections usable with `cnnturk_section_news` |
| `cnnturk_health` | Is cnnturk.com reachable right now? |

## Example

Latest news, 28 November 2026:

```json
{ "count": 2,
  "articles": [
    { "published_at": "2026-11-28 12:16", "section": "ekonomi",
      "title": "TCMB, Fintlix'in faaliyet iznini iptal etti",
      "url": "https://www.cnnturk.com/ekonomi/tcmb-fintlixin-faaliyet-iznini-iptal-etti-3499097" },
    { "published_at": "2026-11-28 12:11", "section": "dunya",
      "title": "Ay yüzeyinin altında devasa yeraltı tünelleri tespit edildi",
      "url": "https://www.cnnturk.com/dunya/ay-yuzeyinin-altinda-devasa-yeralti-tunelleri-tespit-edildi-3499095" } ] }
```

An article, 28 November 2026:

```json
{ "title": "TCMB, Fintlix'in faaliyet iznini iptal etti",
  "author": "AA",
  "date_published": "2026-11-28T12:16:35+03:00",
  "section": "Ekonomi", "word_count": 72,
  "body": "TCMB'nin yayımladığı karara göre, Fintlix Elektronik Para ve Ödeme Hizmetleri AŞ'ye 17 Ekim 2024 tarihli ve 11727/21326 sayılı kararla verilen elektronik para kuruluşu olarak faaliyet izni iptal edildi. …" }
```

## Caveats

- There is **no Google News sitemap** (sitemap.xml, sitemap-news.xml, sitemap_news.xml, google-news.xml all 404, and none is listed in robots.txt) — latest news comes from the `/son-dakika-haberleri/` breaking feed instead.
- Search is a **scan of today's breaking feed (81 titles) + the 5 main section listings**, not a full-archive search: the site's own search (`/arama/`) is disallowed in robots.txt and returns no results, so there is no search API to call.
- Section pages have **no pagination** ("Daha Fazla" is client-side) — each carries ~50 items, so `cnnturk_section_news` sees the current page only.
- `/turkiye-haberleri/` is 404 — the Türkiye section lives at `/turkiye/`; `/ekonomi/`, `/spor/`, `/dunya/` redirect to their `-haberleri/` listings.
- Unknown article slugs **do not 404** — the site redirects them to an unrelated fallback page. `cnnturk_get_article` detects that redirect (the final URL lacks the requested article id) and reports "article not found" instead of returning the wrong article.
- Listing titles are the site's **display titles**, which can differ slightly from the article headline (e.g. the homepage shows "Ay'da devasa yeraltı tünelleri tespit edildi" while the article headline is "Ay yüzeyinin altında devasa yeraltı tünelleri tespit edildi"); `cnnturk_get_article` returns the real headline.
- The site's `wordCount` field is close to the real word count but not exact (73 vs 72, 430 vs 410, 143 vs 141 on three samples) — the `word_count` returned here is computed from the body text.
- **Video** (`/video/...`) and **gallery** (`/<section>/galeri/...`) article pages carry the same full NewsArticle body as text articles, so they are included in listings (unlike Habertürk, whose video pages have no text).
- The earthquake page (`/son-dakika-depremler/`) is only an iframe to a third-party widget — no server-side quake data, so there is no earthquake tool in v1.
- Article bodies come from the page's NewsArticle JSON-LD (`articleBody`, one plain-text block); if a page has no JSON-LD, the HTML paragraphs are used as a fallback.
- Transport uses Chrome TLS impersonation; requests are spaced ~0.8s apart.

## Development

```bash
python -m venv .venv && .venv/bin/pip install -e . pytest
.venv/bin/python -m pytest tests/test_news.py -v    # offline, recorded fixtures
.venv/bin/python -m pytest tests/test_live.py -v    # live, against www.cnnturk.com
.venv/bin/python tests/smoke_live.py                # daily CI probe
```

## License

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — free for personal and non-commercial use; commercial use needs a separate license.

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
