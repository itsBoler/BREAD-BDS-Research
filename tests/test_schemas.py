import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_records  # noqa: E402

VALID = ROOT / "tests" / "fixtures" / "valid"
INVALID = ROOT / "tests" / "fixtures" / "invalid"

SCRIPT_COMMIT = "8c5556705e1d11468bcdebcada0d856f04246453"
FIXTURE_SHA256 = "3417b51159b67dbeb4328aa1768aeb1344fdb062de725a30b261af7449255426"


def load_fixture(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def errors_for(path: Path, schema: str) -> list[str]:
    return validate_records.validate_record(load_fixture(path), schema)


def valid_pair() -> list[tuple[str, dict]]:
    return [
        ("experiment", load_fixture(VALID / "experiment-observed.json")),
        ("finding", load_fixture(VALID / "finding-observed.json")),
    ]


def behavioral_method(method_id: str, evidence_type: str, tool: str) -> dict:
    return {
        "method_id": method_id,
        "evidence_type": evidence_type,
        "tool": tool,
        "independent": True,
    }


def static_method(
    method_id: str,
    tool: str,
    tool_family: str,
    decompiler: bool,
) -> dict:
    return {
        "method_id": method_id,
        "evidence_type": "binary_analysis",
        "tool": tool,
        "tool_family": tool_family,
        "decompiler": decompiler,
        "independent": True,
    }


def complete_reproducibility() -> dict:
    return {
        "inputs_recorded": True,
        "procedure_recorded": True,
        "environment_recorded": True,
        "script_commit": SCRIPT_COMMIT,
        "input_hashes": [{"name": "fixture", "sha256": FIXTURE_SHA256}],
        "tool_versions": {"gcc": "13.3.0", "readelf": "2.42"},
        "raw_observations": ["synthetic raw output"],
        "normalized_observations": ["synthetic normalized output"],
    }


def make_verified(record: dict, domain: str, methods: list[dict]) -> dict:
    record = copy.deepcopy(record)
    record["claim_type"] = "conclusion"
    record["confidence"] = "VERIFIED"
    record["evidence_domain"] = domain
    record["repetitions"] = 3 if domain == "behavioral" else 1
    record["methods"] = copy.deepcopy(methods)
    record["provenance"] = sorted({method["evidence_type"] for method in methods})
    record["reproducibility"] = complete_reproducibility()
    record["reproduction"] = {
        "clean_checkout": True,
        "separate_run": True,
        "run_id": "synthetic-run-001",
    }
    if domain == "behavioral":
        record["reproduction"].update(
            {
                "fresh_fixture_copy": True,
                "fresh_server_process": True,
            }
        )
    return record


class SchemaTestCase(unittest.TestCase):
    def assertInvalidBoth(self, records: list[tuple[str, dict]], expected: str) -> None:
        for schema, record in records:
            with self.subTest(schema=schema):
                errors = validate_records.validate_record(record, schema)
                self.assertTrue(errors)
                self.assertTrue(
                    any(expected in error for error in errors),
                    errors,
                )


class ValidRecordsTests(SchemaTestCase):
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

    def test_known_tool_family_matching_is_case_insensitive(self) -> None:
        for schema, base in valid_pair():
            with self.subTest(schema=schema):
                record = copy.deepcopy(base)
                record["confidence"] = "CROSS_VALIDATED"
                record["evidence_domain"] = "static_binary"
                record["repetitions"] = 1
                record["methods"] = [
                    static_method("readelf", "READELF", "binutils", False),
                    static_method("r2", "R2", "radare2", False),
                ]
                record["provenance"] = ["binary_analysis"]
                self.assertEqual(
                    validate_records.validate_record(record, schema),
                    [],
                )

    def test_no_valid_fixture_claims_owner_promotion(self) -> None:
        for path in VALID.glob("*.json"):
            record = load_fixture(path)
            promotion = record.get("owner_promotion")
            if isinstance(promotion, dict):
                self.assertIsNot(promotion.get("promoted"), True, path.name)


class InvalidRecordsTests(SchemaTestCase):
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

    def test_cross_validated_behavioral_requires_different_evidence_groups(self) -> None:
        errors = errors_for(
            INVALID / "cross-validated-insufficient-methods.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(
            any("non-community evidence groups" in error for error in errors),
            errors,
        )

    def test_cross_validated_static_requires_distinct_tool_families(self) -> None:
        errors = errors_for(
            INVALID / "cross-validated-static-same-tool.json",
            "finding",
        )
        self.assertTrue(errors)
        self.assertTrue(
            any("distinct known tool_family" in error for error in errors),
            errors,
        )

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

    def test_behavioral_verified_rejects_community_reference_plus_behavior_pack(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = make_verified(
                base,
                "behavioral",
                [
                    behavioral_method("community", "community_reference", "community note"),
                    behavioral_method("pack", "behavior_pack", "Behavior Pack"),
                ],
            )
            records.append((schema, record))
        self.assertInvalidBoth(records, "non-community evidence groups")

    def test_behavior_pack_and_bds_dump_count_as_one_group(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = make_verified(
                base,
                "behavioral",
                [
                    behavioral_method("pack", "behavior_pack", "Behavior Pack"),
                    behavioral_method("dump", "bds_dump", "world dump"),
                ],
            )
            record["confidence"] = "CROSS_VALIDATED"
            records.append((schema, record))
        self.assertInvalidBoth(records, "non-community evidence groups")

    def test_static_verified_rejects_two_decompilers_only(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = make_verified(
                base,
                "static_binary",
                [
                    static_method("ghidra", "ghidra", "ghidra", True),
                    static_method("radare2-decompiler", "radare2-r2ghidra", "radare2", True),
                ],
            )
            records.append((schema, record))
        self.assertInvalidBoth(records, "non-decompiler")

    def test_static_methods_require_controlled_family_and_decompiler_flag(self) -> None:
        for schema, base in valid_pair():
            with self.subTest(schema=schema):
                missing_family = copy.deepcopy(base)
                missing_family["methods"][0].pop("tool_family")
                errors = validate_records.validate_record(missing_family, schema)
                self.assertTrue(errors)
                self.assertTrue(any("tool_family" in error for error in errors), errors)

                invalid_family = copy.deepcopy(base)
                invalid_family["methods"][0]["tool_family"] = "ghidra-headless"
                errors = validate_records.validate_record(invalid_family, schema)
                self.assertTrue(errors)
                self.assertTrue(any("tool_family" in error for error in errors), errors)

                missing_decompiler = copy.deepcopy(base)
                missing_decompiler["methods"][0].pop("decompiler")
                errors = validate_records.validate_record(missing_decompiler, schema)
                self.assertTrue(errors)
                self.assertTrue(any("decompiler" in error for error in errors), errors)

    def test_static_aliases_with_same_family_are_not_distinct(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = copy.deepcopy(base)
            record["confidence"] = "CROSS_VALIDATED"
            record["evidence_domain"] = "static_binary"
            record["repetitions"] = 1
            record["methods"] = [
                static_method("ghidra-a", "ghidra", "ghidra", True),
                static_method("ghidra-b", "ghidra-headless", "ghidra", True),
            ]
            record["provenance"] = ["binary_analysis"]
            records.append((schema, record))
        self.assertInvalidBoth(records, "distinct known tool_family")

    def test_ghidra_headless_cannot_self_declare_other_family(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = make_verified(
                base,
                "static_binary",
                [
                    static_method("ghidra", "ghidra", "ghidra", True),
                    static_method("ghidra-headless", "ghidra-headless", "other", True),
                ],
            )
            records.append((schema, record))
        self.assertInvalidBoth(records, "known tool maps to 'ghidra'")

    def test_ghidra_cannot_self_declare_binutils_family(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = make_verified(
                base,
                "static_binary",
                [
                    static_method("ghidra-a", "ghidra", "ghidra", True),
                    static_method("ghidra-b", "ghidra", "binutils", True),
                ],
            )
            records.append((schema, record))
        self.assertInvalidBoth(records, "known tool maps to 'ghidra'")

    def test_unknown_static_tool_must_declare_other_family(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = copy.deepcopy(base)
            record["confidence"] = "CROSS_VALIDATED"
            record["evidence_domain"] = "static_binary"
            record["repetitions"] = 1
            record["methods"] = [
                static_method("custom", "custom-disassembler", "binutils", False),
                static_method("readelf", "readelf", "binutils", False),
            ]
            record["provenance"] = ["binary_analysis"]
            records.append((schema, record))
        self.assertInvalidBoth(records, "must declare tool_family 'other'")

    def test_other_family_does_not_count_toward_distinct_families(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = copy.deepcopy(base)
            record["confidence"] = "CROSS_VALIDATED"
            record["evidence_domain"] = "static_binary"
            record["repetitions"] = 1
            record["methods"] = [
                static_method("readelf", "readelf", "binutils", False),
                static_method("custom", "custom-disassembler", "other", False),
            ]
            record["provenance"] = ["binary_analysis"]
            records.append((schema, record))
        self.assertInvalidBoth(records, "distinct known tool_family")

    def test_question_and_hypothesis_may_only_be_unverified(self) -> None:
        records = []
        for schema, base in valid_pair():
            for claim_type in ("question", "hypothesis"):
                record = copy.deepcopy(base)
                record["claim_type"] = claim_type
                record["confidence"] = "OBSERVED"
                records.append((schema, record))
        self.assertInvalidBoth(records, "UNVERIFIED")

    def test_question_with_verified_confidence_is_rejected(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = copy.deepcopy(base)
            record["claim_type"] = "question"
            record["confidence"] = "VERIFIED"
            records.append((schema, record))
        self.assertInvalidBoth(records, "UNVERIFIED")

    def test_verified_requires_all_reproducibility_flags_true(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = make_verified(
                base,
                "behavioral",
                [
                    behavioral_method("runtime", "runtime_observation", "BDS console"),
                    behavioral_method("dump", "bds_dump", "world dump"),
                ],
            )
            for flag in (
                "inputs_recorded",
                "procedure_recorded",
                "environment_recorded",
            ):
                record["reproducibility"][flag] = False
            records.append((schema, record))

        for schema, record in records:
            with self.subTest(schema=schema):
                errors = validate_records.validate_record(record, schema)
                for flag in (
                    "inputs_recorded",
                    "procedure_recorded",
                    "environment_recorded",
                ):
                    self.assertTrue(any(flag in error for error in errors), errors)

    def test_verified_requires_script_commit_hashes_tools_and_observations(self) -> None:
        required_fields = (
            "script_commit",
            "input_hashes",
            "tool_versions",
            "raw_observations",
            "normalized_observations",
        )
        for schema, base in valid_pair():
            with self.subTest(schema=schema):
                record = make_verified(
                    base,
                    "behavioral",
                    [
                        behavioral_method("runtime", "runtime_observation", "BDS console"),
                        behavioral_method("dump", "bds_dump", "world dump"),
                    ],
                )
                for field in required_fields:
                    mutated = copy.deepcopy(record)
                    del mutated["reproducibility"][field]
                    errors = validate_records.validate_record(mutated, schema)
                    self.assertTrue(errors)
                    self.assertTrue(
                        any(field in error for error in errors),
                        f"missing {field} errors: {errors}",
                    )

    def test_owner_promotion_owner_must_be_itsBoler(self) -> None:
        records = []
        for schema, base in valid_pair():
            record = make_verified(
                base,
                "behavioral",
                [
                    behavioral_method("runtime", "runtime_observation", "BDS console"),
                    behavioral_method("dump", "bds_dump", "world dump"),
                ],
            )
            record["owner_promotion"] = {
                "promoted": True,
                "owner": "anyone",
                "promoted_at": "2026-12-30T00:00:00Z",
                "evidence_reviewed": True,
            }
            records.append((schema, record))

        for schema, record in records:
            with self.subTest(schema=schema):
                errors = validate_records.validate_record(record, schema)
                self.assertTrue(errors)
                self.assertTrue(
                    any("owner_promotion.owner" in error for error in errors),
                    errors,
                )
                self.assertFalse(
                    any("promoted_at" in error for error in errors),
                    errors,
                )

    def test_owner_promotion_time_requires_time_and_timezone(self) -> None:
        for promoted_at in ("2026-12-30", "2026-12-30T12:00:00"):
            records = []
            for schema, base in valid_pair():
                record = make_verified(
                    base,
                    "behavioral",
                    [
                        behavioral_method("runtime", "runtime_observation", "BDS console"),
                        behavioral_method("dump", "bds_dump", "world dump"),
                    ],
                )
                record["owner_promotion"] = {
                    "promoted": True,
                    "owner": "itsBoler",
                    "promoted_at": promoted_at,
                    "evidence_reviewed": True,
                }
                records.append((schema, record))

            for schema, record in records:
                with self.subTest(schema=schema, promoted_at=promoted_at):
                    errors = validate_records.validate_record(record, schema)
                    self.assertTrue(errors)
                    self.assertTrue(
                        any("promoted_at" in error for error in errors),
                        errors,
                    )


if __name__ == "__main__":
    unittest.main()
