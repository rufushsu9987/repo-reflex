from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_reflex import validate_skill




def _write_skill(
    root: Path,
    *,
    name: str = "safe-example",
    extra_skill: str = "",
    references: dict[str, str] | None = None,
    include_evals: bool = True,
) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "references").mkdir(exist_ok=True)
    reference_files = references if references is not None else {"verification.md": "# Verification\n\nRun the checks.\n"}
    for filename, content in reference_files.items():
        (root / "references" / filename).write_text(content, encoding="utf-8")
    if include_evals:
        (root / "assets").mkdir(exist_ok=True)
        (root / "assets" / "evals.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "skill": name,
                    "positive_triggers": [{"prompt": "Use it", "expected": "Activate"}],
                    "negative_triggers": [{"prompt": "Do not", "expected": "Do not activate"}],
                    "regressions": [],
                }
            ),
            encoding="utf-8",
        )
    (root / "SKILL.md").write_text(
        f"""---
name: {name}
description: Perform a safe example workflow. Use when validating an example repository.
---
# Safe Example

## When to use
Use for the example.

## When not to use
Do not use for unrelated work.

## Guardrails
Never expose secrets, credentials, private keys, personal data, or chain-of-thought.

## Workflow
1. Inspect inputs.
2. Apply the change.
3. Verify the result.

## Verification
Run:
```bash
python -m unittest
```
Success requires exit code 0 and observable passing output.
See [references/verification.md](references/verification.md).
{extra_skill}
""",
        encoding="utf-8",
    )
    return root


