from __future__ import annotations

from pathlib import Path
from typing import Any

from .errors import ValidationError
from .evidence import build_bundle
from .holonomy import load_weights, score_bundle
from .proof_registry import (
    build_proof_object,
    load_proof_manifest,
    read_json,
    repo_root,
    write_json,
)
from .reports import load_report_policy, report_to_markdown, score_to_report
from .schemas import validate_payload

CANONICAL_APPLICATION_CLAIM = "P008"
SUPPLEMENTARY_APPLICATIONS = ("claims-triage", "model-governance")
APPLICATION_RUN_REQUIRED_KEYS = (
    "title",
    "profile",
    "created",
    "data_ref",
    "bundle_ref",
    "score_ref",
    "report_ref",
    "report_md_ref",
    "proof_ref",
    "doc_ref",
)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_application_runs(root: Path | None = None) -> dict[str, dict[str, str]]:
    manifest = load_proof_manifest(CANONICAL_APPLICATION_CLAIM, root)
    runs = manifest.get("application_runs")
    if not isinstance(runs, dict) or not runs:
        raise ValidationError("P008 manifest must declare application_runs")

    normalized: dict[str, dict[str, str]] = {}
    for name, spec in runs.items():
        if not isinstance(spec, dict):
            raise ValidationError(f"P008 application run {name!r} must be a mapping")
        missing = [key for key in APPLICATION_RUN_REQUIRED_KEYS if key not in spec]
        if missing:
            missing_csv = ", ".join(missing)
            raise ValidationError(f"P008 application run {name!r} missing keys: {missing_csv}")
        normalized[name] = {key: str(value) for key, value in spec.items()}
    return normalized


def canonical_application_packs(root: Path | None = None) -> tuple[str, ...]:
    return tuple(load_application_runs(root).keys())


def build_application_run_artifacts(
    application_name: str,
    *,
    root: Path | None = None,
    weights_path: Path | None = None,
    policy_path: Path | None = None,
) -> dict[str, Any]:
    base = root or repo_root()
    runs = load_application_runs(base)
    try:
        spec = runs[application_name]
    except KeyError as exc:
        raise ValidationError(f"Unknown canonical application pack: {application_name}") from exc

    resolved_weights_path = weights_path or base / "configs" / "weights" / "default.yml"
    resolved_policy_path = policy_path or base / "configs" / "risk" / "default.yml"

    raw_path = base / spec["data_ref"]
    bundle = build_bundle(read_json(raw_path), raw_path)
    score = score_bundle(bundle, load_weights(resolved_weights_path))
    report = score_to_report(score, load_report_policy(resolved_policy_path))
    proof_object = build_proof_object(
        CANONICAL_APPLICATION_CLAIM,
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
    report_markdown = report_to_markdown(report, profile=spec["profile"])

    validate_payload(bundle, "evidence-bundle", root=base)
    validate_payload(report, "actuarial-report", root=base)
    validate_payload(proof_object, "proof-object", root=base)

    return {
        "name": application_name,
        "spec": spec,
        "bundle": bundle,
        "score": score,
        "report": report,
        "proof": proof_object,
        "report_markdown": report_markdown,
    }


def write_application_run_artifacts(
    artifacts: dict[str, Any],
    *,
    root: Path | None = None,
) -> None:
    base = root or repo_root()
    spec = artifacts["spec"]
    write_json(base / spec["bundle_ref"], artifacts["bundle"])
    write_json(base / spec["score_ref"], artifacts["score"])
    write_json(base / spec["report_ref"], artifacts["report"])
    write_text(base / spec["report_md_ref"], artifacts["report_markdown"] + "\n")
    write_json(base / spec["proof_ref"], artifacts["proof"])


def reproduce_application_runs(
    names: tuple[str, ...] | None = None,
    *,
    root: Path | None = None,
    weights_path: Path | None = None,
    policy_path: Path | None = None,
) -> dict[str, dict[str, Any]]:
    base = root or repo_root()
    selected = names or canonical_application_packs(base)
    reproduced: dict[str, dict[str, Any]] = {}
    for name in selected:
        artifacts = build_application_run_artifacts(
            name,
            root=base,
            weights_path=weights_path,
            policy_path=policy_path,
        )
        write_application_run_artifacts(artifacts, root=base)
        reproduced[name] = artifacts
    return reproduced
