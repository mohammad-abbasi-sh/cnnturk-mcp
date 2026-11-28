"""Offline tests for cnnturk_mcp.news — recorded real cnnturk.com pages.

Fixtures are real pages fetched 2026-11-28 (plain curl, browser UA):
- homepage.html: / (79 deduped article links; display titles can
  differ slightly from article headlines, e.g. "Ay'da devasa
  yeraltı tünelleri tespit edildi").
- son-dakika.html: /son-dakika-haberleri/ (81 articles; the first
  8 are hero cards with <time datetime>, the rest are timeline
  rows with hour/minute spans; one pinned deprem roundup card
  carries no time at all).
- son-dakika-turkiye.html: /son-dakika-haberleri/turkiye/ (21
  articles, all timeline rows — no <time datetime> anywhere, so
  the date comes from the page_date argument).
- section-ekonomi.html: /ekonomi-haberleri/ (51 articles).
- section-turkiye.html: /turkiye/ (48 articles).
- article.html: TCMB/Fintlix story 3499097 (AA, published
  2026-11-28T12:16:35+03:00, 72 words; the site's wordCount
  field says 73).
- article-video.html: video story 3499086 (HABER MERKEZİ, 141
  words — video pages carry a full articleBody here).
- article-galeri.html: gallery story 3499027 (HABER MERKEZİ,
  410 words — gallery pages carry a full articleBody too).
"""
import json
import os
import unittest

from cnnturk_mcp import news as N
from cnnturk_mcp import server as S

FIX = os.path.join(os.path.dirname(__file__), "fixtures")


def _read(name: str) -> str:
    with open(os.path.join(FIX, name), encoding="utf-8") as f:
        return f.read()


class TestSonDakikaParse(unittest.TestCase):
    def test_count_and_first(self):
        rows = N.parse_son_dakika(_read("son-dakika.html"))
        self.assertEqual(len(rows), 81)
        first = rows[0]
        self.assertEqual(first["title"], "TCMB, Fintlix'in faaliyet iznini iptal etti")
        self.assertEqual(first["published_at"], "2026-11-28 12:16")
        self.assertEqual(first["section"], "ekonomi")
        self.assertTrue(first["url"].endswith("-3499097"))

    def test_timeline_rows_get_date(self):
        rows = N.parse_son_dakika(_read("son-dakika.html"))
        ninth = rows[8]
        self.assertEqual(ninth["published_at"], "2026-11-28 11:23")
        self.assertEqual(ninth["section"], "turkiye")

    def test_almost_all_have_time(self):
        rows = N.parse_son_dakika(_read("son-dakika.html"))
        timed = [r for r in rows if r.get("published_at")]
        self.assertEqual(len(timed), 80)
        # The one without a time is the pinned daily deprem roundup.
        timeless = [r for r in rows if "published_at" not in r]
        self.assertEqual(len(timeless), 1)
        self.assertIn("deprem", timeless[0]["title"].lower())

    def test_sections(self):
        rows = N.parse_son_dakika(_read("son-dakika.html"))
        sections = {r.get("section") for r in rows}
        for s in ("turkiye", "dunya", "ekonomi", "spor"):
            self.assertIn(s, sections)

    def test_category_feed(self):
        rows = N.parse_son_dakika(
            _read("son-dakika-turkiye.html"), page_date="2026-11-28"
        )
        self.assertEqual(len(rows), 21)
        self.assertEqual(
            rows[0]["title"],
            "Adalet Bakanı Gürlek'ten fon soruşturması açıklaması: "
            "İddianame yazım aşamasına başlanacak",
        )
        self.assertEqual(rows[0]["published_at"], "2026-11-28 11:52")
        self.assertTrue(all(r.get("section") == "turkiye" for r in rows))


