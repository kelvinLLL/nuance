# Source Strategy

Use an API-first pyramid:

1. `GitHub`
   Best for programming tools, frameworks, libraries, and developer infra.
   Good signals: stars, forks, watchers, recent push date, topics.

2. `Hacker News`
   Best for discovery spikes and "people are suddenly talking about this" validation.
   Good signals: score, comments, linked canonical URL.

3. `RSS`
   Best for curated editorial coverage in AI and psychology where raw repos alone are too narrow.
   Good signals: recency, repeated mentions across feeds, source reputation.

4. `Semantic Scholar / arXiv`
   Best for papers, methods, and benchmark-heavy AI or psychology items.

5. `HTML collection pages`
   Use only where APIs or feeds do not cover the space well enough.
   Keep extraction simple: collect links, preserve source page, avoid brittle DOM assumptions.

When adding a new source, decide first whether it improves:

- novelty detection
- durable-value detection
- domain coverage
- canonical entity matching

If it improves none of these, skip it.

