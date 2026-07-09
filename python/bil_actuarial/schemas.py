from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from .errors import ValidationError
from .proof_registry import repo_root

SCHEMA_FILES = {
    "evidence-bundle": "evidence-bundle.v1.schema.json",
    "invariant-vector": "invariant-vector.v1.schema.json",
    "proof-object": "proof-object.v1.schema.json",
    "actuarial-report": "actuarial-report.v1.schema.json",
    "simulation-result": "simulation-result.v1.schema.json",
    "reconstructability-check": "reconstructability-check.v1.schema.json",
    "sdk-manifest": "sdk-manifest.v1.schema.json",
}


def schema_path(kind: str, root: Path | None = None) -> Path:
    base = root or repo_root()
    try:
        filename = SCHEMA_FILES[kind]
    except KeyError as exc:
        raise ValidationError(f"Unknown schema kind: {kind}") from exc
    return base / "schemas" / filename


def load_schema(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_payload(payload: Any, schema_kind: str, root: Path | None = None) -> None:
    path = schema_path(schema_kind, root)
    validate_payload_against_path(payload, path)


def validate_payload_against_path(payload: Any, path: Path) -> None:
    schema = load_schema(path)
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(payload), key=lambda item: list(item.path))
    if errors:
        rendered = "; ".join(error.message for error in errors)
        raise ValidationError(f"{path.name} validation failed: {rendered}")


def validate_json_file(path: Path, schema_kind: str, root: Path | None = None) -> None:
    payload = json.loads(path.read_text(encoding="utf-8"))
    validate_payload(payload, schema_kind, root=root)