class TestListingParse(unittest.TestCase):
    def test_homepage(self):
        rows = N.parse_listing(_read("homepage.html"))
        self.assertEqual(len(rows), 79)
        self.assertEqual(
            rows[0]["title"], "Ay'da devasa yeraltı tünelleri tespit edildi"
        )
        self.assertEqual(rows[0]["section"], "dunya")
        self.assertTrue(rows[0]["url"].endswith("-3499095"))

    def test_ekonomi(self):
        rows = N.parse_listing(_read("section-ekonomi.html"))
        self.assertEqual(len(rows), 51)
        self.assertEqual(
            rows[0]["title"], "TCMB, Fintlix'in faaliyet iznini iptal etti"
        )
        self.assertEqual(rows[0]["section"], "ekonomi")

    def test_turkiye(self):
        rows = N.parse_listing(_read("section-turkiye.html"))
        self.assertEqual(len(rows), 48)
        self.assertIn("Adalet Bakanı", rows[0]["title"])
        self.assertEqual(rows[0]["section"], "turkiye")

    def test_all_have_url_title(self):
        for name in ("homepage.html", "section-ekonomi.html",
                     "section-turkiye.html"):
            for r in N.parse_listing(_read(name)):
                self.assertIn("cnnturk.com", r["url"])
                self.assertTrue(r["title"])
                self.assertNotIn("finans.cnnturk.com", r["url"])

    def test_video_and_galeri_included(self):
        rows = N.parse_listing(_read("section-ekonomi.html"))
        urls = [r["url"] for r in rows]
        self.assertTrue(any("/galeri/" in u for u in urls))
        sd = N.parse_son_dakika(_read("son-dakika.html"))
        self.assertTrue(any("/video/" in r["url"] for r in sd))


class TestArticleParse(unittest.TestCase):
    def setUp(self):
        self.a = N.parse_article(_read("article.html"))

    def test_core(self):
        self.assertEqual(
            self.a["title"], "TCMB, Fintlix'in faaliyet iznini iptal etti"
        )
        self.assertEqual(self.a["author"], "AA")
        self.assertEqual(self.a["date_published"], "2026-11-28T12:16:35+03:00")
        self.assertEqual(self.a["date_modified"], "2026-11-28T12:16:35+03:00")
        # Real word count (the site's wordCount field says 73).
        self.assertEqual(self.a["word_count"], 72)

    def test_body(self):
        self.assertIn("Fintlix", self.a["body"])
        self.assertIn("elektronik para", self.a["body"])

    def test_image_and_url(self):
        self.assertTrue(
            self.a["image"].startswith("https://image.cnnturk.com/")
        )
        self.assertTrue(self.a["url"].rstrip("/").endswith("-3499097"))

    def test_video_article(self):
        b = N.parse_article(_read("article-video.html"))
        self.assertEqual(b["author"], "HABER MERKEZİ")
        self.assertEqual(b["word_count"], 141)
        self.assertIn("BEŞİKTAŞ", b["title"])

    def test_galeri_article(self):
        b = N.parse_article(_read("article-galeri.html"))
        self.assertEqual(b["author"], "HABER MERKEZİ")
        self.assertEqual(b["word_count"], 410)
        self.assertIn("BENZİN", b["title"])

    def test_no_body(self):
        with self.assertRaises(ValueError):
            N.parse_article("<html><body>no article here</body></html>")


class TestServerValidation(unittest.TestCase):
    def test_bad_section_returns_error_json(self):
        out = json.loads(S.cnnturk_section_news(section="nope"))
        self.assertIn("error", out)
        self.assertIn("section must be one of", out["error"])

    def test_bad_limit_returns_error_json(self):
        out = json.loads(S.cnnturk_latest_news(limit=99))
        self.assertIn("error", out)

    def test_bad_category_returns_error_json(self):
        out = json.loads(S.cnnturk_latest_news(category="nope"))
        self.assertIn("error", out)

    def test_empty_article_returns_error_json(self):
        out = json.loads(S.cnnturk_get_article(""))
        self.assertIn("error", out)

    def test_list_sections(self):
        out = json.loads(S.cnnturk_list_sections())
        slugs = [s["slug"] for s in out["sections"]]
        self.assertEqual(len(slugs), 13)
        self.assertIn("turkiye", slugs)
        self.assertIn("ekonomi", slugs)
        self.assertIn("yesildoga", slugs)


class TestTrHelpers(unittest.TestCase):
    def test_tr_lower(self):
        self.assertEqual(N.tr_lower("İstanbul"), "istanbul")
        self.assertEqual(N.tr_lower("IĞDIR"), "ığdır")
        self.assertEqual(N.tr_lower("Şoför"), "şoför")


if __name__ == "__main__":
    unittest.main()
