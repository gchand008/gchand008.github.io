"""Check local navigation, metadata and safe external link attributes."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import unittest

ROOT = Path(__file__).resolve().parent

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.headings = []
        self.main_count = 0
        self.canonical = False

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a":
            self.links.append(attrs)
        if tag == "h1":
            self.headings.append(attrs)
        if tag == "main":
            self.main_count += 1
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href") == "https://gchand008.github.io/"

class SiteChecks(unittest.TestCase):
    def test_navigation_and_metadata(self):
        page = Page()
        page.feed((ROOT / "index.html").read_text(encoding="utf-8-sig"))
        self.assertEqual(len(page.headings), 1)
        self.assertEqual(page.main_count, 1)
        self.assertTrue(page.canonical)
        for attrs in page.links:
            href = attrs.get("href", "")
            if href.startswith("#"):
                self.assertIn(href[1:], page.ids)
            elif href:
                self.assertEqual(urlparse(href).scheme, "https")
            if attrs.get("target") == "_blank":
                self.assertTrue({"noopener", "noreferrer"} <= set(attrs.get("rel", "").split()))

if __name__ == "__main__":
    unittest.main()
