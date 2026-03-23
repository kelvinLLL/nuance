from __future__ import annotations

from pathlib import Path

from pipelines.models import EntityRecord
from pipelines.utils import ensure_dir, read_json, write_json


def load_entities(state_dir: Path) -> dict[str, EntityRecord]:
    payload = read_json(state_dir / "entities.json", default={})
    return {key: EntityRecord.from_dict(value) for key, value in payload.items()}


def save_entities(state_dir: Path, entities: dict[str, EntityRecord]) -> None:
    ensure_dir(state_dir)
    payload = {key: entity.to_dict() for key, entity in sorted(entities.items())}
    write_json(state_dir / "entities.json", payload)

