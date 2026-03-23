from __future__ import annotations

import email.utils
import html
import xml.etree.ElementTree as ET
from datetime import date

from pipelines.models import Observation
from pipelines.sources.base import FetchResult
from pipelines.utils import normalize_space, safe_fetch_text, strip_html


def parse_rss_entries(
    xml_text: str,
    *,
    source_name: str,
    domain: str,
    feed_url: str,
    snapshot_date: date,
    limit: int = 8,
) -> list[Observation]:
    root = ET.fromstring(xml_text)
    items = root.findall(".//item")
    observations = []
    for item in items[:limit]:
        title = normalize_space(item.findtext("title", default="Untitled"))
        link = normalize_space(item.findtext("link", default=feed_url))
        description = strip_html(html.unescape(item.findtext("description", default="")))
        published_at = item.findtext("pubDate")
        if published_at:
            parsed = email.utils.parsedate_to_datetime(published_at)
            published_at = parsed.date().isoformat()
        observations.append(
            Observation(
                source="rss",
                external_id=link,
                title=title,
                url=link,
                summary=description[:280],
                observed_on=snapshot_date.isoformat(),
                published_at=published_at,
                signals={"engagement": float(max(1, len(title.split()) + len(description.split()) // 25))},
                metadata={"domain_hint": domain, "feed_name": source_name},
                kind_hint="article",
                tags=[source_name, domain],
            )
        )
    return observations


def fetch_rss_feed(feed: dict[str, str], snapshot_date: date) -> FetchResult:
    text, error = safe_fetch_text(feed["url"])
    if error:
        return FetchResult(source=feed["name"], errors=[error])
    try:
        observations = parse_rss_entries(
            text,
            source_name=feed["name"],
            domain=feed["domain"],
            feed_url=feed["url"],
            snapshot_date=snapshot_date,
        )
        return FetchResult(source=feed["name"], observations=observations)
    except ET.ParseError as exc:
        return FetchResult(source=feed["name"], errors=[str(exc)])