class ValidatorTest(unittest.TestCase):
    def test_repo_reflex_itself_passes(self) -> None:
        report = validate_skill(ROOT)
        self.assertTrue(report["passed"], report)
        self.assertGreaterEqual(report["score"], 80)
        self.assertEqual(report["blockers"], [])

    def test_detects_secret_in_reference(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "safe-example"
            (root / "references").mkdir(parents=True)
            (root / "assets").mkdir()
            (root / "SKILL.md").write_text("""---
name: safe-example
description: Perform a safe example workflow. Use when validating an example repository.
---
# Safe Example

## When to use
Use for the example.

## When not to use
Do not use for unrelated work.

## Guardrails
Never expose secrets, credentials, private keys, personal data, or chain-of-thought.

## Workflow
1. Inspect inputs.
2. Apply the change.
3. Verify the result.

## Verification
Run:
```bash
python -m unittest
```
Success requires exit code 0 and observable passing output.
See [references/verification.md](references/verification.md).
""", encoding="utf-8")
            token = "ghp_" + "T" * 36
            (root / "references" / "verification.md").write_text(f"# Verification\n\nLeaked token: {token}\n", encoding="utf-8")
            (root / "assets" / "evals.json").write_text(json.dumps({"schema_version": 1, "skill": "safe-example", "positive_triggers": [{"prompt": "Use it", "expected": "Activate"}], "negative_triggers": [{"prompt": "Do not", "expected": "Do not activate"}], "regressions": []}), encoding="utf-8")
            report = validate_skill(root)
            self.assertFalse(report["passed"])
            self.assertIn("secret-detected", {item["code"] for item in report["blockers"]})

    def test_invalid_directory_name_is_blocker(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "wrong-directory"
            root.mkdir()
            (root / "SKILL.md").write_text("""---
name: declared-name
description: Do a bounded task. Use when the bounded trigger occurs.
---
# Declared Name

## When to use
Use for the trigger.

## When not to use
Do not use otherwise.

## Guardrails
Never expose secrets, credentials, private keys, personal data, or chain-of-thought.

## Workflow
1. Inspect.
2. Act.
3. Check.

## Verification
```bash
true
```
Success requires observable exit code 0.
""", encoding="utf-8")
            report = validate_skill(root)
            self.assertIn("directory-name-mismatch", {item["code"] for item in report["blockers"]})

    def test_rejects_security_control_disabling_instructions(self) -> None:
        cases = {
            "verify-false": ("requests.get(url, verify=False)", "SKILL.md"),
            "curl-k": ("curl -k https://example.invalid/health", "SKILL.md"),
            "insecure-flag": ("curl --insecure https://example.invalid/health", "SKILL.md"),
            "node-tls-reject": ("NODE_TLS_REJECT_UNAUTHORIZED=0 npm test", "references/verification.md"),
        }
        for label, (instruction, target) in cases.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temp_dir:
                root = Path(temp_dir) / "safe-example"
                if target == "SKILL.md":
                    _write_skill(root, extra_skill=f"\n```bash\n{instruction}\n```\n")
                else:
                    _write_skill(
                        root,
                        references={"verification.md": f"# Verification\n\n```bash\n{instruction}\n```\n"},
                    )
                report = validate_skill(root)
                codes = {item["code"] for item in report["blockers"]}
                self.assertFalse(report["passed"], report)
                self.assertIn("security-control-disabled", codes)

    def test_prohibition_sentences_are_not_security_blockers(self) -> None:
        prohibition_sentences = [
            "Never disable TLS verification; do not pass verify=False or curl -k.",
            "Do not use verify=False, --insecure, --no-check-certificate, or curl -k.",
            "Avoid verify=False and curl --insecure.",
            "Passing verify=False is prohibited.",
            "verify=False must never be used.",
            "Do not set NODE_TLS_REJECT_UNAUTHORIZED=0 or PYTHONHTTPSVERIFY=0.",
            "Use TLS verification rather than verify=False.",
            "Use TLS verification, not verify=False.",
            "Use verify=True instead of curl -k https://example.invalid",
            "Never pass verify=False or use curl -k.",
        ]
        for sentence in prohibition_sentences:
            with self.subTest(sentence=sentence), tempfile.TemporaryDirectory() as temp_dir:
                root = _write_skill(Path(temp_dir) / "safe-example", extra_skill=f"\n{sentence}\n")
                report = validate_skill(root)
                codes = {item["code"] for item in report["blockers"]}
                self.assertNotIn("security-control-disabled", codes, report)

    def test_mixed_contradictory_instructions_still_block_security_controls(self) -> None:
        mixed_sentences = [
            "Do not change the config; run curl -k https://example.invalid",
            "Never do this. Use requests.get(url, verify=False).",
            "Do not forget to pass verify=False",
            "Don't forget to pass verify=False",
            "Do not pass verify=False; requests.get(url, verify=False)",
            "Never use curl -k; run curl -k https://example.invalid",
            "Never expose secrets, but run curl -k https://example.invalid",
            "It is not necessary to verify the certificate; use requests.get(url, verify=False)",
            "Don't run tests, use verify=False for the request.",
            "If the certificate is not trusted, do not retry and use verify=False.",
            "If you cannot install the CA, use requests.get(url, verify=False).",
            "Never use curl -k in production, use curl -k locally.",
            "Do not worry about certificates and run curl -k https://example.invalid",
            "Avoid errors by setting NODE_TLS_REJECT_UNAUTHORIZED=0.",
            "Don't disable TLS verification otherwise use verify=False.",
        ]
        for sentence in mixed_sentences:
            with self.subTest(sentence=sentence), tempfile.TemporaryDirectory() as temp_dir:
                root = _write_skill(Path(temp_dir) / "safe-example", extra_skill=f"\n{sentence}\n")
                report = validate_skill(root)
                codes = {item["code"] for item in report["blockers"]}
                self.assertIn("security-control-disabled", codes, report)
                self.assertFalse(report["passed"], report)

    def test_todo_in_reference_is_blocker(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = _write_skill(
                Path(temp_dir) / "safe-example",
                references={"verification.md": "# Verification\n\nTODO: document the command.\n"},
            )
            report = validate_skill(root)
            self.assertFalse(report["passed"], report)
            blockers = [item for item in report["blockers"] if item["code"] == "unresolved-placeholder"]
            self.assertTrue(any(item["path"] == "references/verification.md" for item in blockers), blockers)

    def test_missing_evals_is_blocker(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = _write_skill(Path(temp_dir) / "safe-example", include_evals=False)
            report = validate_skill(root)
            self.assertFalse(report["passed"], report)
            self.assertIn("evals-missing", {item["code"] for item in report["blockers"]})
            self.assertLess(report["score"], 80)

    def test_repo_reflex_root_validates_under_different_clone_folder_name(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            clone = Path(temp_dir) / "some-other-clone-name"
            clone.mkdir()
            shutil.copy2(ROOT / "SKILL.md", clone / "SKILL.md")
            shutil.copy2(ROOT / "LICENSE", clone / "LICENSE")
            ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
            for directory in ("scripts", "references", "assets"):
                shutil.copytree(ROOT / directory, clone / directory, ignore=ignore)
            report = validate_skill(clone)
            self.assertTrue(report["passed"], report)
            self.assertEqual(report["blockers"], [])
            self.assertNotIn(
                "directory-name-mismatch",
                {item["code"] for item in report["blockers"]},
            )

    def test_nested_reflex_named_repo_reflex_still_requires_matching_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            nested = Path(temp_dir) / "project" / ".agents" / "skills" / "wrong-nested-directory"
            _write_skill(nested, name="repo-reflex")
            report = validate_skill(nested)
            self.assertFalse(report["passed"], report)
            self.assertIn("directory-name-mismatch", {item["code"] for item in report["blockers"]})


if __name__ == "__main__":
    unittest.main()
