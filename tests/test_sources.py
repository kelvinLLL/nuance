from __future__ import annotations

import unittest
from datetime import date

from pipelines.sources.html_links import extract_candidate_links
from pipelines.sources.rss_feed import parse_rss_entries


class SourceParsingTest(unittest.TestCase):
    def test_extract_candidate_links_filters_and_resolves_urls(self) -> None:
        html = """
        <html><body>
          <a href="/tools/docusaurus">Docusaurus documentation generator</a>
          <a href="/tools/noise">Random thing</a>
        </body></html>
        """
        links = extract_candidate_links(
            html,
            base_url="https://example.com/topic/docs",
            include_keywords=["docs", "generator"],
            limit=5,
        )
        self.assertEqual(links, [("Docusaurus documentation generator", "https://example.com/tools/docusaurus")])

    def test_parse_rss_entries_creates_observations(self) -> None:
        xml = """
        <rss><channel>
          <item>
            <title>Why Docusaurus works well for docs</title>
            <link>https://example.com/docusaurus</link>
            <description>Docs can feel like a frontend product.</description>
            <pubDate>Sun, 22 Mar 2026 10:00:00 GMT</pubDate>
          </item>
        </channel></rss>
        """
        items = parse_rss_entries(
            xml,
            source_name="Example Feed",
            domain="programming",
            feed_url="https://example.com/feed.xml",
            snapshot_date=date(2026, 3, 23),
        )
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Why Docusaurus works well for docs")
        self.assertEqual(items[0].metadata["domain_hint"], "programming")

    def test_parse_rss_entries_strips_malformed_html_fragments(self) -> None:
        xml = """
        <rss><channel>
          <item>
            <title>Malformed summary example</title>
            <link>https://example.com/malformed</link>
            <description><![CDATA[<p>Useful summary.</p><p>The post <a href="https://example.com/post">Broken]]></description>
          </item>
        </channel></rss>
        """
        items = parse_rss_entries(
            xml,
            source_name="Example Feed",
            domain="programming",
            feed_url="https://example.com/feed.xml",
            snapshot_date=date(2026, 3, 23),
        )
        self.assertEqual(items[0].summary, "Useful summary. The post Broken")
        self.assertNotIn("<", items[0].summary)


if __name__ == "__main__":
    unittest.main()
