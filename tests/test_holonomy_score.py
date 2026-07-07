from __future__ import annotations

import json
import unittest

from bil_actuarial.holonomy import compute_epi_ihs
from bil_actuarial.proof_registry import repo_root


class HolonomyScoreTests(unittest.TestCase):
    def test_near_trivial_bundle_scores_low_holonomy(self) -> None:
        result = compute_epi_ihs(
            {
                "provenance": 1.0,
                "modelState": 1.0,
                "inputState": 1.0,
                "controls": 1.0,
                "accountability": 1.0,
                "temporalOrder": 1.0,
                "legalContext": 0.9,
                "reconstructability": 1.0,
            }
        )
        self.assertAlmostEqual(result["EPI"], 0.9875)
        self.assertAlmostEqual(result["IHS"], 0.0125)

    def test_path_dependent_ordering(self) -> None:
        root = repo_root()
        near_trivial = json.loads(
            (
                root
                / "proof_objects"
                / "P003-institutional-holonomy"
                / "examples"
                / "near_trivial.json"
            ).read_text(encoding="utf-8")
        )
        material = json.loads(
            (
                root
                / "proof_objects"
                / "P003-institutional-holonomy"
                / "examples"
                / "material_distortion.json"
            ).read_text(encoding="utf-8")
        )
        severe = json.loads(
            (
                root
                / "proof_objects"
                / "P003-institutional-holonomy"
                / "examples"
                / "severe_distortion.json"
            ).read_text(encoding="utf-8")
        )

        near_score = compute_epi_ihs(
            near_trivial["invariants"], path_history=near_trivial.get("pathHistory")
        )
        material_score = compute_epi_ihs(
            material["invariants"], path_history=material.get("pathHistory")
        )
        severe_score = compute_epi_ihs(severe["invariants"], path_history=severe.get("pathHistory"))

        self.assertLess(near_score["IHS"], material_score["IHS"])
        self.assertLess(material_score["IHS"], severe_score["IHS"])
        self.assertEqual(material_score["method"], "path_weighted_holonomy")


if __name__ == "__main__":
    unittest.main()
