from __future__ import annotations

import json
from pathlib import Path

from app.core.models import Element, Recipe
from app.utils.paths import get_config_path


class ConfigSaverError(Exception):
    """JSON kaydetme katmaninda olusan hatalar."""


def save_elements(elements: list[Element]) -> None:
    data = {
        "elements": [
            {
                "key": e.key,
                "display_name": e.display_name,
                "active": e.active,
                "purity": e.purity,
                "aliases": e.aliases,
                "unit": e.unit,
            }
            for e in elements
        ]
    }
    _write_config("element_definitions.json", data)


def save_recipes(recipes: list[Recipe]) -> None:
    data = {
        "recipes": [
            {
                "code": r.code,
                "display_name": r.display_name,
                "aliases": r.aliases,
                "targets": r.targets,
            }
            for r in recipes
        ]
    }
    _write_config("recipes.json", data)


def _write_config(filename: str, data: dict) -> None:
    path = get_config_path(filename)
    try:
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as exc:
        raise ConfigSaverError(f"JSON dosyasi yazilamadi: {path}. {exc}") from exc
