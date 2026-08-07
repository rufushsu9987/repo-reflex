# Contributing to RepoReflex

RepoReflex values small, verified improvements over broad prompt collections. A contribution should make the capture loop safer, clearer, more portable, or easier to validate.

## Before opening a pull request

1. Open or reference an issue for behavior changes larger than a typo or test fix.
2. Use synthetic fixtures. Never contribute private repository content or real credentials.
3. Keep runtime code dependency-free unless a dependency has a compelling security and maintenance justification.
4. Preserve local-first behavior. New network calls, telemetry, hosted services, and required external model APIs are out of scope for the core skill.
5. Add or update tests for every behavior change.
6. Run:

```bash
make test
make validate
make package
```

## What a new rule needs

A proposed instruction should include:

- the recurring failure or decision it addresses;
- why general agent capability is insufficient;
- observable evidence or a reproducible public fixture;
- a bounded positive trigger;
- a similar negative trigger;
- an exact verification path;
- security and privacy implications;
- the smaller alternatives considered, such as a test or project instruction.

Avoid rules whose only justification is personal preference.

## Code style

- Python 3.10+;
- standard library only;
- type annotations for public functions;
- bounded subprocesses and clear error messages;
- no shell invocation with `shell=True`;
- deterministic output where practical;
- no secret values in logs, exceptions, fixtures, or reports;
- tests use `unittest` and temporary directories.

## Skill style

- Follow the Agent Skills open format.
- Keep `SKILL.md` under 500 lines and preferably under 300.
- Put details into one-level `references/` files.
- Describe what the skill does and when to use it in frontmatter.
- Include anti-triggers and observable verification.
- Add positive, negative, and regression cases to `assets/evals.json`.
- Never claim a command passed when it was not run.

## Pull request checklist

- [ ] The change is focused and justified by a real failure or clear design requirement.
- [ ] Tests pass locally.
- [ ] Root and example skills pass strict validation.
- [ ] Packaging is deterministic.
- [ ] No secrets or private data are present.
- [ ] README and changelog are updated when user-visible behavior changes.
- [ ] Compatibility and limitations are explicit.

## Commit and release discipline

Use clear imperative commit messages. Releases use semantic versioning:

- patch for compatible fixes and stronger guardrails;
- minor for new supported capture behavior or helper capability;
- major for incompatible output or workflow changes.

Generated `.skill` archives and checksums are release assets, not hand-edited source.
