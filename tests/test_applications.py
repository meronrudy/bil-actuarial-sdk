from __future__ import annotations

import unittest

from bil_actuarial.applications import build_application_run_artifacts, load_application_runs
from bil_actuarial.proof_registry import read_json, repo_root, validate_registry


class ApplicationArtifactTests(unittest.TestCase):
    def test_canonical_application_artifacts_match_committed_outputs(self) -> None:
        root = repo_root()
        for name, spec in load_application_runs(root).items():
            artifacts = build_application_run_artifacts(name, root=root)
            self.assertEqual(artifacts["bundle"], read_json(root / spec["bundle_ref"]))
            self.assertEqual(artifacts["score"], read_json(root / spec["score_ref"]))
            self.assertEqual(artifacts["report"], read_json(root / spec["report_ref"]))
            self.assertEqual(artifacts["proof"], read_json(root / spec["proof_ref"]))
            self.assertEqual(
                artifacts["report_markdown"] + "\n",
                (root / spec["report_md_ref"]).read_text(encoding="utf-8"),
            )

    def test_registry_accepts_multi_run_p008_manifest(self) -> None:
        self.assertEqual(validate_registry(), [])


if __name__ == "__main__":
    unittest.main()
