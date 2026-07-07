from __future__ import annotations

from pathlib import Path

from .config import load_mapping_file
from .evidence import INVARIANT_INDEX, normalize_invariants, normalize_path_history


def load_weights(path: Path | None) -> dict[str, float]:
    if path is None:
        return {name: 1.0 for name in INVARIANT_INDEX}
    data = load_mapping_file(path)
    return {name: float(data.get(name, 1.0)) for name in INVARIANT_INDEX}


def _weighted_average(values: dict[str, float], weights: dict[str, float]) -> float:
    total_weight = sum(weights.values()) or float(len(INVARIANT_INDEX))
    return sum(values[name] * weights[name] for name in INVARIANT_INDEX) / total_weight


def _weighted_distance(
    left: dict[str, float], right: dict[str, float], weights: dict[str, float]
) -> float:
    distances = {name: abs(left[name] - right[name]) for name in INVARIANT_INDEX}
    return _weighted_average(distances, weights)


def compute_epi_ihs(
    invariants: dict[str, float],
    weights: dict[str, float] | None = None,
    path_history: list[dict] | None = None,
) -> dict:
    normalized = normalize_invariants(invariants)
    resolved_weights = weights or {name: 1.0 for name in INVARIANT_INDEX}
    epi = _weighted_average(normalized, resolved_weights)
    baseline_ihs = 1.0 - epi
    ihs = baseline_ihs
    method = "weighted_metric_distance"

    result = {
        "method": method,
        "EPI": round(epi, 6),
        "IHS": round(ihs, 6),
        "weights": {name: round(resolved_weights[name], 6) for name in INVARIANT_INDEX},
        "components": normalized,
    }

    normalized_history = normalize_path_history(path_history)
    if normalized_history:
        states = normalized_history + [{"label": "terminal", "invariants": normalized}]
        step_drifts = [
            _weighted_distance(previous["invariants"], current["invariants"], resolved_weights)
            for previous, current in zip(states, states[1:], strict=False)
        ]
        origin_drift = _weighted_distance(states[0]["invariants"], normalized, resolved_weights)
        average_step_drift = sum(step_drifts) / len(step_drifts)
        max_step_drift = max(step_drifts)
        ihs = max(baseline_ihs, origin_drift, average_step_drift)
        result["method"] = "path_weighted_holonomy"
        result["IHS"] = round(ihs, 6)
        result["pathSummary"] = {
            "steps": len(states),
            "originLabel": states[0]["label"],
            "terminalLabel": "terminal",
            "originDrift": round(origin_drift, 6),
            "averageStepDrift": round(average_step_drift, 6),
            "maxStepDrift": round(max_step_drift, 6),
        }
    return result


def score_bundle(bundle: dict, weights: dict[str, float] | None = None) -> dict:
    result = compute_epi_ihs(bundle["invariants"], weights, bundle.get("pathHistory"))
    result["bundleId"] = bundle["bundleId"]
    result["decisionId"] = bundle["decisionId"]
    return result
