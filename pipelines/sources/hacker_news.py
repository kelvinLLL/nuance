from __future__ import annotations

from datetime import date

from pipelines.models import Observation
from pipelines.sources.base import FetchResult
from pipelines.utils import safe_fetch_json, strip_html


def fetch_hacker_news(snapshot_date: date, limit: int = 30) -> FetchResult:
    story_ids, error = safe_fetch_json("https://hacker-news.firebaseio.com/v0/topstories.json")
    if error:
        return FetchResult(source="hacker-news", errors=[error])

    observations: list[Observation] = []
    errors: list[str] = []
    for story_id in story_ids[:limit]:
        payload, item_error = safe_fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
        if item_error:
            errors.append(item_error)
            continue
        if payload.get("type") != "story":
            continue

        url = payload.get("url") or f"https://news.ycombinator.com/item?id={payload['id']}"
        observations.append(
            Observation(
                source="hacker-news",
                external_id=str(payload["id"]),
                title=payload.get("title", "Untitled"),
                url=url,
                summary=strip_html(payload.get("text") or "")[:280],
                observed_on=snapshot_date.isoformat(),
                signals={
                    "score": float(payload.get("score", 0.0)),
                    "comments": float(payload.get("descendants", 0.0)),
                },
                metadata={},
                kind_hint="article",
                tags=["hacker-news"],
            )
        )

    return FetchResult(source="hacker-news", observations=observations, errors=errors)
