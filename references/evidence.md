# RepoReflex Evidence Record

This record explains why the root skill exists and which observable artifacts support its current behavior. It is not a transcript and does not contain private reasoning.

## Problem evidence

- Coding-agent corrections commonly live only in a session and are difficult to review, version, or reuse after the session ends.
- The open Agent Skills format provides a portable directory for reusable procedures, scripts, references, and assets.
- Existing approaches cover transcript-driven skill editing, general persistent memory, benchmark-driven evolution, and background evolution services; the lightweight repository-evidence capture boundary remains useful.
- A reusable lesson needs bounded activation, an anti-trigger, observable verification, and a way to reject one-off or unverified knowledge.

See `docs/LANDSCAPE.md` in the source repository for the related-work review. The packaged skill does not depend on that project-only document.

## Implementation evidence

| Capability | Observable artifact |
| --- | --- |
| Capture bounded Git evidence | `scripts/collect_evidence.py` |
| Redact credential-like values | `scripts/redact.py` and `scripts/_common.py` |
| Create a repository-local reflex without silent overwrite | `scripts/scaffold_reflex.py` |
| Score structure, triggers, verification, safety, and context size | `scripts/validate_reflex.py` |
| Build a byte-reproducible archive and checksum | `scripts/package_skill.py` |
| Define positive, negative, and regression activation cases | `assets/evals.json` |
| Exercise redaction, collection, scaffolding, validation, examples, links, and packaging | source repository `tests/` |

## Release evidence

The latest observed commands, scores, test count, package integrity result, and blocked external CLI smoke test are recorded in [verification.md](verification.md). The release checksum in `dist/SHA256SUMS` is authoritative for a built artifact.

## Assumptions and limits

- The host coding agent can interpret the current task and repository context semantically.
- Pattern-based redaction is defense-in-depth, not proof that arbitrary proprietary secret formats are absent.
- Trigger fixtures document expected behavior but do not yet run the same semantic benchmark across every supported model and client.
- Correct structure and passing tests do not guarantee that a generated domain procedure is logically correct; human review remains required.
