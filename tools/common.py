"""Small standard-library helpers for the offline specification tools."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


class DuplicateKeyError(ValueError):
    pass


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate key: {key}")
        result[key] = value
    return result


def load_data(path: Path) -> Any:
    """Load the repository's JSON-compatible YAML subset with duplicate rejection."""
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs)


def dump_data(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def spec_files() -> list[Path]:
    return sorted((ROOT / "spec").glob("*.yaml"))


def walk(value: Any, path: tuple[str, ...] = ()):
    yield path, value
    if isinstance(value, dict):
        for key, child in value.items():
            yield from walk(child, path + (str(key),))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk(child, path + (str(index),))


def definition_rows(modules: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def add_fields(domain: str, fields: Any, family: str = "") -> None:
        if not isinstance(fields, dict):
            return
        for name, value in fields.items():
            if not isinstance(value, dict):
                continue
            row = {"domain": domain, "family": family, "field": name, **value}
            rows.append(row)

    memory = modules.get("memory", {}).get("memory", {})
    add_fields("memory", memory.get("fields"))
    midi = modules.get("memory-midi", modules.get("midi", {})).get("memory_midi", {})
    add_fields("memory-midi", midi.get("fields"))
    assignments = modules.get("assignments", {}).get("assignments", {})
    add_fields("assignment", assignments.get("fields"))
    system = modules.get("system", {}).get("area", {})
    add_fields("system", system.get("fields"))
    effects = modules.get("effects", {}).get("fx_params", {})
    for family, fields in effects.items():
        add_fields("effect", fields, family)
    return rows


def finding_data() -> dict[str, Any]:
    return load_data(ROOT / "findings" / "index.yaml")


def evidence_data() -> dict[str, Any]:
    return load_data(ROOT / "findings" / "evidence.yaml")
