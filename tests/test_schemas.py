import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_records  # noqa: E402

VALID = ROOT / "tests" / "fixtures" / "valid"
INVALID = ROOT / "tests" / "fixtures" / "invalid"


def load_fixture(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def errors_for(path: Path, schema: str) -> list[str]:
    return validate_records.validate_record(load_fixture(path), schema)


class ValidRecordsTests(unittest.TestCase):
    def test_valid_experiment_passes(self) -> None:
        self.assertEqual(
            errors_for(VALID / "experiment-observed.json", "experiment"),
            [],
        )

    def test_valid_finding_passes(self) -> None:
        self.assertEqual(
            errors_for(VALID / "finding-observed.json", "finding"),
            [],
        )

    def test_repeated_behavioral_with_three_repetitions_passes(self) -> None:
        self.assertEqual(
            errors_for(VALID / "finding-repeated-behavioral.json", "finding"),
            [],
        )

    def test_static_binary_cross_validation_with_two_tools_passes(self) -> None:
        self.assertEqual(
            errors_for(VALID / "finding-cross-validated-static.json", "finding"),
            [],
        )

    def test_synthetic_binary_manifest_passes(self) -> None:
        record = load_fixture(VALID / "binary-manifest-synthetic.json")
        self.assertEqual(record["target"]["bds_version"], "N/A")
        self.assertEqual(
            errors_for(VALID / "binary-manifest-synthetic.json", "binary-manifest"),
            [],
        )

    def test_no_valid_fixture_claims_owner_promotion(self) -> None:
        for path in VALID.glob("*.json"):
            record = load_fixture(path)
            promotion = record.get("owner_promotion")
            if isinstance(promotion, dict):
                self.assertIsNot(promotion.get("promoted"), True, path.name)


class InvalidRecordsTests(unittest.TestCase):
    def test_behavioral_repeated_requires_three_repetitions(self) -> None:
        errors = errors_for(
            INVALID / "repeated-behavioral-fewer-than-3.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(any("repetitions" in error for error in errors), errors)

    def test_cross_validated_requires_two_method_entries(self) -> None:
        record = load_fixture(VALID / "finding-cross-validated-static.json")
        record["methods"] = record["methods"][:1]
        errors = validate_records.validate_record(record, "finding")
        self.assertTrue(errors)
        self.assertTrue(any("methods" in error for error in errors), errors)

    def test_cross_validated_behavioral_requires_different_evidence_types(self) -> None:
        errors = errors_for(
            INVALID / "cross-validated-insufficient-methods.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(
            any("different evidence_type" in error for error in errors),
            errors,
        )

    def test_cross_validated_static_requires_distinct_tools(self) -> None:
        errors = errors_for(
            INVALID / "cross-validated-static-same-tool.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(any("distinct tools" in error for error in errors), errors)

    def test_verified_requires_reproduction(self) -> None:
        errors = errors_for(
            INVALID / "verified-missing-reproduction.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(any("reproduction" in error for error in errors), errors)

    def test_verified_requires_owner_promotion(self) -> None:
        errors = errors_for(
            INVALID / "verified-missing-owner-promotion.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(any("owner_promotion" in error for error in errors), errors)

    def test_verified_rejects_unpromoted_owner_record(self) -> None:
        errors = errors_for(
            INVALID / "verified-not-promoted.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(any("owner_promotion" in error for error in errors), errors)

    def test_missing_target_version_fails(self) -> None:
        errors = errors_for(INVALID / "missing-target-version.json", "finding")
        self.assertTrue(errors)
        self.assertTrue(any("bds_version" in error for error in errors), errors)

    def test_missing_binary_hash_fails(self) -> None:
        errors = errors_for(
            INVALID / "missing-binary-hash.json",
            "binary-manifest",
        )
        self.assertTrue(errors)
        self.assertTrue(any("binary_sha256" in error for error in errors), errors)

    def test_unknown_confidence_fails(self) -> None:
        errors = errors_for(INVALID / "unknown-confidence.json", "finding")
        self.assertTrue(errors)
        self.assertTrue(any("confidence" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
