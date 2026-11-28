"""Live tests for cnnturk_mcp — real requests to cnnturk.com.

Requires network + Chrome TLS impersonation (curl-cffi). The server
is polite by design (~0.8s between requests), so this file takes
~30s. Run: python -m pytest tests/test_live.py -v

Headlines change during the day; tests assert structure and sane
ranges, not exact titles.
"""
import unittest

from cnnturk_mcp import http as H
from cnnturk_mcp import news as N


class TestLiveBreaking(unittest.TestCase):
    def test_son_dakika(self):
        html_text = H.fetch_son_dakika_html()
        rows = N.parse_son_dakika(html_text)
        self.assertGreater(len(rows), 50)
        self.assertIn("cnnturk.com", rows[0]["url"])
        self.assertTrue(rows[0]["title"])
        self.assertIn("published_at", rows[0])

    def test_son_dakika_category(self):
        html_text = H.fetch_son_dakika_html("turkiye")
        rows = N.parse_son_dakika(html_text)
        self.assertGreater(len(rows), 5)
        self.assertTrue(all(r.get("section") == "turkiye" for r in rows))


class TestLiveSections(unittest.TestCase):
    def test_turkiye(self):
        html_text = H.fetch_section_html("turkiye")
        rows = N.parse_listing(html_text)
        self.assertGreater(len(rows), 20)
        self.assertIn("cnnturk.com", rows[0]["url"])

    def test_ekonomi(self):
        html_text = H.fetch_section_html("ekonomi")
        rows = N.parse_listing(html_text)
        self.assertGreater(len(rows), 20)

    def test_spor(self):
        html_text = H.fetch_section_html("spor")
        rows = N.parse_listing(html_text)
        self.assertGreater(len(rows), 10)

    def test_homepage(self):
        html_text = H.fetch_home_html()
        rows = N.parse_listing(html_text)
        self.assertGreater(len(rows), 50)
        self.assertIn("cnnturk.com", rows[0]["url"])


class TestLiveArticle(unittest.TestCase):
    def test_known_article(self):
        html_text = H.fetch_article_html(
            "https://www.cnnturk.com/ekonomi/"
            "tcmb-fintlixin-faaliyet-iznini-iptal-etti-3499097"
        )
        a = N.parse_article(html_text)
        self.assertIn("Fintlix", a["title"])
        self.assertEqual(a["author"], "AA")
        self.assertGreater(a["word_count"], 50)

    def test_bare_id_resolves(self):
        html_text = H.fetch_article_html("3499097")
        a = N.parse_article(html_text)
        self.assertIn("Fintlix", a["title"])

    def test_unknown_article_404(self):
        with self.assertRaises(H.CnnturkError):
            H.fetch_article_html(
                "https://www.cnnturk.com/turkiye/boyle-bir-haber-yok-0000000"
            )


class TestLiveHealth(unittest.TestCase):
    def test_health_ok(self):
        result = H.health_check()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["http_status"], 200)


if __name__ == "__main__":
    unittest.main()
