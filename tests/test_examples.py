from __future__ import annotations

import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_reflex import validate_skill


class ExampleSkillsTest(unittest.TestCase):
    def test_examples_pass_strict_quality_gate(self) -> None:
        for relative in ("examples/pnpm-ci-cache", "examples/terraform-workload-identity"):
            with self.subTest(relative=relative):
                report = validate_skill(ROOT / relative)
                self.assertTrue(report["passed"], report)
                self.assertEqual(report["blockers"], [])
                self.assertEqual(report["warnings"], [])
                self.assertGreaterEqual(report["score"], 80)


if __name__ == "__main__":
    unittest.main()
