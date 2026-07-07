from __future__ import annotations

import unittest

from bil_actuarial.proof_registry import repo_root
from bil_actuarial.reports import load_report_policy, score_to_report


class ReportTests(unittest.TestCase):
    def test_report_contains_policy_and_evidence_metrics(self) -> None:
        score = {
            "bundleId": "bundle-0001",
            "decisionId": "decision-0001",
            "EPI": 0.875,
            "IHS": 0.125,
        }
        policy = load_report_policy(repo_root() / "configs" / "risk" / "default.yml")
        report = score_to_report(score, policy)
        self.assertEqual(report["policyVersion"], "2026-07-06")
        self.assertEqual(report["evidenceMetrics"]["EPI"], 0.875)
        self.assertEqual(report["underwritingClass"], "monitoring")


if __name__ == "__main__":
    unittest.main()
