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

    def test_report_command_supports_profiles(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            score_path = Path(temp_dir) / "score.json"
            score_path.write_text(
                json.dumps(
                    {
                        "bundleId": "bundle-1",
                        "decisionId": "decision-1",
                        "EPI": 0.81,
                        "IHS": 0.19,
                    }
                ),
                encoding="utf-8",
            )
            env = os.environ.copy()
            env["PYTHONPATH"] = "python"
            expectations = {
                "underwriting": ("# Underwriting Memo: decision-1", "bind-and-monitor control"),
                "reserving": ("# Reserve Memo: decision-1", "reserve sensitivity"),
                "audit-assurance": ("# Audit Assurance Memo: decision-1", "proof object"),
            }
            for profile, expected in expectations.items():
                output = Path(temp_dir) / f"{profile}.md"
                subprocess.run(
                    [
                        "python3",
                        "-m",
                        "bil_actuarial.cli",
                        "report",
                        str(score_path),
                        "--format",
                        "markdown",
                        "--profile",
                        profile,
                        "--out",
                        str(output),
                    ],
                    cwd=repo_root(),
                    check=True,
                    env=env,
                )
                content = output.read_text(encoding="utf-8")
                self.assertIn(expected[0], content)
                self.assertIn(expected[1], content)

            json_output = Path(temp_dir) / "report.json"
            subprocess.run(
                [
                    "python3",
                    "-m",
                    "bil_actuarial.cli",
                    "report",
                    str(score_path),
                    "--format",
                    "json",
                    "--profile",
                    "underwriting",
                    "--out",
                    str(json_output),
                ],
                cwd=repo_root(),
                check=True,
                env=env,
            )
            payload = json.loads(json_output.read_text(encoding="utf-8"))
            self.assertEqual(payload["decisionId"], "decision-1")
            self.assertEqual(payload["evidenceMetrics"]["EPI"], 0.81)

    def test_reproduce_p008_writes_canonical_application_outputs(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = "python"
        subprocess.run(
            ["python3", "-m", "bil_actuarial.cli", "reproduce", "P008"],
            cwd=repo_root(),
            check=True,
            env=env,
        )

        base = repo_root() / "proof_objects" / "P008-applications" / "output"
        for name in ("ai-underwriting", "ai-reserving", "ai-audit-assurance"):
            output_dir = base / name
            for filename in ("score.json", "report.json", "report.md", "run-0001.json"):
                self.assertTrue((output_dir / filename).exists(), f"missing {name}/{filename}")

        self.assertFalse((base / "claims-triage").exists())
        self.assertFalse((base / "model-governance").exists())

    def test_reproduce_p006_writes_reconstructability_outputs(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = "python"
        subprocess.run(
            ["python3", "-m", "bil_actuarial.cli", "reproduce", "P006"],
            cwd=repo_root(),
            check=True,
            env=env,
        )
        output_dir = repo_root() / "proof_objects" / "P006-sdk-reconstructability" / "output"
        self.assertTrue((output_dir / "reconstructability_check.json").exists())
        self.assertTrue((output_dir / "sample_report.md").exists())

    def test_reproduce_p007_writes_sdk_manifest_outputs(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = "python"
        subprocess.run(
            ["python3", "-m", "bil_actuarial.cli", "reproduce", "P007"],
            cwd=repo_root(),
            check=True,
            env=env,
        )
        output_dir = (
            repo_root() / "proof_objects" / "P007-deterministic-evidence-infrastructure" / "output"
        )
        self.assertTrue((output_dir / "sdk_manifest.json").exists())
        self.assertTrue((output_dir / "sample_report.md").exists())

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
