from __future__ import annotations

import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts._common import parse_frontmatter, redact_text, slugify, summarize_findings


class CommonHelpersTest(unittest.TestCase):
    def test_slugify_produces_valid_shape(self) -> None:
        self.assertEqual(slugify("  Kubernetes Rollout / Diagnosis  "), "kubernetes-rollout-diagnosis")

    def test_parse_frontmatter_supports_top_level_fields(self) -> None:
        text = """---
name: example-skill
description: \"Does a thing. Use when a thing happens.\"
metadata:
  version: \"1.0.0\"
---
# Example
"""
        fields, body, errors = parse_frontmatter(text)
        self.assertEqual(errors, [])
        self.assertEqual(fields["name"], "example-skill")
        self.assertIn("# Example", body)

    def test_redaction_removes_multiple_secret_classes(self) -> None:
        github_token = "ghp_" + "A" * 36
        aws_key = "AKIA" + "B" * 16
        jwt = "eyJ" + "a" * 12 + "." + "b" * 12 + "." + "c" * 12
        source = f"""GITHUB_TOKEN={github_token}
aws={aws_key}
Authorization: Bearer {'z' * 32}
jwt={jwt}
https://alice:secret@example.invalid/path
"""
        redacted, findings = redact_text(source)
        self.assertNotIn(github_token, redacted)
        self.assertNotIn(aws_key, redacted)
        self.assertNotIn(jwt, redacted)
        self.assertNotIn("alice:secret", redacted)
        self.assertGreaterEqual(sum(summarize_findings(findings).values()), 5)

    def test_redaction_handles_git_diff_assignment_prefix(self) -> None:
        token = "ghp_" + "Q" * 36
        redacted, findings = redact_text(f"+API_TOKEN={token}\n")
        self.assertNotIn(token, redacted)
        self.assertTrue(findings)


if __name__ == "__main__":
    unittest.main()
