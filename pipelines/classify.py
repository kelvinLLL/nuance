from __future__ import annotations

from pipelines.models import Observation
from pipelines.utils import normalize_space


DOMAIN_KEYWORDS = {
    "ai": {
        "ai": 1.4,
        "llm": 2.5,
        "agent": 1.8,
        "model": 1.2,
        "inference": 1.2,
        "benchmark": 1.2,
        "hugging face": 1.5,
        "transformer": 1.4,
        "multimodal": 1.6,
        "dataset": 1.1,
        "diffusion": 1.4,
    },
    "programming": {
        "framework": 1.6,
        "library": 1.4,
        "developer": 1.2,
        "programming": 1.6,
        "typescript": 1.4,
        "python": 1.2,
        "javascript": 1.2,
        "docs": 1.0,
        "documentation": 1.2,
        "code": 0.8,
        "repository": 1.3,
        "static site": 1.4,
        "tooling": 1.2,
    },
    "psychology": {
        "psychology": 2.4,
        "mental health": 1.8,
        "behavior": 1.3,
        "therapy": 1.6,
        "cognition": 1.5,
        "cognitive": 1.4,
        "mindfulness": 1.4,
        "anxiety": 1.6,
        "depression": 1.6,
        "wellbeing": 1.2,
        "well-being": 1.2,
        "neuroscience": 1.4,
    },
}


def infer_kind(observation: Observation) -> str:
    if observation.kind_hint:
        return observation.kind_hint

    if observation.source == "github":
        return "repository"
    if observation.source in {"semantic-scholar", "arxiv"}:
        return "paper"

    text = normalize_space(
        " ".join(
            [
                observation.title.lower(),
                observation.summary.lower(),
                " ".join(tag.lower() for tag in observation.tags),
            ]
        )
    )
    if "framework" in text or "library" in text or "tool" in text:
        return "tool"
    if "paper" in text or "study" in text:
        return "paper"
    return "article"


def classify_domains(observation: Observation) -> list[str]:
    hint = observation.metadata.get("domain_hint")
    if isinstance(hint, str) and hint in DOMAIN_KEYWORDS:
        return [hint]

    text = normalize_space(
        " ".join(
            [
                observation.title.lower(),
                observation.summary.lower(),
                observation.url.lower(),
                " ".join(tag.lower() for tag in observation.tags),
                " ".join(str(value).lower() for value in observation.metadata.values() if isinstance(value, str)),
            ]
        )
    )

    scores = {domain: 0.0 for domain in DOMAIN_KEYWORDS}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        for keyword, weight in keywords.items():
            if keyword in text:
                scores[domain] += weight

    if observation.source == "github":
        scores["programming"] += 1.4
    if observation.source == "semantic-scholar":
        scores["ai"] += 0.7
        scores["psychology"] += 0.5
    if observation.source == "hacker-news":
        scores["programming"] += 0.5

    top_score = max(scores.values())
    if top_score <= 0:
        return ["programming"] if observation.source == "github" else ["ai"]

    threshold = max(1.0, top_score * 0.68)
    winners = [domain for domain, score in scores.items() if score >= threshold]
    return sorted(winners)

