import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ConfigurationTests(unittest.TestCase):
    def test_versions_registry_is_pending_and_empty(self) -> None:
        with (ROOT / "config" / "versions.json").open(encoding="utf-8") as handle:
            registry = json.load(handle)
        self.assertEqual(registry["status"], "pending")
        self.assertEqual(registry["versions"], [])

    def test_toolchain_actions_are_full_commit_shas(self) -> None:
        with (ROOT / "config" / "toolchain.json").open(encoding="utf-8") as handle:
            toolchain = json.load(handle)
        for action, sha in toolchain["actions"].items():
            self.assertRegex(sha, r"^[0-9a-f]{40}$", action)

    def test_ci_requirements_are_exactly_pinned(self) -> None:
        lines = [
            line.strip()
            for line in (ROOT / "requirements-ci.txt")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertTrue(lines)
        for line in lines:
            self.assertRegex(line, r"^[A-Za-z0-9_.-]+==[A-Za-z0-9_.+-]+$")


if __name__ == "__main__":
    unittest.main()
