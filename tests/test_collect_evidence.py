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
            changes = {entry["path"]: entry["status"] for entry in packet["working_tree"]["changes"]}
            self.assertIn("app.txt", changes)
            self.assertEqual(changes["app.txt"], " M")
            commands = {entry["command"] for entry in packet["detected_verification_commands"]}
            self.assertIn("npm run test", commands)
            self.assertIn("npm run lint", commands)
            self.assertGreaterEqual(packet["working_tree"]["sensitive_paths_skipped"], 1)
            self.assertTrue(packet["redactions"])

    def _init_repo(self, repo: Path) -> None:
        self._run(repo, "git", "init", "-b", "main")
        self._run(repo, "git", "config", "user.email", "tests@example.invalid")
        self._run(repo, "git", "config", "user.name", "RepoReflex Tests")

    def test_collects_committed_fix_diff_when_worktree_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            self._init_repo(repo)
            (repo / "app.txt").write_text("initial-line\n", encoding="utf-8")
            self._run(repo, "git", "add", "app.txt")
            self._run(repo, "git", "commit", "-m", "initial")
            (repo / "app.txt").write_text("fixed-line\n", encoding="utf-8")
            self._run(repo, "git", "add", "app.txt")
            self._run(repo, "git", "commit", "-m", "fix")
            packet = collect_evidence(repo, include_diff=True, max_diff_chars=20_000)
            diff = packet["working_tree"]["diff"] or ""
            self.assertIn("+fixed-line", diff)
            self.assertIn("-initial-line", diff)
            self.assertTrue(packet["working_tree"]["diff_stat"])

    def test_collects_single_commit_diff_when_repository_has_only_one_commit(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            self._init_repo(repo)
            (repo / "app.txt").write_text("only-commit-line\n", encoding="utf-8")
            self._run(repo, "git", "add", "app.txt")
            self._run(repo, "git", "commit", "-m", "initial fix")
            packet = collect_evidence(repo, include_diff=True, max_diff_chars=20_000)
            diff = packet["working_tree"]["diff"] or ""
            self.assertIn("+only-commit-line", diff)
            self.assertTrue(packet["working_tree"]["diff_stat"])

    def test_collects_untracked_file_contents_and_redacts_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            self._init_repo(repo)
            (repo / "app.txt").write_text("base\n", encoding="utf-8")
            self._run(repo, "git", "add", "app.txt")
            self._run(repo, "git", "commit", "-m", "initial")
            token = "ghp_" + "U" * 36
            (repo / "new-notes.txt").write_text(
                f"untracked-visible-line\nAPI_TOKEN={token}\n", encoding="utf-8"
            )
            (repo / ".env").write_text("SECRET=untracked-sensitive-value\n", encoding="utf-8")
            packet = collect_evidence(repo, include_diff=True, max_diff_chars=20_000)
            rendered = json.dumps(packet)
            diff = packet["working_tree"]["diff"] or ""
            self.assertIn("+untracked-visible-line", diff)
            self.assertIn("new-notes.txt", diff)
            self.assertNotIn(token, rendered)
            self.assertNotIn("untracked-sensitive-value", rendered)
            paths = {entry["path"] for entry in packet["working_tree"]["changes"]}
            self.assertIn("new-notes.txt", paths)
            self.assertNotIn(".env", paths)

    def test_committed_fix_diff_survives_untracked_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            self._init_repo(repo)
            (repo / "app.txt").write_text("initial-line\n", encoding="utf-8")
            self._run(repo, "git", "add", "app.txt")
            self._run(repo, "git", "commit", "-m", "initial")
            (repo / "app.txt").write_text("fixed-line\n", encoding="utf-8")
            self._run(repo, "git", "add", "app.txt")
            self._run(repo, "git", "commit", "-m", "fix")
            (repo / "untracked.txt").write_text("untracked-content\n", encoding="utf-8")
            packet = collect_evidence(repo, include_diff=True, max_diff_chars=20_000)
            diff = packet["working_tree"]["diff"] or ""
            self.assertIn("+fixed-line", diff)
            self.assertIn("+untracked-content", diff)


if __name__ == "__main__":
    unittest.main()
