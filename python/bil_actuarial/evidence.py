from __future__ import annotations

import uuid
from pathlib import Path

INVARIANT_INDEX = {
    "provenance": "P",
    "modelState": "M",
    "inputState": "I",
    "controls": "C",
    "accountability": "A",
    "temporalOrder": "Theta",
    "legalContext": "J",
    "reconstructability": "R",
}


def clamp_unit_interval(value: float) -> float:
    return max(0.0, min(1.0, round(float(value), 6)))


def normalize_invariants(invariants: dict[str, float]) -> dict[str, float]:
    normalized = {}
    for name in INVARIANT_INDEX:
        normalized[name] = clamp_unit_interval(invariants.get(name, 0.0))
    return normalized


def normalize_path_history(path_history: list[dict] | None) -> list[dict]:
    normalized_history = []
    for index, entry in enumerate(path_history or []):
        invariants = entry.get("invariants", entry)
        normalized_history.append(
            {
                "label": entry.get("label", f"step-{index + 1}"),
                "invariants": normalize_invariants(invariants),
            }
        )
    return normalized_history


def build_bundle(raw: dict, source: Path | None = None) -> dict:
    source_id = source.as_posix() if source else "inline"
    invariants = raw.get("invariants") or raw.get("evidence", {}).get("invariants") or {}
    return {
        "bundleId": raw.get("bundleId") or f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, source_id)}",
        "decisionId": raw.get("decisionId") or raw.get("decision", {}).get("id") or source_id,
        "invariants": normalize_invariants(invariants),
        "metadata": raw.get("metadata", {}),
        "pathHistory": normalize_path_history(
            raw.get("pathHistory") or raw.get("evidence", {}).get("pathHistory") or []
        ),
    }


def build_invariant_vector(bundle: dict) -> dict:
    invariants = normalize_invariants(bundle["invariants"])
    return {
        "bundleId": bundle["bundleId"],
        "decisionId": bundle["decisionId"],
        "vector": {symbol: invariants[name] for name, symbol in INVARIANT_INDEX.items()},
    }
