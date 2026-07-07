from __future__ import annotations

import subprocess
from pathlib import Path

from .errors import ValidationError
from .proof_registry import repo_root

REQUIRED_FILES = [
    "README.md",
    "LICENSE",
    "CITATION.cff",
    "codemeta.json",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "SECURITY.md",
    "REPRODUCIBILITY.md",
    "REPO_HYGIENE.md",
    "environment.yml",
    "requirements.txt",
    "requirements-dev.txt",
    ".pre-commit-config.yaml",
]

FORBIDDEN_SEGMENTS = [
    "__pycache__/",
    ".pytest_cache/",
    ".ruff_cache/",
    ".mypy_cache/",
    ".ipynb_checkpoints/",
    "target/",
    "build/",
    "dist/",
    "site/",
    "_book/",
    "docs/_build/",
]


def _git_list_paths(root: Path) -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return [line for line in result.stdout.splitlines() if line.strip()]


def validate_repo_hygiene(root: Path | None = None) -> None:
    base = root or repo_root()
    if not (base / ".git").exists():
        raise ValidationError("Repository is not initialized as a git working tree")

    missing = [path for path in REQUIRED_FILES if not (base / path).exists()]
    if missing:
        raise ValidationError(f"Missing required repo hygiene files: {', '.join(missing)}")

    offenders = []
    for relative_path in _git_list_paths(base):
        normalized = relative_path.replace("\\", "/")
        if any(segment in normalized for segment in FORBIDDEN_SEGMENTS):
            offenders.append(normalized)
    if offenders:
        raise ValidationError(
            "Generated/cache artifacts must not appear in tracked or non-ignored files: "
            + ", ".join(sorted(offenders))
        )
