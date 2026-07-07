from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from bil_actuarial.proof_registry import repo_root


class CliTests(unittest.TestCase):
    def test_simulate_command_writes_json(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "simulation.json"
            env = os.environ.copy()
            env["PYTHONPATH"] = "python"
            subprocess.run(
                [
                    "python3",
                    "-m",
                    "bil_actuarial.cli",
                    "simulate",
                    "configs/simulation/tvar.yml",
                    "--out",
                    str(output),
                ],
                cwd=repo_root(),
                check=True,
                env=env,
            )
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertIn("results", payload)

    def test_reproduce_unknown_claim_fails(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = "python"
        result = subprocess.run(
            ["python3", "-m", "bil_actuarial.cli", "reproduce", "P999"],
            cwd=repo_root(),
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not wired", result.stderr + result.stdout)


if __name__ == "__main__":
    unittest.main()
