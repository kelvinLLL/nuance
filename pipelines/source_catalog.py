from __future__ import annotations

from datetime import date, timedelta


def github_queries(snapshot_date: date) -> list[dict[str, str]]:
    start = (snapshot_date - timedelta(days=30)).isoformat()
    return [
        {
            "domain": "ai",
            "query": f"topic:llm stars:>80 pushed:>={start}",
        },
        {
            "domain": "ai",
            "query": f"topic:ai-agent stars:>40 pushed:>={start}",
        },
        {
            "domain": "programming",
            "query": f"topic:developer-tools stars:>80 pushed:>={start}",
        },
        {
            "domain": "programming",
            "query": f"topic:documentation stars:>50 pushed:>={start}",
        },
        {
            "domain": "programming",
            "query": f"topic:static-site-generator stars:>50 pushed:>={start}",
        },
        {
            "domain": "psychology",
            "query": f"topic:psychology stars:>10 pushed:>={start}",
        },
    ]


RSS_FEEDS = [
    {
        "name": "Hugging Face Blog",
        "domain": "ai",
        "url": "https://huggingface.co/blog/feed.xml",
    },
    {
        "name": "GitHub Engineering",
        "domain": "programming",
        "url": "https://github.blog/engineering/feed/",
    },
    {
        "name": "PsyPost",
        "domain": "psychology",
        "url": "https://www.psypost.org/feed/",
    },
]


HTML_PAGES = [
    {
        "name": "LibHunt Documentation",
        "domain": "programming",
        "url": "https://www.libhunt.com/topic/documentation",
        "include_keywords": ["documentation", "docs", "framework", "generator"],
        "limit": 10,
    }
]

