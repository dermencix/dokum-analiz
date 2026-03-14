from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "config"


def get_project_root() -> Path:
    return PROJECT_ROOT


def get_config_dir() -> Path:
    return CONFIG_DIR


def get_config_path(filename: str) -> Path:
    config_path = CONFIG_DIR / filename

    if not config_path.exists():
        raise FileNotFoundError(f"Config dosyasi bulunamadi: {config_path}")

    if not config_path.is_file():
        raise FileNotFoundError(f"Beklenen config yolu bir dosya degil: {config_path}")

    return config_path
