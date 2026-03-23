from __future__ import annotations

from dataclasses import dataclass, field

from pipelines.models import Observation


@dataclass
class FetchResult:
    source: str
    observations: list[Observation] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

