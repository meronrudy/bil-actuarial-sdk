from __future__ import annotations

import unittest

from bil_actuarial.proof_registry import repo_root
from bil_actuarial.simulation import load_simulation_config, run_simulation


class SimulationTests(unittest.TestCase):
    def test_simulation_is_deterministic_and_ordered(self) -> None:
        config_path = repo_root() / "configs" / "simulation" / "tvar.yml"
        first = run_simulation(load_simulation_config(config_path), config_path)
        second = run_simulation(load_simulation_config(config_path), config_path)
        self.assertEqual(first, second)
        rows = {row["scenario"]: row for row in first["results"]}
        self.assertLess(rows["baseline"]["expectedLoss"], rows["monitoring"]["expectedLoss"])
        self.assertLess(rows["monitoring"]["expectedLoss"], rows["intervention"]["expectedLoss"])
        self.assertLess(rows["baseline"]["tvar"], rows["monitoring"]["tvar"])
        self.assertLess(rows["monitoring"]["tvar"], rows["intervention"]["tvar"])


if __name__ == "__main__":
    unittest.main()
