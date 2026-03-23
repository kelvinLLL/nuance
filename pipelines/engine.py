from __future__ import annotations

import hashlib
from datetime import date
from pathlib import Path

from pipelines.classify import classify_domains, infer_kind
from pipelines.models import EntityRecord, Observation
from pipelines.render import write_generated_site
from pipelines.scoring import observation_heat, score_entity
from pipelines.source_catalog import HTML_PAGES, RSS_FEEDS
from pipelines.sources.github_search import fetch_github
from pipelines.sources.hacker_news import fetch_hacker_news
from pipelines.sources.html_links import fetch_html_page
from pipelines.sources.rss_feed import fetch_rss_feed
from pipelines.storage import load_entities, save_entities
from pipelines.utils import canonicalize_url, github_repo_key, read_json, slugify, write_json


def load_fixture_observations(fixtures_path: Path, snapshot_date: date) -> list[Observation]:
    payload = read_json(fixtures_path, default=[])
    observations = []
    for item in payload:
        observation = Observation.from_dict(
            {
                **item,
                "observed_on": item.get("observed_on", snapshot_date.isoformat()),
            }
        )
        observations.append(observation)
    return observations


def canonical_key_for_observation(observation: Observation) -> str:
    if observation.canonical_key:
        return observation.canonical_key

    override = observation.metadata.get("canonical_key")
    if isinstance(override, str) and override:
        return override

    repo_key = github_repo_key(observation.url)
    if repo_key:
        return repo_key

    return canonicalize_url(observation.url).lower()


def entity_id_for_key(canonical_key: str) -> str:
    return hashlib.sha1(canonical_key.encode("utf-8")).hexdigest()[:12]


def merge_observations(entities: dict[str, EntityRecord], observations: list[Observation], snapshot_date: date) -> dict[str, EntityRecord]:
    for observation in observations:
        observation.domains = classify_domains(observation)
        observation.kind_hint = infer_kind(observation)
        observation.heat = observation_heat(observation, snapshot_date)
        canonical_key = canonical_key_for_observation(observation)
        observation.canonical_key = canonical_key

        entity = entities.get(canonical_key)
        if entity is None:
            title = observation.metadata.get("entity_title") or observation.title
            summary = observation.metadata.get("entity_summary") or observation.summary
            canonical_url = observation.metadata.get("canonical_url") or canonicalize_url(observation.url)
            entity = EntityRecord(
                entity_id=entity_id_for_key(canonical_key),
                slug=slugify(title),
                title=title,
                canonical_key=canonical_key,
                canonical_url=canonical_url,
                summary=summary,
                kind=observation.kind_hint or "article",
                domains=observation.domains,
                first_seen_on=observation.observed_on,
                last_seen_on=observation.observed_on,
            )
            entities[canonical_key] = entity

        entity.add_observation(observation)

    return entities


def summarize_entity(entity: EntityRecord) -> dict:
    return {
        "entity_id": entity.entity_id,
        "slug": entity.slug,
        "title": entity.title,
        "summary": entity.summary,
        "kind": entity.kind,
        "domains": entity.domains,
        "canonical_url": entity.canonical_url,
        "first_seen_on": entity.first_seen_on,
        "last_seen_on": entity.last_seen_on,
        "scores": entity.scores,
        "source_names": entity.source_names,
    }


def build_rankings(entities: dict[str, EntityRecord], snapshot_date: date) -> tuple[dict, dict[str, dict], dict[str, dict]]:
    overall = {"new_fancy": [], "proven_rising": []}
    domains = {domain: {"new_fancy": [], "proven_rising": []} for domain in ("ai", "programming", "psychology")}
    items = {}

    for entity in entities.values():
        entity.scores = score_entity(entity, snapshot_date)
        summary = summarize_entity(entity)

        overall["new_fancy"].append(summary)
        overall["proven_rising"].append(summary)
        for domain in entity.domains:
            if domain in domains:
                domains[domain]["new_fancy"].append(summary)
                domains[domain]["proven_rising"].append(summary)

        items[entity.slug] = {
            "_entity_record": entity,
            "public": {
                **summary,
                "daily_heat": entity.daily_heat,
                "daily_mentions": entity.daily_mentions,
            },
        }

    for bucket in (overall, *domains.values()):
        bucket["new_fancy"] = sorted(bucket["new_fancy"], key=lambda item: item["scores"]["new_fancy"], reverse=True)
        bucket["proven_rising"] = sorted(bucket["proven_rising"], key=lambda item: item["scores"]["proven_rising"], reverse=True)

    overview_payload = {
        "snapshot_date": snapshot_date.isoformat(),
        "overview": overall,
        "domains": domains,
    }
    domain_payloads = {
        domain: {
            "snapshot_date": snapshot_date.isoformat(),
            "domain": domain,
            "label": domain.title() if domain != "ai" else "AI",
            **payload,
        }
        for domain, payload in domains.items()
    }
    return overview_payload, domain_payloads, items


def collect_live_observations(snapshot_date: date) -> tuple[list[Observation], list[dict[str, object]]]:
    results = [fetch_github(snapshot_date), fetch_hacker_news(snapshot_date)]
    results.extend(fetch_rss_feed(feed, snapshot_date) for feed in RSS_FEEDS)
    results.extend(fetch_html_page(page, snapshot_date) for page in HTML_PAGES)

    observations: list[Observation] = []
    errors: list[dict[str, object]] = []
    for result in results:
        observations.extend(result.observations)
        if result.errors:
            errors.append({"source": result.source, "errors": result.errors})
    return observations, errors


def run_pipeline(workspace: Path, snapshot_date: date, fixtures_path: Path | None = None) -> dict:
    state_dir = workspace / "data" / "state"
    raw_dir = workspace / "data" / "raw"
    normalized_dir = workspace / "data" / "normalized"
    rankings_dir = workspace / "data" / "rankings"
    generated_dir = workspace / "generated"

    entities = load_entities(state_dir)
    if fixtures_path is None:
        observations, errors = collect_live_observations(snapshot_date)
    else:
        observations = load_fixture_observations(fixtures_path, snapshot_date)
        errors = []

    write_json(raw_dir / f"{snapshot_date.isoformat()}.json", [item.to_dict() for item in observations])
    if errors:
        write_json(raw_dir / f"{snapshot_date.isoformat()}-errors.json", errors)
    entities = merge_observations(entities, observations, snapshot_date)
    overview_payload, domain_payloads, items = build_rankings(entities, snapshot_date)

    save_entities(state_dir, entities)
    write_json(
        normalized_dir / f"{snapshot_date.isoformat()}.json",
        {key: entity.to_dict() for key, entity in entities.items()},
    )
    write_json(rankings_dir / f"{snapshot_date.isoformat()}.json", overview_payload)
    write_generated_site(generated_dir, snapshot_date, overview_payload, domain_payloads, items)
    return overview_payload
