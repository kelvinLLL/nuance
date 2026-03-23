from __future__ import annotations

from datetime import date, timedelta

from pipelines.models import EntityRecord, Observation
from pipelines.utils import clamp, decay, log_scale, parse_iso_date


def observation_heat(observation: Observation, snapshot_date: date) -> float:
    signals = observation.signals

    if observation.source == "github":
        stars = float(signals.get("stars", 0.0))
        forks = float(signals.get("forks", 0.0))
        watchers = float(signals.get("watchers", 0.0))
        pushed_at = parse_iso_date(observation.metadata.get("pushed_at"))
        freshness_bonus = 0.0
        if pushed_at:
            freshness_bonus = 2.0 * decay((snapshot_date - pushed_at).days, half_life_days=14)
        return round((0.75 * log_scale(stars, divisor=3.5) + 0.25 * log_scale(forks + watchers, divisor=3.6)) * 8 + freshness_bonus, 4)

    if observation.source == "hacker-news":
        score = float(signals.get("score", 0.0))
        comments = float(signals.get("comments", 0.0))
        return round((log_scale(score, divisor=2.8) + 0.7 * log_scale(comments, divisor=2.6)) * 7, 4)

    if observation.source == "semantic-scholar":
        citations = float(signals.get("citations", 0.0))
        influential = float(signals.get("influential_citations", 0.0))
        return round((0.8 * log_scale(citations, divisor=3.1) + 0.9 * log_scale(influential, divisor=2.7)) * 7, 4)

    if observation.source == "rss":
        return round(4.5 + 1.8 * log_scale(float(signals.get("engagement", 1.0)), divisor=2.5), 4)

    if observation.source == "html":
        return round(4.0 + 1.2 * log_scale(float(signals.get("engagement", 1.0)), divisor=2.5), 4)

    return round(4.0 + 2.0 * log_scale(float(signals.get("engagement", 1.0)), divisor=2.6), 4)


def rolling_sum(values: dict[str, float], end_date: date, days: int) -> float:
    total = 0.0
    for offset in range(days):
        current = (end_date - timedelta(days=offset)).isoformat()
        total += float(values.get(current, 0.0))
    return total


def streak_days(entity: EntityRecord, snapshot_date: date) -> int:
    streak = 0
    cursor = snapshot_date
    while entity.daily_mentions.get(cursor.isoformat(), 0) > 0:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def score_entity(entity: EntityRecord, snapshot_date: date) -> dict[str, float]:
    total_heat = sum(entity.daily_heat.values())
    recent_7 = rolling_sum(entity.daily_heat, snapshot_date, 7)
    previous_7 = rolling_sum(entity.daily_heat, snapshot_date - timedelta(days=7), 7)
    recent_30 = rolling_sum(entity.daily_heat, snapshot_date, 30)
    age_days = max((snapshot_date - date.fromisoformat(entity.first_seen_on)).days, 0)
    since_latest_days = max((snapshot_date - date.fromisoformat(entity.last_seen_on)).days, 0)

    freshness = decay(since_latest_days, half_life_days=7)
    novelty = clamp(1 - (age_days / 45.0))
    authority = clamp(log_scale(total_heat, divisor=3.3))
    multi_source = clamp(len(entity.source_names) / 4.0)
    stability = clamp(streak_days(entity, snapshot_date) / 7.0)
    recent_heat = clamp(log_scale(recent_7, divisor=2.8))
    rising = clamp((recent_7 + 1.0) / (previous_7 + 1.0) / 2.4)
    long_term_presence = clamp(log_scale(recent_30, divisor=3.0))

    new_fancy = 100 * (
        0.34 * novelty
        + 0.23 * freshness
        + 0.18 * multi_source
        + 0.25 * recent_heat
    )
    proven_rising = 100 * (
        0.28 * authority
        + 0.18 * stability
        + 0.22 * rising
        + 0.17 * multi_source
        + 0.15 * long_term_presence
    )

    return {
        "new_fancy": round(new_fancy, 2),
        "proven_rising": round(proven_rising, 2),
        "freshness": round(freshness * 100, 2),
        "momentum": round(rising * 100, 2),
        "authority": round(authority * 100, 2),
    }

