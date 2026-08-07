from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_reflex import validate_skill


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


if __name__ == "__main__":
    unittest.main()
