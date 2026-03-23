from __future__ import annotations

import json
import math
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


USER_AGENT = "novel-nuance/0.1 (+https://github.com/facebook/docusaurus)"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, payload: Any) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return cleaned or "item"


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def strip_html(value: str) -> str:
    extractor = _HTMLTextExtractor()
    extractor.feed(value)
    extractor.close()
    text = " ".join(extractor.parts)
    text = re.sub(r"<[^>\n]*>?", " ", text)
    return normalize_space(text)


def parse_iso_date(value: str | None) -> date | None:
    if not value:
        return None
    if len(value) == 10:
        return date.fromisoformat(value)
    normalized = value.replace("Z", "+00:00")
    return datetime.fromisoformat(normalized).date()


def parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    if len(value) == 10:
        return datetime.fromisoformat(value + "T00:00:00+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def daterange(end_date: date, days: int) -> list[date]:
    return [end_date - timedelta(days=offset) for offset in range(days)]


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def log_scale(value: float, divisor: float = 5.0) -> float:
    if value <= 0:
        return 0.0
    return clamp(math.log1p(value) / divisor)


def decay(days_old: int, half_life_days: float = 7.0) -> float:
    if days_old <= 0:
        return 1.0
    return clamp(0.5 ** (days_old / half_life_days))


def canonicalize_url(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    scheme = parsed.scheme or "https"
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip("/")
    if netloc == "github.com":
        parts = [piece for piece in path.split("/") if piece]
        if len(parts) >= 2:
            path = "/" + "/".join(parts[:2])
    if netloc in {"docusaurus.io", "www.docusaurus.io"} and path.startswith("/docs"):
        path = ""
    rebuilt = urllib.parse.urlunsplit((scheme, netloc, path, "", ""))
    return rebuilt.rstrip("/")


def github_repo_key(url: str) -> str | None:
    parsed = urllib.parse.urlsplit(url)
    if parsed.netloc.lower() != "github.com":
        return None
    parts = [piece for piece in parsed.path.split("/") if piece]
    if len(parts) < 2:
        return None
    return f"github:{parts[0].lower()}/{parts[1].lower()}"


def fetch_json(url: str, headers: dict[str, str] | None = None) -> Any:
    request_headers = {"User-Agent": USER_AGENT}
    if headers:
        request_headers.update(headers)
    request = urllib.request.Request(url, headers=request_headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_text(url: str, headers: dict[str, str] | None = None) -> str:
    request_headers = {"User-Agent": USER_AGENT}
    if headers:
        request_headers.update(headers)
    request = urllib.request.Request(url, headers=request_headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def safe_fetch_json(url: str, headers: dict[str, str] | None = None) -> tuple[Any | None, str | None]:
    try:
        return fetch_json(url, headers=headers), None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return None, str(exc)


def safe_fetch_text(url: str, headers: dict[str, str] | None = None) -> tuple[str | None, str | None]:
    try:
        return fetch_text(url, headers=headers), None
    except (urllib.error.URLError, TimeoutError, UnicodeDecodeError) as exc:
        return None, str(exc)
