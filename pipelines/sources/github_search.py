from __future__ import annotations

import os
import urllib.parse
from datetime import date

from pipelines.models import Observation
from pipelines.sources.base import FetchResult
from pipelines.source_catalog import github_queries
from pipelines.utils import safe_fetch_json


def fetch_github(snapshot_date: date) -> FetchResult:
    token = os.environ.get("GITHUB_TOKEN")
    headers = {
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    observations: list[Observation] = []
    errors: list[str] = []
    for entry in github_queries(snapshot_date):
        params = urllib.parse.urlencode(
            {
                "q": entry["query"],
                "sort": "stars",
                "order": "desc",
                "per_page": "6",
            }
        )
        payload, error = safe_fetch_json(f"https://api.github.com/search/repositories?{params}", headers=headers)
        if error:
            errors.append(f"{entry['domain']}: {error}")
            continue

        for item in payload.get("items", []):
            observations.append(
                Observation(
                    source="github",
                    external_id=item["full_name"],
                    title=item["name"],
                    url=item["html_url"],
                    summary=item.get("description") or "",
                    observed_on=snapshot_date.isoformat(),
                    signals={
                        "stars": float(item.get("stargazers_count", 0.0)),
                        "forks": float(item.get("forks_count", 0.0)),
                        "watchers": float(item.get("watchers_count", 0.0)),
                    },
                    metadata={
                        "domain_hint": entry["domain"],
                        "canonical_key": f"github:{item['full_name'].lower()}",
                        "pushed_at": item.get("pushed_at", "")[:10],
                        "full_name": item["full_name"],
                    },
                    kind_hint="repository",
                    tags=list(item.get("topics", [])),
                )
            )

    return FetchResult(source="github", observations=observations, errors=errors)

