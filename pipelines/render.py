from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

from pipelines.models import EntityRecord
from pipelines.utils import ensure_dir, strip_html, write_json


DOMAIN_LABELS = {
    "ai": "AI",
    "programming": "Programming",
    "psychology": "Psychology",
    "overall": "Overall",
}


def _board_doc(title: str, slug: str, endpoint: str, intro: str) -> str:
    return f"""---
title: {_yaml_string(title)}
slug: {_yaml_string(slug)}
sidebar_position: 1
---

import TrendBoard from '@site/src/components/TrendBoard';

{intro}

<TrendBoard endpoint="{endpoint}" />
"""


def _yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _html_link(url: str, label: str | None = None) -> str:
    safe_url = html.escape(url, quote=True)
    safe_label = html.escape(label or url)
    return f'<a href="{safe_url}">{safe_label}</a>'


def _item_doc(entity: EntityRecord) -> str:
    safe_summary = strip_html(entity.summary)
    timeline_rows = "\n".join(
        f"| {day} | {entity.daily_heat[day]:.2f} | {entity.daily_mentions.get(day, 0)} |"
        for day in sorted(entity.daily_heat.keys(), reverse=True)
    )
    source_lines = "\n".join(
        f"- `{observation.observed_on}` `{observation.source}` {_html_link(observation.url, strip_html(observation.title))}"
        for observation in sorted(entity.observations, key=lambda item: (item.observed_on, item.source), reverse=True)
    )
    domains = ", ".join(entity.domains)

    return f"""---
title: {_yaml_string(entity.title)}
slug: {_yaml_string(f"/items/{entity.slug}")}
---

> Kind: `{entity.kind}`  
> Domains: `{domains}`  
> First seen: `{entity.first_seen_on}`  
> Last seen: `{entity.last_seen_on}`

{_html_link(entity.canonical_url)}

## Why it matters

{safe_summary}

## Scores

- `New & Fancy`: **{entity.scores['new_fancy']:.2f}**
- `Proven & Rising`: **{entity.scores['proven_rising']:.2f}**
- `Freshness`: **{entity.scores['freshness']:.2f}**
- `Authority`: **{entity.scores['authority']:.2f}**
- `Momentum`: **{entity.scores['momentum']:.2f}**

## Signal Timeline

| Date | Heat | Mentions |
| --- | ---: | ---: |
{timeline_rows}

## Source Trail

{source_lines}
"""


def _methodology_doc() -> str:
    return """---
title: "Methodology"
slug: "/methodology"
sidebar_position: 99
---

# Methodology

Novel Nuance keeps two parallel rankings:

- `New & Fancy`: favor recent discoveries, freshness, and cross-source surprise.
- `Proven & Rising`: favor authority, staying power, and renewed momentum.

The implementation borrows four product patterns:

- `Exploding Topics`: use multiple weak signals instead of one viral spike.
- `Futurepedia`: keep item pages explainable instead of dumping raw links.
- `LibHunt`: score developer tools with context, not stars alone.
- `Docusaurus`: ship the result as browsable docs, not just raw JSON.

The pipeline stores daily observations, preserves first-seen dates, and recalculates scores from rolling windows so the rankings can refresh incrementally.
"""


def write_generated_site(
    generated_dir: Path,
    snapshot_date: date,
    overview_payload: dict,
    domain_payloads: dict[str, dict],
    entity_payloads: dict[str, dict],
) -> None:
    docs_dir = generated_dir / "docs"
    api_dir = generated_dir / "api"
    ensure_dir(docs_dir / "domains")
    ensure_dir(docs_dir / "items")
    ensure_dir(docs_dir / "daily")
    ensure_dir(api_dir / "overview")
    ensure_dir(api_dir / "domains")
    ensure_dir(api_dir / "items")
    ensure_dir(api_dir / "snapshots")

    (docs_dir / "home.mdx").write_text(
        _board_doc(
            title="Novel Nuance",
            slug="/",
            endpoint="/api/overview/latest.json",
            intro="A daily field guide to interesting, high-value things worth noticing right now.",
        ),
        encoding="utf-8",
    )

    for domain, payload in domain_payloads.items():
        (docs_dir / "domains" / f"{domain}.mdx").write_text(
            _board_doc(
                title=DOMAIN_LABELS[domain],
                slug=f"/domains/{domain}",
                endpoint=f"/api/domains/{domain}.json",
                intro=f"The latest `{DOMAIN_LABELS[domain]}` watchlist, split into short-term novelty and durable rise.",
            ),
            encoding="utf-8",
        )
        write_json(api_dir / "domains" / f"{domain}.json", payload)

    latest_daily_doc = _board_doc(
        title=f"Daily Snapshot {snapshot_date.isoformat()}",
        slug="/daily/latest",
        endpoint=f"/api/snapshots/{snapshot_date.isoformat()}.json",
        intro="Today’s snapshot, with the exact ranking state that generated this site build.",
    )
    (docs_dir / "daily" / "latest.mdx").write_text(latest_daily_doc, encoding="utf-8")
    (docs_dir / "daily" / f"{snapshot_date.isoformat()}.mdx").write_text(
        _board_doc(
            title=f"Daily Snapshot {snapshot_date.isoformat()}",
            slug=f"/daily/{snapshot_date.isoformat()}",
            endpoint=f"/api/snapshots/{snapshot_date.isoformat()}.json",
            intro="A preserved snapshot page for this specific day.",
        ),
        encoding="utf-8",
    )

    for slug, payload in entity_payloads.items():
        entity = payload["_entity_record"]
        (docs_dir / "items" / f"{slug}.md").write_text(_item_doc(entity), encoding="utf-8")
        write_json(api_dir / "items" / f"{slug}.json", payload["public"])

    (docs_dir / "methodology.mdx").write_text(_methodology_doc(), encoding="utf-8")
    write_json(api_dir / "overview" / "latest.json", overview_payload)
    write_json(api_dir / "snapshots" / f"{snapshot_date.isoformat()}.json", overview_payload)
    write_json(api_dir / "snapshot-latest.json", overview_payload)

    write_json(
        docs_dir / "items" / "_category_.json",
        {
            "label": "Items",
            "position": 20,
            "link": {
                "type": "generated-index",
                "title": "Tracked Items",
                "slug": "/items",
            },
        },
    )
    write_json(
        docs_dir / "daily" / "_category_.json",
        {
            "label": "Daily",
            "position": 30,
            "link": {
                "type": "generated-index",
                "title": "Daily Snapshots",
                "slug": "/daily",
            },
        },
    )
