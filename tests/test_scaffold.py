from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.scaffold_reflex import scaffold_reflex
from scripts.validate_reflex import validate_skill


class ScaffoldTest(unittest.TestCase):
    def test_scaffold_uses_portable_default_and_requires_completion(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            result = scaffold_reflex(repo, name="Kubernetes Rollout Diagnosis", description="Diagnose stalled Kubernetes rollouts using events and probe state. Use when a Deployment rollout stalls or times out.")
            destination = repo / str(result["path"])
            self.assertEqual(destination, repo / ".agents" / "skills" / "kubernetes-rollout-diagnosis")
            self.assertTrue((destination / "SKILL.md").is_file())
            self.assertTrue((destination / "references" / "evidence.md").is_file())
            self.assertTrue((destination / "references" / "verification.md").is_file())
            self.assertTrue((destination / "assets" / "evals.json").is_file())
            report = validate_skill(destination)
            self.assertFalse(report["passed"])
            self.assertIn("unresolved-placeholder", {item["code"] for item in report["blockers"]})

    def test_scaffold_does_not_overwrite_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            kwargs = {"name": "pnpm-ci-cache", "description": "Use the repository's pnpm cache strategy. Use when editing CI cache steps."}
            scaffold_reflex(repo, **kwargs)
            with self.assertRaises(FileExistsError):
                scaffold_reflex(repo, **kwargs)


if __name__ == "__main__":
    unittest.main()
