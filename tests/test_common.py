from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts._common import parse_frontmatter, redact_text, run_git, slugify, summarize_findings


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

    def test_redaction_handles_json_query_basic_cookie_aws_connection_and_unclosed_key(self) -> None:
        aws_secret = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
        self.assertEqual(len(aws_secret), 40)
        cases = {
            "json-password": (
                '{"username": "alice", "password": "JsonPassword123"}',
                "JsonPassword123",
            ),
            "query-access-token": (
                "https://example.invalid/callback?access_token=QuerySecret123&state=keep",
                "QuerySecret123",
            ),
            "basic-auth": (
                "Authorization: Basic dXNlcjpCYXNpY1NlY3JldA==",
                "dXNlcjpCYXNpY1NlY3JldA==",
            ),
            "cookie-header": (
                "Cookie: sessionid=CookieSecret123; theme=dark",
                "CookieSecret123",
            ),
            "aws-secret-key": (
                f"profile aws_secret_access_key={aws_secret}",
                aws_secret,
            ),
            "connection-string": (
                "Server=db.example;Database=app;User Id=app;Password=ConnSecret99;Encrypt=true",
                "ConnSecret99",
            ),
            "unclosed-private-key": (
                "before-key\n-----BEGIN RSA PRIVATE KEY-----\nMIIEUnclosedKeyBody\nstill-key\n",
                "MIIEUnclosedKeyBody",
            ),
        }
        for label, (source, secret) in cases.items():
            with self.subTest(label=label):
                redacted, findings = redact_text(source)
                self.assertNotIn(secret, redacted)
                self.assertTrue(findings, f"expected redaction finding for {label}")

    def test_redaction_does_not_treat_shell_pwd_as_password(self) -> None:
        source = "PWD=/home/alice/project\npwd=/home/alice/project\nexport PWD=/tmp/work\n"
        redacted, findings = redact_text(source)
        self.assertEqual(redacted, source)
        self.assertEqual(findings, [])

    def test_run_git_preserves_leading_porcelain_status_space(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True, text=True)
            subprocess.run(["git", "config", "user.email", "tests@example.invalid"], cwd=repo, check=True, capture_output=True, text=True)
            subprocess.run(["git", "config", "user.name", "RepoReflex Tests"], cwd=repo, check=True, capture_output=True, text=True)
            (repo / "tracked.txt").write_text("one\n", encoding="utf-8")
            subprocess.run(["git", "add", "tracked.txt"], cwd=repo, check=True, capture_output=True, text=True)
            subprocess.run(["git", "commit", "-m", "initial"], cwd=repo, check=True, capture_output=True, text=True)
            (repo / "tracked.txt").write_text("two\n", encoding="utf-8")
            status = run_git(repo, ["status", "--short", "--untracked-files=all"])
            self.assertEqual(status, " M tracked.txt")


if __name__ == "__main__":
    unittest.main()
