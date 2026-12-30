# Changelog

All notable changes to RepoReflex will be documented here. The project follows Semantic Versioning.

## [Unreleased]

### Fixed

- Preserve leading whitespace in Git porcelain status output so the first unstaged filename is not truncated.
- Include committed fix diffs when the tracked working tree is clean and include redacted contents of untracked text files.
- Expand redaction for JSON password fields, query-string tokens, Basic auth, cookies, connection-string passwords, and unclosed private-key blocks.
- Preserve shell `PWD`/`pwd`/`OLDPWD` assignments only when the value looks like a filesystem path; redact non-path values.
- Detect bare 40-character AWS secret access keys near `AKIA`/`ASIA` access key IDs or as high-entropy random-looking tokens, including alphanumeric ones without `/` or `+`, without redacting Git SHAs, readable paths, CamelCase identifiers, or ordinary words.
- Reject actual security-control-disabling instructions, unresolved TODOs in `references/*.md`, and missing `assets/evals.json` during validation while allowing prohibitive mentions only when the prohibition directly governs the match or a short list of alternatives containing it.
- Document global-install script locations and how to locate the installed skill directory in both READMEs.
- Allow the repository root skill to validate from a differently named clone directory while keeping nested directory-name checks strict.

### Planned

- Inventory overlap report across repository reflexes.
- Additional public examples and model-neutral trigger evaluation fixtures.

## [0.1.0] - 2026-08-07

### Added

- Portable `repo-reflex` Agent Skill with capture, improve, validate, and inventory modes.
- Evidence-based create, improve, route, or skip decision workflow.
- Dependency-free Git evidence collector with bounded redacted diffs.
- Deterministic redaction for common private keys, provider tokens, bearer tokens, JWTs, authenticated URLs, and sensitive assignments.
- Repository-local reflex scaffolder with safe overwrite behavior.
- 100-point structural, discoverability, procedure, verification, safety, and context-efficiency validator.
- Positive, negative, and regression trigger fixtures.
- Deterministic `.skill` packaging and SHA-256 checksums.
- Synthetic pnpm CI cache and Terraform workload identity examples.
- English and Traditional Chinese documentation.
- CI, release workflow, issue templates, security policy, and organic launch playbook.
