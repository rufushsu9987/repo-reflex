# RepoReflex v0.1.0 — Initial release

**Your repository learns from every agent session.**

RepoReflex turns a verified coding-agent fix, explicit user correction, repository diff, and successful checks into a small repository-local Agent Skill with bounded triggers and regression cases.

## Highlights

- Capture, improve, validate, and inventory workflows in one portable `SKILL.md`.
- Evidence-based create / improve / route / skip decision instead of learning every incidental detail.
- Zero-dependency Python helpers for Git evidence collection, deterministic redaction, scaffolding, validation, and packaging.
- Positive, negative, and regression activation cases in `assets/evals.json`.
- A 100-point quality gate covering specification, discoverability, procedure, verification, safety, and context efficiency.
- Local-first operation with no telemetry, daemon, database, proxy, or external model API.
- Deterministic `.skill` archive and SHA-256 checksum.
- Complete pnpm CI cache and Terraform workload identity examples.

## Install

```bash
npx skills add rufushsu9987/repo-reflex -g -y
```

After a verified fix, ask your coding agent:

```text
Capture this fix as a repo reflex.
```

## Compatibility

The canonical skill follows the open Agent Skills directory format. The optional helper scripts require Python 3.10+ and Git; the semantic workflow remains readable without them.

## Verification snapshot

- 17 standard-library unit and repository-quality tests passed.
- The root skill scored 99/100 with zero blockers and zero warnings.
- Both complete example skills scored 100/100 under strict validation.
- Two independent package builds were byte-identical, the checksum verified, and ZIP integrity testing passed.
- The external `npx skills add . --list` smoke test must be repeated from a normal public npm environment because the release-preparation sandbox uses a restricted internal registry.

## Security

Review generated evidence before committing it. Pattern-based redaction is defense-in-depth and cannot identify every proprietary secret format. Keep private transcripts, hidden reasoning, real credentials, customer data, and production endpoints out of captured artifacts.

## Release assets

- `repo-reflex.skill`
- `SHA256SUMS`
- GitHub-generated source archives
