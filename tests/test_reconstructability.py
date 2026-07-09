from __future__ import annotations

import unittest

from bil_actuarial.proof_registry import read_json, repo_root
from bil_actuarial.reconstructability import (
    build_reconstructability_artifacts,
    evaluate_reconstructability,
)


class ReconstructabilityTests(unittest.TestCase):
    def test_reconstructability_artifacts_match_committed_outputs(self) -> None:
        root = repo_root()
        artifacts = build_reconstructability_artifacts(root=root)
        self.assertEqual(
            artifacts["check"],
            read_json(
                root
                / "proof_objects"
                / "P006-sdk-reconstructability"
                / "output"
                / "reconstructability_check.json"
            ),
        )
        self.assertEqual(
            artifacts["markdown"] + "\n",
            (
                root
                / "proof_objects"
                / "P006-sdk-reconstructability"
                / "output"
                / "sample_report.md"
            ).read_text(encoding="utf-8"),
        )

    def test_decision_id_tamper_breaks_reconstructability(self) -> None:
        root = repo_root()
        artifacts = build_reconstructability_artifacts(root=root)
        references = artifacts["check"]["references"] | {"reproduce": "just reproduce P008"}
        bundle = read_json(root / artifacts["check"]["references"]["bundleRef"])
        score = read_json(root / artifacts["check"]["references"]["scoreRef"])
        report = read_json(root / artifacts["check"]["references"]["reportRef"])
        proof = read_json(root / artifacts["check"]["references"]["proofRef"])
        report["decisionId"] = "tampered-decision"
        check = evaluate_reconstructability(bundle, score, report, proof, references, root=root)
        self.assertFalse(check["checks"]["sharedDecisionId"])
        self.assertFalse(check["reconstructable"])

    def test_doc_ref_tamper_breaks_reconstructability(self) -> None:
        root = repo_root()
        artifacts = build_reconstructability_artifacts(root=root)
        references = artifacts["check"]["references"] | {"docRef": "docs/examples/missing.md"}
        bundle = read_json(root / artifacts["check"]["references"]["bundleRef"])
        score = read_json(root / artifacts["check"]["references"]["scoreRef"])
        report = read_json(root / artifacts["check"]["references"]["reportRef"])
        proof = read_json(root / artifacts["check"]["references"]["proofRef"])
        check = evaluate_reconstructability(bundle, score, report, proof, references, root=root)
        self.assertFalse(check["checks"]["docLinkResolves"])
        self.assertFalse(check["reconstructable"])


if __name__ == "__main__":
    unittest.main()
