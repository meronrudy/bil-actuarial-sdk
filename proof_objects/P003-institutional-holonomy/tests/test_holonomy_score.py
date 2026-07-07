from __future__ import annotations

import unittest

from bil_actuarial.holonomy import compute_epi_ihs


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


if __name__ == "__main__":
    unittest.main()
