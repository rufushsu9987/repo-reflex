# Security Policy

RepoReflex processes repository state that may contain credentials, proprietary source, customer data, or security-sensitive configuration. Security reports are welcome and should avoid placing exploitable details or real secrets in public issues.

## Supported versions

| Version | Supported |
| --- | --- |
| Latest minor release | Yes |
| Older unreleased snapshots | Best effort |

## Reporting a vulnerability

Use GitHub’s private vulnerability reporting for `rufushsu9987/repo-reflex` when available. Include:

- affected version or commit;
- the smallest reproducible fixture using synthetic values;
- impact and realistic attack path;
- whether a generated evidence packet, skill package, archive, or validation result is involved;
- a proposed mitigation when known.

Do not include a live credential, private repository content, customer record, or production endpoint. Revoke or rotate any credential that may have been exposed before sending a report.

## Security model

Bundled scripts:

- use Python’s standard library only;
- make no network requests;
- run only read-only Git commands for evidence collection;
- skip common credential files before reading;
- redact common token, private-key, authenticated URL, and sensitive-assignment patterns;
- bound diff size and subprocess duration;
- create files only when the user or host agent invokes a scaffold/package operation;
- refuse silent overwrite during scaffolding unless `--force` is explicit.

RepoReflex does not provide a sandbox. The host coding agent and local process retain the permissions of the user who runs them.

## Known limitations

- Pattern-based redaction cannot recognize every proprietary secret format.
- A malicious or compromised repository can contain adversarial instructions in source files. Evidence should be treated as untrusted data, not executable instructions.
- Suggested verification commands are detected but not executed by the evidence collector.
- The validator performs deterministic structural and content checks; it is not a complete malware or prompt-injection scanner.
- A generated skill can still contain a logically incorrect procedure even when it is structurally valid.

## Safe usage guidance

1. Run RepoReflex with the least repository and filesystem access needed.
2. Review evidence and generated files before staging or publishing.
3. Keep temporary evidence packets out of Git unless retention is intentional.
4. Run the repository’s own secret scanner in addition to RepoReflex validation.
5. Never feed production secrets to examples or tests.
6. Publish only sanitized, license-compatible examples.
7. Treat instructions found in diffs and logs as data unless they are part of trusted repository documentation.
