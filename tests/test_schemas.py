from __future__ import annotations

import unittest

from bil_actuarial.errors import ValidationError
from bil_actuarial.schemas import validate_payload


class SchemaTests(unittest.TestCase):
    def test_valid_bundle_schema(self) -> None:
        payload = {
            "bundleId": "bundle-1",
            "decisionId": "decision-1",
            "metadata": {},
            "pathHistory": [],
            "invariants": {
                "provenance": 1.0,
                "modelState": 1.0,
                "inputState": 1.0,
                "controls": 1.0,
                "accountability": 1.0,
                "temporalOrder": 1.0,
                "legalContext": 1.0,
                "reconstructability": 1.0,
            },
        }
        validate_payload(payload, "evidence-bundle")

    def test_invalid_bundle_schema_rejects_extra_field(self) -> None:
        payload = {
            "bundleId": "bundle-1",
            "decisionId": "decision-1",
            "metadata": {},
            "pathHistory": [],
            "unexpected": True,
            "invariants": {
                "provenance": 1.0,
                "modelState": 1.0,
                "inputState": 1.0,
                "controls": 1.0,
                "accountability": 1.0,
                "temporalOrder": 1.0,
                "legalContext": 1.0,
                "reconstructability": 1.0,
            },
        }
        with self.assertRaises(ValidationError):
            validate_payload(payload, "evidence-bundle")


if __name__ == "__main__":
    unittest.main()
