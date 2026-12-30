from __future__ import annotations

import ast
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


class RepositoryQualityTest(unittest.TestCase):
    def test_local_markdown_links_resolve(self) -> None:
        broken: list[str] = []
        for markdown in sorted(ROOT.rglob("*.md")):
            if any(part in {".git", "dist", "__pycache__"} for part in markdown.parts):
                continue
            for raw_target in MARKDOWN_LINK.findall(markdown.read_text(encoding="utf-8")):
                target = raw_target.strip().strip("<>").split(maxsplit=1)[0]
                if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                    continue
                path_part = unquote(target.split("#", 1)[0])
                if not path_part:
                    continue
                base = ROOT if markdown.name == "SKILL.template.md" else markdown.parent
                if not (base / path_part).resolve().exists():
                    broken.append(f"{markdown.relative_to(ROOT)} -> {target}")
        self.assertEqual([], broken, "Broken local Markdown links:\n" + "\n".join(broken))

    def test_release_version_is_consistent(self) -> None:
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        release_notes = (ROOT / "docs" / "RELEASE-v0.1.0.md").read_text(encoding="utf-8")
        self.assertRegex(pyproject, r'(?m)^version = "0\.1\.0"$')
        self.assertIn("## [0.1.0] - 2026-08-07", changelog)
        self.assertIn("# RepoReflex v0.1.0", release_notes)

    def test_public_install_and_privacy_promises_are_documented(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("npx skills add rufushsu9987/repo-reflex -g -y", readme)
        self.assertIn("no telemetry", readme.lower())
        self.assertIn("no network calls", readme.lower())
        self.assertIn("private chain-of-thought", readme.lower())

    def test_readmes_document_global_install_script_locations(self) -> None:
        for filename in ("README.md", "README.zh-TW.md"):
            with self.subTest(filename=filename):
                readme = (ROOT / filename).read_text(encoding="utf-8")
                self.assertIn("$SKILL_DIR/scripts/", readme)
                self.assertIn("$SKILL_DIR/scripts/collect_evidence.py", readme)
                self.assertIn("repo-reflex/SKILL.md", readme)
                self.assertIn("~/.claude/skills/repo-reflex/", readme)
                self.assertIn("~/.codex/skills/repo-reflex/", readme)
                self.assertIn("~/.cursor/skills/repo-reflex/", readme)

    def test_bundled_scripts_are_dependency_free_and_do_not_open_network_clients(self) -> None:
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertRegex(pyproject, r"(?m)^dependencies = \[\]$")
        blocked_modules = {"aiohttp", "http", "httpx", "requests", "socket", "urllib.request"}
        violations: list[str] = []
        for script in sorted((ROOT / "scripts").glob("*.py")):
            tree = ast.parse(script.read_text(encoding="utf-8"), filename=str(script))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name in blocked_modules or alias.name.split(".", 1)[0] in blocked_modules:
                            violations.append(f"{script.name}: imports {alias.name}")
                elif isinstance(node, ast.ImportFrom) and node.module and node.module in blocked_modules:
                    violations.append(f"{script.name}: imports from {node.module}")
                elif isinstance(node, ast.Call):
                    for keyword in node.keywords:
                        if keyword.arg == "shell" and isinstance(keyword.value, ast.Constant) and keyword.value.value is True:
                            violations.append(f"{script.name}: uses shell=True")
        self.assertEqual([], violations)


if __name__ == "__main__":
    unittest.main()
