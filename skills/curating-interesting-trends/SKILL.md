---
name: curating-interesting-trends
description: Use when discovering, ranking, and refreshing interesting high-value items across AI, programming, or psychology, especially when Codex must combine multiple sources, preserve incremental history, maintain heat rankings, and publish the result as a Docusaurus docs site.
---

# Curating Interesting Trends

## Overview

Build and maintain a daily-updating discovery system for "interesting, high-value things" instead of a one-shot scraper.
Use it when the output should feel editorial, explainable, and browsable in docs form, with separate rankings for novelty and durable value.

## Core Workflow

1. Inspect the current workspace before adding anything.
2. Prefer public APIs and feeds first; add HTML scraping only where API coverage is weak.
3. Normalize every fetched item into an entity with a stable canonical key.
4. Keep two ranking lenses:
   - `New & Fancy`: recent, surprising, worth clicking now.
   - `Proven & Rising`: established but still gaining attention.
5. Store incremental history by day so rankings can be recomputed from rolling windows.
6. Publish both `Markdown/MDX` and `JSON`.
7. Use `Docusaurus` as the presentation layer so the result is a browsable knowledge product, not a terminal dump.

## Recommended Layout

Use this shape unless the existing repo already has a better equivalent:

```text
data/
  raw/            # raw observations per day
  normalized/     # normalized entities per snapshot
  rankings/       # ranking snapshots per day
  state/          # persistent entity history and dedupe state
generated/
  docs/           # MDX/Markdown for Docusaurus
  api/            # JSON for dashboards/components
pipelines/
  sources/        # GitHub, Hacker News, RSS, HTML collectors
  classify/       # domain labeling and dedupe logic
  scoring/        # ranking formulas and windows
site/             # Docusaurus site
```

## Source Strategy

Read `references/source-strategy.md` when choosing or expanding sources.

Default ordering:

1. GitHub search for repos and developer tools.
2. Hacker News for discussion and discovery spikes.
3. RSS feeds for curated editorial sources.
4. Semantic Scholar or arXiv for research-heavy coverage.
5. HTML collection pages only for gaps the other sources miss.

Do not start with brittle scraping when a stable API or feed exists.

## Ranking Rules

Read `references/ranking-playbook.md` before changing scoring.

Non-negotiable rules:

- Keep `New & Fancy` and `Proven & Rising` separate.
- Preserve `first_seen_on`, `last_seen_on`, `daily_heat`, and `daily_mentions`.
- Prefer canonical entity titles over article headlines during merge.
- Make item pages explain why the thing matters now.

## Benchmark

Use `scripts/docusaurus_benchmark.py` after meaningful changes.

The benchmark is intentionally simple:

- Feed the pipeline a fixture or live snapshot that contains `Docusaurus`.
- Confirm it lands in the `programming` rankings.
- Confirm the item page keeps the canonical entity name `Docusaurus`, not a discussion headline.

If this benchmark fails, do not trust the entity merge logic.

## Output Standard

The final artifact should include:

- Daily docs pages that a human can browse.
- JSON snapshots that a component can render.
- Stable item detail pages.
- A methodology page explaining why scores move.

The project should feel closer to an editorial watchlist than a raw scraper dashboard.
