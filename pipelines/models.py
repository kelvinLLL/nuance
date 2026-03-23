from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Observation:
    source: str
    external_id: str
    title: str
    url: str
    summary: str
    observed_on: str
    published_at: str | None = None
    signals: dict[str, float] = field(default_factory=dict)
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    kind_hint: str | None = None
    domains: list[str] = field(default_factory=list)
    heat: float = 0.0
    canonical_key: str | None = None

    def observation_id(self) -> str:
        return f"{self.source}:{self.external_id}:{self.observed_on}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "external_id": self.external_id,
            "title": self.title,
            "url": self.url,
            "summary": self.summary,
            "observed_on": self.observed_on,
            "published_at": self.published_at,
            "signals": self.signals,
            "tags": self.tags,
            "metadata": self.metadata,
            "kind_hint": self.kind_hint,
            "domains": self.domains,
            "heat": self.heat,
            "canonical_key": self.canonical_key,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Observation":
        return cls(
            source=payload["source"],
            external_id=payload["external_id"],
            title=payload["title"],
            url=payload["url"],
            summary=payload.get("summary", ""),
            observed_on=payload["observed_on"],
            published_at=payload.get("published_at"),
            signals=dict(payload.get("signals", {})),
            tags=list(payload.get("tags", [])),
            metadata=dict(payload.get("metadata", {})),
            kind_hint=payload.get("kind_hint"),
            domains=list(payload.get("domains", [])),
            heat=float(payload.get("heat", 0.0)),
            canonical_key=payload.get("canonical_key"),
        )


@dataclass
class EntityRecord:
    entity_id: str
    slug: str
    title: str
    canonical_key: str
    canonical_url: str
    summary: str
    kind: str
    domains: list[str]
    first_seen_on: str
    last_seen_on: str
    observations: list[Observation] = field(default_factory=list)
    seen_observation_ids: list[str] = field(default_factory=list)
    daily_heat: dict[str, float] = field(default_factory=dict)
    daily_mentions: dict[str, int] = field(default_factory=dict)
    source_names: list[str] = field(default_factory=list)
    scores: dict[str, float] = field(default_factory=dict)

    def add_observation(self, observation: Observation) -> None:
        observation_id = observation.observation_id()
        if observation_id in self.seen_observation_ids:
            return

        self.observations.append(observation)
        self.seen_observation_ids.append(observation_id)
        self.last_seen_on = max(self.last_seen_on, observation.observed_on)
        self.first_seen_on = min(self.first_seen_on, observation.observed_on)
        self.daily_heat[observation.observed_on] = round(
            self.daily_heat.get(observation.observed_on, 0.0) + observation.heat,
            4,
        )
        self.daily_mentions[observation.observed_on] = self.daily_mentions.get(observation.observed_on, 0) + 1
        if observation.source not in self.source_names:
            self.source_names.append(observation.source)

        preferred_summary = str(observation.metadata.get("entity_summary", "")).strip()
        preferred_title = str(observation.metadata.get("entity_title", "")).strip()
        if preferred_summary:
            self.summary = preferred_summary
        elif len(observation.summary) > len(self.summary):
            self.summary = observation.summary

        if preferred_title:
            self.title = preferred_title
        elif not self.title.strip():
            self.title = observation.title

        if observation.domains:
            combined = sorted(set(self.domains + observation.domains))
            self.domains = combined

    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "slug": self.slug,
            "title": self.title,
            "canonical_key": self.canonical_key,
            "canonical_url": self.canonical_url,
            "summary": self.summary,
            "kind": self.kind,
            "domains": self.domains,
            "first_seen_on": self.first_seen_on,
            "last_seen_on": self.last_seen_on,
            "observations": [observation.to_dict() for observation in self.observations],
            "seen_observation_ids": self.seen_observation_ids,
            "daily_heat": self.daily_heat,
            "daily_mentions": self.daily_mentions,
            "source_names": self.source_names,
            "scores": self.scores,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "EntityRecord":
        return cls(
            entity_id=payload["entity_id"],
            slug=payload["slug"],
            title=payload["title"],
            canonical_key=payload["canonical_key"],
            canonical_url=payload["canonical_url"],
            summary=payload.get("summary", ""),
            kind=payload["kind"],
            domains=list(payload.get("domains", [])),
            first_seen_on=payload["first_seen_on"],
            last_seen_on=payload["last_seen_on"],
            observations=[Observation.from_dict(item) for item in payload.get("observations", [])],
            seen_observation_ids=list(payload.get("seen_observation_ids", [])),
            daily_heat=dict(payload.get("daily_heat", {})),
            daily_mentions=dict(payload.get("daily_mentions", {})),
            source_names=list(payload.get("source_names", [])),
            scores=dict(payload.get("scores", {})),
        )
