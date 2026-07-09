from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any

from .proof_registry import load_proof_manifest, repo_root
from .schemas import SCHEMA_FILES

IMPLEMENTED_STATUSES = {"experimental", "implemented"}
PUBLIC_COMMANDS = (
    "bundle",
    "invariants",
    "score",
    "report",
    "proof-object",
    "simulate",
    "validate-registry",
    "validate-docs",
    "build-docs",
    "validate-schemas",
    "validate-examples",
    "check-hygiene",
    "reproduce",
    "figures",
)


def _read_toml(path: Path) -> dict[str, Any]:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def _implemented_claims(root: Path) -> list[dict[str, str]]:
    entries = []
    registry_path = root / "proof_objects" / "registry.jsonl"
    for line in registry_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        if entry["status"] not in IMPLEMENTED_STATUSES:
            continue
        manifest = load_proof_manifest(entry["id"], root)
        proof_dir = next((root / "proof_objects").glob(f"{entry['id']}*"))
        entries.append(
            {
                "id": entry["id"],
                "title": entry["title"],
                "status": entry["status"],
                "module": entry["module"],
                "manifestRef": proof_dir.relative_to(root).joinpath("proof-object.yml").as_posix(),
                "outputRef": str(manifest.get("output_ref", "")),
                "reproduce": entry["reproduce"],
            }
        )
    return sorted(entries, key=lambda item: item["id"])


def build_sdk_manifest_artifacts(*, root: Path | None = None) -> dict[str, Any]:
    base = root or repo_root()
    pyproject = _read_toml(base / "pyproject.toml")
    cargo = _read_toml(base / "Cargo.toml")
    python_modules = sorted(
        path.relative_to(base).as_posix()
        for path in (base / "python" / "bil_actuarial").glob("*.py")
    )
    rust_modules = sorted(cargo["workspace"]["members"])
    implemented_claims = _implemented_claims(base)
    reproducibility = ["just quality", "just validate", "just docs"] + [
        claim["reproduce"] for claim in implemented_claims
    ]
    manifest = {
        "manifestId": "P007-sdk-manifest-v1",
        "sdkVersion": pyproject["project"]["version"],
        "publicCommands": list(PUBLIC_COMMANDS),
        "schemas": [
            {"kind": kind, "path": f"schemas/{filename}"}
            for kind, filename in sorted(SCHEMA_FILES.items())
        ],
        "implementedProofClaims": implemented_claims,
        "pythonModules": python_modules,
        "rustModules": rust_modules,
        "reproducibilityEntrypoints": reproducibility,
    }
    return {
        "manifest": manifest,
        "markdown": sdk_manifest_to_markdown(manifest),
    }


def sdk_manifest_to_markdown(manifest: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# SDK Manifest",
            "",
            f"- Manifest ID: `{manifest['manifestId']}`",
            f"- SDK version: `{manifest['sdkVersion']}`",
            f"- Public commands: `{len(manifest['publicCommands'])}`",
            f"- Versioned schemas: `{len(manifest['schemas'])}`",
            f"- Implemented proof claims: `{len(manifest['implementedProofClaims'])}`",
            f"- Python modules: `{len(manifest['pythonModules'])}`",
            f"- Rust modules: `{len(manifest['rustModules'])}`",
            "",
            "Reproducibility entrypoints:",
            *[f"- `{command}`" for command in manifest["reproducibilityEntrypoints"]],
        ]
    )
