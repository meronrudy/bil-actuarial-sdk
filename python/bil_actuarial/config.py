from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from .errors import ConfigError


def load_mapping_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ConfigError(f"Config file does not exist: {path}")

    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return {}

    if path.suffix == ".json":
        payload = json.loads(text)
    elif path.suffix in {".yml", ".yaml"}:
        payload = yaml.safe_load(text) or {}
    else:
        raise ConfigError(f"Unsupported config format: {path.suffix}")

    if not isinstance(payload, dict):
        raise ConfigError(f"Config file must contain a mapping: {path}")
    return payload
