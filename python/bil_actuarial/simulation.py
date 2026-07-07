from __future__ import annotations

import hashlib
import math
from pathlib import Path
from random import Random
from typing import Any

from .config import load_mapping_file
from .errors import ConfigError


def _scenario_seed(base_seed: int, scenario_name: str) -> int:
    material = f"{base_seed}:{scenario_name}".encode("utf-8")
    digest = hashlib.sha256(material).hexdigest()
    return int(digest[:12], 16)


def load_simulation_config(path: Path) -> dict[str, Any]:
    config = load_mapping_file(path)
    if "scenarios" not in config or not isinstance(config["scenarios"], dict):
        raise ConfigError("Simulation config must define a 'scenarios' mapping")
    return config


def _simulate_scenario(
    *,
    scenario: str,
    epi: float,
    ihs: float,
    trials: int,
    base_loss: float,
    tail_quantile: float,
    seed: int,
) -> dict[str, Any]:
    rng = Random(seed)
    losses: list[float] = []
    drift_multiplier = 1.0 + (1.0 - epi) * 0.45 + ihs * 0.9
    volatility = 0.18 + (1.0 - epi) * 0.22 + ihs * 0.35

    for _ in range(trials):
        body = 0.85 + rng.random() * 0.35
        tail_u = rng.random()
        tail_factor = 1.0 + tail_u * volatility
        tail_boost = 1.0 + (tail_u**5) * (0.8 + ihs + (1.0 - epi))
        losses.append(base_loss * drift_multiplier * body * tail_factor * tail_boost)

    losses.sort()
    tail_count = max(1, math.ceil(trials * (1.0 - tail_quantile)))
    tail_losses = losses[-tail_count:]
    return {
        "scenario": scenario,
        "epi": round(epi, 6),
        "ihs": round(ihs, 6),
        "expectedLoss": round(sum(losses) / len(losses), 6),
        "tvar": round(sum(tail_losses) / len(tail_losses), 6),
    }


def run_simulation(config: dict[str, Any], source: Path | None = None) -> dict[str, Any]:
    seed = int(config.get("seed", 7))
    trials = int(config.get("trials", 1000))
    base_loss = float(config.get("baseLoss", 100000.0))
    tail_quantile = float(config.get("tailQuantile", 0.95))
    source_name = source.stem if source else "simulation"

    results = []
    for scenario_name, scenario_data in config["scenarios"].items():
        results.append(
            _simulate_scenario(
                scenario=scenario_name,
                epi=float(scenario_data["epi"]),
                ihs=float(scenario_data["ihs"]),
                trials=trials,
                base_loss=base_loss,
                tail_quantile=tail_quantile,
                seed=_scenario_seed(seed, scenario_name),
            )
        )

    results.sort(key=lambda item: item["scenario"])
    return {
        "simulationId": f"{source_name}-{seed}",
        "seed": seed,
        "trials": trials,
        "baseLoss": round(base_loss, 6),
        "tailQuantile": round(tail_quantile, 6),
        "results": results,
    }


def simulation_to_markdown(result: dict[str, Any]) -> str:
    lines = [
        f"# Simulation Study: {result['simulationId']}",
        "",
        f"- Seed: `{result['seed']}`",
        f"- Trials: `{result['trials']}`",
        f"- Base loss: `{result['baseLoss']}`",
        f"- Tail quantile: `{result['tailQuantile']}`",
        "",
        "| Scenario | EPI | IHS | Expected Loss | TVaR |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in result["results"]:
        lines.append(
            f"| {row['scenario']} | {row['epi']} | {row['ihs']} | "
            f"{row['expectedLoss']} | {row['tvar']} |"
        )
    return "\n".join(lines)
