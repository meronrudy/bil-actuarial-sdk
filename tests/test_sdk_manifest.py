from __future__ import annotations

import unittest

from bil_actuarial.cli import build_parser
from bil_actuarial.proof_registry import read_json, repo_root
from bil_actuarial.sdk_manifest import PUBLIC_COMMANDS, build_sdk_manifest_artifacts


def parser_commands() -> list[str]:
    parser = build_parser()
    for action in parser._actions:
        if getattr(action, "choices", None):
            return sorted(action.choices.keys())
    return []


class SdkManifestTests(unittest.TestCase):
    def test_sdk_manifest_matches_committed_outputs(self) -> None:
        root = repo_root()
        artifacts = build_sdk_manifest_artifacts(root=root)
        self.assertEqual(
            artifacts["manifest"],
            read_json(
                root
                / "proof_objects"
                / "P007-deterministic-evidence-infrastructure"
                / "output"
                / "sdk_manifest.json"
            ),
        )
        self.assertEqual(
            artifacts["markdown"] + "\n",
            (
                root
                / "proof_objects"
                / "P007-deterministic-evidence-infrastructure"
                / "output"
                / "sample_report.md"
            ).read_text(encoding="utf-8"),
        )

    def test_public_commands_match_cli_parser(self) -> None:
        self.assertEqual(sorted(PUBLIC_COMMANDS), parser_commands())

    def test_sdk_manifest_includes_only_implemented_claims(self) -> None:
        manifest = build_sdk_manifest_artifacts(root=repo_root())["manifest"]
        claim_ids = [claim["id"] for claim in manifest["implementedProofClaims"]]
        self.assertIn("P007", claim_ids)
        self.assertNotIn("P001", claim_ids)


if __name__ == "__main__":
    unittest.main()
