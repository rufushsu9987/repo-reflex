from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.collect_evidence import collect_evidence


class EvidenceCollectorTest(unittest.TestCase):
    def _run(self, repo: Path, *args: str) -> None:
        subprocess.run(args, cwd=repo, check=True, capture_output=True, text=True)

    def test_collects_git_evidence_without_exposing_secret(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            self._run(repo, "git", "init", "-b", "main")
            self._run(repo, "git", "config", "user.email", "tests@example.invalid")
            self._run(repo, "git", "config", "user.name", "RepoReflex Tests")
            (repo / "package.json").write_text(json.dumps({"scripts": {"test": "node --test", "lint": "eslint ."}}), encoding="utf-8")
            (repo / "app.txt").write_text("safe=true\n", encoding="utf-8")
            self._run(repo, "git", "add", "package.json", "app.txt")
            self._run(repo, "git", "commit", "-m", "initial")
            token = "ghp_" + "S" * 36
            (repo / "app.txt").write_text(f"safe=true\nAPI_TOKEN={token}\n", encoding="utf-8")
            (repo / ".env").write_text(f"SECRET={token}\n", encoding="utf-8")
            packet = collect_evidence(repo, include_diff=True, max_diff_chars=20_000)
            rendered = json.dumps(packet)
            self.assertNotIn(token, rendered)
            self.assertEqual(packet["repository"]["branch"], "main")
            self.assertGreaterEqual(packet["working_tree"]["change_count"], 1)
            commands = {entry["command"] for entry in packet["detected_verification_commands"]}
            self.assertIn("npm run test", commands)
            self.assertIn("npm run lint", commands)
            self.assertGreaterEqual(packet["working_tree"]["sensitive_paths_skipped"], 1)
            self.assertTrue(packet["redactions"])


if __name__ == "__main__":
    unittest.main()
