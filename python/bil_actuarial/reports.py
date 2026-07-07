from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import load_mapping_file

DEFAULT_POLICY = {
    "policyVersion": "built-in",
    "loss": {
        "ihsMultiplier": 0.64,
        "epiPenaltyThreshold": 0.85,
        "epiPenaltyMultiplier": 0.10,
    },
    "reserve": {
        "ihsMultiplier": 0.15,
        "epiPenaltyThreshold": 0.80,
        "epiPenaltyMultiplier": 0.05,
    },
    "tailRiskThresholds": {"moderate": 0.20, "severe": 0.40},
    "underwritingThresholds": {"preferred": 0.90, "monitoring": 0.75},
}


def load_report_policy(path: Path | None) -> dict[str, Any]:
    if path is None:
        return DEFAULT_POLICY

    payload = load_mapping_file(path)
    policy = DEFAULT_POLICY | payload
    policy["loss"] = DEFAULT_POLICY["loss"] | payload.get("loss", {})
    policy["reserve"] = DEFAULT_POLICY["reserve"] | payload.get("reserve", {})
    policy["tailRiskThresholds"] = DEFAULT_POLICY["tailRiskThresholds"] | payload.get(
        "tailRiskThresholds", {}
    )
    policy["underwritingThresholds"] = DEFAULT_POLICY["underwritingThresholds"] | payload.get(
        "underwritingThresholds", {}
    )
    return policy


def classify_tail_risk(ihs: float, policy: dict[str, Any]) -> str:
    thresholds = policy["tailRiskThresholds"]
    if ihs >= float(thresholds["severe"]):
        return "severe"
    if ihs >= float(thresholds["moderate"]):
        return "moderate"
    return "mild"


def classify_underwriting(epi: float, policy: dict[str, Any]) -> str:
    thresholds = policy["underwritingThresholds"]
    if epi >= float(thresholds["preferred"]):
        return "preferred"
    if epi >= float(thresholds["monitoring"]):
        return "monitoring"
    return "intervention"


def score_to_report(score: dict, policy: dict[str, Any]) -> dict:
    epi = float(score["EPI"])
    ihs = float(score["IHS"])
    loss_policy = policy["loss"]
    reserve_policy = policy["reserve"]

    expected_loss_modifier = 1.0 + ihs * float(loss_policy["ihsMultiplier"])
    expected_loss_modifier += max(0.0, float(loss_policy["epiPenaltyThreshold"]) - epi) * float(
        loss_policy["epiPenaltyMultiplier"]
    )

    reserve_adjustment = ihs * float(reserve_policy["ihsMultiplier"])
    reserve_adjustment += max(0.0, float(reserve_policy["epiPenaltyThreshold"]) - epi) * float(
        reserve_policy["epiPenaltyMultiplier"]
    )

    return {
        "bundleId": score["bundleId"],
        "decisionId": score["decisionId"],
        "policyVersion": policy["policyVersion"],
        "evidenceMetrics": {"EPI": round(epi, 6), "IHS": round(ihs, 6)},
        "expectedLossModifier": round(expected_loss_modifier, 6),
        "tailRiskFlag": classify_tail_risk(ihs, policy),
        "underwritingClass": classify_underwriting(epi, policy),
        "reserveAdjustment": round(reserve_adjustment, 6),
    }


def report_to_markdown(report: dict) -> str:
    return "\n".join(
        [
            f"# Actuarial Memo: {report['decisionId']}",
            "",
            f"- Bundle: `{report['bundleId']}`",
            f"- Policy version: `{report['policyVersion']}`",
            f"- EPI: `{report['evidenceMetrics']['EPI']}`",
            f"- IHS: `{report['evidenceMetrics']['IHS']}`",
            f"- Expected loss modifier: `{report['expectedLossModifier']}`",
            f"- Tail risk flag: `{report['tailRiskFlag']}`",
            f"- Underwriting class: `{report['underwritingClass']}`",
            f"- Reserve adjustment: `{report['reserveAdjustment']}`",
        ]
    )
