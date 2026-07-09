from __future__ import annotations

from pathlib import Path
from typing import Any

from .applications import load_application_runs, reproduce_application_runs
from .proof_registry import build_proof_object, read_json, repo_root

RECONSTRUCTABILITY_CLAIM = "P006"
AUDIT_APPLICATION_NAME = "ai-audit-assurance"


def _audit_references(root: Path) -> dict[str, str]:
    spec = load_application_runs(root)[AUDIT_APPLICATION_NAME]
    return {
        "dataRef": spec["data_ref"],
        "bundleRef": spec["bundle_ref"],
        "scoreRef": spec["score_ref"],
        "reportRef": spec["report_ref"],
        "proofRef": spec["proof_ref"],
        "docRef": spec["doc_ref"],
    }


def evaluate_reconstructability(
    bundle: dict[str, Any],
    score: dict[str, Any],
    report: dict[str, Any],
    proof: dict[str, Any],
    references: dict[str, str],
    *,
    root: Path | None = None,
) -> dict[str, Any]:
    base = root or repo_root()
    spec = load_application_runs(base)[AUDIT_APPLICATION_NAME]
    expected_proof = build_proof_object(
        "P008",
        bundle,
        score,
        output_ref=spec["proof_ref"],
        created_override=spec["created"],
        reference_overrides={
            "dataRef": spec["data_ref"],
            "docRef": spec["doc_ref"],
            "outputRef": spec["proof_ref"],
        },
        root=base,
    )
    proof_command = str(proof.get("reproducibilityCommand", ""))
    checks = {
        "pathsResolve": all(
            (base / references[key]).exists()
            for key in ("dataRef", "bundleRef", "scoreRef", "reportRef", "proofRef", "docRef")
        ),
        "sharedBundleId": (
            bundle["bundleId"] == score["bundleId"] == report["bundleId"] == proof["inputBundle"]
        ),
        "sharedDecisionId": (bundle["decisionId"] == score["decisionId"] == report["decisionId"]),
        "proofHashMatches": proof.get("hash") == expected_proof["hash"],
        "docLinkResolves": (base / references["docRef"]).exists(),
        "reproducibilityCommandPresent": bool(proof_command),
    }
    return {
        "checkId": "P006-reconstructability-check",
        "claimId": RECONSTRUCTABILITY_CLAIM,
        "applicationPack": AUDIT_APPLICATION_NAME,
        "bundleId": bundle["bundleId"],
        "decisionId": bundle["decisionId"],
        "proofObjectId": proof["proofObjectId"],
        "proofHashExpected": expected_proof["hash"],
        "proofHashActual": str(proof.get("hash", "")),
        "references": {
            **references,
            "reproduce": proof_command,
        },
        "checks": checks,
        "reconstructable": all(checks.values()),
    }


def build_reconstructability_artifacts(
    *,
    root: Path | None = None,
    refresh_application: bool = False,
) -> dict[str, Any]:
    base = root or repo_root()
    if refresh_application:
        reproduce_application_runs(names=(AUDIT_APPLICATION_NAME,), root=base)

    references = _audit_references(base)
    bundle = read_json(base / references["bundleRef"])
    score = read_json(base / references["scoreRef"])
    report = read_json(base / references["reportRef"])
    proof = read_json(base / references["proofRef"])
    check = evaluate_reconstructability(
        bundle,
        score,
        report,
        proof,
        references,
        root=base,
    )
    return {
        "check": check,
        "markdown": reconstructability_to_markdown(check),
    }


def reconstructability_to_markdown(check: dict[str, Any]) -> str:
    status = "pass" if check["reconstructable"] else "fail"
    return "\n".join(
        [
            "# Reconstructability Check",
            "",
            f"- Claim: `{check['claimId']}`",
            f"- Application pack: `{check['applicationPack']}`",
            f"- Bundle: `{check['bundleId']}`",
            f"- Decision: `{check['decisionId']}`",
            f"- Proof object: `{check['proofObjectId']}`",
            f"- Result: `{status}`",
            f"- Expected proof hash: `{check['proofHashExpected']}`",
            f"- Actual proof hash: `{check['proofHashActual']}`",
            "",
            "Checks:",
            f"- pathsResolve: `{check['checks']['pathsResolve']}`",
            f"- sharedBundleId: `{check['checks']['sharedBundleId']}`",
            f"- sharedDecisionId: `{check['checks']['sharedDecisionId']}`",
            f"- proofHashMatches: `{check['checks']['proofHashMatches']}`",
            f"- docLinkResolves: `{check['checks']['docLinkResolves']}`",
            "- reproducibilityCommandPresent: "
            f"`{check['checks']['reproducibilityCommandPresent']}`",
        ]
    )
