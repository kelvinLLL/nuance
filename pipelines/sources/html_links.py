from __future__ import annotations

from html.parser import HTMLParser
from urllib.parse import urljoin
from datetime import date

from pipelines.models import Observation
from pipelines.sources.base import FetchResult
from pipelines.utils import normalize_space, safe_fetch_text


class LinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._href: str | None = None
        self._text_chunks: list[str] = []
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        attributes = dict(attrs)
        self._href = attributes.get("href")
        self._text_chunks = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text_chunks.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag != "a" or self._href is None:
            return
        text = normalize_space("".join(self._text_chunks))
        if text:
            self.links.append((text, self._href))
        self._href = None
        self._text_chunks = []


def extract_candidate_links(html_text: str, *, base_url: str, include_keywords: list[str], limit: int) -> list[tuple[str, str]]:
    parser = LinkCollector()
    parser.feed(html_text)
    collected = []
    seen = set()
    for text, href in parser.links:
        haystack = f"{text} {href}".lower()
        if include_keywords and not any(keyword.lower() in haystack for keyword in include_keywords):
            continue
        absolute_url = urljoin(base_url, href)
        if absolute_url in seen:
            continue
        seen.add(absolute_url)
        collected.append((text, absolute_url))
        if len(collected) >= limit:
            break
    return collected


def fetch_html_page(page: dict[str, str], snapshot_date: date) -> FetchResult:
    text, error = safe_fetch_text(page["url"])
    if error:
        return FetchResult(source=page["name"], errors=[error])

    links = extract_candidate_links(
        text,
        base_url=page["url"],
        include_keywords=page.get("include_keywords", []),
        limit=int(page.get("limit", 8)),
    )
    observations = [
        Observation(
            source="html",
            external_id=url,
            title=title,
            url=url,
            summary=f"Collected from {page['name']}.",
            observed_on=snapshot_date.isoformat(),
            signals={"engagement": 1.0},
            metadata={"domain_hint": page["domain"], "source_page": page["url"]},
            kind_hint="tool",
            tags=[page["name"], page["domain"]],
        )
        for title, url in links
    ]
    return FetchResult(source=page["name"], observations=observations)

