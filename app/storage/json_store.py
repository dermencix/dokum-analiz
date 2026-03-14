from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonStoreError(Exception):
    """JSON okuma katmaninda olusan hatalar."""


def read_json_file(file_path: Path) -> Any:
    if not file_path.exists():
        raise JsonStoreError(f"JSON dosyasi bulunamadi: {file_path}")

    if not file_path.is_file():
        raise JsonStoreError(f"Beklenen JSON yolu bir dosya degil: {file_path}")

    try:
        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as exc:
        raise JsonStoreError(
            f"Gecersiz JSON icerigi: {file_path} (satir {exc.lineno}, sutun {exc.colno})"
        ) from exc
    except OSError as exc:
        raise JsonStoreError(f"JSON dosyasi okunamadi: {file_path}. {exc}") from exc


def read_json_object(file_path: Path) -> dict[str, Any]:
    data = read_json_file(file_path)

    if not isinstance(data, dict):
        raise JsonStoreError(f"JSON kok yapisi nesne olmalidir: {file_path}")

    return data
