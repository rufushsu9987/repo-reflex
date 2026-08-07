from __future__ import annotations

import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.package_skill import package_skill

MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


class PackageTest(unittest.TestCase):
    def test_package_is_deterministic_and_excludes_project_only_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            first = Path(temp_dir) / "first.skill"
            second = Path(temp_dir) / "second.skill"
            first_result = package_skill(ROOT, first)
            second_result = package_skill(ROOT, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertEqual(first_result["sha256"], second_result["sha256"])
            with zipfile.ZipFile(first) as archive:
                names = set(archive.namelist())
            self.assertIn("SKILL.md", names)
            self.assertIn("scripts/validate_reflex.py", names)
            self.assertIn("references/safe-capture.md", names)
            self.assertIn("references/evidence.md", names)
            self.assertIn("assets/evals.json", names)
            self.assertNotIn("README.md", names)
            self.assertFalse(any(name.startswith("tests/") for name in names))
            self.assertFalse(any(name.startswith("docs/") for name in names))

    def test_packaged_markdown_has_no_broken_local_links(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = Path(temp_dir) / "repo-reflex.skill"
            package_skill(ROOT, archive_path)
            extract_root = Path(temp_dir) / "extracted"
            with zipfile.ZipFile(archive_path) as archive:
                archive.extractall(extract_root)
            broken: list[str] = []
            for markdown in sorted(extract_root.rglob("*.md")):
                for raw_target in MARKDOWN_LINK.findall(markdown.read_text(encoding="utf-8")):
                    target = raw_target.strip().strip("<>").split(maxsplit=1)[0]
                    if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                        continue
                    path_part = unquote(target.split("#", 1)[0])
                    if not path_part:
                        continue
                    base = extract_root if markdown.name == "SKILL.template.md" else markdown.parent
                    if not (base / path_part).resolve().exists():
                        broken.append(f"{markdown.relative_to(extract_root)} -> {target}")
            self.assertEqual([], broken, "Broken packaged links:\n" + "\n".join(broken))


if __name__ == "__main__":
    unittest.main()
