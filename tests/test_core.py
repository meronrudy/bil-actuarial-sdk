from __future__ import annotations

import unittest

from bil_actuarial.evidence import build_invariant_vector
from bil_actuarial.holonomy import compute_epi_ihs
from bil_actuarial.proof_registry import build_proof_object


class CoreWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bundle = {
            "bundleId": "bundle-0001",
            "decisionId": "credit-decision-0001",
            "invariants": {
                "provenance": 1.0,
                "modelState": 1.0,
                "inputState": 1.0,
                "controls": 0.5,
                "accountability": 1.0,
                "temporalOrder": 1.0,
                "legalContext": 0.5,
                "reconstructability": 1.0,
            },
        }

    def test_invariant_vector_projection(self) -> None:
        vector = build_invariant_vector(self.bundle)
        self.assertEqual(vector["vector"]["P"], 1.0)
        self.assertEqual(vector["vector"]["C"], 0.5)
        self.assertEqual(vector["vector"]["J"], 0.5)

    def test_epi_ihs_is_deterministic(self) -> None:
        result = compute_epi_ihs(self.bundle["invariants"])
        self.assertEqual(result["EPI"], 0.875)
        self.assertEqual(result["IHS"], 0.125)

    def test_proof_object_hash_is_present(self) -> None:
        result = compute_epi_ihs(self.bundle["invariants"])
        result["bundleId"] = self.bundle["bundleId"]
        result["decisionId"] = self.bundle["decisionId"]
        proof_object = build_proof_object(
            "P003",
            self.bundle,
            result,
            output_ref="proof_objects/P003-institutional-holonomy/output/run-0001.json",
        )
        self.assertIn("hash", proof_object)
        self.assertEqual(proof_object["result"]["EPI"], 0.875)
        self.assertEqual(proof_object["created"], "2026-07-09")
        self.assertEqual(
            proof_object["mathRef"], "proof_objects/P003-institutional-holonomy/formalization.tex"
        )


if __name__ == "__main__":
    unittest.main()
