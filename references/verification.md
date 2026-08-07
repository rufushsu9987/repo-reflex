# RepoReflex Verification

This file records checks actually executed against the release candidate. A command is marked passed only when its observable result was produced successfully.

## Required checks

### Unit tests

- Command: `python -m unittest discover -s tests -v`
- Expected: all standard-library unit tests pass with exit code 0.
- Last result: passed on 2026-08-07.
- Observed: 17 tests ran; 17 passed; exit code 0.

### Skill validation

- Command: `python scripts/validate_reflex.py . --strict --json`
- Expected: `passed` is `true`, score is at least 80, and both blocker and warning arrays are empty.
- Last result: passed on 2026-08-07.
- Observed: root `repo-reflex` scored 99/100 with zero blockers and zero warnings. `pnpm-ci-cache` and `terraform-workload-identity` each scored 100/100 under strict validation.

### Reproducible package

- Command: `python scripts/package_skill.py --source . --output dist/repo-reflex.skill`
- Expected: the command exits 0, emits a SHA-256 digest, and the archive contains `SKILL.md`, `scripts/`, `references/`, and `assets/` without project-only test or documentation files.
- Last result: passed on 2026-08-07.
- Observed: two independently built archives were byte-identical. The release package contains 20 files, passes ZIP integrity testing, and `SHA256SUMS` verifies successfully. Rebuild the package after changing this record and treat the checksum file as the final authority.

### Agent Skills discovery

- Command: `npx skills add . --list`
- Expected: the CLI discovers exactly one public skill named `repo-reflex`.
- Last result: environment-blocked on 2026-08-07.
- Observed: Node.js 22.16.0 and npm 10.9.2 were present, but the sandbox’s internal npm mirror returned `404 Not Found` for the public `skills` package. Local format discovery is covered by strict validation; repeat this smoke test from a normal public npm environment before announcement.

## Manual checks

- [x] README promise matches implemented behavior.
- [x] No example contains a real token, private endpoint, customer identifier, or private-key material.
- [x] `SKILL.md` remains below 500 lines and references stay one navigation level deep.
- [x] Natural-language positive and negative trigger cases are understandable without project context.
- [x] Bundled scripts contain no network client or external model API dependency.

## Known limitations

- Pattern-based secret redaction cannot guarantee detection of every proprietary credential format.
- Trigger evals are structured fixtures, not a model-independent semantic benchmark runner.
- The evidence collector can inspect only current repository state; it does not read unavailable conversation history.
- Git commands are read-only, but very large diffs are intentionally truncated.
- The external `skills` CLI smoke test remains to be repeated outside the restricted npm mirror used for release preparation.
