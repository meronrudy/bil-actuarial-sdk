from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

import yaml

from .errors import ValidationError

IMPLEMENTED_STATUSES = {"experimental", "implemented"}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def proof_object_directory(claim: str, root: Path | None = None) -> Path:
    base = root or repo_root()
    proof_dir_candidates = list((base / "proof_objects").glob(f"{claim}*"))
    if not proof_dir_candidates:
        raise ValidationError(f"No proof object directory for {claim}")
    return proof_dir_candidates[0]


def load_proof_manifest(claim: str, root: Path | None = None) -> dict:
    manifest_path = proof_object_directory(claim, root) / "proof-object.yml"
    return yaml.safe_load(manifest_path.read_text(encoding="utf-8"))


def build_proof_object(
    claim: str,
    input_bundle: dict,
    result: dict,
    *,
    output_ref: str,
    root: Path | None = None,
) -> dict:
    manifest = load_proof_manifest(claim, root)
    material = json.dumps(
        {
            "claim": claim,
            "bundle": input_bundle,
            "result": result,
            "outputRef": output_ref,
        },
        sort_keys=True,
    ).encode("utf-8")
    digest = hashlib.sha256(material).hexdigest()
    return {
        "proofObjectId": f"{claim}-run-{digest[:8]}",
        "claimId": claim,
        "claimText": manifest["claim"],
        "inputBundle": input_bundle["bundleId"],
        "method": result["method"],
        "result": {"EPI": result["EPI"], "IHS": result["IHS"]},
        "mathRef": manifest.get("math_ref", ""),
        "codeRef": manifest.get("code_ref", manifest.get("sdk_modules", [""])[0]),
        "testRef": manifest.get("test_ref", manifest.get("tests", [""])[0]),
        "dataRef": manifest.get("data_ref", ""),
        "outputRef": output_ref,
        "docRef": manifest.get("doc_ref", ""),
        "reproducibilityCommand": manifest["reproducibility"]["command"],
        "hash": digest,
        "created": date.today().isoformat(),
    }


def validate_registry(root: Path | None = None) -> list[str]:
    base = root or repo_root()
    registry = base / "proof_objects" / "registry.jsonl"
    errors: list[str] = []
    for line_number, line in enumerate(registry.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        entry = json.loads(line)
        try:
            proof_dir = proof_object_directory(entry["id"], base)
            manifest = load_proof_manifest(entry["id"], base)
        except ValidationError:
            errors.append(f"Line {line_number}: no proof object directory for {entry['id']}")
            continue

        for expected in ("proof-object.yml", "claim.md", "dissertation-link.md"):
            if not (proof_dir / expected).exists():
                errors.append(f"{proof_dir.name}: missing {expected}")

        reproduce = entry.get("reproduce", "")
        if not reproduce.startswith("just reproduce "):
            errors.append(f"{proof_dir.name}: invalid reproduce command {reproduce!r}")
        if not (base / entry["module"]).exists():
            errors.append(f"{proof_dir.name}: missing registry module path {entry['module']}")

        for key in (
            "id",
            "title",
            "claim",
            "dissertation_chapter",
            "sdk_modules",
            "reproducibility",
        ):
            if key not in manifest:
                errors.append(f"{proof_dir.name}: manifest missing {key}")

        if entry.get("status") in IMPLEMENTED_STATUSES:
            for key in ("math_ref", "code_ref", "test_ref", "data_ref", "doc_ref", "output_ref"):
                if key not in manifest:
                    errors.append(f"{proof_dir.name}: implemented claim missing {key}")
                    continue
                if not (base / manifest[key]).exists():
                    errors.append(
                        f"{proof_dir.name}: referenced path does not exist: {manifest[key]}"
                    )
    return errors
