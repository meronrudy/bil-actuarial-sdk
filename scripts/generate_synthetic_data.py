from __future__ import annotations

import csv
from pathlib import Path
from random import Random


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    target = root / "data" / "synthetic" / "credit_decisions_10k.csv"
    rng = Random(7)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["decision_id", "epi_seed", "ihs_seed"])
        for index in range(10_000):
            writer.writerow(
                [
                    f"credit-{index:05d}",
                    round(rng.uniform(0.65, 0.99), 6),
                    round(rng.uniform(0.01, 0.35), 6),
                ]
            )


if __name__ == "__main__":
    main()
