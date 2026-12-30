from __future__ import annotations

import random
import string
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

    def test_redaction_preserves_only_path_like_pwd_values(self) -> None:
        preserved = [
            "PWD=/home/alice/project",
            "pwd=/home/alice/project",
            "export PWD=/tmp/work",
            'PWD="/home/alice/project"',
            "pwd='/tmp/work'",
            "+PWD=/home/alice/project",
            "-pwd=/home/alice/project",
            r"PWD=C:\Users\alice\project",
            "pwd=C:/Users/alice/project",
            r"PWD=\\server\share\project",
            "PWD=./relative",
            "pwd=../relative",
            "pwd=~/project",
            "OLDPWD=/home/alice/old",
        ]
        for source in preserved:
            with self.subTest(source=source):
                redacted, findings = redact_text(source)
                self.assertEqual(redacted, source)
                self.assertEqual(findings, [])

    def test_redaction_masks_non_path_pwd_values(self) -> None:
        secrets = {
            "PWD=hunter2secret": "hunter2secret",
            "pwd: SuperSecret99": "SuperSecret99",
            "export PWD=exportsecret99": "exportsecret99",
            'PWD="hunter2secret"': "hunter2secret",
            "+PWD=diffsecret99": "diffsecret99",
            "-pwd=diffsecret99": "diffsecret99",
            "OLDPWD=oldsecret99": "oldsecret99",
            "pwd=relative/secret99": "relative/secret99",
            "PWD=C:secretdrive99": "C:secretdrive99",
        }
        for source, secret in secrets.items():
            with self.subTest(source=source):
                redacted, findings = redact_text(source)
                self.assertNotIn(secret, redacted)
                self.assertIn("[REDACTED]", redacted)
                self.assertIn("sensitive-assignment", summarize_findings(findings))

    def test_redaction_handles_mixed_pwd_path_and_secret_lines(self) -> None:
        source = "PWD=/home/alice/project\nPWD=hunter2secret\npwd: SuperSecret99\n"
        redacted, findings = redact_text(source)
        self.assertIn("PWD=/home/alice/project", redacted)
        self.assertNotIn("hunter2secret", redacted)
        self.assertNotIn("SuperSecret99", redacted)
        self.assertEqual(summarize_findings(findings), {"sensitive-assignment": 2})

    def test_redaction_detects_bare_aws_secret_access_keys(self) -> None:
        documented_example = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
        plus_token = "Ab3+DefGhiJklMnoPqrStuVwXyZ01234567/9AbC"
        access_key_secret = "K7mN2pQ9rS4tU8vW6xY3zA5bC1dE0fG2hI4jL6mN"
        for token in (documented_example, plus_token, access_key_secret):
            self.assertEqual(len(token), 40)
        cases = {
            "standalone-documented": (documented_example, documented_example),
            "standalone-plus-token": (f"token={plus_token}", plus_token),
            "near-akia-same-line": (
                f"aws_access_key_id=AKIAIOSFODNN7EXAMPLE aws_secret_access_key={access_key_secret}",
                access_key_secret,
            ),
            "near-asia-next-line": (
                f"ASIAIOSFODNN7EXAMPLE\nsecret={access_key_secret}\n",
                access_key_secret,
            ),
            "before-access-key": (
                f"{access_key_secret} AKIAIOSFODNN7EXAMPLE",
                access_key_secret,
            ),
        }
        for label, (source, secret) in cases.items():
            with self.subTest(label=label):
                redacted, findings = redact_text(source)
                self.assertNotIn(secret, redacted)
                self.assertIn("aws-secret-key", summarize_findings(findings))

    def test_redaction_detects_random_alphanumeric_bare_aws_secrets(self) -> None:
        alphabets = (
            string.ascii_letters + string.digits,
            string.ascii_letters + string.digits + "+/",
        )
        for alphabet in alphabets:
            rng = random.Random(20261230)
            for _ in range(1000):
                token = "".join(rng.choice(alphabet) for _ in range(40))
                with self.subTest(token=token):
                    redacted, findings = redact_text(token)
                    self.assertNotIn(token, redacted)
                    self.assertIn("aws-secret-key", summarize_findings(findings))

    def test_redaction_preserves_aws_secret_false_positives(self) -> None:
        lowercase_sha = "d670460b4b4aece5915caf5c68d12f560a9fe3e4"
        uppercase_sha = "D670460B4B4AECE5915CAF5C68D12F560A9FE3E4"
        mixed_hex = "aB" * 20
        ordinary_word = "abcdefghijklmnopqrstuvwxyzabcdefghijklmn"
        mixed_alnum_no_symbol = "Abcdefghij1234567890Abcdefghij1234567890"
        readable_path = "components/authentication/LoginPage2View"
        readable_camel_case = "PaymentGatewayClientFactoryProviderImpl2"
        lower_heavy_camel_case = "UserProfileControllerImplV2Configuration"
        low_entropy = "a" * 20 + "B" * 10 + "1" * 9 + "/"
        for token in (
            lowercase_sha,
            uppercase_sha,
            mixed_hex,
            ordinary_word,
            mixed_alnum_no_symbol,
            readable_path,
            readable_camel_case,
            lower_heavy_camel_case,
            low_entropy,
        ):
            with self.subTest(token=token):
                redacted, findings = redact_text(token)
                self.assertEqual(redacted, token)
                self.assertEqual(findings, [])
        redacted, _ = redact_text(f"AKIAIOSFODNN7EXAMPLE {lowercase_sha}")
        self.assertIn(lowercase_sha, redacted)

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
